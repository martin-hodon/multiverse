"""mm_shop_people_0.py -- the supermarket game's people (people/shoppers/..., people/staff/...): full standing
figures, front view, one build for all (peoplelib.Body), feet on y 238. Staff of the game's own chain wear its
uniform (deep teal polo, mint collar and trim, blank white badge, dark grey trousers); specialists wear their trade's
clothes."""
import math
from core import asset, shade, smooth, poly, rect_d, oval_d, arc_d, outline, mix, f
from peoplelib import (Body, person, draw_arm, torso_side_d, _top_side, _head_side, _shoe_side, _ik, SKIN, HAIR, TEAL, MINT, TROUSER_GREY, FOOT, side_shade, hand, apron, tabard, hivis,
                       badge, tie, scarf, backpack_back, backpack_straps, tool_belt, cap, flat_cap, toque, hard_hat,
                       peaked_cap, paper_cap, headset, headphones, basket, tote, paper_list, phone, briefcase, cane, balloon,
                       carton, parcel, mop, bouquet_arm, leaflet, open_hand, hammer, cable_coil, fish, clipboard, radio, newspaper, folder, cup, bouquet,
                       bottle)


def A(group, id_, title, word="-", note=""):
    meta = {}
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    return asset("people/%s/%s" % (group, id_), title, **meta)


def uni(**kw):
    """the shop uniform: teal polo, mint collar and cuffs, grey trousers, black shoes"""
    d = dict(top=("polo", TEAL, MINT), legs=("trousers", TROUSER_GREY), shoes=("shoe", "#26292e"), sleeves="short", cuff=MINT)
    d.update(kw)
    return d


def both_front(b, cx, cy, half):
    """both hands at the sides of a held thing (cx, cy), half wide"""
    sh = b.sh
    b.arm(-1, ((cx - half - 10, sh + 38), (cx - half + 1, cy), True))
    b.arm(1, ((cx + half + 10, sh + 38), (cx + half - 1, cy), True))


# ---- shoppers --------------------------------------------------------------------------------------------------------
@A("shoppers", "shopper-woman", "Shopper (woman)", "shopper", "with a shop basket, casual coat")
def shopper_woman(p):
    b = Body()
    person(p, b, SKIN[2], ("long", HAIR["auburn"]), top=("coat", "#c8553d"), inner="#efe3c8", legs=("jeans", "#3d5a80"),
           shoes=("boot", "#5a3a2a"), arms={-1: "out"}, hold=lambda p, b: basket(p, *b.hand(-1)), hands_over={-1: True})


@A("shoppers", "shopper-man", "Shopper (man)", note="jacket, reading his shopping list")
def shopper_man(p):
    b = Body()
    person(p, b, SKIN[5], ("crop", HAIR["black"]), top=("jacket", "#3f6b4a"), inner="#d9d2c3", legs=("trousers", "#b59d76"),
           shoes=("shoe", "#3a2e2a"), arms={1: ((b.cx + 38, b.sh + 46), (b.cx + 14, b.sh + 40), True)}, face={"beard": HAIR["black"]},
           hold=hold_list)


def hold_list(p, b):
    """the list held up in front of the chest, tilted toward him as he reads it"""
    hx, hy = b.hand(1)
    with p.group("rotate(-14 %s %s)" % (f(hx), f(hy))):
        paper_list(p, hx - 2, hy + 2)


@A("shoppers", "shopper-elderly-woman", "Elderly shopper", note="walking stick and a shopping bag")
def shopper_elderly_woman(p):
    b = Body("elder")
    def hold(p, b):
        if b.view == "side":   # the cane in the near hand, its tip stepping with the far leg
            hx, hy = b.side_hand
            tip = b.cx + {0: 4, 1: 14, 2: 30, 3: 16}[b.phase]
            p.tube("M%s,%s L%s,%s" % (f(hx + 1), f(hy - 2), f(tip), f(236)), "#6e4a2e", 5)
            p.tube(smooth([(hx - 9, hy + 3), (hx - 6, hy - 6), (hx + 1, hy - 7), (hx + 3, hy - 1)], closed=False), "#6e4a2e", 6)
            p.path(rect_d(tip - 3.5, 231, 7, 6, 2), "#3a3330")
            return
        cane(p, *b.hand(-1))
        tote(p, *b.hand(1), col="#e0a03a")
    if b.view == "side":
        b.side_hold, b.side_target, b.no_squeeze = [-1], (b.cx + 18, b.sh + 56), True
    person(p, b, SKIN[1], ("curly", HAIR["white"]), top=("coat", "#7a5a8c"), inner="#e7d9e9", legs=("skirt", "#5a4a6a", "#c9b3a0"),
           shoes=("shoe", "#3a2e2a"), arms={-1: ((b.cx - 34, b.sh + 36), (b.cx - 40, b.sh + 60), True), 1: "out"},
           face={"glasses": "#6b5a70", "lines": True}, hold=hold, hands_over={-1: True, 1: True},
           hold_far=lambda p, b: tote(p, *b.side_far_hand, col=shade("#e0a03a", -.12), goods=False))


@A("shoppers", "shopper-elderly-man", "Elderly man", note="flat cap, cardigan")
def shopper_elderly_man(p):
    b = Body("elder")
    person(p, b, SKIN[4], ("bald", HAIR["grey"]), top=("cardigan", "#9c6b3a"), inner="#e8e4da", collar="shirt",
           legs=("trousers", "#4a4f5a"), shoes=("shoe", "#2e2622"), face={"glasses": "#3a3330", "moustache": HAIR["grey"], "lines": True},
           head=lambda p, b: flat_cap(p, b, "#6d6a5e"))


@A("shoppers", "shopper-child", "Child", "child", "with a balloon")
def shopper_child(p):
    b = Body("child")
    if b.view == "side": b.no_squeeze, b.side_target = True, (b.cx + 14, b.sh + 10)
    person(p, b, SKIN[6], ("puffs", HAIR["black"]), top=("dress", "#e86f8a"), sleeves="short", legs=("skirt", "#e86f8a"),
           shoes=("sneaker", "#4a6fd1"), arms={1: ((b.cx + 26, b.sh + 22), (b.cx + 28, b.sh + 2), True)},
           hold=lambda p, b: balloon(p, b.hand(1)[0], b.hand(1)[1] - 4, 178, 62) if b.view != "side" else
               balloon(p, b.side_hand[0], b.side_hand[1] - 4, b.side_hand[0] + 6, 58))
    


@A("shoppers", "shopper-teen", "Teenager", "teenager", "hoodie, headphones, phone")
def shopper_teen(p):
    b = Body("teen")
    person(p, b, SKIN[3], ("side", HAIR["dark"]), top=("hoodie", "#6c5ba8"), legs=("jeans", "#2f3e5c"), shoes=("sneaker", "#d8d4cc"),
           arms={1: "chest"}, head=lambda p, b: headphones(p, b), hold=lambda p, b: phone(p, *b.hand(1)))


@A("shoppers", "shopper-parent", "Parent with baby", "parent", "a baby asleep in a sling")
def shopper_parent(p):
    b = Body()
    baby = SKIN[2]
    def sling(p, b):
        cx, sh = b.cx, b.sh
        col = "#d97b54"
        if b.view == "back":
            p.path(poly([(cx + 14, sh - 1), (cx + 24, sh + 2), (cx - 16, sh + 62), (cx - 24, sh + 56)]), shade(col, -.1))
            return
        if b.view == "side":   # the bundle on the chest, the baby's head on top, asleep, facing the parent
            p.tube(smooth([(cx - 6, sh - 2), (cx + 12, sh + 6), (cx + 16, sh + 30)], closed=False), shade(col, -.1), 7)
            bx, by = cx + 22, sh + 16
            p.oval(bx, by, 12, 12.5, baby)
            p.path(smooth([(bx - 2, by - 11), (bx + 3, by - 16), (bx + 8, by - 13), (bx + 4, by - 10)]), HAIR["brown"], width=2)
            p.stroke(arc_d(bx - 5, by + 1, 3, 2, 20, 160), "#3a2a22", 1.8)
            p.circle(bx - 4, by + 6, 2.8, mix(baby, "#ef8a7a", .5), line=False, opacity=.7)
            d = smooth([(cx + 8, sh + 22), (cx + 34, sh + 24), (cx + 38, sh + 44), (cx + 26, sh + 64), (cx + 10, sh + 58)])
            p.path(d, col)
            p.stroke("M%s,%s L%s,%s" % (f(cx + 22), f(sh + 28), f(cx + 24), f(sh + 56)), shade(col, -.25), 1.4)
            return
        p.path(poly([(cx + 14, sh - 1), (cx + 24, sh + 2), (cx - 16, sh + 62), (cx - 24, sh + 56)]), shade(col, -.1))
        p.path(rect_d(cx + 13, sh + 8, 10, 7, 1.5), "#c9ced2", line="#6b7176", width=1.6)          # the strap's flat buckle
        bx, by = cx - 4, sh + 15
        for s in (-1, 1): p.circle(bx + s * 13, by + 1, 3.6, baby)                    # the baby: ears, head
        p.oval(bx, by, 13.5, 12.5, baby)
        p.path(smooth([(bx - 4, by - 10), (bx - 1, by - 16), (bx + 5, by - 15), (bx + 2, by - 13), (bx + 3, by - 10), (bx, by - 11.5)]), HAIR["brown"], width=2)
        for s in (-1, 1):
            p.stroke(arc_d(bx + s * 5, by + 1, 3, 2, 20, 160), "#3a2a22", 1.8)   # closed, sleeping eyes
            p.circle(bx + s * 8, by + 5, 2.8, mix(baby, "#ef8a7a", .5), line=False, opacity=.7)
        p.stroke(arc_d(bx, by + 6.5, 2, 1.2, 20, 160), shade(baby, -.4), 1.5)
        d = smooth([(cx - 27, sh + 26), (cx + 21, sh + 26), (cx + 20, sh + 50), (cx - 3, sh + 64), (cx - 26, sh + 50)])
        p.path(d, col)
        side_shade(p, d, cx + 6, shade(col, -.14))
        p.path(d, "none")
        for x in (cx - 14, cx + 6): p.stroke("M%s,%s L%s,%s" % (f(x), f(sh + 30), f(x + 2), f(sh + 54)), shade(col, -.25), 1.4)
    person(p, b, SKIN[2], ("crop", HAIR["brown"]), top=("sweater", "#7d9a6a"), legs=("jeans", "#34425c"), shoes=("sneaker", "#5a4f48"),
           arms={-1: ((b.cx - 36, b.sh + 44), (b.cx - 14, b.sh + 58), True)}, over=sling)


@A("shoppers", "shopper-student", "Student", "student", "backpack, scarf")
def shopper_student(p):
    b = Body()
    person(p, b, SKIN[4], ("twists", HAIR["black"]), top=("sweater", "#4b7fb8"), legs=("trousers", "#3b3f52"), shoes=("sneaker", "#a63b33"),
           back=lambda p, b: backpack_back(p, b, "#e2a13a"),
           over=lambda p, b: (backpack_straps(p, b, shade("#e2a13a", -.2)), scarf(p, b, "#c44a3a", stripe="#f0d7a0")))


@A("shoppers", "shopper-business", "Business shopper", note="suit, briefcase")
def shopper_business(p):
    b = Body()
    person(p, b, SKIN[6], ("bun", HAIR["black"]), top=("blazer", "#3c4250"), inner="#f2f0ec", legs=("trousers", "#3c4250"),
           shoes=("shoe", "#1f1d1d"), arms={1: "out"}, hold=lambda p, b: briefcase(p, *b.hand(1)), hands_over={1: True})


@A("shoppers", "shopper-wheelchair", "Shopper in a wheelchair", note="pushing her own wheelchair, a basket on her lap")
def shopper_wheelchair(p):
    b = Body("seated")
    if b.view == "side": return wheelchair_side(p, b)
    cx, sh, hip = b.cx, b.sh, b.hip
    ph = b.phase
    rot = 0 if ph is None else ph * 15                 # the wheels turn a quarter of the spoke spacing a frame
    push = {None: 0, 0: -9, 1: 0, 2: 9, 3: 0}[ph]     # the hands ride the rims from the top forward and down
    p.shadow(cx, 150, y=FOOT, h=7, opacity=.16)
    b.hold_static = True   # (her lap and basket do not move with the pushing hands)
    skin, legc = SKIN[3], "#3b4a63"
    frame, tyre, rim = "#5d6670", "#2b2d31", "#b9c0c6"

    WHEELS = ((cx - 53, 11), (cx + 60, 26))

    def chair_still(p, b):   # backrest, posts and the wheels' tyres and discs: the same in every frame
        p.path(rect_d(cx - 34, sh + 4, 68, hip - sh - 4, 4), "#2f3640")           # the backrest behind her
        for s in (-1, 1): p.limb((cx + s * 33, sh - 2), (cx + s * 33, hip + 4), 6, 6, frame)
        for x, rx in WHEELS:
            p.path(oval_d(x, 194, rx, 44), tyre)
            p.path(oval_d(x, 194, rx - 4.5, 39), rim)
            p.path(oval_d(x, 194, rx - 7.5, 35.5), "#e6eaed", line=False)

    def chair(p, b):
        from peoplelib import _cached
        _cached(p, b, "chair", lambda: chair_still(p, b))
        for x, rx in WHEELS:   # the spokes turn
            for a in (30 + rot, 90 + rot, 150 + rot):
                c, s = math.cos(math.radians(a)) * (rx - 8), math.sin(math.radians(a)) * 35
                p.stroke("M%s,%s L%s,%s" % (f(x - c), f(194 - s), f(x + c), f(194 + s)), "#8f979e", 1.3)
            p.circle(x, 194, 3.5, frame, width=1.6)
            s = 1 if x > cx else -1
            p.path(oval_d(x + s * 3, 194, rx - 4, 38), "none", line=outline("#9aa3aa"), width=4.5)
            p.path(oval_d(x + s * 3, 194, rx - 4, 38), "none", line="#c9d0d5", width=2)

    def lap(p, b):
        # the seat frame and footrest, the foreshortened thighs (knees toward us), shins, shoes on the footplate
        for s in (-1, 1):
            p.tube("M%s,%s L%s,%s L%s,%s" % (f(cx + s * 30), f(hip + 6), f(cx + s * 24), f(222), f(cx + s * 22), f(230)), frame, 4)
            p.limb((cx + s * 30, 224), (cx + s * 30, 232), 5, 5, frame)
            p.circle(cx + s * 30, 232, 6, tyre, width=2)
        for s in (-1, 1):
            d = poly([(cx + s * 3, 196), (cx + s * 21, 196), (cx + s * 19, 220), (cx + s * 5, 220)])
            p.path(d, legc if s < 0 else shade(legc, -.15))
            p.path(rect_d(cx + s * 12 - 10, 218, 20, 10, (7, 7, 3, 3)), "#4a3a32")
        p.path(rect_d(cx - 28, 227, 56, 5, 2), frame)
        d = smooth([(cx - 26, hip - 4), (cx + 26, hip - 4), (cx + 25, 200, 0), (cx + 2, 202), (cx - 2, 202), (cx - 25, 200, 0)], t=.6)
        p.path(d, legc)
        side_shade(p, d, cx + 8, shade(legc, -.15))
        p.path(d, "none")
        basket(p, cx + 2, hip - 36)

    if b.view == "front": chair(p, b)   # (behind her; from behind it is drawn over her, below)
    person(p, b, skin, ("bob", HAIR["dark"]), top=("cardigan", "#4f8fc0"), inner="#f3e9d6", legs=("none", legc), shadow=False,
           arms={-1: ((cx - 40, sh + 34 + push * .4), (cx - 52, sh + 52 + push), False), 1: ((cx + 42, sh + 34 + push * .4), (cx + 56, sh + 54 + push), False)},
           hold=lap, face={"open": True, "smile": 4})
    if b.view == "back":
        p.raw('<g transform="matrix(-1 0 0 1 256 0)">')
        chair(p, b)
        for s in (-1, 1): hand(p, b.hand(s), b.hr, skin)
        p.raw("</g>")


def wheelchair_side(p, b):
    """the wheelchair shopper in profile, facing right: the big wheel (spokes turning frame by frame), her near hand
    pushing its rim, the basket on her lap"""
    cx, sh, hip = b.cx, b.sh, b.hip
    ph = b.phase or 0
    skin, legc, top, inner = SKIN[3], "#3b4a63", "#4f8fc0", "#f3e9d6"
    frame, tyre = "#5d6670", "#2b2d31"
    wx, wy, R = cx, 194, 44
    rot = ph * 15
    p.shadow(cx + 4, 140, y=FOOT, h=7, opacity=.16)

    def wheel(x, y, k=0.0):
        p.circle(x, y, R - 3, "none", line=outline(tyre), width=9)
        p.circle(x, y, R - 3, "none", line=shade(tyre, k), width=6)
        p.circle(x, y, R - 8, "none", line=shade("#b9c0c6", k), width=2.5)
        for i in range(6):
            a = math.radians(rot + i * 30)
            c, s = math.cos(a) * (R - 9), math.sin(a) * (R - 9)
            p.stroke("M%s,%s L%s,%s" % (f(x - c), f(y - s), f(x + c), f(y + s)), shade("#8f979e", k), 1.4)
        p.circle(x, y, R - 13, "none", line=outline("#9aa3aa"), width=4.5)
        p.circle(x, y, R - 13, "none", line=shade("#c9d0d5", k), width=2.2)
        p.circle(x, y, 4, shade(frame, k), width=1.6)

    def rim_hand(x, y, a):
        a = math.radians(a)
        return (x + (R - 13) * math.cos(a), y + (R - 13) * math.sin(a))
    ang = {0: -110, 1: -85, 2: -60, 3: -85}[ph]
    sx, sy = cx - 2, sh + 8
    up = fo = 30

    def arm(hand_at, skin_, col_):
        # the upper arm down and back (about 60 degrees below the horizontal), the elbow just behind her back,
        # the forearm forward to the rim
        el = (sx - 13 + (hand_at[0] - wx) * .15, sy + 25)
        b.arms["side"] = (el, hand_at, True)
        b._shoulder_side = (sx, sy)
        draw_arm(p, b, "side", skin_, col_, "long", None, True)

    wheel(wx + 6, wy - 3, -.18)                                                   # the far wheel
    arm(rim_hand(wx + 6, wy - 3, ang), shade(skin, -.12), shade(top, -.16))
    def static():
        _static(p, b, cx, sh, hip, skin, legc, top, inner, frame, tyre)
    from peoplelib import _cached
    _cached(p, b, "chair", static)
    wheel(wx, wy)                                                               # the near wheel, over her hip
    arm(rim_hand(wx, wy, ang), skin, top)


def _static(p, b, cx, sh, hip, skin, legc, top, inner, frame, tyre):
    """the parts of the side view that don't move: chair frame, her legs, body, head, the basket"""
    p.tube("M%s,%s L%s,%s L%s,%s" % (f(cx - 26), f(hip + 2), f(cx - 30), f(sh - 2), f(cx - 42), f(sh - 4)), frame, 5)   # back post, push handle
    p.path(rect_d(cx - 32, sh + 4, 8, hip - sh - 2, 3), "#2f3640")              # the backrest's edge
    p.tube("M%s,%s L%s,%s L%s,%s" % (f(cx - 28), f(hip + 4), f(cx + 34), f(hip + 6), f(cx + 44), f(226)), frame, 4)
    p.path(rect_d(cx + 32, 226, 22, 5, 2), frame)                               # the footplate
    p.limb((cx + 50, 218), (cx + 50, 232), 4, 4, frame)
    p.circle(cx + 50, 232, 6, tyre, width=2)                                    # the caster
    for k_, dx in ((-.15, 4), (0, 0)):                                         # thighs forward, shins down to the plate
        c = shade(legc, k_)
        knee, ank = (cx + 38 + dx, hip - 2), (cx + 40 + dx, 217)
        p.tube(smooth([(cx - 6 + dx, hip - 4), knee, ank], closed=False, t=.2), c, 18)
        _shoe_side(p, ank, 0, shade("#4a3a32", k_), "shoe")
    p.limb((cx + 1, b.chin - 10), (cx, sh + 4), 13, 13, shade(skin, -.12))
    _top_side(p, b, ("cardigan", top), inner)
    _head_side(p, b, skin, ("bob", HAIR["dark"]), {"open": True})
    basket(p, cx + 18, hip - 40)


@A("shoppers", "shopper-headscarf", "Shopper (headscarf)", note="headscarf, long coat, a shopping bag")
def shopper_headscarf(p):
    b = Body()
    person(p, b, SKIN[3], ("hijab", "#c46d7e"), top=("coat", "#4f5f82"), inner="#4f5f82", legs=("trousers", "#2f3440"),
           shoes=("shoe", "#2a2422"), arms={-1: "out"}, hold=lambda p, b: tote(p, *b.hand(-1), col="#8fbf6a"), hands_over={-1: True})


@A("shoppers", "shopper-sporty", "Jogger", note="tracksuit, water bottle")
def shopper_sporty(p):
    b = Body()
    person(p, b, SKIN[5], ("pony", HAIR["black"]), top=("track", "#d9443a"), legs=("trousers", "#2f3440"), shoes=("sneaker", "#3fb3d9"),
           arms={1: "lift"}, top_hold=lambda p, b: (bottle(p, b.hand(1)[0], b.hand(1)[1] - 4), hand(p, b.hand(1), b.hr, SKIN[5])))


# ---- staff ------------------------------------------------------------------------------------------------------------
@A("staff", "cashier", "Cashier", "cashier", "the shop's uniform, at ease")
def cashier(p):
    b = Body()
    def hold(p, b): badge(p, b)
    person(p, b, SKIN[4], ("curly", HAIR["dark"]), arms={-1: "front", 1: "front"}, hold=hold, **uni())


@A("staff", "shelf-stacker", "Shelf stacker", note="uniform, carrying a carton of stock")
def shelf_stacker(p):
    b = Body()
    both_front(b, b.cx, b.sh + 62, 32)
    def hold(p, b):
        badge(p, b)
        carton(p, b.cx, b.sh + 62, label=b.view == "front")
    person(p, b, SKIN[1], ("side", HAIR["ginger"]), hold=hold, **uni())


@A("staff", "cleaner", "Cleaner", "cleaner", "overall, holding a mop")
def cleaner(p):
    b = Body()
    col = "#5f7f84"
    if b.view == "side": b.side_target, b.no_squeeze = (b.cx + 42, b.sh + 46), True
    def mop_hold(p, b):
        if b.view == "side":   # upright in front of her: the top ahead of her face, the head on the floor ahead of her feet
            mop(p, b.cx + 41, b.sh - 26, b.cx + 46, FOOT)
        else: mop(p, b.cx + 38, b.sh - 20, b.cx + 58, FOOT)
    def over(p, b):
        if b.view != "front": return
        p.stroke("M%s,%s L%s,%s" % (f(b.cx), f(b.sh + 6), f(b.cx), f(b.hip + 2)), shade(col, -.35), 2)
        p.path(rect_d(b.cx - 22, b.sh + 18, 14, 12, (1, 1, 3, 3)), shade(col, -.06))
        badge(p, b, b.cx + 13, b.sh + 20)
    person(p, b, SKIN[5], ("crop", HAIR["black"]), top=("overall", col, shade(col, .2)), collar="polo", legs=("trousers", col),
           shoes=("shoe", "#2a2c30"), arms={1: ((b.cx + 40, b.sh + 34), (b.cx + 44, b.sh + 46), True)}, over=over,
           hold=mop_hold)


@A("staff", "construction-worker", "Construction worker", "builder", "hard hat, hi-vis vest, tool belt, hammer")
def construction_worker(p):
    b = Body()
    if b.view == "side": b.side_target, b.no_squeeze = (b.cx + 5, b.sh + 70), True   # the hammer hangs by her thigh
    person(p, b, SKIN[3], ("crop", HAIR["black"]), top=("tee", "#58606a"), sleeves="short", legs=("trousers", "#4a5a6e"),
           shoes=("boot", "#7a5230"), arms={1: ((b.cx + 42, b.sh + 40), (b.cx + 40, b.sh + 26), True)},
           over=lambda p, b: (hivis(p, b, "#f2782a"), tool_belt(p, b)), head=lambda p, b: hard_hat(p, b, "#f2c230"),
           hold=lambda p, b: hammer(p, *b.hand(1), ang=-95) if b.view != "side" else hammer(p, *b.side_hand, ang=86, L=48))


@A("staff", "electrician", "Electrician", "electrician", "hard hat, hi-vis vest, a coil of cable")
def electrician(p):
    b = Body()
    person(p, b, SKIN[2], ("pony", HAIR["brown"]), top=("tee", "#2f4566"), sleeves="long", legs=("trousers", "#3f4a3f"),
           shoes=("boot", "#3a2e2a"), arms={-1: ((b.cx - 38, b.sh + 42), (b.cx - 30, b.sh + 52), True)},
           over=lambda p, b: hivis(p, b, "#d6e43a", band="#cfd3d3"), head=lambda p, b: hard_hat(p, b, "#f4f4ee"),
           top_hold=lambda p, b: (cable_coil(p, *b.hand(-1)), hand(p, b.hand(-1), b.hr, SKIN[2])))


@A("staff", "baker", "Baker", "baker", "white jacket, baker's hat, floury apron, baguettes")
def baker(p):
    b = Body()
    def over(p, b):
        d = apron(p, b, "#efe6d2", bib=False, bottom=b.hip + 54)
        if b.view != "front": return
        with p.clip(d):
            for x, y in ((112, 150), (140, 160), (122, 176), (150, 184), (104, 190), (134, 140)): p.circle(x, y, 4, "#ffffff", line=False, opacity=.8)
    def hold(p, b):
        for i, dx in enumerate((-4, 6)):
            p.limb((b.cx + 30 + dx, b.sh + 66), (b.cx + 46 + dx, b.sh - 4), 11, 10, "#d8a356" if i else "#c98f45")
            for k in range(3):
                y = b.sh + 50 - k * 18
                x = b.cx + 30 + dx + (b.sh + 66 - y) * 16 / 70
                p.stroke("M%s,%s L%s,%s" % (f(x - 3), f(y + 3), f(x + 3), f(y - 3)), "#a8702e", 1.6)
    person(p, b, SKIN[6], ("crop", HAIR["black"]), top=("whitecoat", "#f8f8f4"), legs=("trousers", "#55585c"), shoes=("shoe", "#2a2a2c"),
           arms={1: ((b.cx + 40, b.sh + 40), (b.cx + 34, b.sh + 50), True)}, over=over, head=lambda p, b: toque(p, b), hold=hold)


@A("staff", "butcher", "Butcher", "butcher", "white coat, striped apron, paper cap")
def butcher(p):
    b = Body()
    person(p, b, SKIN[1], ("bob", HAIR["blond"]), top=("whitecoat", "#f8f8f4"), legs=("trousers", "#3a3e44"), shoes=("shoe", "#2a2a2c"),
           arms={-1: "front", 1: "front"}, over=lambda p, b: apron(p, b, "#2f4a7a", stripes="#eef0f2", bottom=b.hip + 60, pocket=False),
           head=lambda p, b: paper_cap(p, b, band="#2f4a7a"))


@A("staff", "fishmonger", "Fishmonger", "fishmonger", "rubber apron, wellies, holding a fish")
def fishmonger(p):
    b = Body()
    both_front(b, b.cx, b.hip - 14, 30)
    person(p, b, SKIN[1], ("crop", HAIR["salt"]), top=("sweater", "#3c4a5a"), legs=("trousers", "#2f3440"), shoes=("boot", "#eef1ee"),
           face={"beard": "#9a5b34"}, over=lambda p, b: apron(p, b, "#e8a53a", bottom=b.hip + 70, pocket=False),
           hold=lambda p, b: fish(p, b.cx + 2, b.hip - 14))


@A("staff", "info-clerk", "Information clerk", note="uniform blazer, headset, friendly")
def info_clerk(p):
    b = Body()
    if b.view == "side": b.side_hold, b.side_target, b.no_squeeze = [-1], (b.cx + 20, b.sh + 30), True

    def hold(p, b):
        if b.view != "side":
            badge(p, b, b.cx + 17, b.sh + 24); leaflet(p, b.cx - 12, b.sh + 50); return
        hx, hy = b.side_hand   # the leaflet gripped at its top edge, held flat to her chest, its face turned to us
        p.path(rect_d(hx - 4, hy - 2, 9, 32, 1), "#fbfaf4", line="#7d8a88", width=2)
        p.path(rect_d(hx - 4, hy - 2, 9, 8, (1, 1, 0, 0)), MINT, line=False)
        p.stroke("M%s,%s L%s,%s" % (f(hx - 1.5), f(hy + 14), f(hx + 2.5), f(hy + 14)), "#9aa3ab", 1.4)
        p.stroke("M%s,%s L%s,%s" % (f(hx - 1.5), f(hy + 19), f(hx + 2.5), f(hy + 19)), "#9aa3ab", 1.4)
    person(p, b, SKIN[6], ("locs", HAIR["black"]), top=("blazer", TEAL), inner=MINT, legs=("trousers", TROUSER_GREY),
           shoes=("shoe", "#26292e"), face={"open": True}, hands=b.view == "side",
           arms={1: ((b.cx + 42, b.sh + 44), (b.cx + 40, b.sh + 20), True), -1: ((b.cx - 36, b.sh + 44), (b.cx - 16, b.sh + 56), True)},
           head=lambda p, b: headset(p, b), hold=hold,
           hands_over={-1: True, 1: open_hand})


@A("staff", "store-manager", "Store manager", "manager", "shirt and teal tie, clipboard")
def store_manager(p):
    b = Body()
    def hold(p, b):
        badge(p, b, b.cx + 16, b.sh + 16)
        clipboard(p, b.cx - 20, b.sh + 46, ang=-8)
    person(p, b, SKIN[4], ("side", HAIR["salt"]), top=("shirt", "#f2f3f0"), cuff=None, legs=("trousers", "#33373c"), shoes=("shoe", "#1f1d1d"),
           arms={-1: ((b.cx - 38, b.sh + 42), (b.cx - 24, b.sh + 62), True)}, over=lambda p, b: tie(p, b, TEAL), hold=hold)


@A("staff", "security-guard", "Security guard", "guard", "dark uniform, cap, radio")
def security_guard(p):
    b = Body()
    navy = "#26324f"
    def over(p, b):
        if b.view == "side":
            p.path(rect_d(b.cx - 17, b.hip - 8, 33, 7, 1), "#1d1f24")
            p.path(rect_d(b.cx - 8, b.sh - 1, 14, 5, 1), "#3a4a70", line=outline(navy), width=1.6)
            return
        for s in (-1, 1): p.path(rect_d(b.cx + s * (b.sw - 12) - 7, b.sh + 1, 14, 5, 1), "#3a4a70", line=outline(navy), width=1.6)
        if b.view == "back":
            p.path(rect_d(b.cx - b.hw - 1, b.hip - 8, 2 * b.hw + 2, 7, 1), "#1d1f24")
            return
        p.path(rect_d(b.cx + 10, b.sh + 14, 12, 12, 1), shade(navy, .1))
        p.path(smooth([(b.cx - 22, b.sh + 12, 0), (b.cx - 8, b.sh + 12, 0), (b.cx - 8, b.sh + 22), (b.cx - 15, b.sh + 29, 0), (b.cx - 22, b.sh + 22)], t=.6),
               "#4a6aa8", line="#c9d0e0", width=1.8)
        p.path(rect_d(b.cx - b.hw - 1, b.hip - 8, 2 * b.hw + 2, 7, 1), "#1d1f24")
    person(p, b, SKIN[5], ("bun", HAIR["black"]), top=("shirt", navy, shade(navy, .1)), legs=("trousers", "#1f2840"), shoes=("shoe", "#16171a"),
           arms={1: "chest"}, over=over, head=lambda p, b: peaked_cap(p, b, navy, band="#4a6aa8"), hold=lambda p, b: radio(p, *b.hand(1)))


def regular_d6(cx, cy):
    from core import regular_d
    return regular_d(cx, cy, 5.5, 6)


@A("staff", "delivery-driver", "Delivery driver", note="cap, polo shirt, carrying a parcel")
def delivery_driver(p):
    b = Body()
    both_front(b, b.cx, b.sh + 46, 32)
    person(p, b, SKIN[2], ("crop", HAIR["brown"]), top=("polo", "#d9c49a", "#7a5230"), sleeves="short", cuff="#7a5230",
           legs=("trousers", "#6b4a2b"), shoes=("sneaker", "#3a2e2a"), head=lambda p, b: cap(p, b, "#7a5230"),
           hold=lambda p, b: parcel(p, b.cx, b.sh + 46, 66, 48, col="#b5814a", tape="#e2c590"))


@A("staff", "kiosk-vendor", "Kiosk vendor", note="cardigan over the uniform polo, holding a newspaper")
def kiosk_vendor(p):
    b = Body("elder")
    both_front(b, b.cx, b.sh + 52, 22)
    def over(p, b):
        cx, sh = b.cx, b.sh
        if b.view == "back":
            p.path(smooth([(cx - 11, sh - 1), (cx, sh - 4), (cx + 11, sh - 1), (cx + 9, sh + 4), (cx, sh + 3), (cx - 9, sh + 4)]), MINT)
            return
        if b.view == "side":
            p.path(poly([(cx - 3, sh - 3), (cx + 7, sh - 2), (cx + 10, sh + 6), (cx + 4, sh + 3)]), MINT)
            return
        for s in (-1, 1): p.path(poly([(cx + s * 1, sh + 4), (cx + s * 9, sh - 3), (cx + s * 13, sh + 1), (cx + s * 7, sh + 10)]), MINT)
        badge(p, b, cx + 16, sh + 20)
    person(p, b, SKIN[4], ("bun", HAIR["grey"]), top=("cardigan", "#8a8580"), inner=TEAL, legs=("trousers", TROUSER_GREY),
           shoes=("shoe", "#26292e"), face={"glasses": "#5a4038", "lines": True}, over=over,
           hold=lambda p, b: newspaper(p, b.cx, b.sh + 50))


@A("staff", "office-clerk", "Office clerk", "clerk", "cardigan, glasses, holding a folder")
def office_clerk(p):
    b = Body()
    person(p, b, SKIN[3], ("crop", HAIR["black"]), top=("cardigan", "#c99a3a"), inner="#bcd3ea", collar="shirt",
           legs=("trousers", "#4a4f5a"), shoes=("shoe", "#3a2e2a"), face={"glasses": "#2a2a2c"},
           arms={-1: ((b.cx - 38, b.sh + 44), (b.cx - 16, b.sh + 48), True)}, hold=lambda p, b: folder(p, b.cx - 14, b.sh + 36, ang=-6))


@A("staff", "barista", "Barista", "barista", "uniform polo, brown apron, a coffee cup")
def barista(p):
    b = Body()
    person(p, b, SKIN[3], ("bun", HAIR["dark"]), arms={1: "lift"}, over=lambda p, b: (apron(p, b, "#7a5238", bottom=b.hip + 50), badge(p, b, b.cx + 18, b.sh + 12)),
           top_hold=lambda p, b: (cup(p, b.hand(1)[0], b.hand(1)[1] - 2), hand(p, b.hand(1), b.hr, SKIN[3])), **uni())


@A("staff", "florist", "Florist", "florist", "green apron, a bunch of flowers")
def florist(p):
    b = Body()
    person(p, b, SKIN[4], ("buzz", HAIR["dark"]), top=("shirt", "#e8dcc0", "#e8dcc0"), legs=("trousers", "#4a4237"), shoes=("shoe", "#3a2e2a"),
           arms={-1: ((b.cx - 38, b.sh + 50), (b.cx + 2, b.sh + 60), True)}, face={"beard": HAIR["dark"]},
           over=lambda p, b: apron(p, b, "#4f8a3a", bottom=b.hip + 56, pocket=False),
           hold=lambda p, b: bouquet_arm(p, (b.cx - 44, b.sh + 92), (b.cx + 14, b.sh + 40)))


# ---- walk sheets ------------------------------------------------------------------------------------------------------
def write_walk(words=()):
    """assets2d/people/walk/<id tail>.svg for every person (4 phases x front/back/side), and its index.json list"""
    import json, os
    import core
    from peoplelib import walk_sheet
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "assets2d", "people", "walk")
    os.makedirs(out, exist_ok=True)
    ids = sorted(k for k in core.REGISTRY if k.startswith("people/"))
    for k in ids:
        tail = k.rsplit("/", 1)[1]
        if words and not any(w in tail for w in words): continue
        title, fn, _ = core.REGISTRY[k]
        open(os.path.join(out, tail + ".svg"), "w").write(walk_sheet(fn, title))
    json.dump([k.rsplit("/", 1)[1] for k in ids], open(os.path.join(out, "index.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    import sys
    print(write_walk(sys.argv[1:]))
