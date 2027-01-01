"""mvcore.wasm checked against the JS it stands in for (wasmcheck.html): creature looks' shapes and dresses built with
sculpt.js's field in JS and in WebAssembly and compared to the bit, pregen tiles decoded both ways. Rebuild the module
first if wasm/ changed (code/rust/build.sh).

    python3 test/wasmcheck.py [every] [tiles]     # every n-th look (default 12; 1: all of them), tiles to decode (40)
Exits 1 on any difference.
"""
import json, sys
import headless

every = sys.argv[1] if len(sys.argv) > 1 else "12"
tiles = sys.argv[2] if len(sys.argv) > 2 else "40"
r = headless.run_page(f"wasmcheck.html?every={every}&tiles={tiles}", ready="!!window.__check",
                      result="JSON.stringify(window.__check)", timeout=7200, log=True)
R = json.loads(r)
if R.get("error"):
    sys.exit(R["error"])
bad = R["shapeDiff"] + R["dressDiff"] + R["tileDiff"]
for d in R["diffs"][:20]:
    print("  DIFF", d)
print("PASS" if not bad and R["looks"] else f"FAIL: {bad} differ")
sys.exit(1 if bad or not R["looks"] else 0)
