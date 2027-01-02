"""The long-necked giants and their two-legged forerunners kept as rows (rowlib.py): by neck, head, back and the tail's end."""
from rowlib import *

D = "dinosaurs/"
B, L, P, A, M, T = (D + n for n in ("brachiosaurus", "diplodocus", "patagotitan", "apatosaurus", "amargasaurus", "plateosaurus"))
# each base: the neck's root, the head's joint
N = {B: ([1.91, 5.39, 0], [6.5, 11.95, 0]), L: ([1.9, 3.65, 0], [8.95, 5.53, 0]), P: ([2.57, 4.73, 0], [12.82, 9.48, 0]), A: ([1.79, 3.19, 0], [7.6, 6.26, 0]), M: ([.85, 1.64, 0], [2.97, 2.34, 0]), T: ([1.26, 1.74, 0], [2.94, 2.75, 0])}
def drawn(path, by, grow=1): return neck(N[path][0], by, N[path][1], grow)
def tails(path, by, x=-2.0, y=4.1, up=1): return {"on": "^tail/", "at": [x, y, 0], "by": [by, up, 1]}


def pal(body, back, belly, leg=None, **o): return {**{k: body for k in ("body", "front", "neck", "head", "tail", "crest")}, "back": back, "belly": belly, "leg": leg or body, "spine": back, **o}


NOSP = r"[nbt]spine\d "
def studs(rows, r, color="@stud", up=.6):   # bony knobs in the skin: [(bone, x, y, z)]
    return [ell(f"stud{i}", [x, y + .25 * r, z], [r, r * up, r], color, .01, bone=b, mirror=z > 0) for i, (b, x, y, z) in enumerate(rows)]


row(B, "giraffatitan", "Giraffatitan brancai, Late Jurassic (150 Ma) of Tendaguru in Tanzania: 23 m long and 13 m high, the mounted giant of Berlin, long taken for Brachiosaurus -- slimmer, with a higher shoulder, a longer neck and a tall thin arch of bone over the nose.", 1.25,
    build=[*drawn(B, [1.04, 1.1, .9]), wide(.9)], colors=pal("#8a7a5a", "#5c503c", "#d2c29c", crest="#a8623e"),
    shapes=[ell("archHigh", [6.99, 12.84, 0], [.15, .19, .08], "@crest", .05, 24, bone="neckTuft")])
CAM = drawn(B, [.8, .5, 1.0], [1.4, 1.5, 1.5])
row(B, "camarasaurus", "Camarasaurus, Late Jurassic (155-145 Ma) of North America: 15 m, the commonest big dinosaur of the Morrison plains -- a short deep blunt head like a bulldog's with huge nostrils and strong spoon teeth, a shorter neck, fore and hind legs nearly even.", .95,
    build=[legs(4.0, .86), {"on": "^(body|front)/(torso|spine|chest|hips|belly)", "at": [-1.9, 3.9, 0], "by": [1, .94, 1]}, *neck([1.91, 4.83, 0], [.86, .5, 1.0], [6.5, 11.39, 0], [1.25, 1.5, 1.5])], colors=pal("#7c6e4e", "#50462f", "#ccbb90"), drop="arch archTop")
row(L, "barosaurus", "Barosaurus lentus, Late Jurassic (152-150 Ma) of North America: 26 m; close to Diplodocus but all neck -- its neck bones half as long again, 9 m of neck in front of a shorter tail; a mother rearing to defend her young stands in New York.", 1.06,
    build=[*drawn(L, [1.42, 1.2, .9]), tails(L, .82)], colors=pal("#6c7258", "#474d3a", "#c2c09c", spine="#3c4232"), drop=NOSP)
row(L, "supersaurus", "Supersaurus vivianae, Late Jurassic (153 Ma) of Colorado and Wyoming: 35 m or more, perhaps the longest animal of all time -- a 15 m neck held low before it, a deep chest, tall spines over the hips and a whip of a tail.", 1.3,
    build=[*drawn(L, [1.36, 1.05, 1.2]), tails(L, 1.05), wide(1.12), {"on": "^body/(hips|spine|bspine)", "at": [-1.2, 3.9, 0], "by": [1, 1.3, 1]}], colors=pal("#6a6660", "#423f3c", "#b8b2a4", spine="#35322e"))
row(P, "dreadnoughtus", "Dreadnoughtus schrani, Late Cretaceous (77 Ma) of Patagonia: 26 m, near 50 tonnes, known from the most complete skeleton of any giant titan; a thick powerful neck, a tail drawn short and muscular -- and it was not yet full grown.", .92,
    build=[*drawn(P, [.93, .95, 1.2], 1.1), tails(P, .78, -2.7, 5.8), wide(1.1)], colors=pal("#8a7c68", "#5c5244", "#cfc2a8"))
row(P, "alamosaurus", "Alamosaurus sanjuanensis, Late Cretaceous (70-66 Ma) of New Mexico and Texas: 25 to 30 m, the last giant long-neck of North America, in the land of Tyrannosaurus; bony plates and knobs lay in the skin of its back.", .97,
    build=[*drawn(P, [1.0, 1.2, .9]), wide(.96)], colors=pal("#a07c54", "#6c5036", "#dcc69c", stud="#c4a070"), drop=NOSP,
    shapes=[studs([("body", x, y, z) for x, y in ((1.5, 6.5), (.7, 6.72), (-.1, 6.78), (-.9, 6.74), (-1.7, 6.6)) for z, y in ((.35, y), (.95, y - .42))] + [("tail", -3.2 - .9 * i, 6.66 - .15 * i, .3 - .02 * i) for i in range(5)], .26)])
row(D + "mamenchisaurus", "omeisaurus", "Omeisaurus tianfuensis, Middle Jurassic (168-164 Ma) of Sichuan: 18 m, of them 9 m neck on a small high-hipped body; an elder cousin of Mamenchisaurus from the bone beds of Zigong, with nostrils far forward and a wedge of a head.", .82,
    colors=pal("#68764e", "#434e34", "#c8c698"))

row(M, "dicraeosaurus", "Dicraeosaurus hansemanni, Late Jurassic (150 Ma) of Tanzania: 14 m, a small long-neck among the giants of Tendaguru -- a short neck, a large head, and along the back a high ridge of forked spines under the skin, like a tent's pole line.", 1.45,
    colors=pal("#7e6444", "#523f2b", "#d0b88e", ridge="#94502e"), drop=r"(neck|back)Spine\d",
    shapes=[sail("ridgeNeck", [(2.7, 2.42), (2.3, 2.42), (1.9, 2.4), (1.5, 2.37), (1.1, 2.28), (.8, 2.2)], [.05, .14, .22, .29, .33, .35], "@back", "neck", .07, tip="@ridge", tipAt=.6), sail("ridgeBack", [(.9, 2.2), (.5, 2.17), (0, 2.17), (-.5, 2.17), (-.95, 2.16), (-1.3, 2.1)], [.35, .35, .33, .35, .3, .12], "@back", "body", .08, tip="@ridge", tipAt=.6)])
row(M, "brachytrachelopan", "Brachytrachelopan mesai, Late Jurassic (150 Ma) of Patagonia: 10 m, the long-neck without a long neck -- the shortest of all sauropods', good for one height of bush only; a tall ridge along the back. Found by a shepherd looking for lost sheep.", 1.18,
    build=drawn(M, [.5, .2, 1.12], 1.05), colors=pal("#6e6a4a", "#46442e", "#c6be92", ridge="#5a7a6a"), drop=r"(neck|back)Spine\d",
    shapes=[sail("ridgeNeck", [(1.75, 1.86), (1.5, 1.92), (1.25, 1.97), (1.0, 2.05), (.8, 2.12)], [.03, .1, .18, .27, .33], "@back", "neck", .08, tip="@ridge", tipAt=.6), sail("ridgeBack", [(.9, 2.15), (.5, 2.17), (0, 2.17), (-.5, 2.17), (-.95, 2.16), (-1.3, 2.1)], [.32, .38, .4, .38, .3, .12], "@back", "body", .08, tip="@ridge", tipAt=.6)])
row(A, "saltasaurus", "Saltasaurus loricatus, Late Cretaceous (70-68 Ma) of Argentina: 11 m, small and stout, the first long-neck found with armour -- bony plates as big as a hand amid thousands of little studs in the skin; its eggs lie by the thousand in the nesting ground of Auca Mahuevo.", .6,
    build=[*drawn(A, [.82, .85, .72], 1.35), tails(A, .78, -1.8, 3.7), wide(1.15)], colors=pal("#7a6650", "#4e4032", "#cdb996", stud="#b09468"), drop=NOSP,
    shapes=[studs([("body", x, y + dy, z) for x, y in ((1.0, 4.52), (.4, 4.52), (-.2, 4.54), (-.8, 4.52), (-1.4, 4.48)) for z, dy in ((0, 0), (.42, -.12), (.82, -.46))] + [("tail", -2.3 - .6 * i, 4.5 - .08 * i, .0) for i in range(6)] + [("neck", 1.9 + .55 * i, 4.55 + .24 * i, 0) for i in range(4)], .21)])
row(A, "shunosaurus", "Shunosaurus lii, Middle Jurassic (168-162 Ma) of Sichuan: 11 m, a plain early long-neck with a short neck for its kind and, alone among them, a club at the tip of the tail: a bony lump with two pairs of short spikes, to swing at hunters.", .68,
    build=[*drawn(A, [.68, .55, .62], 1.3), tails(A, .72, -1.8, 3.7), wide(.86)], colors=pal("#6a7a56", "#45523a", "#c6c49a", spike="#d8c8a0"), drop=NOSP,
    shapes=[tube("clubHandle", [[-5.5, 3.5, 0, .22], [-7, 3.33, 0, .19], [-8.6, 3.03, 0, .15], [-10.1, 2.73, 0, .13]], "@body", .1, "tail"), ell("club", [-10.1, 2.73, 0], [.42, .2, .24], "@back", .1, 8, bone="tail"), *[horn(f"clubSpike{i}", [x, 2.78, .08], [x - .05, 3.05, .24], [x - .22, 3.3, .36], .11, "@spike", "tail") for i, x in enumerate((-9.9, -10.25))]])

# ---- the forerunners ----------------------------------------------------------------------------------------------------------
row(T, "massospondylus", "Massospondylus carinatus, Early Jurassic (200-183 Ma) of southern Africa: 4 to 6 m, slighter than Plateosaurus, with a tiny head on a long thin neck and big thumb claws; clutches of its eggs hold the oldest dinosaur young known, curled ready to hatch.", .58,
    build=[{"on": "^(neck|head)/", "at": N[T][0], "by": [1.15, 1.18, .82]}, {"on": "^head/", "at": [3.19, 2.93, 0], "by": .82}, {"on": "^body/(torso|ribs|belly|chest|breast)", "at": [.6, 1.95, 0], "by": [1, .84, .85]}, wide(.9)], colors=pal("#96683e", "#604026", "#e0c090", flank="#a87c50", muzzle="#96683e"))
row(T, "lufengosaurus", "Lufengosaurus huenei, Early Jurassic (200-190 Ma) of Yunnan in China: 6 to 9 m, the first dinosaur skeleton mounted in China (1941); heavier in neck and hands than Plateosaurus, a bony bump behind the nostril and another on the cheek.", .95,
    build=[wide(1.15), {"on": "^(neck|head)/", "at": N[T][0], "by": [.95, .9, 1.15]}, {"on": "^head/", "at": [2.86, 2.65, 0], "by": [1.2, 1.35, 1.2]}, arms([1.34, 1.54, .24], 1.1)], colors=pal("#5e6a52", "#3c4636", "#c0c09c", flank="#6e7a60", muzzle="#5e6a52"))
SMALL = [{"on": "^(neck|head)/", "at": N[T][0], "by": [.66, .62, .8]}, {"on": "^head/", "at": [2.37, 2.37, 0], "by": [1.5, 1.6, 1.3]}, {"on": "^body/", "at": [.6, 1.85, 0], "by": [1, .72, .8]}, wide(.85)]
row(T, "thecodontosaurus", "Thecodontosaurus antiquus, Late Triassic (205 Ma) of Bristol in England: 2 m, a light quick runner on the limestone islands of the Triassic sea, on its hind legs; short neck, large eyes, leaf-shaped teeth; named in 1836, among the first dinosaurs ever.", .29,
    build=[*SMALL, arms([1.34, 1.54, .2], .8)], colors=pal("#7e7e46", "#50522e", "#dcd6a0", flank="#8e8e56", muzzle="#7e7e46"))
row(T, "anchisaurus", "Anchisaurus polyzelus, Early Jurassic (195 Ma) of Connecticut: 2.2 m, slim and low, walking on twos or fours with a narrow head and narrow feet; its bones, found in 1818, were taken for a man's before anyone knew of dinosaurs.", .3,
    build=[legs(1.6, .8), {"on": "^(neck|head)/", "at": [1.26, 1.42, 0], "by": [.82, .72, .7]}, {"on": "^head/", "at": [2.64, 2.15, 0], "by": [1.5, 1.15, 1.2]}, {"on": "^body/", "at": [.6, 1.55, 0], "by": [1, .74, .78]}, wide(.85)], colors=pal("#8a5e46", "#56392a", "#dabb98", flank="#9c7056", muzzle="#8a5e46"))

if __name__ == "__main__": save()
