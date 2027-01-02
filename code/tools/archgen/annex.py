"""annex.py -- WHAT STANDS ROUND A CHURCH OF THE GOTHIC TABLES (2027-01-01): minster.py builds the church, great.py's kit its mapped surroundings, and the two become one building.

    K = Annex("st-barbara", "St Barbara's Church, Kutna Hora"); K.slab(...); K.block(...); K.grove(...)      as on any Great
    K.done("what stands round it ...", era=, region=, paint=)                                              added to the church's file and finish
    ground(w=, e=, n=, s=)       the `ground` of the church's table entry: a level base as large as the plot, its doors hung; the annex lays what lies on it
A part whose name the church has already is called "outer <name>". The annex's rules name their parts, so none reaches the church; its first match wins."""
import json, os, re
from folded import read
from great import Great
from kit import ROOT, index_add, write_json
GROUND = ("paving", "lawn", "gravel", "sand")


class Annex(Great):
    def write(self, name, title, about, era, region, rules, finish_about, stone, site=None, **extra):
        p = lambda d: os.path.join(ROOT, f"assets/{d}/{name}.json"); A, F = read(p("architecture")), json.load(open(p("finishes"))); mine = self.D.parts
        new = {n: f"outer {n}" if n in A["parts"] else n for n in mine}; low = {n for r in GROUND for n in self.roles.get(r, ()) if n in getattr(self, "low", ()) or mine.get(n, {}).get("type") == "prism"}
        if self.doors:
            by = {}
            for d in self.doors: by.setdefault((d[4], d[5]), []).append(list(d[:4]))
            for k, ((w, h), at) in enumerate(by.items()): n = f"outer doors {k + 1}"; mine[n] = {"type": "marker", "role": "door", "data": {"w": w, "h": h}, "at": at}; new[n] = n; self.D.build.append(n)
        b = [n for n in self.D.build if n in new]; A["build"] = [*[new[n] for n in b if n in low], *A["build"], *[new[n] for n in b if n not in low]]; A["parts"].update({new[n]: d for n, d in mine.items()})
        panes = [f"{new[n]} glass" for n in self.G if n in new]; out = []
        for r in rules:
            q = r.get("parts"); q = panes if q == ["kind:glass"] else [new.get(n, n) for n in ([q] if isinstance(q, str) else q or [])]
            if q: out.append({**r, "parts": q})
        A["_about"] = re.sub(r" NOT BUILT: [^.]*\\.", "", A["_about"]).replace(" Plan after (c)", f" {about} Plan after (c)"); A.update(era=era, region=region); F["rules"] = out + F["rules"]
        write_json(f"assets/architecture/{name}.json", A); write_json(f"assets/finishes/{name}.json", F)
        if self.doors:
            f = p("doors"); D = json.load(open(f)) if os.path.exists(f) else {"name": f"{title}: doors", "building": name, "_about": f"{title}: its doors", "doors": []}; by = {}
            for d in self.doors: by.setdefault((d[6], d[7], str(d[8])), ([], d[8]))[0].append([d[0], d[2]])
            D["doors"] = [d for d in D["doors"] if not d.get("markers")] + [{"markers": True, "near": n, "style": s, "leaves": l, **kw} for (s, l, _), (n, kw) in by.items()]; write_json(f"assets/doors/{name}.json", D); index_add(("Doors", f"doors/{name}"))
        print(f"{name}: {len(mine)} parts round it, {len(A['parts'])} in all")


def ground(w=20, e=14, n=14, s=14, wide=5, **k):
    def lay(S, P): S.site(w=w, e=e, n=n, s_=s, **k); S.pave("flags before the front", [(-wide, S.z1 + .1), (-wide, S.z1 + 3), (wide, S.z1 + 3), (wide, S.z1 + .1)], "sand", h=.07)
    return lay
