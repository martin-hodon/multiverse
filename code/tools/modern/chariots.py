"""THE CHARIOTS OF GREECE AND ROME (2027-01-01; docs/modern.md): two wheels, a pole for a pair, a place to stand for the driver, open
behind -- in the carriages' frame (carriages.py: the ground under its middle, +x its front, +z its right), without the horses;
their wheels are carriages.py's, undished. Written to assets/items/carriages."""
import math
from kit import item, box, rod, lathe, ring, sweep, write, catalogue
from carriages import wheels

AX = -0.9   # (the axle; the pole's head is as far before the middle)


def bow(half, front, back, n=9):
    """a chariot's outline seen from above: from the open back on the left round the front to the right, [x, z]"""
    arc = [[front - half * 0.75 + half * 0.75 * math.sin(a), -half * math.cos(a)] for a in [math.pi * k / (n - 1) for k in range(n)]]
    return [[back, -half], *arc, [back, half]]


def gear(r, n, track, sr, hub, yoke_y, x_yoke, floor):
    """the wheels on their axle, the pole rising under the floor to the yoke, its two neck pads, the yoke's pin and lashing"""
    return [wheels("wheel", AX, r, track, n=n, w=.045, f=.055, hr=hub, hl=.3, sr=sr), rod("axle", "gear", .034, [AX, r, -track / 2 - .17], [AX, r, track / 2 + .17], 10), rod("linchpin", "iron", .009, [AX, r - .06, track / 2 + .155], [AX, r + .06, track / 2 + .155], 6, mirror="z"), box("axleBlock", "gear", [.12, max(.03, floor - r - .03), .1], [AX, (floor + r) / 2, .26], mirror="z"),
            sweep("pole", "gear", [[AX - .06, floor - .05, 0], [AX + .6, floor - .05, 0], [AX + 1.0, floor + .03, 0], [x_yoke - .5, yoke_y - .2, 0], [x_yoke + .12, yoke_y - .02, 0]], None, radii=[.038, .038, .036, .03, .024], sides=10, seg=4),
            sweep("yoke", "gear", [[x_yoke, yoke_y + .06, -.72], [x_yoke, yoke_y + .12, -.45], [x_yoke, yoke_y + .03, -.14], [x_yoke, yoke_y + .03, .14], [x_yoke, yoke_y + .12, .45], [x_yoke, yoke_y + .06, .72]], .028, sides=8, seg=4), rod("yokePin", "iron", .012, [x_yoke, yoke_y - .06, 0], [x_yoke, yoke_y + .12, 0], 6), ring("lashing", "leather", .045, .014, [x_yoke, yoke_y + .005, 0, 0, 0, 90], sides=6), ring("reinRing", "iron", .03, .006, [x_yoke, yoke_y + .172, .45, 0, 0, 90], sides=6, mirror="z"),
            sweep("neckPad", "leather", [[x_yoke, yoke_y - .22, .2], [x_yoke, yoke_y + .02, .3], [x_yoke, yoke_y + .09, .45], [x_yoke, yoke_y + .02, .6], [x_yoke, yoke_y - .22, .7]], .026, sides=8, seg=3, mirror="z")]


def rim(id_, mat, path, y, r, **k):
    """a rail bent round the outline at height y"""
    return sweep(id_, mat, [[x, y, z] for x, z in path], r, sides=8, seg=3, **k)


def greek_chariot():
    # THE GREEK CHARIOT of the vase paintings and the games (~750-300 BC): four stout spokes to a wheel, the car a bent rail on a few
    # posts, knee-high and open, its floor of plaited straps giving underfoot; a second, higher rail before the driver to hold on by;
    # from it a strap to the pole's head.
    r, fl, half, front, back = .42, .52, .48, AX + .36, AX - .24
    plan = bow(half, front, back)
    posts = plan[1:-1:2]
    parts = [*gear(r, 4, 1.34, .03, .07, 1.3, 1.02, fl),
             rim("sole", "gear", plan, fl, .028), rod("soleBack", "gear", .026, [back, fl, -half], [back, fl, half], 8), box("strapAcross", "leather", [.042, .012, 2 * half - .04], [0, fl + .012, 0], along={"n": 9, "from": [back + .05, 0, 0], "to": [AX + .2, 0, 0]}), box("strapAlong", "leather", [front - back - .1, .012, .042], [(front + back) / 2 - .02, fl + .02, 0], along={"n": 11, "from": [0, 0, -.36], "to": [0, 0, .36]}),
             rim("rail", "gear", plan, fl + .42, .022), *[rod(f"post{k}", "gear", .016, [x, fl, z], [x, fl + .42, z], 8) for k, (x, z) in enumerate([plan[0], *posts, plan[-1]])],
             # (the hand rail, a loop over the front; the breast of hide laced in under it)
             sweep("handRail", "gear", [[AX + .02, fl + .42, -half + .01], [AX + .12, fl + .68, -half * .84], [front - .05, fl + .8, -half * .4], [front, fl + .82, 0], [front - .05, fl + .8, half * .4], [AX + .12, fl + .68, half * .84], [AX + .02, fl + .42, half - .01]], .02, sides=8, seg=4),
             sweep("breast", "hide", [[x, fl + .21, z] for x, z in plan[2:-2]], None, section=[.008, .38], up=[0, 1, 0], seg=2), rod("frontPost", "gear", .016, [front, fl, 0], [front, fl + .82, 0], 8),
             rod("poleStay", "leather", .012, [front, fl + .8, 0], [.98, 1.33, 0], 6)]
    return item("Greek chariot", "carriage", "a Greek chariot as the vases show it, for the games and the procession, ~750-300 BC: two four-spoked wheels on a broad axle, a bent-wood car a metre wide, knee-high and open behind, its floor of plaited straps, a breast of hide and a higher hand rail before the driver; the curved pole to the yoke of a pair, a stay from the rail to its head",
        {"gear": {"pick": ["ash", "#6e3a26", "#8a5a30"]}, "iron": "bronze", "brass": "bronze", "leather": "leather-dark", "hide": {"pick": ["leather", "leather-red"]}}, parts, markers=[{"role": "stand", "at": [AX, fl + .02, 0], "data": {"face": 0, "driver": 1}}], era="-750--300", region="Greece")


def roman_chariot():
    # THE ROMAN RACING CHARIOT (biga; with two more horses on traces a quadriga) of the mosaics and the small bronzes, ~100 BC-400 AD: as
    # light as could be, 25-35 kg: small six-spoked wheels (eight on some), a low rounded breastwork of leather on bent wood, a floor of straps; the driver's weight
    # right over the axle.
    r, fl, half, front, back = .34, .44, .36, AX + .3, AX - .2
    plan = bow(half, front, back)
    top = lambda x: fl + .34 + .32 * max(0, (x - back) / (front - back)) ** 1.5        # (the breastwork's edge, rising to the front)
    parts = [*gear(r, 6, 1.5, .02, .06, 1.28, 1.06, fl),
             rim("sole", "gear", plan, fl, .024), rod("soleBack", "gear", .022, [back, fl, -half], [back, fl, half], 8), box("strapAcross", "strap", [.04, .012, 2 * half - .04], [0, fl + .01, 0], along={"n": 8, "from": [back + .04, 0, 0], "to": [AX + .16, 0, 0]}), box("strapAlong", "strap", [front - back - .08, .012, .04], [(front + back) / 2 - .02, fl + .018, 0], along={"n": 8, "from": [0, 0, -.27], "to": [0, 0, .27]}),
             # (the breastwork: leather over ribs, each strip as high as the edge there, a padded rail along the top; painted bands)
             *[box(f"breast{k}", "body", [math.hypot(x1 - x0, z1 - z0) + .012, (top(x0) + top(x1)) / 2 - fl, .014], [(x0 + x1) / 2, (fl + (top(x0) + top(x1)) / 2) / 2, (z0 + z1) / 2, round(-math.degrees(math.atan2(z1 - z0, x1 - x0)), 2), 0, 0]) for k, ((x0, z0), (x1, z1)) in enumerate(zip(plan, plan[1:]))],
             sweep("padding", "strap", [[x, top(x), z] for x, z in plan], .026, sides=8, seg=3), *[sweep(f"band{k}", "gilt", [[x + .012 * (x > AX), fl + y, z * 1.03] for x, z in plan], None, section=[.006, .03], up=[0, 1, 0], seg=3) for k, y in enumerate((.1, .25))],
             *[rod(f"rib{k}", "gear", .013, [x, fl, z * .965], [x, top(x), z * .965], 6) for k, (x, z) in enumerate(plan[0:-1:2] + [plan[-1]])], lathe("boss", "gilt", [[.07, 0], [.06, .015], [.03, .03], [0, .04]], [front + .006, fl + .44, 0, 0, 0, -90], sides=16),
             rod("poleStay", "strap", .01, [front, fl + .56, 0], [.98, 1.29, 0], 6), rod("traceBar", "gear", .016, [AX + .62, fl - .09, -.62], [AX + .62, fl - .09, .62], 8), ring("traceRing", "iron", .035, .007, [AX + .62, fl - .09, .6, 0, 0, 0], sides=6, mirror="z")]
    return item("Roman chariot", "carriage", "a Roman racing chariot, the biga of the circus (a quadriga with two more horses on traces), ~100 BC-400 AD: as light as it could be made -- small six-spoked wheels set wide, a car hardly wider than its driver, its rounded breastwork of painted leather on bent ribs rising to the front, a floor of straps over the axle, open behind; the pole to a pair's yoke, the bar for the outer horses' traces",
        {"gear": "ash", "iron": "iron", "brass": "bronze", "leather": "leather-dark", "strap": "leather-dark", "body": {"pick": ["#8e2a22", "#2e5a3a", "#2c4a7c", "#d8d2c0"]}, "gilt": "gilt"}, parts, markers=[{"role": "stand", "at": [AX, fl + .02, 0], "data": {"face": 0, "driver": 1}}], era="-100-400", region="Rome")


MADE = {"greek-chariot": greek_chariot, "roman-chariot": roman_chariot}


def write_all():
    for name, make in MADE.items(): write("carriages/" + name, make(), "ancient carriages")


if __name__ == "__main__":
    write_all(); catalogue({"ancient carriages": "carriages and sleighs"}, prefix="Items: ")
