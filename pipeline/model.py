"""Assemble the model: both body sides, four layers, skin weights, palette coordinates."""

import functools
import pickle
from dataclasses import dataclass, field, replace
from typing import NamedTuple

import numpy as np
from scipy.spatial import cKDTree

from . import catalog, forms, geometry, kept, laid, lattice, meshops, parallel, pose, rig, shade, skin, strung
from .paths import BODY, BUILD, build_of

LAYER_ORDER = ("muscles", "bones", "connective", "shell")
# default palette colours, sRGB 0-255
LAYER_COLOR = {
    "muscles": (150, 152, 158),
    "bones": (232, 226, 205),
    "connective": (214, 219, 228),
    "shell": (150, 152, 158),  # the head: same grey as the muscles, so it does not read as a separate layer
}
PALETTE_ROWS = 8  # shade ramp per cell: row 0 darkest
CELL_PX = 4
SHADE_MIN = 0.42  # brightness of fully occluded surface
ISOLATE_SHADE_MIN = 0.72  # shade floor for cells shown alone: their baked occlusion came from hidden neighbours
AO_GAMMA = 1.8  # contrast of the baked occlusion
WEIGHT_SMOOTHING = 3  # rounds of evening out the skin weights over the soft structures
BORDER_STRENGTH = 0.55  # how much the line between two neighbouring structures is darkened


@dataclass
class Layer:
    name: str
    V: np.ndarray  # (n, 3) float32 rest positions
    N: np.ndarray  # (n, 3) float32 normals
    UV: np.ndarray  # (n, 2) float32: u selects the palette cell, v the shade
    joints: np.ndarray  # (n, 4) uint16
    weights: np.ndarray  # (n, 4) float32
    F: np.ndarray  # (m, 3) uint32
    cell: np.ndarray  # (n,) uint16 palette cell of each vertex
    occlusion: np.ndarray  # (n,) float32
    # what is added to position and normal before the skinning (n, k, 6) float32, a pose taking so much of each of the
    # k shapes as `drive` says; None on both where the layer has none
    shapes: np.ndarray | None = None
    drive: forms.Forms | None = None
    limb: np.ndarray | None = None  # (n,) uint8 the limb a vertex is held apart with in the files (forms.limbs)


@dataclass
class Instance:
    """One highlightable structure on one body side."""

    id: str
    structure: catalog.Structure
    cell: int
    side: str
    triangles: int = 0


@dataclass
class Model:
    skeleton: rig.Skeleton
    layers: dict = field(default_factory=dict)
    instances: list = field(default_factory=list)
    # {layer: which of its faces lie on the body's outside}, of a full model whose patches are cut (patches.apply): as
    # the lattice of the body they were cut on says; before, one has to ask that
    outside: dict = field(default_factory=dict)
    # {structure: (joints, weights) of its right side before what the tissue says of it}, of those it says something of
    plain: dict = field(default_factory=dict)
    shapes: forms.Forms | None = None  # of a model without a surface that has them: those its clips still drive

    @property
    def triangles(self):
        return sum(len(layer.F) for layer in self.layers.values())


def shapes_of(m):
    """The shapes (forms.Forms) that the layers of a model have between them, None for none."""
    if m.shapes:
        return m.shapes
    found = {form.id: form for layer in m.layers.values() if layer.drive for form in layer.drive.forms}
    return forms.Forms(list(found.values())) if found else None


def untouched(m):
    """The model as it is without what the tissue says of it (forms.py): the tissue is worked out from it, and what came
    of that must not change where it begins."""
    if not m.plain:
        return m
    meshes, layers = lattice.load_meshes(), {name: replace(layer) for name, layer in m.layers.items()}
    for name in {i.structure.layer for i in m.instances if i.structure.id in m.plain}:
        layer = layers[name]
        layer.V, layer.joints, layer.weights = layer.V.copy(), layer.joints.copy(), layer.weights.copy()
        layer.shapes = layer.drive = layer.limb = None
    for i in m.instances:
        if i.structure.id in m.plain:
            layer, (joints, weights) = layers[i.structure.layer], m.plain[i.structure.id]
            _, V, F = meshes[i.structure.id][0]
            if i.side == "l":
                V, _ = meshops.mirror_x(V, F)
                joints = np.where(weights > 0, m.skeleton.mirror[joints], 0).astype(np.uint16)
            mine = layer.cell == i.cell
            layer.V[mine], layer.joints[mine], layer.weights[mine] = V, joints, weights
    return replace(m, layers=layers, plain={})


def uv_for(cell, occlusion):
    u = (np.asarray(cell) + 0.5) / catalog.PALETTE_CELLS
    v = (0.5 + np.clip(occlusion, 0, 1) * (PALETTE_ROWS - 1)) / PALETTE_ROWS
    return np.stack([u, v], axis=1).astype(np.float32)


def palette_image(colors=None, lifted=()):
    """Default palette, (rows, cells * CELL_PX, 4) uint8.

    `colors` overrides cells: {cell: (r, g, b[, a])}, which then darken as the muscles do. Cells in `lifted` use the
    brighter isolate ramp.
    """
    cells = np.zeros((catalog.PALETTE_CELLS, 4), np.float64)
    cells[:, 3] = 255
    for layer, ranges in catalog.CELL_RANGES.items():
        for lo, hi in ranges:
            cells[lo:hi, :3] = LAYER_COLOR[layer]
    for cell, rgba in (catalog.colors() | (colors or {})).items():
        cells[cell, : len(rgba)] = rgba
    row = np.arange(PALETTE_ROWS) / (PALETTE_ROWS - 1)
    image = np.repeat(cells[None, :, :], PALETTE_ROWS, axis=0)
    image[..., :3] *= (SHADE_MIN + (1 - SHADE_MIN) * row)[:, None, None]
    if len(lifted):
        image[:, list(lifted), :3] = (
            cells[list(lifted), :3][None] * (ISOLATE_SHADE_MIN + (1 - ISOLATE_SHADE_MIN) * row)[:, None, None]
        )
    return np.repeat(np.round(image), CELL_PX, axis=1).astype(np.uint8)


def build(log=print, body=BODY):
    """The model of a body, as build/ holds it: assembled anew when something its assembly used has changed
    (kept.apart)."""
    folder = build_of(body)
    stored = folder / "model.pkl"
    kept.apart("model", "model._store", [stored], log, body)
    return pickle.loads(stored.read_bytes())


def _store():
    (BUILD / "model.pkl").write_bytes(pickle.dumps(_assemble(print), protocol=pickle.HIGHEST_PROTOCOL))


def _split(parts, W):
    """Weights of a muscle's parts [((id, key), V, F)], one below the other, as {(id, key): its own}."""
    return dict(zip([part for part, *_ in parts], np.split(W, np.cumsum([len(V) for _, V, _ in parts])[:-1])))


class Piece(NamedTuple):
    """A mesh of the full model on one side of the body, as one of its layers holds it."""

    structure: catalog.Structure
    key: str
    instance: Instance
    V: np.ndarray
    N: np.ndarray
    F: np.ndarray

    def full(self, value):
        """`value` for each of its vertices."""
        return np.full(len(self.V), value)

    @property
    def part(self):
        return self.structure.id, self.key

    @property
    def fine(self):
        """Whether the lattice is too coarse for it: a sheet, or a small part that keeps the source's surface."""
        return self.structure.own_mesh or self.structure.generate in geometry.MADE


def _pieces(structures, meshes):
    """The instances of the full model, and their meshes layer by layer as it holds them, those of the face last in
    each: the points that come before are the main files' own (pack.py, ports.py). A left one is the exact mirror image
    of the right one."""
    instances, out, face = [], [], catalog.of_a_face()
    for s in structures:
        for name, cell, side in s.instances if s.id in meshes else ():
            instances.append(instance := Instance(name, s, cell, side))
            for key, V, F in meshes[s.id]:
                V, F = meshops.mirror_x(V, F) if side == "l" else (V, F)
                instance.triangles += len(F)
                out.append(Piece(s, key, instance, V, meshops.vertex_normals(V, F), F))
    return instances, sorted(out, key=lambda p: (LAYER_ORDER.index(p.structure.layer), p.structure.id in face))


def _shaded(log):
    """What `_shade` finds, kept by itself (kept.apart): it asks nothing of the weights and is made beside them."""
    stored = BUILD / "shade.npz"
    kept.apart("shade", "model._store_shade", [stored], log, tight=True)
    with np.load(stored) as data:
        return data["ao"], data["line"]


def _store_shade():
    ao, line = _shade(_pieces(catalog.load(), lattice.load_meshes())[1], print)
    lattice.savez(BUILD / "shade.npz", {"ao": ao, "line": line})


def _shade(pieces, log):
    """How open each vertex lies at rest, 0 to 1, and how much a border between two structures darkens it."""
    V, N = (np.concatenate([getattr(piece, a) for piece in pieces]).astype(np.float64) for a in ("V", "N"))
    F = meshops.merge([(piece.V, piece.F) for piece in pieces])[1].astype(np.int64)
    bones = np.concatenate([piece.full(piece.structure.layer == "bones") for piece in pieces])
    fine = np.concatenate([piece.full(piece.fine) for piece in pieces])
    ao, line = np.zeros((2, len(V)))
    body = lattice.load()  # one lattice after the other: each takes 0.4 GB
    grid, label, bone, solid = body.grid, body.label, body.part > 0, body.label > 0
    del body
    ao[bones] = shade.occlusion(V[bones], N[bones], shade.density(bone), grid)
    label[bone] = 0  # borders between soft-tissue structures only
    line[~bones] = shade.borders(V[~bones], shade.border_field(label), grid)
    del label, bone
    solid = shade.density(solid)
    ao[~bones] = shade.occlusion(V[~bones], N[~bones], solid, grid)
    ao **= AO_GAMMA
    _shade_fine(pieces, ao, line, log)
    # the lines between structures, on the outside only near another structure's outside (ADR 23)
    code = {sid: k for k, sid in enumerate(dict.fromkeys(piece.structure.id for piece in pieces))}
    code = np.concatenate([piece.full(code[piece.structure.id]) for piece in pieces])
    return ao, shade.seen_lines(V, N, F, code, line, ~bones, solid, grid, fine)


def _shade_fine(pieces, ao, line, log):
    """The occlusion of the sheets and small parts, in place: by rays against every mesh round them, as the lattice is
    too coarse for them, and lines wherever another structure's outside lies close by (shade.NEAR_FINE)."""
    ends = np.cumsum([len(piece.V) for piece in pieces])[:-1]
    own = [item for item in zip(pieces, np.split(ao, ends), np.split(line, ends)) if item[0].fine]
    if not own:
        return
    lo, hi = (f(np.stack([f(piece.V, axis=0) for piece, *_ in own]), axis=0) for f in (np.min, np.max))
    reach = shade.DISTANCES[-1]
    beside = [p for p in pieces if (p.V.max(axis=0) > lo - reach).all() and (p.V.min(axis=0) < hi + reach).all()]
    tree, right = meshops.triangle_tree(*meshops.merge([(piece.V, piece.F) for piece in beside])), {}
    for piece, ao, line in own:  # parts of the arrays given
        side = piece.V[:, 0] <= 1e-9
        if piece.part in right:  # the left twin, vertex by vertex the mirror image
            ao[:] = right[piece.part]
        else:
            ao[side] = shade.among(piece.V[side], piece.N[side], tree) ** AO_GAMMA
            if side.all():
                right[piece.part] = ao.copy()
            else:  # on the midline: the left half takes the right one's
                nearest = cKDTree(piece.V[side]).query(piece.V[~side] * [-1.0, 1.0, 1.0])[1]
                ao[~side] = ao[side][nearest]
        line[:] = 1.0
    fine = {piece.structure.id for piece, *_ in own}
    log(f"shaded by rays: {sum(len(piece.V) for piece, *_ in own)} vertices of {len(fine)} thin or small structures")


def _bound(skeleton, structures):
    """What `binding` of joints.yaml says of single structures: (those strung between their attachments, {structure id:
    entry}; those handed to a joint by their distance from it; those handed to a hinge's joint by their place along its
    bone, the last two as {structure id: arguments of skin.outward and skin.cut}, for right sides as the meshes are)."""
    binding = skeleton.config["binding"]
    strings = {sid: spec for name, spec in binding.get("strung", {}).items() for sid in spec.get("muscles", [name])}
    joint = lambda spec: skeleton.index(skeleton.joints(spec["joint"])[0])  # noqa: E731
    outward, cuts = binding.get("outward", {}), binding.get("cut", {})
    by_field = {s.id for s in structures if s.layer != "bones"}
    for name, given in (("strung", strings), ("outward", outward), ("cut", cuts)):
        if unknown := set(given) - by_field:
            raise ValueError(f"binding.{name} names no soft structure handed over by the field: {sorted(unknown)}")
    outward = {sid: (joint(spec), *spec["span"], spec.get("blend", 1.0)) for sid, spec in outward.items()}
    return strings, outward, {sid: (joint(spec), *spec["span"]) for sid, spec in cuts.items()}


def _weights(structures, meshes, skeleton, log):
    """The weights of every mesh, a right side each, {(structure id, part key): (joints, weights)}, and the limb of each
    structure by its lattice label.

    The weights of all soft tissue come first, evened out together so that neighbours agree where they touch. Hinges
    (elbow, knee) hand their tissue to the in-between joints after that: evened out in stages, a vertex at the elbow
    would follow upper arm, in-between joint and forearm at once and be drawn towards the axis in a deep bend. Other
    joints before it, where the mixed stages distort less.
    """
    bone_weights, field_ = rig.bone_weights(skeleton, meshes), skin.body_field(log)
    number = {sid: i for i, sid in enumerate(lattice.load_ids(), start=1)}  # lattice label of every structure
    binding, hinges = skeleton.config["binding"], skeleton.hinges
    others = [j for j in skeleton.eases if j not in hinges]
    holding = set(binding.get("hold", ()))  # bones that hold the tissue lying on them
    if unknown := holding - {s.id for s in structures if s.layer == "bones"}:
        raise ValueError(f"binding.hold names no bone: {sorted(unknown)}")
    strings, outward, cuts = _bound(skeleton, structures)
    crooks = {skeleton.index(skeleton.joints(n)[0]): dict(at) for n, at in binding.get("crook", {}).items()}
    besides = {joint: set(at.pop("but", ())) for joint, at in crooks.items()}
    limb_of = skin._limbs(skeleton)
    soft, bones, keys, apart, limbs = [], [], [], {}, {}
    for s in structures:
        for key, V, F in meshes.get(s.id, ()):
            if s.layer == "bones":
                bones.append((V, F, bone_weights[(s.id, key)], s.paired, s.id in holding))
                continue
            limb = limbs[s.id] = field_.structure_limb[number[s.id]]
            W = field_.sample(V, skeleton.mirror, limb)
            if s.joints:
                W = skin.restrict(W, skin.allowed(skeleton, s), V)
            if s.id in cuts:
                W = skin.cut(W, V, skeleton, *cuts[s.id])
            if s.id in outward:
                W = skin.outward(W, V, skeleton, *outward[s.id])
            staged = skin.ease(skin.twist(W, V, skeleton), skeleton, others)
            if not strings.get(s.id, {}).get("evened", True):  # left out of the evening out
                apart[(s.id, key)] = staged
                continue
            soft.append((V, F, staged, limb, field_.joined(V), s.paired))
            keys.append((s.id, key))
    # held at its origin while the rest turns outward, a structure handed over by distance tore into spikes there
    unheld = [k for k, (sid, _) in enumerate(keys) if sid in outward]
    evened = dict(zip(keys, skin.smooth_together(soft, bones, skeleton.mirror, WEIGHT_SMOOTHING, unheld=unheld)))
    evened |= apart
    for name, spec in binding.get("strung", {}).items():
        parts = [((sid, key), V, F) for sid in spec.get("muscles", [name]) for key, V, F in meshes[sid]]
        given = np.concatenate([evened[part] for part, *_ in parts])
        W = strung.weights(skeleton, spec, [(V, F) for _, V, F in parts], given, meshes, bone_weights)
        evened |= _split(parts, W)
    flat = binding.get("laid", {})  # and the broad ones over all of those, each on the ones before

    def carried_by(part, V):
        """Weights of the points of a part as they are by now, a bone's or a soft structure's."""
        return np.tile(bone_weights[part], (len(V), 1)) if part in bone_weights else evened[part]

    field_ = None  # lets 0.7 GB go: the search takes a minute
    for name, spec in flat.get("sheets", {}).items():
        parts = [((sid, key), V, F) for sid in spec.get("muscles", [name]) for key, V, F in meshes[sid]]
        of = lambda ids: [(V, F, carried_by((sid, key), V)) for sid in ids for key, V, F in meshes[sid]]  # noqa: E731
        under, beside, over, follows = (of(spec.get(key, ())) for key in ("under", "beside", "over", "follows"))
        W = np.concatenate([evened[part] for part, *_ in parts])
        over_all = {}, *spec.get("poses", flat["poses"]), *spec.get("also", ())
        matrices = np.array([pose.matrices(skeleton, at) for at in over_all])
        bones_of = [*spec.get("begins", {}).get("from", ()), *(sid for end in spec["ends"] for sid in end["bones"])]
        ends = {sid: meshes[sid] for sid in bones_of}
        found = spec, [(V, F) for _, V, F in parts], W, under, ends, matrices, beside, over, follows
        search = functools.partial(laid.weights, skeleton, *found)
        W = kept.result(f"laid/{name}", search, *found, skeleton.names, skeleton.chains)  # all it asks the skeleton
        evened |= _split(parts, W)
        log(f"laid over what is beneath: {name}, {len(W)} points in {len(matrices)} poses")

    out = {}
    for s in structures:
        for key, V, _ in meshes.get(s.id, ()):
            part = s.id, key
            if s.layer == "bones":
                W = np.tile(bone_weights[part], (len(V), 1))
            else:
                W = evened[part]
                for joint, at in crooks.items():  # the muscles in the crook of a hinge
                    if limbs[s.id] == limb_of[joint] and s.id not in besides[joint]:
                        W = skin.folded(W, V, skeleton, joint, **at)
                W = skin.ease(W, skeleton, hinges)
                if s.joints and s.id not in strings:  # the neighbours it was evened out with may follow others
                    W = skin.restrict(W, skin.allowed(skeleton, s), V)
            out[part] = skin.top_influences(W, skeleton.parents)
    return out


def _moved(fitted, piece):
    """The shapes (n, k, 6) of a piece's vertices: nothing where the tissue says nothing of it."""
    if piece.structure.id not in fitted.rest:
        return np.zeros((len(piece.V), len(fitted.forms.names), 6), np.float32)
    return fitted.shapes(piece.structure.id, piece.instance.side, piece.V.astype(np.float64), piece.F)


def _assemble(log):
    structures, meshes, skeleton = catalog.load(), lattice.load_meshes(), rig.build()
    with parallel.threads(1) as pool:
        shaded = pool.submit(_shaded, log)
        weights = _weights(structures, meshes, skeleton, log)
        ao, line = shaded.result()
    # what the tissue worked out before says of some of them (ADR 46): their surface at rest, weights and shapes
    fitted = forms.load(skeleton, meshes, log)
    plain = {sid: weights[sid, meshes[sid][0][0]] for sid in fitted.rest}
    weights |= {(sid, meshes[sid][0][0]): own for sid, own in fitted.weights.items()}
    meshes = {**meshes, **{sid: [(meshes[sid][0][0], V, meshes[sid][0][2])] for sid, V in fitted.rest.items()}}
    instances, pieces = _pieces(structures, meshes)
    moving = []
    for piece in pieces:
        joints, own = weights[piece.part]
        if piece.instance.side == "l":
            joints = np.where(own > 0, skeleton.mirror[joints], 0).astype(np.uint16)
        moving.append((piece.V, piece.N, piece.F, joints, own))
    # what a raised arm or a bent hip opens is no darker than it is there
    opened = [pose.matrices(skeleton, spec) for spec in skeleton.config["opened"]]
    ao = np.minimum(ao + np.concatenate(shade.freed(moving, opened)), 1) * (1 - BORDER_STRENGTH * line)

    model = Model(skeleton, instances=instances, plain=plain)
    ao = np.split(ao, np.cumsum([len(piece.V) for piece in pieces])[:-1])
    for name in LAYER_ORDER:
        own = [k for k, piece in enumerate(pieces) if piece.structure.layer == name]
        if not own:
            continue
        V, F = meshops.merge([(pieces[k].V, pieces[k].F) for k in own])
        N, joints, weights = (np.concatenate([moving[k][i] for k in own]) for i in (1, 3, 4))
        cell = np.concatenate([pieces[k].full(pieces[k].instance.cell) for k in own]).astype(np.uint16)
        shown = np.concatenate([ao[k] for k in own]).astype(np.float32)
        beside = {}
        if any(pieces[k].structure.id in fitted.rest for k in own):
            beside = dict(shapes=np.concatenate([_moved(fitted, pieces[k]) for k in own]), drive=fitted.forms)
            limb = [fitted.limb(p.structure.id) for p in (pieces[k] for k in own)]
            limb = [n + (n > 0 and pieces[k].instance.side == "l") for n, k in zip(limb, own)]
            beside["limb"] = np.concatenate([pieces[k].full(n) for k, n in zip(own, limb)]).astype(np.uint8)
        model.layers[name] = Layer(
            name,
            V.astype(np.float32),
            N.astype(np.float32),
            uv_for(cell, shown),
            joints,
            weights,
            F.astype(np.uint32),
            cell,
            shown,
            **beside,
        )
        log(f"layer {name:11s} {len(model.layers[name].V):6d} verts {len(model.layers[name].F):6d} tris")
    return model
