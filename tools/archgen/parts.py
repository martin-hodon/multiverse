"""PARTS OVER PLACES: the part constructors the village-family generators share (riverside.py, harbour.py,
caerphilly.py) -- each takes its places as tuples (x, y, z[, yaw]) after its own numbers, and a part placed at several
places is one part with several `at`s. (kit.py's `at` is the landmark scripts' single rounded place instead.)"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def at(*pts): return [list(p) if len(p) == 4 else [*p, 0] for p in pts]


def box(w, l, h, *pts, **k): return {"type": "box", "width": w, "length": l, "height": h, "at": at(*pts), **k}


def col(r, h, *pts, sides=8, **k): return {"type": "column", "radius": r, "height": h, "sides": sides, "at": at(*pts), **k}


def item(path, *pts, **k): return {"type": "item", "item": path, "at": at(*pts), **k}


# (2026-12-01, for civic.py: the walls, the roof and the vault a small civic building is made of)
def enclosure(rect, t, h, faces, *pts, **k):
    """walls round a rect plan [w, d], `faces` {"0": front (+z), "1": +x, "2": back, "3": -x} each its openings"""
    return {"type": "enclosure", "plan": {"rect": list(rect)}, "thickness": t, "height": h, "faces": faces, "at": at(*pts), **k}


def opening(width, springing, sill=0, profile="flat", glass=False, pattern="1", **k):
    """one face's openings: `pattern` how many ("1", or 2 with a `middle` -- a door between windows)"""
    return {"pattern": pattern, "width": width, "sill": sill, "springing": springing, "head": {"profile": profile}, "glass": glass, **k}


def roof(form, w, l, pitch, overhang, *pts, **k):
    return {"type": "roof", "form": form, "width": w, "length": l, "pitch": pitch, "overhang": overhang, "at": at(*pts), **k}


def dome(r, *pts, sides=12, thickness=0, profile="semicircular", **k):
    return {"type": "dome", "sides": sides, "radius": r, "thickness": thickness, "head": {"profile": profile}, "at": at(*pts), **k}


def marker(role, *pts, repeat=None, **data):
    return {"type": "marker", "role": role, "at": at(*pts), "data": data, **({"repeat": repeat} if repeat else {})}


def write_asset(base, path, doc):
    """assets/<base>/<path>.json, indented one space"""
    full = os.path.join(ROOT, "assets", base, path + ".json")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w").write(json.dumps(doc, indent=1) + "\n")
