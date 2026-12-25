"""samples.py -- four pictures that set the look for every group (core.py's THE LOOK): an animal, a fruit, a tree, a
flower (the oak has moved to trees_a.py). Group modules (mammals.py, birds.py, trees.py ...) follow these: side view facing right, two or three tones,
outlines in the fill's own dark, patterns clipped to the body, the subject standing on GROUND."""
from core import GROUND, asset, shade, smooth, limb_d


@asset("animals/mammals/red-fox", "Red fox", three_d="creatures/mammals/fox")
def red_fox(p):
    fur, pale, sock = "#d9692a", "#f3e6d2", "#3a2a22"
    far = shade(fur, -.22)
    p.shadow(130, 176)

    def leg(x_hip, y_hip, x_foot, col, front):
        # an upper leg tapering to the ankle, the black sock below it, the paw a flat oval on the ground
        knee = (x_hip + (x_foot - x_hip) * .5 + (6 if front else -8), y_hip + (GROUND - y_hip) * .52)
        p.path(smooth([(x_hip - 11, y_hip), (x_hip + 11, y_hip), (knee[0] + 6, knee[1]), (x_foot + 5, GROUND - 14),
                       (x_foot - 5, GROUND - 14), (knee[0] - 6, knee[1])], t=.7), col)
        p.path(smooth([(x_foot - 5, GROUND - 18), (x_foot + 5, GROUND - 18), (x_foot + 6, GROUND - 4), (x_foot + 12, GROUND - 2),
                       (x_foot + 11, GROUND + 1), (x_foot - 6, GROUND + 1)], t=.6), sock)

    leg(86, 162, 80, far, False); leg(176, 160, 184, far, True)             # far legs, in shade
    # the brush: from the rump, low and full, its white tip
    tail = smooth([(70, 146), (52, 150), (30, 166), (14, 186), (12, 202), (28, 204), (50, 194), (72, 172)])
    p.path(tail, fur)
    with p.clip(tail):
        p.blob(16, 200, 20, 16, pale, line=False)
    body = smooth([(66, 150), (92, 128), (140, 124), (184, 128), (204, 146), (196, 170), (150, 178), (100, 176), (72, 168)])
    p.path(body, fur)
    with p.clip(body):
        p.path(smooth([(110, 182), (150, 166), (190, 160), (210, 150), (210, 190), (110, 192)]), pale, line=False)
    leg(98, 164, 94, fur, False); leg(186, 162, 196, fur, True)             # near legs
    # the head: far ear, skull and long muzzle, the white cheek and chin, near ear, nose, eye
    p.shape([(182, 106), (190, 80, 0), (202, 104)], far)
    head = smooth([(176, 136), (180, 110), (200, 98), (220, 104), (246, 120, 0), (240, 128), (214, 138), (192, 148)])
    p.path(head, fur)
    with p.clip(head):
        p.path(smooth([(196, 150), (210, 128), (234, 126), (250, 124), (250, 150)]), pale, line=False)
    p.shape([(192, 104), (200, 74, 0), (214, 102)], fur)
    p.shape([(198, 100), (201, 84, 0), (208, 100)], sock, line=False)
    p.circle(245, 121, 4, sock, line=False)
    p.eye(216, 112, 3.4, iris="#2b1d12")


@asset("food/fruit/apple", "Apple", three_d="items/food/apple")
def apple(p):
    red, light = "#c8312a", "#e0574a"
    p.shadow(128, 150, y=226)
    body = smooth([(128, 78), (162, 62), (198, 82), (208, 130), (190, 190), (158, 222), (128, 212), (98, 222), (66, 190), (48, 130), (58, 82), (94, 62)])
    p.path(body, red)
    with p.clip(body):
        p.path(smooth([(70, 96), (96, 76), (112, 92), (96, 150), (80, 190), (60, 160)]), light, line=False)
        p.blob(152, 200, 50, 26, shade(red, -.2), line=False)
    p.limb((128, 80), (138, 46), 7, 5, "#6b4a2b")
    p.leaf((140, 56), (190, 40), 26, "#5d9a3a", bend=-.12, vein=shade("#5d9a3a", -.35))
    p.blob(92, 98, 10, 6, "#ffffff", rot=-40, line=False, opacity=.55)


@asset("plants/flowers/tulip", "Tulip", three_d="plants/flowers/tulip")
def tulip(p):
    red, stem = "#d3263a", "#4c8a3a"
    p.shadow(128, 90)
    p.path(smooth([(126, 232, 0), (124, 160), (128, 96), (132, 160), (132, 232, 0)], t=.6), stem)
    p.leaf((124, 230), (84, 120), 34, stem, bend=.08)
    p.leaf((132, 230), (168, 140), 30, shade(stem, -.15), bend=-.06)
    p.shape([(98, 70), (128, 48, 0), (158, 70), (160, 96), (146, 112), (110, 112), (96, 96)], shade(red, -.2))
    p.shape([(100, 66), (114, 40, 0), (130, 64), (132, 110), (112, 112), (100, 96)], red)
    p.shape([(126, 64), (144, 40, 0), (158, 68), (156, 98), (144, 112), (128, 110)], shade(red, .12))
