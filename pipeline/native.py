import ctypes
import hashlib
import os
import platform
import shutil
import subprocess
import threading
from pathlib import Path

import numpy as np

from . import trace
from .paths import CACHE

COMPILERS = ("cc", "gcc", "clang")
COMPILE = ("-O3", "-ffp-contract=off", "-fPIC", "-shared")
_THREADS = (("-static", "-Wa,-muse-unaligned-vector-move"), ("-lpthread",)) if os.name == "nt" else (("-pthread",), ())
MORE = {"tissue/kernels": [((*own, "-fno-math-errno", *_THREADS[0]), _THREADS[1]) for own in (("-march=native",), ())]}
WHOLE, REAL = ctypes.c_int64, ctypes.c_double
WHOLES, REALS = (np.ctypeslib.ndpointer(kind, flags="C_CONTIGUOUS") for kind in (np.int64, np.float64))
NONE = np.iinfo(np.int64).max


@trace.once
def compiled(name, function, *takes):
    source = Path(__file__).parent / f"{name}.c"
    compiler = next(filter(None, map(shutil.which, COMPILERS)), None)
    if compiler is None:
        return None
    ways = MORE.get(name, [((), ())])
    command = (Path(compiler).stem, *COMPILE)
    if name in MORE:
        command = (*command, ways, platform.processor())
    made_from = hashlib.sha256(source.read_bytes() + repr((command, platform.platform())).encode()).hexdigest()
    made = CACHE / f"{name.replace('/', '-')}-{made_from[:16]}.so"
    try:
        if not made.exists():
            tmp = made.with_name(f".tmp.{os.getpid()}.{threading.get_ident()}.{made.name}")
            made.parent.mkdir(exist_ok=True)
            for before, after in ways:
                command = [compiler, *COMPILE, *before, "-o", tmp, source, "-lm", *after]
                done = subprocess.run(command, capture_output=True)
                if not done.returncode:
                    break
            done.check_returncode()
            try:
                os.replace(tmp, made)
            except OSError:
                tmp.unlink(missing_ok=True)
                if not made.exists():
                    raise
        found = getattr(ctypes.CDLL(str(made)), function)
    except (OSError, subprocess.CalledProcessError):
        return None
    found.argtypes, found.restype = takes, None
    return found


@trace.once
def projector():
    terms = np.array([[1e16, 1.0, -1e16]])
    if np.einsum("ni,ni->n", terms, np.ones_like(terms))[0] != 1.0:
        return None
    return compiled("projection", "onto", REALS, REALS, REALS, REALS, WHOLES, WHOLE, WHOLE, REAL, REALS)


def cast():
    axes, met = [REALS] * 3, [WHOLES] * 2
    return compiled("rays", "cast", *axes, WHOLES, WHOLE, WHOLE, WHOLE, WHOLE, ctypes.c_int, *met)


def looks(V, F, directions, step):
    from . import rays

    if cast() is None or not len(F):
        return rays.looks(V, F, directions, step)
    return _looks(np.ascontiguousarray(np.asarray(V, float).T), np.ascontiguousarray(F, np.int64), directions, step)


def _looks(axes, F, directions, step):
    from . import rays

    bits, kept = int(len(F) - 1).bit_length(), {}
    for d in (tuple(np.asarray(d, float).tolist()) for d in directions):
        if (opposite := tuple(-x for x in d)) in kept:
            keys = kept.pop(opposite)
        else:
            u, w, z = rays.across(d, step) @ axes
            i, j = int(np.floor(u.min())), int(np.floor(w.min()))
            tall, wide = int(np.ceil(u.max())) - i + 1, int(np.ceil(w.max())) - j + 1
            keys, kept[d] = np.full((2, tall * wide), NONE)
            cast()(u, w, z, F, len(F), i, j, wide, bits, keys, kept[d])
        keys = keys[keys != NONE]
        yield keys & ((1 << bits) - 1), (keys >> bits) & 1 == 1


def through():
    return compiled(
        "through", "through", WHOLE, REALS, WHOLE, WHOLES, WHOLE, REALS, WHOLE, WHOLES, WHOLE, REAL, WHOLES, WHOLES
    )


def posed():
    small = np.ctypeslib.ndpointer(np.int32, flags="C_CONTIGUOUS")
    return compiled("posed", "posed", WHOLE, WHOLE, small, small, REALS, REALS, REALS)


def folded():
    columns, flags = np.ctypeslib.ndpointer(np.int64, flags="F_CONTIGUOUS"), np.ctypeslib.ndpointer(bool)
    at_rest = REALS, REALS, flags, WHOLES, WHOLES
    return compiled(
        "folded",
        "folded",
        REALS,
        columns,
        WHOLE,
        *at_rest,
        REALS,
        REAL,
        REAL,
        WHOLES,
        WHOLE,
        flags,
        flags,
        REALS,
        REALS,
    )


def search():
    return compiled("nearest", "nearest", REALS, WHOLES, WHOLE, REALS, WHOLES, WHOLE, REAL, WHOLES)


def beside(points):
    from scipy.spatial import cKDTree

    return cKDTree(points, leafsize=1).indices.astype(np.int64)


def nearest(points, order, asked, reach, turn=None, start=None):
    points, asked = (np.ascontiguousarray(a, np.float64) for a in (points, asked))
    if search() is None:
        return _nearest(points, asked, reach)
    if not np.isfinite(points).all():
        raise ValueError("points must be finite")
    found = np.full(len(asked), -1) if start is None else np.array(start, np.int64)
    turn = np.arange(len(asked)) if turn is None else turn
    search()(points, order, len(points), asked, turn, len(asked), reach, found)
    return found


def _nearest(points, asked, reach):
    from scipy.spatial import cKDTree

    found = np.full(len(asked), -1)
    low, high = points.min(axis=0) - reach, points.max(axis=0) + reach
    close = np.flatnonzero(np.all((asked > low) & (asked < high), axis=1))
    tree = cKDTree(points, leafsize=32, balanced_tree=False, compact_nodes=False)
    distance, number = tree.query(asked[close], distance_upper_bound=reach)
    found[close] = np.where(np.isfinite(distance), number, -1)
    return found
