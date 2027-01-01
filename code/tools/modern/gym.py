"""THE GYM (2026-12-31; docs/modern.md): what stands in a fitness centre -- the treadmill, the exercise bike, the weight bench under
its barbell, the dumbbell rack, the punch bag on its stand, the rolled mats -- and the dumbbell in the hand (items/modern/gym).

THE FRAME is the furniture's: the origin on the floor under the middle; whoever uses a machine FACES +x."""
from kit import item, box, rod, lathe, sphere, sweep, ring, write

GROUP = "gym"
GROUPS = {GROUP: "The gym"}
STEEL = {"frame": "paint-black", "steel": "chrome", "rubber": "plastic-black", "pad": "upholstery", "grey": "plastic-grey"}
DECK = 0.16   # the treadmill's belt over the floor


def treadmill():
    return item("Treadmill", GROUP, "a running machine: the belt on its low deck between the side rails, two uprights with handrails and the console", {**STEEL, "belt": "#26282a", "screen": "#3f7f9c"}, [
        box("deck", "frame", [1.7, 0.12, 0.72], [0, 0.08, 0]),
        box("belt", "belt", [1.6, 0.02, 0.5], [0, DECK - 0.01, 0]),
        box("rails", "grey", [1.7, 0.03, 0.1], [[0, 0.155, 0.31], [0, 0.155, -0.31]]),
        box("hood", "frame", [0.32, 0.12, 0.72], [0.74, 0.21, 0]),
        rod("uprights", "frame", 0.035, [0.72, 0.15, 0.34], [0.62, 1.15, 0.34], 8, mirror="z"),
        rod("handrails", "steel", 0.02, [0.62, 1.0, 0.34], [0.1, 0.95, 0.34], 8, mirror="z"),
        box("console", "frame", [0.08, 0.3, 0.72], [0.62, 1.25, 0, 0, 0, -20]),
        box("screen", "screen", [0.01, 0.2, 0.36], [0.572, 1.265, 0, 0, 0, -20]),
    ])


def bike():
    return item("Exercise bike", GROUP, "an indoor cycle: the flywheel before, the saddle and handlebars on their posts, pedals on the crank", STEEL, [
        box("feet", "frame", [0.08, 0.05, 0.5], [[-0.45, 0.025, 0], [0.45, 0.025, 0]]),
        box("beam", "frame", [0.95, 0.07, 0.07], [0, 0.08, 0]),
        rod("seat post", "frame", 0.03, [-0.15, 0.1, 0], [-0.28, 0.88, 0], 10),
        box("saddle", "pad", [0.27, 0.06, 0.17], [-0.28, 0.91, 0], round=0.025),
        rod("stem", "frame", 0.03, [0.3, 0.1, 0], [0.24, 1.02, 0], 10),
        rod("frame", "frame", 0.03, [0.28, 0.42, 0], [-0.18, 0.3, 0], 10),
        rod("bar", "rubber", 0.018, [0.28, 1.04, -0.22], [0.28, 1.04, 0.22], 8),
        ring("wheel", "steel", 0.22, 0.03, [0.42, 0.34, 0, 0, 90, 0]),
        lathe("hub", "grey", [[0, -0.02], [0.2, -0.02], [0.2, 0.02], [0, 0.02]], [0.42, 0.34, 0, 0, 90, 0], sides=20),
        box("cranks", "steel", [0.17, 0.02, 0.02], [[0.02, 0.36, 0.07], [-0.12, 0.36, -0.07]]),
        box("pedals", "rubber", [0.1, 0.02, 0.08], [[0.1, 0.36, 0.12], [-0.2, 0.36, -0.12]]),
        box("display", "frame", [0.03, 0.12, 0.18], [0.27, 1.13, 0, 0, 0, -25]),
    ])


def bench():
    plates = [[0, 0], [0.225, 0], [0.225, 0.045], [0, 0.045]]
    return item("Weight bench", GROUP, "a bench for the bench press, the loaded barbell on its two uprights", STEEL, [
        box("pad", "pad", [1.2, 0.08, 0.28], [0, 0.44, 0], round=0.03),
        box("spine", "frame", [1.1, 0.06, 0.06], [0, 0.37, 0]),
        box("legs", "frame", [0.06, 0.37, 0.06], [[-0.45, 0.185, 0], [0.45, 0.185, 0]]),
        box("feet", "frame", [0.06, 0.05, 0.5], [0.45, 0.025, 0]),
        box("uprights", "frame", [0.06, 1.0, 0.06], [[-0.52, 0.5, 0.5], [-0.52, 0.5, -0.5]]),
        box("base", "frame", [0.08, 0.05, 1.1], [-0.52, 0.025, 0]),
        box("hooks", "steel", [0.12, 0.03, 0.05], [[-0.47, 0.98, 0.5], [-0.47, 0.98, -0.5]]),
        rod("bar", "steel", 0.014, [-0.46, 1.01, -1.05], [-0.46, 1.01, 1.05], 10),
        lathe("plates", "rubber", plates, [[-0.46, 1.01, 0.74, 0, 90, 0], [-0.46, 1.01, -0.785, 0, 90, 0]], sides=24),
        lathe("small plates", "rubber", [[0, 0], [0.16, 0], [0.16, 0.035], [0, 0.035]], [[-0.46, 1.01, 0.79, 0, 90, 0], [-0.46, 1.01, -0.825, 0, 90, 0]], sides=20),
    ])


def _dumbbell(at=(0, 0, 0), n=""):
    x, y, z = at
    return [rod("grip" + n, "steel", 0.014, [x, y, z - 0.07], [x, y, z + 0.07], 8),
            box("heads" + n, "rubber", [0.11, 0.11, 0.07], [[x, y, z + 0.105], [x, y, z - 0.105]], round=0.02)]


def dumbbell():
    return item("Dumbbell", GROUP, "a dumbbell: the knurled grip between two rubber heads", STEEL, _dumbbell(), hold={"grip": [0, 0, 0], "axis": [0, 0, 1], "face": [1, 0, 0]})


def rack():
    shelf = [(0.32, 0.05), (0.68, -0.05)]
    return item("Dumbbell rack", GROUP, "a rack of dumbbells on two sloping shelves, its back to -z", STEEL, [
        box("ends", "frame", [0.05, 0.85, 0.42], [[-0.85, 0.425, 0], [0.85, 0.425, 0]]),
        *[box(f"shelf {i}", "frame", [1.7, 0.03, 0.26], [0, y, z]) for i, (y, z) in enumerate(shelf)],
        *[p for i, (y, z) in enumerate(shelf) for k in range(5) for p in _dumbbell((-0.64 + k * 0.32, y + 0.07, z), f" {i}{k}")],
    ])


def bag():
    return item("Punch bag", GROUP, "a heavy punch bag hung by its chain from a steel stand", {**STEEL, "leather": "#7c2a22"}, [
        box("base", "frame", [1.0, 0.06, 0.9], [-0.1, 0.03, 0]),
        box("post", "frame", [0.09, 2.3, 0.09], [-0.5, 1.15, 0]),
        box("arm", "frame", [0.62, 0.08, 0.08], [-0.23, 2.28, 0]),
        rod("chain", "steel", 0.012, [0, 2.25, 0], [0, 1.92, 0], 6),
        lathe("bag", "leather", [[0, 0.72], [0.15, 0.73], [0.18, 0.8], [0.18, 1.84], [0.15, 1.91], [0, 1.92]], [0, 0, 0], sides=18),
        lathe("band", "rubber", [[0.182, 1.6], [0.186, 1.6], [0.186, 1.7], [0.182, 1.7]], [0, 0, 0], sides=18),
    ])


def mat():
    return item("Exercise mat", GROUP, "a mat on the floor, its end curling up from the roll it was", {"mat": "#4a6f86"}, [
        box("mat", "mat", [1.75, 0.012, 0.62], [0, 0.006, 0]),
        rod("curl", "mat", 0.018, [-0.875, 0.02, -0.31], [-0.875, 0.02, 0.31], 10),
    ])


def write_all():
    for name, make in {"treadmill": treadmill, "exercise-bike": bike, "weight-bench": bench, "dumbbell": dumbbell, "dumbbell-rack": rack, "punch-bag": bag, "exercise-mat": mat}.items():
        write(f"modern/{GROUP}/{name}", make())
