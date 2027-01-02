#!/usr/bin/env python3
"""build.py -- write the 2D pictures (code/tools/svg2d/<group modules>) to assets2d/ and its index.

    python3 code/tools/svg2d/build.py                 every picture -> assets2d/<id>.svg, assets2d/index.json
    python3 code/tools/svg2d/build.py fox apple       only ids containing one of the words (the index keeps the rest)
    python3 code/tools/svg2d/build.py --sheet OUT.png [words...]   also a contact sheet (rsvg-convert + magick), labelled
    python3 code/tools/svg2d/build.py --big DIR [words...]          also each picture at 512 px in DIR (for a close look)

Every module in code/tools/svg2d/ but core.py / build.py / *lib.py is imported; its @asset functions register pictures
(core.REGISTRY). A picture function takes a core.Pic and draws into it. The index lists
{id, title, group, file, three_d?, note?} sorted by id; assets2d.html reads it.
"""
import fcntl, importlib, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(ROOT, "assets2d")
sys.path.insert(0, HERE)
import core  # noqa: E402


FAILED = []


def load():
    for fn in sorted(os.listdir(HERE)):
        if fn.endswith(".py") and fn not in ("core.py", "build.py") and not fn.endswith("lib.py") and not fn.startswith("_"):
            try: importlib.import_module(fn[:-3])
            except Exception as e:   # (another agent's module half written: skip it, keep its pictures in the index)
                FAILED.append(fn); print("skipped %s: %s" % (fn, e), file=sys.stderr)


def render(id_):
    title, fn, meta = core.REGISTRY[id_]
    pic = core.Pic(title, meta.get("note", ""))
    fn(pic)
    return pic.svg()


def main(argv):
    sheet = big = None
    if "--sheet" in argv: i = argv.index("--sheet"); sheet = argv[i + 1]; del argv[i:i + 2]
    if "--big" in argv: i = argv.index("--big"); big = argv[i + 1]; del argv[i:i + 2]
    words = argv
    load()
    ids = sorted(k for k in core.REGISTRY if not words or any(w in k for w in words))
    idx_path = os.path.join(OUT, "index.json")
    os.makedirs(OUT, exist_ok=True)
    # (several agents build their own groups at once: the index's read-merge-write is done under a lock file, and the
    #  index is written to a temporary file and renamed, so a reader never sees it half written)
    lock = open(os.path.join(OUT, "../temp/index2d.lock"), "w")
    fcntl.flock(lock, fcntl.LOCK_EX)
    index = {e["id"]: e for e in json.load(open(idx_path))} if os.path.exists(idx_path) and words else {}
    for k in ids:
        s = render(k)
        path = os.path.join(OUT, k + ".svg")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w").write(s)
        title, _, meta = core.REGISTRY[k]
        index[k] = {"id": k, "title": title, "group": k.rsplit("/", 1)[0], "file": k + ".svg", **meta}
    # (an id no longer registered drops out of the index; its file is left for the caller to delete. A build with words
    #  drops only ids those words match: another agent's module may be mid-edit and register nothing for a moment)
    if not FAILED: index = {k: v for k, v in index.items()
                            if k in core.REGISTRY or (words and not any(w in k for w in words))}
    with open(idx_path + ".tmp", "w") as fh:
        json.dump(sorted(index.values(), key=lambda e: e["id"]), fh, indent=1, ensure_ascii=False)
    os.replace(idx_path + ".tmp", idx_path)
    fcntl.flock(lock, fcntl.LOCK_UN)
    print("%d pictures written, %d in the index" % (len(ids), len(index)))
    if big:
        os.makedirs(big, exist_ok=True)
        for k in ids:
            subprocess.run(["rsvg-convert", "-w", "512", "-h", "512", "-b", "#f4f1ea", os.path.join(OUT, k + ".svg"),
                            "-o", os.path.join(big, k.replace("/", "_") + ".png")], check=True)
    if sheet:
        with tempfile.TemporaryDirectory() as tmp:
            pngs = []
            for k in ids:
                p = os.path.join(tmp, k.replace("/", "_") + ".png")
                subprocess.run(["rsvg-convert", "-w", "200", "-h", "200", "-b", "#f4f1ea", os.path.join(OUT, k + ".svg"), "-o", p], check=True)
                pngs.append((p, core.REGISTRY[k][0]))
            args = ["magick", "montage"]
            for p, t in pngs: args += ["-label", t, p]
            args += ["-tile", "8x", "-geometry", "200x200+6+6", "-pointsize", "13", "-background", "#ffffff", sheet]
            subprocess.run(args, check=True)
        print("sheet:", sheet)


if __name__ == "__main__":
    main(sys.argv[1:])
