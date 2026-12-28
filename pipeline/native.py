"""What takes the checks longest, in C (ADR 4.5): the rays of `rays.looks` (rays.c), in a quarter of the time that NumPy
takes for them step by step, and the points nearest to others (nearest.c), in half of SciPy's. The results are the same,
one by one and in the same order (tests/test_native.py).

The machine's C compiler makes each file once and leaves it in .cache/. Without one, everything runs in NumPy and SciPy.
"""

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

# the first of these the machine has: MinGW on Windows brings gcc and no cc
COMPILERS = ("cc", "gcc", "clang")
# a product and a sum are rounded each by itself, as in NumPy
COMPILE = ("-O3", "-ffp-contract=off", "-fPIC", "-shared")
# What else a source is compiled with, before its name and after it, one way after the other until one compiles it: the
# kernels of the tissue run on threads of their own and may use all that this processor has. Windows gives a thread's
# stack no more than 16 bytes of alignment: there vectors are moved as if they had none, and its threads are linked in
_THREADS = (("-static", "-Wa,-muse-unaligned-vector-move"), ("-lpthread",)) if os.name == "nt" else (("-pthread",), ())
MORE = {"tissue/kernels": [((*own, "-fno-math-errno", *_THREADS[0]), _THREADS[1]) for own in (("-march=native",), ())]}
WHOLE, REAL = ctypes.c_int64, ctypes.c_double
WHOLES, REALS = (np.ctypeslib.ndpointer(kind, flags="C_CONTIGUOUS") for kind in (np.int64, np.float64))
NONE = np.iinfo(np.int64).max  # on a line that meets no face


@trace.once
def compiled(name, function, *takes):
    """`function` of <name>.c, which takes these types, or None where nothing compiles it. Who calls it is recorded as
    reading that file."""
    source = Path(__file__).parent / f"{name}.c"
    compiler = next(filter(None, map(shutil.which, COMPILERS)), None)
    if compiler is None:
        return None
    ways = MORE.get(name, [((), ())])
    command = (Path(compiler).stem, *COMPILE)
    if name in MORE:  # and for what processor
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
            except OSError:  # Windows, where another thread was first and has it loaded
                tmp.unlink(missing_ok=True)
                if not made.exists():
                    raise
        found = getattr(ctypes.CDLL(str(made)), function)
    except (OSError, subprocess.CalledProcessError):
        return None
    found.argtypes, found.restype = takes, None
    return found


def cast():
    """What casts the rays of one direction and of the opposite one, or None."""
    axes, met = [REALS] * 3, [WHOLES] * 2
    return compiled("rays", "cast", *axes, WHOLES, WHOLE, WHOLE, WHOLE, WHOLE, ctypes.c_int, *met)


def looks(V, F, directions, step):
    """`rays.looks`, compiled where there is a compiler."""
    from . import rays  # here, not above: a model that something of this file helps to make would hold rays.py too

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


def search():
    """What finds the points nearest to others, or None."""
    return compiled("nearest", "nearest", REALS, WHOLES, WHOLE, REALS, WHOLE, REAL, WHOLES)


def beside(points):
    """The points' numbers in an order that puts neighbours beside each other, for `nearest`."""
    from scipy.spatial import cKDTree

    return cKDTree(points, leafsize=1).indices.astype(np.int64)


def nearest(points, order, asked, reach):
    """For each place of `asked` the number of the one of `points` nearest to it, or -1 where none is closer than
    `reach`; of two at the same place either. `order`: `beside` of the points, in this pose or in another."""
    points, asked = (np.ascontiguousarray(a, np.float64) for a in (points, asked))
    if search() is None:
        return _nearest(points, asked, reach)
    if not np.isfinite(points).all():
        raise ValueError("points must be finite")  # as SciPy says; compared in C they would only never be the nearest
    found = np.empty(len(asked), np.int64)
    search()(points, order, len(points), asked, len(asked), reach, found)
    return found


def _nearest(points, asked, reach):
    from scipy.spatial import cKDTree

    found = np.full(len(asked), -1)
    low, high = points.min(axis=0) - reach, points.max(axis=0) + reach
    close = np.flatnonzero(np.all((asked > low) & (asked < high), axis=1))
    # a tree split in the middle of its boxes: built and asked sooner than a balanced one
    tree = cKDTree(points, leafsize=32, balanced_tree=False, compact_nodes=False)
    distance, number = tree.query(asked[close], distance_upper_bound=reach)
    found[close] = np.where(np.isfinite(distance), number, -1)
    return found
