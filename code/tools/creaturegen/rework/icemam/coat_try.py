# COAT TRIAL (2026-12-21): ilib.wool strands (a sculpt `coat`) + ilib.mark_coat amounts tried on two existing woolly
# species, for before/after renders. `python3 coat_try.py mammoth|muskox` writes the coat into that JSON in place
# (the mammoth's: the same as dozen/mammoth.py's own coat lines -- see there; the muskox's JSON is post-processed by
# bigmam/muskox_legs.py, so this would be its coat step). RESULT: the mammoth KEPT (dozen/mammoth.py now applies it);
# the muskox DECLINED -- its long hair is the curtain `brush`es, which take no strands, so only the top grew them and they
# read as quills; its JSON was restored byte for byte.
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ilib

COATS = {
    "mammoth": (dict(length=0.2, gap=0.035, r=0.008, base="@body", tip="@woolTip", lean=0.96, drop=0.85, skirt=-0.55, face=0.3, rise=0.0,
                     vary=0.35, dark=0.35, darkTip="#2a1a10", sparse=0.2),
                {"hump": 1.2, "humpLock": 1.4, "withers": 1.0, "back": 0.8, "rump": 0.7, "neck": 1.1, "dewlap": 1.5, "chest": 1.3, "belly": 1.6,
                 "skirt0": 2.0, "skirt1": 2.0, "skirt2": 2.0, "skirt3": 2.0, "skirt4": 2.0, "scapula": 1.0, "haunch": 0.8, "arm": 1.0,
                 "thigh": 0.9, "chinLock": 1.2, "dome": 0.7, "forehead": 0.5},
                {"woolTip": "#6e4a2c"}),
    "muskox": (dict(length=0.16, gap=0.035, r=0.006, base="@hair", tip="@woolTip", lean=0.97, drop=0.9, skirt=-0.6, face=0.3, rise=0.0,
                    vary=0.3, dark=0.3, darkTip="#1a1410", sparse=0.25),
               {"hump": 1.0, "slope": 1.0, "barrel": 1.4, "rump": 0.9, "quarter": 1.0, "belly": 1.6, "chest": 1.3, "brisket": 1.5,
                "neckBase": 1.2, "neck": 1.2, "crest": 1.0, "scapula": 1.1},
               {"woolTip": "#4a3a2c"}),
}

def apply(name, d):
    kw, amounts, cols = COATS[name]
    kw = dict(kw); args = [kw.pop(k) for k in ("length", "gap", "r", "base", "tip")]
    d["sculpt"]["coat"] = ilib.wool(*args, **kw)
    ilib.mark_coat(d, amounts)
    (d.get("c") if "c" in d else d["colors"]).update(cols)
    return d

if __name__ == "__main__":
    name = sys.argv[1]
    f = os.path.join(HERE, "..", "..", "..", "..", "assets", "creatures", "mammals", f"{name}.json")
    d = ilib.dlib.load(f"mammals/{name}")
    ilib.dlib.save(f"mammals/{name}", apply(name, d))
