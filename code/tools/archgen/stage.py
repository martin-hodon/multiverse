"""stage.py -- A YARD THAT WRITES ITSELF (2027-01-01): meshes, rows of bars, panes and engine parts gathered by ROLE (what they are painted
as), then the building, its finish, its doors and their places in the catalogue written in one call. Used by crystal_palace.py, pompidou.py,
birds_nest.py and casa_mila.py.

    S = Stage("centre-pompidou", "Centre Pompidou")
    S.share("white", "columns", key, lambda: M3()..., SITE.place(x, y, z))     as aachen_kit's Yard: one piece, many places
    S.add("floor", "level 1", {"type": "flight", ...}, about)                  a part of the engine's own
    S.air("hall", outline, y0, y1); S.door(x, y, z, yaw, w, h)
    S.write(ABOUT, {"white": ("#f2f2ee", "#dcdcd6"), "floor": {"pattern": ...}}, era=..., region=...)"""
import math
from aachen_kit import SITE, M3, Buf, Yard, r4
from kit import index_add, write_json
from monument import Site

PI, Q = math.pi, math.pi / 2


class Bars:
    """straight tubes between points, drawn by the engine (truss.js)"""
    def __init__(self, w, h=None, caps=False): self.w, self.h, self.caps, self.V = w, h or w, caps, []
    def line(self, *P):
        """a run through the points"""
        self.V += [[r4(c) for p in (a, b) for c in p] for a, b in zip(P, P[1:]) if math.dist(a, b) > .01]; return self
    def part(self, **kw): return {"type": "bars", "lines": self.V, "w": self.w, "h": self.h, "caps": self.caps, **kw}


class Sheet(Buf):
    """faces seen from both sides: panes, flat iron, cloth"""
    def quad(self, a, b, c, d): self.poly([a, b, c, d]); return self
    def strip(self, a, b, w, n=(0, 0, 1)):
        """a flat bar from a to b, w across, lying in the plane whose normal is n"""
        d = [b[i] - a[i] for i in range(3)]; s = (d[1] * n[2] - d[2] * n[1], d[2] * n[0] - d[0] * n[2], d[0] * n[1] - d[1] * n[0]); k = w / 2 / (math.hypot(*s) or 1)
        return self.quad(*[tuple(p[i] + e * k * s[i] for i in range(3)) for p, e in ((a, -1), (b, -1), (b, 1), (a, 1))])


class Stage(Yard):
    def __init__(self, key, name): super().__init__(); self.key, self.name, self.rooms, self.doors, self.last, self.head, self.tail = key, name, [], [], [], [], []

    def add(self, role, name, d, about=None, at=None): return self.put(role, name, {k: v for k, v in d.items() if k != "at"}, at or d.get("at") or [SITE.place()], about=about)
    def after(self, *names):
        """these are built after all the rest, in this order (what hangs or stands on several floors at once)"""
        self.tail += names
    def first(self, *names):
        """and these before the rest: a frame that carries the floors"""
        self.head += names
    def item(self, name, path, at, **kw): self.last.append((name, {"type": "item", "item": "items/" + path, "at": [[r4(c) for c in p] for p in at], **kw}, None))
    def part(self, name, d, about=None): self.last.append((name, d, about))
    def air(self, name, P, y0, y1, hole=None): self.rooms.append((f"room: {name}", {"type": "interior", "plan": {"points": [[r4(x), r4(z)] for x, z in P]}, **({"hole": {"points": [[r4(x), r4(z)] for x, z in hole]}} if hole else {}), "height": r4(y1 - y0), "at": [[0, r4(y0), 0, 0]]}, None))
    def door(self, x, y, z, yaw, w, h): self.doors.append(([r4(x), r4(y), r4(z), r4(yaw)], r4(w), r4(h)))

    def write(self, about, paint, stone=("#d8d4ca", "#c6c1b5"), look=None, rules=(), finish_about="", **extra):
        """`paint` {role: (colour, its shade) | a finish rule's own keys}; `look` how its doors are made (assets/doors)"""
        self.flush(); S = Site(self.key, self.name); foot = lambda d: (min(d["verts"][1::3]) if d["type"] == "mesh" else min(min(l[1], l[4]) for l in d["lines"]) if "lines" in d else 0) + min(a[1] for a in d["at"])
        late = lambda p: next((i for i, n in [*enumerate(self.tail, 1), *enumerate(self.head, -len(self.head))] if p[0] == n or p[0].startswith(n + " ")), 0)
        for n, d, a in [*sorted(self.parts, key=lambda p: (late(p), foot(p[1]))), *self.last, *self.rooms]: S.D.add(n, d, a)
        for i, (w, h) in enumerate(sorted({d[1:] for d in self.doors})): S.D.add(f"doors {i + 1}", {"type": "marker", "role": "door", "at": [d[0] for d in self.doors if d[1:] == (w, h)], "data": {"w": w, "h": h}})
        if missing := set(self.role) - set(paint): print("  no paint for", sorted(missing))
        R = [{"parts": sorted(self.role[r]), **(p if isinstance(p, dict) else {"color": p[0], "accent": p[1], "pat": "plain"})} for r, p in paint.items() if r in self.role]
        S.write(about, [*rules, *R], {"color": stone[0], "accent": stone[1], "pat": "plain"}, finish_about or f"{self.name} (code/tools/archgen).", **extra)
        if self.doors: write_json(f"assets/doors/{self.key}.json", {"name": f"{self.name}: doors", "building": self.key, "_about": f"the doors of {self.name}", "doors": [{"markers": True, **(look or {"style": "modern"})}]}); index_add(("Doors", f"doors/{self.key}"))
        print("parts", len(S.D.parts))


def tread(n, rise, run, w, soffit=.3, landing=0, **kw): return {"type": "flight", "steps": n, "rise": r4(rise), "run": r4(run), "width": r4(w), "soffit": soffit, "landing": landing, **kw}


def climb(S, role, name, foot, d, w, y0, y1, n, run, about=None, **kw):
    """a straight flight of n steps from `foot` (its middle on the plan) along d, (1, 0), (0, 1) ..., up from y0 to y1"""
    yaw = math.atan2(-d[1], d[0]); return S.add(role, name, tread(n, (y1 - y0) / n, run, w, **kw), about, [[r4(foot[0] - d[1] * w / 2), r4(y0), r4(foot[1] + d[0] * w / 2), r4(yaw)]])


def panel(m, p, q, y0, y1, t=.25):
    """a straight piece of wall from p to q on the plan, t thick, added to the mesh m"""
    k = math.dist(p, q); n = ((q[1] - p[1]) / k * t / 2, -(q[0] - p[0]) / k * t / 2)
    return m.rings([[(c[0] + s * n[0], y, c[1] + s * n[1]) for s, y in ((-1, y0), (1, y0), (1, y1), (-1, y1))] for c in (p, q)])


def lift(S, name, x, z, yaw, stops, speed=2, R=1.72, t=.14, role="lift", about=None):
    """a passenger lift in a round shaft about (x, z), its doors looking along `yaw` (0: +z); `stops` [(floor, the shaft's head over it)]"""
    door = {"5": [{"at": 0, "width": .8, "sill": 0, "springing": 2.15, "head": {"profile": "flat"}, "glass": False}]}; at = lambda y, a: [[r4(x), r4(y), r4(z), r4(a)]]
    for i, (y, h) in enumerate(stops):
        for a, b, f in [(y, y + h, door)] + ([(y + h, stops[i + 1][0], {})] if i + 1 < len(stops) else []):
            S.add(role, f"{name} shaft", {"type": "enclosure", "plan": {"sides": 12, "radius": R}, "thickness": t, "height": r4(b - a), "openings": [], "faces": f}, about, at(a, yaw + PI)); about = None
    S.part(name, {"type": "marker", "role": "elevator", "at": at(stops[0][0], yaw - Q), "data": {"ys": [r4(y) for y, _ in stops], "door": r4(R * math.cos(PI / 12)), "wall": t, "shaft": [-1.2, 1.2, -.8, .8], "speed": speed}}, "the lift (elevators.js)")
