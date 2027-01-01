#!/usr/bin/env python3
"""FLIGHT PITCH (2026-12-19): flypitch.py [NAME[=DEG] ...] (default: every bird with a flight pose) -- a bird drawn standing
with its trunk tipped up (the sculpt's `trunk` ellipsoid turned `rot` z degrees: a songbird's 20, an owl's 60) flew with the
trunk so tipped, the tail hanging under level wings. Writes flags.flight.pitch (skeleton.js FLIGHT pitch: the body turned
aloft, the wings' stroke, the head and the tail's aim kept level) from that tilt (nbwing.flight_pitch), or DEG where given
(0 takes it out). nbwing.flight writes the same on a generator run; this is for the assets already written (their later
hand passes kept) -- idempotent, run again after a generator."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nbwing import flight_pitch, flight_beat, _rx, _ry, _rz
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../assets/creatures/birds")

BEATS = set(range(28, 51))   # (the beats flight_beat writes: rewritten when run again)

def tilt_of(d):
    return next(((s.get("rot") or [0, 0, 0])[2] for s in d.get("sculpt", {}).get("shape", []) if s.get("id") == "trunk"), None)

def semispan(d):
    """the spread wing's reach from the midline aloft (m): the primaries' tips by forward kinematics of their row bones
       (flyRot fully on), as flyck.py"""
    import math
    P = {p["id"]: p for p in d["parts"]}
    def world(pid):
        o = [0, 0, 0]; q = pid
        while q: o = [a + b for a, b in zip(o, P[q]["pos"])]; q = P[q].get("parent")
        return o
    best = None
    for s in d.get("sculpt", {}).get("shape", []):
        if s.get("id") != "spprim" or not isinstance(s.get("rows"), list): continue
        for r in s["rows"]:
            xb = r.get("bone")
            if not xb or xb not in P: continue
            zb = P[xb]["parent"] if P[xb]["parent"].startswith("wz") else None; yb = P[zb or xb]["parent"]
            c = world(xb); q = world(yb); pz = world(zb) if zb else None
            al = math.radians(P[xb]["flyRot"][0]); be = math.radians(P[yb]["flyRot"][1]); ga = math.radians(P[zb]["flyRot"][2]) if zb else 0
            v = r.get("to") or [r["at"][k] + r["dir"][k] * r["len"] for k in range(3)]
            v = [v[k] - c[k] for k in range(3)]; v = _rx(v, al); v = [v[k] + c[k] for k in range(3)]
            if zb: v = [v[k] - pz[k] for k in range(3)]; v = _rz(v, ga); v = [v[k] + pz[k] for k in range(3)]
            v = [v[k] - q[k] for k in range(3)]; v = _ry(v, be); v = [v[k] + q[k] for k in range(3)]
            best = max(best or 0, abs(v[2]))
    return best

def run(name, deg=None):
    path = os.path.join(D, name + ".json"); txt = open(path).read(); d = json.loads(txt)
    fl = d.get("flags", {}).get("flight")
    if not isinstance(fl, dict): return print(name, "-- no flight pose: left")
    pt = flight_pitch(tilt_of(d)) if deg is None else deg
    L = txt.split("\n"); i = next(k for k, l in enumerate(L) if l.startswith('  "flags": '))
    f2 = {k: v for k, v in fl.items() if k != "pitch"}
    if pt: f2["pitch"] = pt
    ss = semispan(d)   # (STROKE, 2026-12-19: a big wing beats shallower -- only where the beat is the default's)
    if ss and f2.get("beat") in (44, *BEATS): f2["beat"] = flight_beat(ss)
    # (BOB, 2026-12-19: the engine bobs a bird bob x max(.3, leg length) m a stroke -- 9 mm for every small bird, half a
    #  sparrow's height, a hummingbird jumping its own height each beat; scaled down with the wing below a 1.2 m semi-span)
    if ss and f2.get("bob", .03) <= .03: f2["bob"] = round(.03 * min(1.0, max(.05, ss / 1.2)), 4)
    m = re.match(r'(\s*"flags": )(.*?)(,?)\s*$', L[i]); fl_all = json.loads(m.group(2)); fl_all["flight"] = f2
    L[i] = m.group(1) + json.dumps(fl_all) + m.group(3)
    out = "\n".join(L); json.loads(out); open(path, "w").write(out)
    print(name, "tilt", tilt_of(d), "-> pitch", pt, "semispan", ss and round(ss, 2), "-> beat", f2.get("beat"), "bob", f2.get("bob"))

if __name__ == "__main__":
    args = sys.argv[1:] or sorted(f[:-5] for f in os.listdir(D) if f.endswith(".json"))
    for a in args:
        n, _, v = a.partition("="); run(n, float(v) if v else None)
