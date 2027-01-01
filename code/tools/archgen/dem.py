"""GROUND FROM A DIGITAL ELEVATION MODEL, shared (2026-12-22; first great_wall.py's own, made general for machu_picchu.py):
the AWS/Mapzen Terrain Tiles (terrarium PNGs: SRTM and others, ~30 m in the Andes and China) sampled on a regular grid in
a site's frame (metres, x east, z south -- osmplan.Site's frame for the same origin) into a small extract
code/tools/archgen/osm/<site>-dem.json, and read back as a bilinear height function.

    python3 code/tools/archgen/dem.py make machu-picchu TILEDIR LAT,LON X0,Z0,X1,Z1 [CELL [ZOOM]]   # tiles t_X_Y.png (zoom 14)
    from dem import Dem
    G = Dem("machu-picchu"); G(x, z)        # metres above the sea, bilinear; clamped at the extract's edges

Tiles: https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png (public; credit "AWS Terrain Tiles
(Mapzen): SRTM and others"). They are not kept in the repo -- only the extract.
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "osm")
CREDIT = "ground from the AWS Terrain Tiles (Mapzen; SRTM and others)"


def make(site, tiledir, origin, box, cell=10.0, zoom=14, about=""):
    """the extract: terrarium tiles sampled bilinearly every `cell` m over box (x0, z0, x1, z1) round origin (lat, lon)"""
    from PIL import Image
    T = {}
    def px(gx, gy):
        x, y = int(gx // 256), int(gy // 256)
        if (x, y) not in T: T[(x, y)] = Image.open(os.path.join(tiledir, f"t_{x}_{y}.png")).convert("RGB").load()
        p = T[(x, y)][int(gx % 256), int(gy % 256)]
        return p[0] * 256 + p[1] + p[2] / 256 - 32768
    def elev(lat, lon):
        n = 2 ** zoom * 256; gx = (lon + 180) / 360 * n - .5; gy = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n - .5
        i, j = math.floor(gx), math.floor(gy); u, v = gx - i, gy - j
        return px(i, j) * (1 - u) * (1 - v) + px(i + 1, j) * u * (1 - v) + px(i, j + 1) * (1 - u) * v + px(i + 1, j + 1) * u * v
    lat0, lon0 = origin; kx = 111320 * math.cos(math.radians(lat0)); kz = 110540
    x0, z0, x1, z1 = box
    nx, nz = int(round((x1 - x0) / cell)) + 1, int(round((z1 - z0) / cell)) + 1
    rows = [" ".join(str(round(elev(lat0 - (z0 + j * cell) / kz, lon0 + (x0 + i * cell) / kx) * 10)) for i in range(nx)) for j in range(nz)]
    out = os.path.join(DIR, site + "-dem.json")
    json.dump({"_about": (about or f"{site}'s ground") + f": metres above the sea x10, every {cell:g} m from origin [x, z] (x east, z south, "
               f"from {lat0},{lon0}); from the AWS Terrain Tiles (terrarium, zoom {zoom}: SRTM and others, Mapzen)",
               "latlon": [lat0, lon0], "origin": [x0, z0], "cell": cell, "rows": rows}, open(out, "w"), separators=(",", ":"))
    print("wrote", out, nx, "x", nz)


class Dem:
    """the extract as a height function: G(x, z) metres above the sea (bilinear, clamped to the extract)"""
    def __init__(self, site):
        d = json.load(open(os.path.join(DIR, site + "-dem.json")))
        self.cell = d["cell"]; self.x0, self.z0 = d["origin"]
        self.H = [[int(v) / 10 for v in r.split()] for r in d["rows"]]
        self.nx, self.nz = len(self.H[0]), len(self.H)
        self.x1, self.z1 = self.x0 + (self.nx - 1) * self.cell, self.z0 + (self.nz - 1) * self.cell

    def __call__(self, x, z):
        fi, fj = (x - self.x0) / self.cell, (z - self.z0) / self.cell
        i, j = max(0, min(self.nx - 2, int(math.floor(fi)))), max(0, min(self.nz - 2, int(math.floor(fj))))
        u, v = min(1, max(0, fi - i)), min(1, max(0, fj - j)); H = self.H
        return H[j][i] * (1 - u) * (1 - v) + H[j][i + 1] * u * (1 - v) + H[j + 1][i] * (1 - u) * v + H[j + 1][i + 1] * u * v


class Grid:
    """A TERRAIN GRID'S NODES and its surface as the engine draws it (2026-12-22, from machu_picchu.py's, made shared for
    mount-rushmore): heights f(x, z) every `cell` m over box (x0, z0, x1, z1); y(x, z) on the TRIANGLES (each cell split
    along its shorter diagonal, as code/js/arch/assemble.js part_terrain) -- what a thing stood on the ground must read"""
    def __init__(self, box, cell, f):
        self.x0, self.z0, self.x1, self.z1 = box; self.c = cell
        self.nx, self.nz = int(round((self.x1 - self.x0) / cell)) + 1, int(round((self.z1 - self.z0) / cell)) + 1
        self.H = [[f(self.x0 + i * cell, self.z0 + j * cell) for i in range(self.nx)] for j in range(self.nz)]

    def has(self, x, z):
        return self.x0 <= x <= self.x1 and self.z0 <= z <= self.z1

    def y(self, x, z):
        fi, fj = (x - self.x0) / self.c, (z - self.z0) / self.c
        i, j = max(0, min(self.nx - 2, int(fi))), max(0, min(self.nz - 2, int(fj))); u, v = fi - i, fj - j
        h00, h10, h01, h11 = self.H[j][i], self.H[j][i + 1], self.H[j + 1][i], self.H[j + 1][i + 1]
        if abs(h00 - h11) <= abs(h10 - h01):
            return h00 + (h10 - h00) * u + (h11 - h10) * v if u >= v else h00 + (h11 - h01) * u + (h01 - h00) * v
        return h00 + (h10 - h00) * u + (h01 - h00) * v if u + v <= 1 else h11 + (h01 - h11) * (1 - u) + (h10 - h11) * (1 - v)


def nested(coarse, boxes, f):
    """finer grids [(box, cell), ...] inside `coarse`, each box on the coarse lattice: their rims follow the coarse
    surface (no crack where they meet); returns (grids finest-first, gy(x, z) the drawn ground's height)"""
    fine = []
    for (x0, z0, x1, z1), cell in boxes:
        def g(x, z, x0=x0, z0=z0, x1=x1, z1=z1):
            return coarse.y(x, z) if (x in (x0, x1) or z in (z0, z1)) else f(x, z)
        fine.append(Grid((x0, z0, x1, z1), cell, g))
    def gy(x, z):
        for G in fine:
            if G.has(x, z): return G.y(x, z)
        return coarse.y(x, z)
    return fine, gy


def ground_parts(add, coarse, fine, kind_of, Y0, prefix="ground", kinds=None, about=None, smooth=2, edge=None, **kw):
    """the ground as `terrain` parts, one a KIND of ground (rock, scree, forest ...) a grid: `kind_of(x, z, slope)` names
    each cell's (at its middle; slope its corners' rise over the cell). The coarse grid leaves out the cells under the
    finer ones; each kind evened out (a cell what most of its neighbours are, `smooth` times) and a cell whose four
    corners all belong to another kind's cells taken into that kind (never two grounds drawn in one place). Heights in
    dm over Y0. `edge` {(kind, neighbour kind): edge kind}: a cell of that kind next to one of the neighbour kind
    becomes the edge kind -- a band between rock and forest finished as a blend of the two, so no cell's hard step shows.
    Returns {kind: [part names]}"""
    out = {}
    for gi, g in enumerate([coarse] + list(fine)):
        cl = {}
        for j in range(g.nz - 1):
            for i in range(g.nx - 1):
                x, z = g.x0 + (i + .5) * g.c, g.z0 + (j + .5) * g.c
                if g is coarse and any(f.has(x, z) for f in fine): continue
                hs = [g.H[j][i], g.H[j][i + 1], g.H[j + 1][i], g.H[j + 1][i + 1]]
                cl[(i, j)] = kind_of(x, z, (max(hs) - min(hs)) / g.c)
        for _ in range(smooth):
            nxt = dict(cl)
            for (i, j), k in cl.items():
                nb = [cl.get((i + a, j + b)) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
                best = max(set(nb) - {None}, key=nb.count, default=k)
                if best != k and nb.count(best) >= 6: nxt[(i, j)] = best
            cl = nxt
        for _ in range(3):
            nodes = {}
            for (i, j), k in cl.items():
                for a in (0, 1):
                    for b in (0, 1): nodes.setdefault(k, set()).add((i + a, j + b))
            changed = False
            for (i, j), k in list(cl.items()):
                for k2, ns in nodes.items():
                    if k2 != k and all((i + a, j + b) in ns for a in (0, 1) for b in (0, 1)):
                        cl[(i, j)] = k2; changed = True; break
            if not changed: break
        if edge:
            cl = {(i, j): next((ek for (k1, k2), ek in edge.items() if k == k1 and any(cl.get((i + a, j + b)) == k2 for a in (-1, 0, 1) for b in (-1, 0, 1))), k)
                  for (i, j), k in cl.items()}
        for kind in (kinds or sorted(set(cl.values()))):
            keep = {(i + a, j + b) for (i, j), k in cl.items() if k == kind for a in (0, 1) for b in (0, 1)}
            if not keep: continue
            nm = f"{prefix} {kind} {gi + 1}"
            add(nm, {"type": "terrain", "origin": [round(g.x0, 4), round(g.z0, 4)], "cell": g.c, "scale": .1, "bottom": False,
                     **({"skirt": 2.0} if gi else {}), **kw,
                     "heights": [" ".join(str(round((g.H[j][i] - Y0) * 10)) if (i, j) in keep else "-" for i in range(g.nx)) for j in range(g.nz)]},
                about if (gi == 0 and about and not out) else None)
            out.setdefault(kind, []).append(nm)
    return out


if __name__ == "__main__":
    if sys.argv[1] == "make":
        site, td = sys.argv[2], sys.argv[3]
        lat, lon = map(float, sys.argv[4].split(",")); box = tuple(map(float, sys.argv[5].split(",")))
        make(site, td, (lat, lon), box, float(sys.argv[6]) if len(sys.argv) > 6 else 10.0, int(sys.argv[7]) if len(sys.argv) > 7 else 14,
             about=f"{site}'s ground")
