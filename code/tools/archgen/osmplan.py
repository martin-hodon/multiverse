#!/usr/bin/env python3
"""GROUND PLANS FROM A SURVEY (2026-12-21): a landmark's buildings, walls and water as OpenStreetMap maps them, as plan
polygons in the asset's frame -- metres, +x east, +z south, y up -- so a generator builds to the outline instead of an
estimate ("ESTIMATED: the plan" -- Malbork's three blocks, docs/arch-fidelity.md 3).

Data (c) OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright): an asset built on it says so
in its _about. Kept as a small EXTRACT per site (code/tools/archgen/osm/<site>.json): only the ways and relations of the
site's box that are buildings, historic, barriers, towers, water -- with their tags and their points.

    python3 code/tools/archgen/osmplan.py fetch malbork 54.0360,19.0230,54.0450,19.0330
    python3 code/tools/archgen/osmplan.py fetch machu-picchu S,W,N,E '"highway"~"steps|footway|path"' '"landuse"'   # + extra kinds
    python3 code/tools/archgen/osmplan.py nodes great-wall S,W,N,E                # + tagged points (towers, peaks with ele)
    python3 code/tools/archgen/osmplan.py clip great-wall                         # drop what lies wholly outside the box
    python3 code/tools/archgen/osmplan.py show malbork [N]            # the outlines, largest first, in metres
    python3 code/tools/archgen/osmplan.py svg malbork out.svg ["Zamek w Malborku" 200]   # a drawing (round one feature, m)

In a generator:
    from osmplan import Site
    S = Site("malbork", origin=(54.0395, 19.0283), yaw=0)       # origin: the asset's 0 (lat, lon); yaw: degrees, the frame
    hi = S.outline(name="Zamek Wysoki")                         # [[x, z], ...] outer ring (largest), closed points dropped
    walls = S.lines(barrier="city_wall")                         # every matching open way: [[[x, z], ...], ...]
    for f in S.find(building="castle"): f.name, f.tags, f.rings  # every feature, rings = [outer, *inners]
"""
import json, math, os, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "osm")
MIRRORS = ["https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter",
           "https://maps.mail.ru/osm/tools/overpass/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
ATTRIBUTION = "(c) OpenStreetMap contributors, ODbL 1.0"
# (only what a plan needs is kept: not the businesses' phone numbers, mails and opening hours that some outlines carry)
KEEP = ("name", "name:en", "name:de", "name:pl", "name:fr", "building", "building:part", "building:levels", "building:min_level", "height",
        "min_height", "roof:shape", "roof:height", "roof:levels", "roof:colour", "roof:material", "building:material", "building:colour",
        "historic", "castle_type", "barrier", "man_made", "tower:type", "natural", "water", "waterway", "bridge", "layer", "amenity",
        "religion", "denomination", "start_date", "wikidata", "wikipedia", "type",
        "highway", "step_count", "landuse", "place", "leisure", "surface", "area", "ele", "tourism", "natural")
KINDS = ['"building"', '"historic"', '"barrier"', '"man_made"="tower"', '"natural"="water"', '"waterway"', '"bridge"']


def fetch(site, bbox, tries=4, extra=()):
    """the site's box (south,west,north,east) from Overpass -- every mirror in turn, backing off -- into osm/<site>.json;
    `extra`: more selectors beside KINDS (2026-12-22, machu-picchu: '"highway"~"steps|footway|path"', '"landuse"', '"place"')"""
    sel = "".join(f"way[{k}]({bbox});relation[{k}]({bbox});" for k in (*KINDS, *extra))
    q = f"[out:json][timeout:120];({sel});out geom;"
    data = urllib.parse.urlencode({"data": q}).encode()
    wait = 10
    for attempt in range(tries):
        for url in MIRRORS:
            try:
                req = urllib.request.Request(url, data=data, headers={"User-Agent": "arch-plan-fetch/0.1"})
                body = urllib.request.urlopen(req, timeout=150).read()
                if not body.lstrip().startswith(b"{"): continue      # (busy: an HTML or text page)
                d = json.loads(body)
            except Exception as e:
                print(f"  {url}: {type(e).__name__}", file=sys.stderr); continue
            keep = []
            for e in d.get("elements", []):
                g = e.get("geometry"); m = e.get("members")
                tags = {k: v for k, v in e.get("tags", {}).items() if k in KEEP}
                if e["type"] == "way" and g: keep.append({"id": e["id"], "type": "way", "tags": tags, "pts": [[p["lat"], p["lon"]] for p in g]})
                elif e["type"] == "relation" and m:
                    keep.append({"id": e["id"], "type": "relation", "tags": tags,
                                 "members": [{"role": x.get("role", ""), "pts": [[p["lat"], p["lon"]] for p in x.get("geometry", []) if p]} for x in m if x.get("type") == "way" and x.get("geometry")]})
            os.makedirs(DIR, exist_ok=True)
            out = {"site": site, "bbox": bbox, "fetched": time.strftime("%Y-%m-%d"), "source": url.split("/")[2], "attribution": ATTRIBUTION, "elements": keep}
            json.dump(out, open(os.path.join(DIR, site + ".json"), "w"), separators=(",", ":"))
            print(f"{site}: {len(keep)} features from {out['source']}")
            return out
        time.sleep(wait); wait *= 2
    raise SystemExit(f"{site}: no Overpass mirror answered")

NODE_KINDS = ['"historic"', '"man_made"="tower"', '"man_made"="watchtower"', '"natural"="peak"', '"natural"="saddle"', '"barrier"="gate"']


def fetch_nodes(site, bbox, tries=4, extra=()):
    """the site's tagged POINTS (towers, ruins, peaks with their `ele`, gates) added to osm/<site>.json as one-point
    features (type "node"; a Feature with one point: its centre is the point). Run after `fetch` (2026-12-22, Great Wall:
    its watchtowers are mapped as points)"""
    p = os.path.join(DIR, site + ".json"); have = json.load(open(p))
    sel = "".join(f"node[{k}]({bbox});" for k in (*NODE_KINDS, *extra))   # (`extra`: as fetch's -- '"name"', '"tourism"')
    data = urllib.parse.urlencode({"data": f"[out:json][timeout:90];({sel});out;"}).encode()
    wait = 10
    for attempt in range(tries):
        for url in MIRRORS:
            try:
                req = urllib.request.Request(url, data=data, headers={"User-Agent": "arch-plan-fetch/0.1"})
                body = urllib.request.urlopen(req, timeout=120).read()
                if not body.lstrip().startswith(b"{"): continue
                d = json.loads(body)
            except Exception as e:
                print(f"  {url}: {type(e).__name__}", file=sys.stderr); continue
            nodes = [{"id": e["id"], "type": "node", "tags": {k: v for k, v in e.get("tags", {}).items() if k in KEEP + ("ele",)},
                      "pts": [[e["lat"], e["lon"]]]} for e in d.get("elements", []) if e["type"] == "node"]
            have["elements"] = [e for e in have["elements"] if e["type"] != "node"] + nodes
            json.dump(have, open(p, "w"), separators=(",", ":"))
            print(f"{site}: {len(nodes)} points from {url.split('/')[2]}")
            return nodes
        time.sleep(wait); wait *= 2
    raise SystemExit(f"{site}: no Overpass mirror answered")


def clip(site):
    """the extract cut to its box: every way or relation member with no point inside it dropped (a country-long relation,
    the Great Wall's, comes whole with `out geom`)"""
    p = os.path.join(DIR, site + ".json"); d = json.load(open(p))
    s, w, n, e = map(float, d["bbox"].split(",")); inside = lambda q: s <= q[0] <= n and w <= q[1] <= e
    keep = []
    for el in d["elements"]:
        if el.get("members") is not None:
            el["members"] = [m for m in el["members"] if any(inside(q) for q in m["pts"])]
            if el["members"]: keep.append(el)
        elif any(inside(q) for q in el["pts"]): keep.append(el)
    print(f"{site}: {len(d['elements'])} -> {len(keep)} features"); d["elements"] = keep
    json.dump(d, open(p, "w"), separators=(",", ":"))


def _join(parts):
    """ways of a relation joined end to end into closed rings"""
    parts = [list(p) for p in parts if len(p) > 1]; rings = []
    while parts:
        ring = parts.pop(0)
        while ring[0] != ring[-1]:
            for i, p in enumerate(parts):
                if p[0] == ring[-1]: ring += p[1:]; break
                if p[-1] == ring[-1]: ring += p[::-1][1:]; break
                if p[-1] == ring[0]: ring = p[:-1] + ring; break
                if p[0] == ring[0]: ring = p[::-1][:-1] + ring; break
            else: break
            parts.pop(i)
        rings.append(ring)
    return rings


class Feature:
    def __init__(self, el, xz):
        self.id, self.tags = el["id"], el["tags"]
        self.name = el["tags"].get("name", el["tags"].get("name:en", ""))
        if el["type"] in ("way", "node"):
            pts = el["pts"]; self.closed = len(pts) > 2 and pts[0] == pts[-1]
            self.rings = [[xz(*p) for p in (pts[:-1] if self.closed else pts)]]
        else:
            outer = _join([m["pts"] for m in el["members"] if m["role"] in ("outer", "")])
            inner = _join([m["pts"] for m in el["members"] if m["role"] == "inner"])
            self.closed = True
            self.rings = [[xz(*p) for p in r[:-1]] for r in sorted(outer, key=len, reverse=True)] + [[xz(*p) for p in r[:-1]] for r in inner]
        self.outer = self.rings[0] if self.rings else []

    @property
    def area(self):
        P = self.outer
        return abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))) / 2 if self.closed and len(P) > 2 else 0.0

    @property
    def length(self):
        P = self.outer
        return sum(math.dist(P[i], P[i + 1]) for i in range(len(P) - 1))

    @property
    def centre(self):
        P = self.outer
        return [sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)] if P else [0, 0]

    def height(self, default=None):
        h = self.tags.get("height", "").replace("m", "").strip()
        try: return float(h)
        except ValueError: return default


class Site:
    def __init__(self, site, origin=None, yaw=0.0):
        self.data = json.load(open(os.path.join(DIR, site + ".json")))
        els = self.data["elements"]
        if origin is None:   # (the middle of everything mapped)
            pts = [p for e in els for p in (e.get("pts") or [q for m in e.get("members", []) for q in m["pts"]])]
            origin = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
        self.origin = origin
        lat0, lon0 = origin; kx = 111320 * math.cos(math.radians(lat0)); kz = 110540
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        def xz(lat, lon):
            x, z = (lon - lon0) * kx, -(lat - lat0) * kz
            return [round(x * c - z * s, 2), round(x * s + z * c, 2)]
        self.features = [Feature(e, xz) for e in els]

    def find(self, name=None, **tags):
        """features with this name (exact, or a substring when it ends in '*') and these tags (a value None: any)"""
        out = []
        for f in self.features:
            if name is not None and not (f.name == name or (name.endswith("*") and name[:-1] in f.name)): continue
            if all((k in f.tags) if v is None else (f.tags.get(k) == v) for k, v in tags.items()): out.append(f)
        return sorted(out, key=lambda f: -max(f.area, f.length * 3))

    def outline(self, name=None, **tags):
        f = self.find(name, **tags)
        if not f: raise KeyError(f"no feature {name!r} {tags}")
        return f[0].outer

    def lines(self, **tags):
        return [f.outer for f in self.find(**tags)]


def show(site, n=60):
    S = Site(site)
    print(f"{site}: {len(S.features)} features, origin {S.origin[0]:.5f},{S.origin[1]:.5f}, {S.data['attribution']}")
    for f in sorted(S.features, key=lambda f: -max(f.area, f.length * 3))[:n]:
        key = ",".join(f"{k}={f.tags[k]}" for k in ("building", "historic", "barrier", "man_made", "natural", "waterway", "height", "building:levels", "roof:shape") if k in f.tags)
        size = f"area {f.area:7.0f}" if f.area else f"line {f.length:7.0f}"
        print(f"  {size}  @{f.centre[0]:7.1f},{f.centre[1]:7.1f}  {f.name[:38]:<38} {key[:80]}  ({'r' if len(f.rings) > 1 else ''}{f.id})")


def _esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def svg(site, path, focus=None, radius=150.0):
    """the outlines drawn; `focus` a feature's name: only what lies within `radius` m of its middle"""
    S = Site(site)
    if focus:
        c = S.find(focus)[0].centre
        S.features = [f for f in S.features if math.dist(f.centre, c) < radius or (f.area > 0 and any(math.dist(p, c) < radius for p in f.outer[::3]))]
        x0, x1, z0, z1 = c[0] - radius, c[0] + radius, c[1] - radius, c[1] + radius
    else:
        xs = [p[0] for f in S.features for r in f.rings for p in r]; zs = [p[1] for f in S.features for r in f.rings for p in r]
        x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    W = 1000; k = W / max(x1 - x0, z1 - z0)
    col = lambda f: "#4a7ab8" if ("natural" in f.tags or "waterway" in f.tags) else "#b0503c" if f.tags.get("building") == "castle" or "historic" in f.tags else "#777" if "barrier" in f.tags else "#bbb"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{int((z1 - z0) * k) + 20}" style="background:#fff">']
    for f in sorted(S.features, key=lambda f: -f.area):
        for r in f.rings:
            d = " ".join(f"{(p[0] - x0) * k:.1f},{(p[1] - z0) * k:.1f}" for p in r)
            out.append(f'<{"polygon" if f.closed else "polyline"} points="{d}" fill="{col(f) if f.closed else "none"}" fill-opacity=".55" stroke="{col(f)}" stroke-width="1.2"><title>{_esc(f.name)} {_esc(f.tags)}</title></{"polygon" if f.closed else "polyline"}>')
        if f.name and f.area > 150: out.append(f'<text x="{(f.centre[0] - x0) * k:.0f}" y="{(f.centre[1] - z0) * k:.0f}" font-size="11" font-family="sans-serif">{_esc(f.name[:30])}</text>')
    out.append(f'<text x="6" y="{int((z1 - z0) * k) + 14}" font-size="10" fill="#555">{S.data["attribution"]}</text></svg>')
    open(path, "w").write("\n".join(out)); print(path)


if __name__ == "__main__":
    cmd, site = sys.argv[1], sys.argv[2]
    if cmd == "fetch": fetch(site, sys.argv[3], extra=sys.argv[4:])
    elif cmd == "nodes": fetch_nodes(site, sys.argv[3], extra=sys.argv[4:])
    elif cmd == "clip": clip(site)
    elif cmd == "show": show(site, int(sys.argv[3]) if len(sys.argv) > 3 else 60)
    elif cmd == "svg": svg(site, sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None, float(sys.argv[5]) if len(sys.argv) > 5 else 150.0)
