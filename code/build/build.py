#!/usr/bin/env python3
"""
Bannerfield distribution build.

index.html (the 3D root) is the single source of truth: markup, CSS, an
import map pointing at unpkg for three.js, and one inline module script
that imports the local modules (species, engines, architecture, flora,
people, rtc). For development you serve the directory and get real files
in devtools.

This script derives local/dist/app/bannerfield.html: one file with the page's code
(its workers and the wasm beside it) bundled and minified -- three.js and OrbitControls are downloaded into
code/vendor/ and inlined. The assets are still fetched at run time, relative
to the page (../../../assets/): serve it from the project's root.

Setup (once):  pip install -r code/build/requirements.txt
Run:           python3 code/build/build.py
"""
import io
import platform
import re
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
INDEX = ROOT / "code/html/index.html"
OUT = ROOT / "local" / "dist" / "app" / "bannerfield.html"   # (three folders deep, as the modules are: their "../../../assets/" is the project's)
VENDOR = ROOT / "code" / "vendor"

THREE_VER = "0.185.1"
VENDORS = {
    # the WEBGPU build (the world's shaders are WGSL: docs/webgpu.md) and the TSL entry point beside it
    "vendor_three.js": f"https://unpkg.com/three@{THREE_VER}/build/three.webgpu.js",
    "three.core.js": f"https://unpkg.com/three@{THREE_VER}/build/three.core.js",   # relative import inside three.webgpu.js
    "vendor_tsl.js": f"https://unpkg.com/three@{THREE_VER}/build/three.tsl.js",
    "vendor_orbit.js": f"https://unpkg.com/three@{THREE_VER}/examples/jsm/controls/OrbitControls.js",
    "vendor_bgu.js": f"https://unpkg.com/three@{THREE_VER}/examples/jsm/utils/BufferGeometryUtils.js",
}
# the bare specifiers the sources use -> the vendored file (the longest first: "three/tsl" before "three")
SPECIFIERS = {"three/addons/controls/OrbitControls.js": "vendor_orbit.js", "three/addons/utils/BufferGeometryUtils.js": "vendor_bgu.js",
              "three/tsl": "vendor_tsl.js", "three/webgpu": "vendor_three.js", "three": "vendor_three.js"}


def fetch_vendors():
    # each vendored file is fetched again when the URL it should come from changes (vendor/sources.json records where
    # each one came from): a file kept under the same name from an older list -- the WebGL build where the WebGPU one
    # is wanted -- would otherwise be bundled for ever
    import json
    VENDOR.mkdir(parents=True, exist_ok=True)
    stamp = VENDOR / "sources.json"
    had = json.loads(stamp.read_text()) if stamp.exists() else {}
    for name, url in VENDORS.items():
        dst = VENDOR / name
        if dst.exists() and had.get(name) == url:
            continue
        print(f"fetching {url}")
        with urllib.request.urlopen(url, timeout=60) as r:
            dst.write_bytes(r.read())
        had[name] = url
        stamp.write_text(json.dumps(had, indent=1))


# the pip esbuild wrapper ships a 2021 binary that cannot parse modern
# three.js (class static blocks), so fetch a current official binary once
ESBUILD_VER = "0.21.5"

def esbuild_bin():
    binp = VENDOR / "esbuild"
    if binp.exists():
        return binp
    arch = {"x86_64": "x64", "aarch64": "arm64", "arm64": "arm64"}[platform.machine()]
    osname = {"linux": "linux", "darwin": "darwin"}[sys.platform[:6].rstrip("0123456789")]
    url = f"https://registry.npmjs.org/@esbuild/{osname}-{arch}/-/{osname}-{arch}-{ESBUILD_VER}.tgz"
    print(f"fetching {url}")
    data = urllib.request.urlopen(url, timeout=120).read()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
        binp.write_bytes(tf.extractfile("package/bin/esbuild").read())
    binp.chmod(0o755)
    return binp


def esbuild(args, stdin=None, cwd=None):
    p = subprocess.run([str(esbuild_bin()), *args], input=stdin, capture_output=True, text=True, cwd=cwd)
    if p.returncode != 0:
        sys.exit(f"esbuild failed:\n{p.stderr}")
    if p.stderr.strip():
        print(p.stderr, file=sys.stderr)
    return p.stdout


def esbuild_stdin(text, loader):
    return esbuild([f"--loader={loader}", "--minify"], stdin=text)


def clean_markup(text):
    no_comments = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return "\n".join(line.strip() for line in no_comments.split("\n") if line.strip())


def build():
    html = INDEX.read_text(encoding="utf-8")

    style_m = re.search(r"<style>(.*?)</style>", html, re.S)
    if not style_m:
        sys.exit("index.html: no <style> block")
    css_min = esbuild_stdin(style_m.group(1), "css").strip()

    module_m = re.search(r'<script type="module">(.*?)</script>', html, re.S)
    if not module_m:
        sys.exit("index.html: no inline module script")
    importmap_m = re.search(r'<script type="importmap">.*?</script>', html, re.S)
    if not importmap_m:
        sys.exit("index.html: no importmap")

    # the page's script bundled where it stands (its relative imports are the page's own), the bare "three" specifiers
    # pointed at the vendored files. An ES MODULE, not an iife: the game waits at the top level (`await` for its
    # catalogue, its terrain, its pregen), which only a module can do -- and a module script is what the page had anyway
    aliases = [f"--alias:{k}={VENDOR / v}" for k, v in SPECIFIERS.items()]
    js_min = esbuild(["--bundle", "--minify", "--format=esm", "--target=esnext", "--log-limit=0", *aliases], module_m.group(1), cwd=INDEX.parent)

    # markup: strip the importmap, swap the module script for the bundle
    head = html[: style_m.start()]
    mid = html[style_m.end() : module_m.start()].replace(importmap_m.group(0), "")
    tail = html[module_m.end() :]
    return (f"{clean_markup(head)}\n<style>{css_min}</style>\n{clean_markup(mid)}\n"
            f"<script type=\"module\">{js_min}</script>\n{clean_markup(tail)}\n")


def beside(text):
    """what the modules open beside themselves -- their WORKERS, the wasm, a table -- put beside the page: in one file
    `import.meta.url` is the page's own. The workers bundled each on its own; the texts hashed for the cache as they are"""
    text = re.sub(r'new URL\((["\'`])(?:\.\./)+js/[\w/]+/(\w+\.js)\1', r'new URL("./\2"', text)
    aliases = [f"--alias:{k}={VENDOR / v}" for k, v in SPECIFIERS.items()]
    files = {f.name: f for f in (ROOT / "code" / "js").rglob("*") if f.is_file()}
    names = {n for f in files.values() if f.suffix == ".js" for n in re.findall(r'["\'`]\./([\w.]+\.(?:js|json|wasm))["\'`]', " ".join(
        l for l in f.read_text(encoding="utf-8").split("\n") if "import.meta.url" in l or "impor" in l and "map((f)" in l))} | {"terrain_worker.js"}
    for n in sorted(names & set(files)):
        src = files[n]
        if "worker" in n: (OUT.parent / n).write_text(esbuild(["--bundle", "--minify", "--format=esm", "--target=esnext", "--log-limit=0", *aliases, str(src)]), encoding="utf-8")
        else: (OUT.parent / n).write_bytes(src.read_bytes())
    print("beside it:", ", ".join(sorted(names & set(files))))
    return text


def main():
    fetch_vendors()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(beside(build()), encoding="utf-8")
    src_bytes = sum(f.stat().st_size for f in (ROOT / "code" / "js").rglob("*.js")) + INDEX.stat().st_size
    print(f"built {OUT.relative_to(ROOT)}: {src_bytes:,} bytes of our source "
          f"(+ three.js) -> {OUT.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
