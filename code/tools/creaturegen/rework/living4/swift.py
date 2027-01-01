# THE COMMON SWIFT (Apus apus; 2026-12-21, rework/living4/swift.py), modelled on nb.py's standing body plan through
# rework/showbirds/sblib.py (imported: make, finish, P, M_, SMALL, PAD ...), the barn swallow's numbers its start. What
# makes it a swift and not the swallow: ALL DARK -- sooty black-brown, a little paler on the forehead, with only a small
# PALE WHITISH THROAT patch (no red, no breast band, no cream belly); the wings LONG, NARROW and SCYTHE-SHAPED (a short
# arm and a very long hand: the folded tips reach well past the tail; spread, a crescent ~42 cm across); the tail SHORT
# with a shallow fork and NO streamers; a flat head, a tiny bill on a very wide gape, a big dark eye in a sunken brow;
# tiny feathered legs with four forward-pointing clinging toes (it can scarcely perch: it clings to walls). 17 cm.
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "showbirds"))
from sblib import *        # noqa: F401,F403
import l4lib               # noqa: E402

c = pal("#2a2624", "#2e2a27", wing="#221f1d", tail="#24201e", bill="#161412", leg="#3a302a", throat="#cfc8bc", fore="#4a4440",
        cheek="#2a2624", gcovTip="#221f1d", prim="#1a1816", primTip="#141210", eye="#0c0a08", lid="#1a1816", wpad="#221f1d")
make("swift", "a common swift (Apus apus), the summer screamer of Europe's town skies (17 cm, the wings ~42 cm across): ALL DARK, sooty black-brown, a little paler on the forehead, a small PALE WHITISH THROAT; the LONG NARROW SCYTHE wings (a short arm, a very long hand) crossing far past the SHORT, shallowly FORKED tail with no streamers; a flat head, a tiny bill on a very wide gape, a big dark eye in a sunken brow; tiny feathered legs with clinging toes. Coats: common swift; pallid swift (paler, browner, a bigger pale throat); alpine swift (bigger, brown, a WHITE BELLY under a brown breast band). Region: europe, mediterranean, north (summer: May to August), neareast. (code/tools/creaturegen/rework/living4/swift.py)",
     .17, c, lid="@lid", sink=.72, socket=1.08,
     bill=dict(len=.022, r=.024, droop=6),
     **M_(SMALL, dict(mesh=[5200, 1000], focus={"head": 3}, tilt=6, trunk=[.2, .076, .08], breast=[.11, .072, .078], bc=[.07, -.008],
     neck=[[.1, .04, .068], [.14, .062, .06]], head=[.16, .072], hr=[.068, .055, .062],
     tail=dict(len=.15, w=.045, n=5, ang=2, spread=.24, lens=[1.3, 1.08, .95, 1.08, 1.3], outline="flight"),
     fold=dict(S=[.07, .04, .08], T=[-.88, -.01, .03], H=.06, w=.03, pad=PAD(col="@wpad", tipCol="@primTip", len=.45, h=.5, dx=-.06)),   # (the scythe: the folded tips crossing ~.5 units past the tail)
     tars=.012, legr=.004, toes=.026, gap=0, eye=.013,   # (lying low on its belly: the legs hidden; a small eye)
     flight=dict(speed=2.8, beat=46),
     spread=dict(span=1.65, armF=.3, asp=3.4, tipC=.12, hsweep=.8, kink=.2, pinch=.8),   # (the swallow's: a wider spread pokes the resting spread-wing sheets out under the breast)
     wing=dict(armK=.6, th=(40, 84), pointed=True, tert=.36, prim=.045, hand=.3, n=NOTRACT),
     flags={"print": "bird", "shy": 6, "peck": 0.6},
     coats=[{"name": "common swift"}, {"name": "common swift"},
            {"name": "pallid swift", "back": "#4a3e34", "under": "#52463c", "wing": "#40362e", "tail": "#42382f", "throat": "#e0d8cc", "cheek": "#4a3e34", "wpad": "#40362e"},
            {"name": "alpine swift", "scale": 1.3, "back": "#4e4234", "under": "#efe8dc", "wing": "#44392d", "tail": "#463a2e", "throat": "#efe8dc", "cheek": "#4e4234", "wpad": "#44392d"}],
     marks=[P("h", "throat", [.05, -.042, 0], [.03, .022, .034], "@throat"),
            P("h", "forehead", [.06, .015, 0], [.025, .02, .04], "@fore", k=.006),
            P("h", "brow", [.045, .02, .03], [.014, .006, .012], "@lid", mirror=True)])))
sys.path.insert(0, CG + "/prehistoric"); import rept, fcntl   # noqa: E402
with open("/home/martin/store/apps/multiverse/temp/index.lock", "a") as lk:
    fcntl.flock(lk, fcntl.LOCK_EX); rept.index_add(["creatures/birds/swift"], "creatures/birds/")
cwd = os.getcwd(); os.chdir(CG + "/sharp"); finish("swift"); os.chdir(cwd)
l4lib.check("creatures/birds/swift"); l4lib.tris("creatures/birds/swift")
if "--shot" in sys.argv:
    v = sys.argv[sys.argv.index("--views") + 1] if "--views" in sys.argv else "side,q,top"
    l4lib.face("creatures/birds/swift", "swift", 0.03, 0.034, 0.07, views=v)
