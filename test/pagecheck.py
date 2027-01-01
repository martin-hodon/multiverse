#!/usr/bin/env python3
"""EVERY PAGE OPENED in headless Chromium, one at a time: the files it asked for and did not get, the exceptions it threw.

    python3 test/pagecheck.py                # every page of code/html, and the way in (index.html)
    python3 test/pagecheck.py assets market  # those whose name holds one of these

The generated cache (local/pregen/) and welle's notes may be absent: a page does without them.
"""
import contextlib, io, os, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "code", "build"))
from headless import run_page, room   # noqa: E402

FLAGS = ["--no-sandbox", "--ignore-gpu-blocklist", "--enable-features=Vulkan", "--use-angle=vulkan", "--enable-unsafe-webgpu", "--window-size=1100,800"]
SETTLE = {"index.html": 60}   # seconds a page is watched after it loaded (the game builds its world; else 8)
OWN_JOB = ("pregen.html",)    # (writes the cache: code/build/pregen.py opens it)
FREE = ("/local/pregen/", "/welle/", "/favicon.ico", "/lang/", "perf_lab.json")   # (made or kept elsewhere: the cache, the notes, the word lists of the speech labs, a lab run's record)

pages = ["./index.html"] + sorted("code/html/" + f for f in os.listdir(os.path.join(ROOT, "code", "html")) if f.endswith(".html") and f not in OWN_JOB)
want = sys.argv[1:]
bad = 0
for page in pages:
    if want and not any(w in page for w in want): continue
    room(1500, page, "python3 test/pagecheck.py")
    missing, out, wait = [], io.StringIO(), SETTLE.get(page.split("code/html/")[-1], 8)
    t0 = time.time()
    with contextlib.redirect_stdout(out):
        try:
            run_page(page, ready="document.readyState === 'complete'", timeout=120, log=True, flags=FLAGS, missing=missing,
                     result=f"new Promise((r) => setTimeout(() => r('ok'), {wait * 1000}))")
        except SystemExit as e: print("  [exception]", e)
    gone = sorted({m for m in missing if not any(x in m for x in FREE)})
    errs = [l.strip() for l in out.getvalue().splitlines() if "[exception]" in l or "[error]" in l]
    ok = not gone and not errs
    bad += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {page:34} {time.time() - t0:4.0f} s", *(f"\n       not there: {m}" for m in gone[:6]), *(f"\n       {e[:220]}" for e in errs[:4]), sep="", flush=True)
print("PASS" if not bad else f"{bad} pages with faults\nFAIL")
sys.exit(1 if bad else 0)
