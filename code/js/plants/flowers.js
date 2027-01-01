// THE FLOWERS (2026-11-18): the meadow's and the cottage beds' flowers, grown here rather than read as items (they were
// code/tools/flowergen.py's polygon plants: flat-coloured petals cut to their outline in triangles, every petal of a whorl
// the same, the stem a straight rod). Now each plant is GROWN from its kind's recipe below with a seeded random, so no
// two petals, leaves or stems are alike, and its look is PAINTED: every petal, leaf, centre and stem is a few textured
// quads whose outline, veins, throat, spots and seeds are a cell of one baked ATLAS (cut out by alpha-to-coverage).
//
//   flowerGeometry(kind, variant)   a plant standing on y = 0: position, normal, uv (into the atlas), indexed;
//                                   userData.top the height of its highest bloom (where a butterfly sits)
//   flowerMaterial()                the one material every flower is drawn with (lit by the world's sun: light.js)
//   FLOWER_KINDS                    the kinds, by name ("daisy", "poppy", ...)
//
// A variant is a colouring and a growth: variant 0 and 1 of a kind differ in colour where the kind comes in several
// (a tulip red or yellow), and every variant is grown with its own random. A plant is about 150-450 triangles.
//
// THE PARTS (each a little mesh into the plant, in its own frame):
//   blade   a petal or a leaf: a grid `rows` along and `cols` across, bent up by `cup` (degrees over the horizontal)
//           and over its length by `curl` (+ up and in, - back), its sides lifted by `cupped`, twisted by `twist`;
//           its shape is the texture's (the cell is painted with the outline: widthAt, petals.js)
//   whorl   n blades round an axis, each a little different (length, angle, curl): the petals of a bloom
//   tube    a stem along a curve, 4 sides
//   dome    a bloom's centre: a low lathe with the centre's cell laid over it from above
//   spike   two crossed quads painted with a spike of florets (lavender): a whorl of florets each would be thousands
//
// THE ATLAS: CELL px square cells, painted on a canvas once (the first call): for every kind and variant its petal
// (and a second where the kind has two: an iris's standards, a rose's sepals, a cornflower's heart) and its centre;
// for every kind its leaf; one stem. Clear texels take the colour of their painted neighbours (bake.js bleed) so the
// mipmaps keep no dark fringe.
import * as THREE from "three";
import { wgslFn, texture, uv, normalWorld, faceDirection, attribute, positionLocal, uniform, renderGroup } from "three/tsl";
import { FOLIAGE_T } from "./foliage.js";
import { WIND, WIND_DIR } from "./grass.js";
import { lightWGSL } from "../engine/light.js";
import { rng } from "../base/rng.js";
import { widthAt } from "../items/petals.js";
import { bleed } from "./bake.js";
import { gpuOnly } from "../engine/gpuonly.js";
import daisy from "../../../assets/plants/flowers/daisy.json" with { type: "json" };
import poppy from "../../../assets/plants/flowers/poppy.json" with { type: "json" };
import sunflower from "../../../assets/plants/flowers/sunflower.json" with { type: "json" };
import tulip from "../../../assets/plants/flowers/tulip.json" with { type: "json" };
import rose from "../../../assets/plants/flowers/rose.json" with { type: "json" };
import cornflower from "../../../assets/plants/flowers/cornflower.json" with { type: "json" };
import buttercup from "../../../assets/plants/flowers/buttercup.json" with { type: "json" };
import bluebell from "../../../assets/plants/flowers/bluebell.json" with { type: "json" };
import foxglove from "../../../assets/plants/flowers/foxglove.json" with { type: "json" };
import lavender from "../../../assets/plants/flowers/lavender.json" with { type: "json" };
import iris from "../../../assets/plants/flowers/iris.json" with { type: "json" };
import lily from "../../../assets/plants/flowers/lily.json" with { type: "json" };
import peony from "../../../assets/plants/flowers/peony.json" with { type: "json" };
import marigold from "../../../assets/plants/flowers/marigold.json" with { type: "json" };
import nettle from "../../../assets/plants/flowers/nettle.json" with { type: "json" };
import erica from "../../../assets/plants/flowers/erica.json" with { type: "json" };
import aloe from "../../../assets/plants/flowers/aloe.json" with { type: "json" };
import agave from "../../../assets/plants/flowers/agave.json" with { type: "json" };
import waterlily from "../../../assets/plants/flowers/waterlily.json" with { type: "json" };
import lotus from "../../../assets/plants/flowers/lotus.json" with { type: "json" };
import petunia from "../../../assets/plants/flowers/petunia.json" with { type: "json" };
import acanthus from "../../../assets/plants/flowers/acanthus.json" with { type: "json" };
import amaryllis from "../../../assets/plants/flowers/amaryllis.json" with { type: "json" };
import tradescantia from "../../../assets/plants/flowers/tradescantia.json" with { type: "json" };
import chlorophytum from "../../../assets/plants/flowers/chlorophytum.json" with { type: "json" };
import zamioculcas from "../../../assets/plants/flowers/zamioculcas.json" with { type: "json" };
import monstera from "../../../assets/plants/flowers/monstera.json" with { type: "json" };
import sansevieria from "../../../assets/plants/flowers/sansevieria.json" with { type: "json" };
import pothos from "../../../assets/plants/flowers/pothos.json" with { type: "json" };
import spathiphyllum from "../../../assets/plants/flowers/spathiphyllum.json" with { type: "json" };
import orchid from "../../../assets/plants/flowers/orchid.json" with { type: "json" };
import rubberplant from "../../../assets/plants/flowers/rubberplant.json" with { type: "json" };
import fern from "../../../assets/plants/flowers/fern.json" with { type: "json" };
import { potShape, potReach } from "./pot.js";
import cyclamen from "../../../assets/plants/flowers/cyclamen.json" with { type: "json" };
import pelargonium from "../../../assets/plants/flowers/pelargonium.json" with { type: "json" };
import dandelion from "../../../assets/plants/flowers/dandelion.json" with { type: "json" };
import clover from "../../../assets/plants/flowers/clover.json" with { type: "json" };
import daffodil from "../../../assets/plants/flowers/daffodil.json" with { type: "json" };
import crocus from "../../../assets/plants/flowers/crocus.json" with { type: "json" };
import snowdrop from "../../../assets/plants/flowers/snowdrop.json" with { type: "json" };
import hyacinth from "../../../assets/plants/flowers/hyacinth.json" with { type: "json" };
import hosta from "../../../assets/plants/flowers/hosta.json" with { type: "json" };
import pansy from "../../../assets/plants/flowers/pansy.json" with { type: "json" };
import echeveria from "../../../assets/plants/flowers/echeveria.json" with { type: "json" };
import crassula from "../../../assets/plants/flowers/crassula.json" with { type: "json" };
import cactus from "../../../assets/plants/flowers/cactus.json" with { type: "json" };
import poinsettia from "../../../assets/plants/flowers/poinsettia.json" with { type: "json" };
import saintpaulia from "../../../assets/plants/flowers/saintpaulia.json" with { type: "json" };
import welwitschia from "../../../assets/plants/flowers/welwitschia.json" with { type: "json" };
import strelitzia from "../../../assets/plants/flowers/strelitzia.json" with { type: "json" };
import equisetum from "../../../assets/plants/flowers/equisetum.json" with { type: "json" };
import victoria from "../../../assets/plants/flowers/victoria.json" with { type: "json" };
import lithops from "../../../assets/plants/flowers/lithops.json" with { type: "json" };
import sarracenia from "../../../assets/plants/flowers/sarracenia.json" with { type: "json" };
import rafflesia from "../../../assets/plants/flowers/rafflesia.json" with { type: "json" };
import pineapple from "../../../assets/plants/flowers/pineapple.json" with { type: "json" };
import heliconia from "../../../assets/plants/flowers/heliconia.json" with { type: "json" };
import calla from "../../../assets/plants/flowers/calla.json" with { type: "json" };
import dahlia from "../../../assets/plants/flowers/dahlia.json" with { type: "json" };
import staghorn from "../../../assets/plants/flowers/staghorn.json" with { type: "json" };
import ghostpipe from "../../../assets/plants/flowers/ghostpipe.json" with { type: "json" };
import schlumbergera from "../../../assets/plants/flowers/schlumbergera.json" with { type: "json" };
import rhipsalis from "../../../assets/plants/flowers/rhipsalis.json" with { type: "json" };
import reed from "../../../assets/plants/flowers/reed.json" with { type: "json" };
import bulrush from "../../../assets/plants/flowers/bulrush.json" with { type: "json" };
import flytrap from "../../../assets/plants/flowers/flytrap.json" with { type: "json" };
import barrel from "../../../assets/plants/flowers/barrel.json" with { type: "json" };
import thistle from "../../../assets/plants/flowers/thistle.json" with { type: "json" };
import hogweed from "../../../assets/plants/flowers/hogweed.json" with { type: "json" };
import wildcarrot from "../../../assets/plants/flowers/wildcarrot.json" with { type: "json" };
import fennel from "../../../assets/plants/flowers/fennel.json" with { type: "json" };
import chrysanthemum from "../../../assets/plants/flowers/chrysanthemum.json" with { type: "json" };
import sugarcane from "../../../assets/plants/flowers/sugarcane.json" with { type: "json" };
import carnation from "../../../assets/plants/flowers/carnation.json" with { type: "json" };
import convallaria from "../../../assets/plants/flowers/convallaria.json" with { type: "json" };
import gladiolus from "../../../assets/plants/flowers/gladiolus.json" with { type: "json" };
import dill from "../../../assets/plants/flowers/dill.json" with { type: "json" };

const DEG = Math.PI / 180, TAU = Math.PI * 2;
const BLOOM = 1.6;   // (the blooms are drawn larger than life -- at true size they vanish at a few metres; code/tools/flowergen.py BLOOM_SCALE)

// ---- THE KINDS: colours, and how each is grown (grow(P, r, v): P the plant's parts, r its random, v its variant).
// petal / petal2: the painted petal -- shape, colours (base to tip; a list: one picked a variant), throat (its share
// from the base, and colour), veins ("fan" from the base, "mid" a midrib and its branches), and touches: spots
// (foxglove), crumple (poppy), sheen (a buttercup's gloss); leaf: the leaf's shape and colour; centre: its painting
const pick = (list, v) => Array.isArray(list) ? list[v % list.length] : list;
const GROW = {
  daisy(P, r) {
    const top = P.stem(.45, .04, .0018);
    for (let i = 0; i < 4; i++) P.leaf([0, .01, 0], i * 95 + r() * 40, 30, -40, .085, .02);
    P.leaf(top.at(.4), r() * 360, 35, -30, .045, .012); P.leaf(top.at(.6), r() * 360, 40, -30, .035, .01);
    P.bloom(top, 25, (B) => {
      B.whorl({ n: 11, r0: .006, L: .022, W: .0055, cup: 4, curl: -10, cupped: .15, cell: "petal" });
      B.whorl({ n: 10, r0: .006, L: .02, W: .0055, cup: 10, curl: -8, cupped: .15, cell: "petal", phase: 16 });
      B.dome(.0078, .0045);
    });
  },
  poppy(P, r) {
    const top = P.stem(.55, .08, .0018, .6);
    P.leaf([0, .02, 0], r() * 360, 25, -45, .11, .035); P.leaf([0, .03, 0], 180 + r() * 60, 30, -45, .1, .03);
    P.leaf(top.at(.3), r() * 360, 35, -35, .06, .02);
    P.bloom(top, 15, (B) => {
      B.whorl({ n: 2, r0: .003, L: .036, W: .046, cup: 30, curl: 16, cupped: .45, cell: "petal", rows: 3, cols: 2 });
      B.whorl({ n: 2, r0: .003, L: .033, W: .044, cup: 38, curl: 18, cupped: .45, cell: "petal", rows: 3, cols: 2, phase: 90 });
      B.dome(.0085, .011);
    });
  },
  sunflower(P, r) {
    const top = P.stem(1.6, .1, .011);
    for (let i = 0; i < 6; i++) P.leaf(top.at(.12 + i * .13), i * 137 + r() * 30, 25, -45, .16 - i * .015, .12 - i * .012, { stalk: .05, cols: 2 });
    P.bloom(top, 55, (B) => {
      B.whorl({ n: 17, r0: .055, L: .075, W: .024, cup: 2, curl: -12, cupped: .2, cell: "petal" });
      B.whorl({ n: 15, r0: .05, L: .065, W: .022, cup: 10, curl: -6, cupped: .2, cell: "petal", phase: 11 });
      B.dome(.064, .013);
    });
  },
  tulip(P, r) {
    const top = P.stem(.4, .02, .003);
    P.leaf([0, .02, 0], r() * 360, 72, -26, .2, .042, { cols: 2 }); P.leaf([0, .03, 0], 170 + r() * 30, 66, -34, .18, .038, { cols: 2 });
    P.bloom(top, 3, (B) => {
      B.whorl({ n: 3, r0: .004, L: .058, W: .044, cup: 74, curl: 12, cupped: .6, cell: "petal", rows: 3, cols: 2 });
      B.whorl({ n: 3, r0: .003, L: .055, W: .042, cup: 80, curl: 10, cupped: .6, cell: "petal", rows: 3, cols: 2, phase: 60 });
    });
  },
  rose(P, r) {
    const top = P.stem(.6, .06, .003);
    for (let i = 0; i < 3; i++) {
      const at = top.at(.25 + i * .2), yaw = 60 + i * 140 + r() * 30;
      for (let k = -1; k <= 1; k++) P.leaf(at, yaw + k * 35, 25 + Math.abs(k) * 5, -25, .045, .03);   // (a pinnate leaf: three leaflets)
    }
    P.bloom(top, 20, (B) => {
      B.whorl({ n: 5, r0: .002, L: .016, W: .007, cup: -35, curl: -10, cupped: .1, cell: "petal2", rows: 2, cols: 1, phase: 36 });
      B.whorl({ n: 5, r0: .003, L: .032, W: .034, cup: 24, curl: 26, cupped: .5, cell: "petal", rows: 2, cols: 2 });
      B.whorl({ n: 5, r0: .002, L: .026, W: .028, cup: 48, curl: 28, cupped: .5, cell: "petal", rows: 2, cols: 2, phase: 36 });
      B.whorl({ n: 4, r0: .001, L: .019, W: .02, cup: 72, curl: 30, cupped: .5, cell: "petal", rows: 2, cols: 1, phase: 10 });
    });
  },
  cornflower(P, r) {
    const top = P.stem(.5, .03, .0016);
    const side = P.branch(top, .55, [.08, .45, .02].map((x, i) => i === 1 ? x : x * (r() < .5 ? -1 : 1)), .0013);
    P.leaf(top.at(.15), r() * 360, 40, -40, .08, .008); P.leaf(top.at(.35), r() * 360, 45, -40, .07, .007);
    const head = (B) => {
      B.whorl({ n: 9, r0: .004, L: .015, W: .01, cup: 22, curl: -6, cupped: .3, cell: "petal" });
      B.whorl({ n: 6, r0: .001, L: .006, W: .003, cup: 60, curl: 0, cell: "petal2", rows: 1, cols: 1 });
    };
    P.bloom(top, 20, head); P.bloom(side, 30, head, .85);
  },
  buttercup(P, r) {
    const top = P.stem(.35, .03, .0014);
    const a = P.branch(top, .55, [-.06, .3, .03], .0012), b = P.branch(top, .7, [.05, .32, -.04], .0012);
    P.leaf([0, .015, 0], r() * 360, 12, -20, .05, .045); P.leaf([0, .02, 0], 150 + r() * 60, 15, -20, .05, .045);
    const cup = (B) => { B.whorl({ n: 5, r0: .0015, L: .012, W: .012, cup: 40, curl: 10, cupped: .45, cell: "petal", rows: 2, cols: 2 }); B.dome(.0032, .0026); };
    P.bloom(top, 10, cup); P.bloom(a, 20, cup, .9); P.bloom(b, 25, cup, .85);
  },
  bluebell(P, r) {
    const top = P.stem(.36, .07, .0018, .9);   // (arching over at the top)
    for (let i = 0; i < 4; i++) P.leaf([0, .01, 0], i * 95 + r() * 40, 72, -55, .23, .014);
    for (let i = 0; i < 5; i++) {   // (the bells hang along one side of the arch)
      const at = top.at(.72 + i * .06);
      P.hang(at, [.012 + r() * .01, -.012, .006 * (r() - .5)], 160 + r() * 15, (B) =>
        B.whorl({ n: 6, r0: .0015, L: .016, W: .008, cup: 82, curl: -80, cupped: .6, cell: "petal", rows: 3, cols: 1 }), 1 - i * .05);
    }
  },
  foxglove(P, r) {
    const top = P.stem(1.2, .03, .005);
    for (let i = 0; i < 5; i++) P.leaf([0, .02, 0], i * 72 + r() * 30, 15, -25, .26, .09, { cols: 2 });
    for (let i = 0; i < 3; i++) P.leaf(top.at(.12 + i * .1), r() * 360, 35, -25, .12 - i * .02, .045);
    for (let i = 0; i < 15; i++) {   // (the bells crowd round one side, smaller toward the tip, the topmost still buds)
      const at = top.at(.48 + i * .034), yaw = r() * 110 - 55, k = 1 - i * .045;
      P.hang(at, [.01 * Math.cos(yaw * DEG), -.004, .01 * Math.sin(yaw * DEG)], 105 + r() * 15, (B) =>
        B.whorl({ n: 5, r0: .004, L: .03, W: .02, cup: i > 12 ? 88 : 82, curl: i > 12 ? 10 : -30, cupped: .55, cell: "petal", rows: 2, cols: 1 }), k * .85);
    }
  },
  lavender(P, r) {   // (a low woody clump of grey needles, a dozen spikes standing out of it)
    for (let i = 0; i < 24; i++) {
      const a = i * 137.5, d = .02 + r() * .06;
      P.leaf([Math.cos(a * DEG) * d, .02 + r() * .12, Math.sin(a * DEG) * d], a, 45 + r() * 35, -25, .08, .013);
    }
    for (let i = 0; i < 12; i++) {
      const a = i * 30 + r() * 25, d = .06 + r() * .08;
      const top = P.stem(.34 + r() * .12, d, .0012, .15, a);
      P.spike(top, .08, .026);
    }
  },
  iris(P, r) {
    const top = P.stem(.7, .015, .004);
    for (let i = 0; i < 5; i++) P.leaf([0, .01, 0], (i - 2) * 14 + 90 + r() * 8, 84 - Math.abs(i - 2) * 5, -6 - r() * 10, .4 + r() * .12, .03, { flat: true });
    P.bloom(top, 2, (B) => {
      B.whorl({ n: 3, r0: .004, L: .052, W: .034, cup: 14, curl: -70, cupped: .35, cell: "petal", rows: 4, cols: 2 });
      B.whorl({ n: 3, r0: .003, L: .044, W: .026, cup: 78, curl: 22, cupped: .5, cell: "petal2", rows: 3, cols: 1, phase: 60 });
    });
  },
  lily(P, r) {
    const top = P.stem(.9, .03, .004);
    for (let i = 0; i < 7; i++) P.leaf(top.at(.12 + i * .1), i * 75 + r() * 30, 35, -35, .1, .016);
    const trumpet = (B) => {
      B.whorl({ n: 6, r0: .004, L: .07, W: .026, cup: 42, curl: -75, cupped: .3, cell: "petal", rows: 4, cols: 1 });
      B.stamens(6, .05, .018);
    };
    P.bloom(top, 55, trumpet); P.hang(top.at(.93), [-.02, .0, .01], 70, trumpet, .9);
  },
  peony(P, r) {   // (a leafy clump of three stems, each with a heavy double bloom: whorls of crumpled petals, the outer
    // open and broad, cupping tighter and smaller to a ball of a heart)
    for (let i = 0; i < 5; i++) P.leaf([0, .04, 0], i * 72 + r() * 30, 20, -35, .13, .06, { cols: 2 });
    for (let s = 0; s < 3; s++) {
      const top = P.stem(.6 + r() * .2, .05 + r() * .05, .0035, .1, s * 120 + r() * 40);
      for (let i = 0; i < 4; i++) P.leaf(top.at(.18 + i * .16), i * 110 + r() * 40, 28, -30, .12, .055, { cols: 2 });
      P.bloom(top, 14, (B) => {
        B.whorl({ n: 6, r0: .004, L: .05, W: .048, cup: 34, curl: 24, cupped: .55, cell: "petal", rows: 3, cols: 2 });
        B.whorl({ n: 7, r0: .003, L: .044, W: .042, cup: 52, curl: 28, cupped: .6, cell: "petal", rows: 3, cols: 2, phase: 25 });
        B.whorl({ n: 8, r0: .002, L: .037, W: .034, cup: 66, curl: 32, cupped: .6, cell: "petal2", rows: 2, cols: 2, phase: 12 });
        B.whorl({ n: 7, r0: .002, L: .03, W: .028, cup: 76, curl: 36, cupped: .6, cell: "petal2", rows: 2, cols: 2, phase: 40 });
        B.whorl({ n: 6, r0: .001, L: .022, W: .02, cup: 84, curl: 40, cupped: .55, cell: "petal2", rows: 2, cols: 1, phase: 5 });
        B.whorl({ n: 5, r0: .001, L: .014, W: .014, cup: 88, curl: 30, cupped: .5, cell: "petal2", rows: 2, cols: 1, phase: 30 });
      }, .95 + .15 * r());
    }
  },
  marigold(P, r) {   // (a bushy clump of finely cut leaves, a few stems each topped by a ruffled pompom, orange or gold)
    for (let i = 0; i < 8; i++) P.leaf([0, .03 + r() * .08, 0], i * 45 + r() * 30, 25 + r() * 25, -30, .07, .028);
    for (let s = 0; s < 5; s++) {
      const top = P.stem(.24 + r() * .12, .04 + r() * .05, .002, .05, s * 72 + r() * 40);
      for (let i = 0; i < 2; i++) P.leaf(top.at(.35 + i * .25), r() * 360, 30, -30, .055, .024);
      P.bloom(top, 12, (B) => {
        B.whorl({ n: 10, r0: .004, L: .017, W: .014, cup: 8, curl: 18, cupped: .4, cell: "petal", rows: 2, cols: 1 });
        B.whorl({ n: 9, r0: .003, L: .015, W: .013, cup: 32, curl: 22, cupped: .45, cell: "petal", rows: 2, cols: 1, phase: 18 });
        B.whorl({ n: 8, r0: .002, L: .012, W: .011, cup: 55, curl: 25, cupped: .45, cell: "petal2", rows: 2, cols: 1, phase: 9 });
        B.whorl({ n: 6, r0: .001, L: .008, W: .008, cup: 75, curl: 20, cupped: .4, cell: "petal2", rows: 1, cols: 1, phase: 30 });
      }, .9 + .2 * r());
    }
  },
  nettle(P, r) {   // (a stand of stiff square stems, toothed leaves in opposite pairs, green tassels of tiny flowers hanging at the nodes)
    for (let s = 0; s < 4; s++) {
      const top = P.stem(.7 + r() * .35, .03 + r() * .04, .003, .04, s * 90 + r() * 50);
      for (let i = 0; i < 6; i++) {
        const t = .14 + i * .14, at = top.at(t), yaw = s * 47 + i * 90, k = 1 - .45 * t;
        for (const sd of [0, 180]) {
          P.leaf(at, yaw + sd, 25, -45, .075 * k + .02, .04 * k + .01, { cols: 2 });
          if (i >= 2 && i < 5) {   // (the tassels: a strand of florets drooping from the leaf's foot)
            const a = (yaw + sd + 40) * DEG;
            P.spike({ tip: [at[0] + Math.cos(a) * .01, at[1], at[2] + Math.sin(a) * .01], dir: [Math.cos(a) * .7, -.7, Math.sin(a) * .7] }, .06, .014);
          }
        }
      }
      P.leaf(top.tip, r() * 360, 70, -20, .03, .014);
    }
  },
  erica(P, r) {   // (heather: a low mound of wiry stems, every one clad in tiny needles and topped by a spike of pink bells)
    for (let i = 0; i < 26; i++) {
      const a = i * 137.5, d = .02 + r() * .12;
      P.leaf([Math.cos(a * DEG) * d, .02 + r() * .1, Math.sin(a * DEG) * d], a, 40 + r() * 40, -10, .05, .01);
    }
    for (let i = 0; i < 20; i++) {
      const a = i * 137.5 + r() * 20, d = .04 + r() * .12;
      const top = P.stem(.16 + r() * .14, d, .0012, .3, a);
      P.spike(top, .065 + r() * .03, .028);
    }
  },
  aloe(P, r, v) {   // (a stemless rosette of thick, channelled, toothed leaves, grey-green flecked pale; a spike of tubular flowers)
    const n = 16;
    for (let i = 0; i < n; i++) {
      const u = i / n, a = i * 137.5;   // (the outer, older leaves first: longer, spread wider)
      P.leaf([0, .02 + u * .05, 0], a, 22 + u * 50, -18 + u * 10, .34 - u * .14, .045 - u * .01, { cupped: .55, cols: 2 });
    }
    if (v % 2 === 0) {
      const top = P.stem(.75 + r() * .2, .05, .006);
      P.spike(top, .2, .07);
    }
  },
  agave(P, r, v) {   // (a great rosette of broad, stiff, grey-blue leaves, each tapering to a black spine, the outer ones
    // arching over; once in its life a tall mast of yellow flowers in tiers -- the second variant in flower)
    const n = 26;
    for (let i = 0; i < n; i++) {
      const u = i / n, a = i * 137.5;
      P.leaf([0, .03 + u * .12, 0], a, 18 + u * 62, (u < .45 ? -32 : -6) * (1 - u), .62 - u * .28, .1 - u * .03, { cupped: .45, cols: 2, rows: 5 });
    }
    if (v % 2 === 1) {
      const top = P.stem(4.2 + r(), .15, .05);
      for (let i = 0; i < 9; i++) {
        const t = .55 + i * .05, at = top.at(t), a = (i * 137.5) * DEG, out = .5 * (1 - i / 11);
        const b = P.branch(top, t, [Math.cos(a) * out, at[1] + .25, Math.sin(a) * out], .01);
        P.spike(b, .14, .14);
      }
    }
  },
  waterlily(P, r) {   // (round notched pads flat on the water, a waxy many-petalled cup or two floating among them)
    for (let i = 0; i < 7; i++) {
      const a = i * 51 * DEG + r(), d = .12 + r() * .35;
      P.pad([Math.cos(a) * d, .01 + i * .0015, Math.sin(a) * d], .1 + r() * .07);
    }
    for (let k = 0; k < 1 + Math.floor(r() * 2); k++) {
      const a = r() * TAU, d = .05 + r() * .2;
      P.bloom({ tip: [Math.cos(a) * d, .02, Math.sin(a) * d], dir: [0, 1, 0] }, 6, (B) => {
        B.whorl({ n: 8, r0: .004, L: .042, W: .015, cup: 14, curl: 10, cupped: .35, cell: "petal", rows: 3, cols: 1 });
        B.whorl({ n: 8, r0: .004, L: .038, W: .014, cup: 36, curl: 10, cupped: .4, cell: "petal", rows: 3, cols: 1, phase: 22 });
        B.whorl({ n: 8, r0: .003, L: .031, W: .012, cup: 58, curl: 8, cupped: .4, cell: "petal", rows: 2, cols: 1, phase: 11 });
        B.whorl({ n: 7, r0: .002, L: .022, W: .009, cup: 76, curl: 5, cupped: .4, cell: "petal", rows: 2, cols: 1, phase: 33 });
        B.dome(.011, .006);
      }, .9 + .2 * r());
    }
  },
  lotus(P, r) {   // (great round pads, a few floating, most held up out of the water on stalks, cupped; the flowers higher still, big
    // cupped blooms round a flat-topped seed head)
    for (let i = 0; i < 3; i++) { const a = i * 2.1 + r(), d = .2 + r() * .3; P.pad([Math.cos(a) * d, .012 + i * .002, Math.sin(a) * d], .15 + r() * .06); }
    for (let i = 0; i < 4; i++) {
      const top = P.stem(.35 + r() * .5, .1 + r() * .2, .005, .1, i * 90 + r() * 40);
      P.pad(top.tip, .18 + r() * .08, { cup: .05, tilt: 10 + r() * 20 });
    }
    for (let k = 0; k < 2; k++) {
      const top = P.stem(.8 + r() * .35, .05 + r() * .12, .005, .05, k * 180 + r() * 60);
      P.bloom(top, 8, (B) => {
        B.whorl({ n: 5, r0: .006, L: .062, W: .044, cup: 30, curl: 26, cupped: .55, cell: "petal", rows: 3, cols: 2 });
        B.whorl({ n: 5, r0: .005, L: .058, W: .042, cup: 50, curl: 24, cupped: .55, cell: "petal", rows: 3, cols: 2, phase: 36 });
        B.whorl({ n: 5, r0: .004, L: .05, W: .036, cup: 68, curl: 18, cupped: .55, cell: "petal", rows: 3, cols: 2, phase: 18 });
        B.dome(.016, .012);
      }, .95 + .15 * r());
    }
  },
  petunia(P, r) {   // (a low sprawling mound of soft oval leaves, its stems trailing out and turning up, each with a wide
    // trumpet or two: five lobes round, flaring out of a narrow throat)
    for (let i = 0; i < 12; i++) P.leaf([0, .02 + r() * .05, 0], i * 30 + r() * 25, 12 + r() * 25, -25, .045, .03, { stalk: .01 });
    const trumpet = (B) => B.whorl({ n: 5, r0: .0015, L: .024, W: .03, cup: 66, curl: -62, cupped: .2, cell: "petal", rows: 3, cols: 2 });
    for (let s = 0; s < 7; s++) {
      const yaw = s * 51 + r() * 30, top = P.stem(.14 + r() * .1, .12 + r() * .1, .0016, .1, yaw);
      for (let i = 0; i < 3; i++) P.leaf(top.at(.3 + i * .22), yaw + 90 * (i % 2 ? 1 : -1) + r() * 30, 25, -25, .035, .022);
      P.bloom(top, 30 + r() * 25, trumpet, .95 + .15 * r());
      if (r() < .5) P.bloom(P.branch(top, .6, [Math.cos((yaw + 40) * DEG) * .06, top.tip[1] - .02, Math.sin((yaw + 40) * DEG) * .06], .0013), 45, trumpet, .85);
    }
  },
  acanthus(P, r, v) {   // (a clump of great glossy deeply cut leaves arching from the ground; one or two stiff spikes of hooded
    // flowers standing a metre and more above them)
    for (let i = 0; i < 11; i++) {
      const u = i / 11;
      P.leaf([0, .02 + u * .03, 0], i * 137.5, 28 + u * 30, -38 + u * 10, .5 - u * .16, .18 - u * .04, { cols: 2, rows: 5, cupped: .15 });
    }
    for (let k = 0; k < 1 + (v % 2); k++) {
      const top = P.stem(.55 + r() * .2, .03 + r() * .04, .006, 0, k * 150 + r() * 60);
      for (let i = 0; i < 3; i++) P.leaf(top.at(.25 + i * .2), r() * 360, 50, -20, .03, .012);
      P.spike(top, .42 + r() * .08, .14);
    }
  },
  amaryllis(P, r) {   // (a fan of broad strap leaves arching low out of the bulb; one stout bare stalk, knee-high, topped by
    // three or four great trumpets facing out every way: two whorls of three broad pointed petals, long stamens curving out)
    for (let i = 0; i < 6; i++) P.leaf([0, .03, 0], i * 60 + r() * 25, 56 + r() * 16, -40, .3 + r() * .08, .03, { flat: true, rows: 4 });
    const top = P.stem(.5 + r() * .12, .02, .008);
    const trumpet = (B) => {
      B.whorl({ n: 3, r0: .005, L: .082, W: .05, cup: 38, curl: -42, cupped: .35, cell: "petal", rows: 4, cols: 2 });
      B.whorl({ n: 3, r0: .004, L: .075, W: .044, cup: 46, curl: -36, cupped: .35, cell: "petal", rows: 4, cols: 2, phase: 60 });
      B.stamens(6, .066, .02);
    };
    const n = r() < .5 ? 3 : 4, a0 = r() * 360;
    for (let i = 0; i < n; i++) {
      const a = (a0 + i * 360 / n + r() * 20) * DEG;
      P.hang(top.at(.98), [Math.cos(a) * .024, .006, Math.sin(a) * .024], 78 + r() * 12, trumpet, .95 + .1 * r());
    }
  },
  tradescantia(P, r) {   // (a low trailing mat: jointed stems leaning out from the middle and lying over, pointed striped
    // leaves clasping them in turn, a small three-petalled flower at a few tips)
    const flower = (B) => { B.whorl({ n: 3, r0: .001, L: .011, W: .011, cup: 12, curl: -15, cupped: .2, cell: "petal", rows: 2, cols: 1 }); B.stamens(6, .007, .006); };
    const n = 8 + Math.floor(r() * 3);
    for (let s = 0; s < n; s++) {
      const yaw = s * 360 / n + r() * 25, a = yaw * DEG, out = .2 + r() * .1, down = .02 + r() * .16;   // (trailing over the pot's rim and down: 2026-12-06)
      const top = P.curve([Math.cos(a) * .02, .01, Math.sin(a) * .02], [Math.cos(a) * .14, .13 + r() * .04, Math.sin(a) * .14], [Math.cos(a) * out, -down, Math.sin(a) * out], .0025);
      for (let i = 0; i < 6; i++) P.leaf(top.at(.12 + i * .15), yaw + (i % 2 ? 70 : -70) + r() * 20, 18 + r() * 12, -18, .05 + r() * .015, .022, { cols: 2, flat: true });
      P.leaf(top.tip, yaw + r() * 30 - 15, 40, -20, .04, .018, { cols: 2, flat: true });
      if (r() < .45) P.bloom(top, 25, flower, .9 + .2 * r());
    }
  },
  chlorophytum(P, r) {   // (a fountain of striped strap leaves arching over; pale runners arching off, each with a tiny plant at
    // its end -- a tuft of the same leaves -- and a white six-petalled star or two)
    for (let i = 0; i < 22; i++) {
      const u = i / 22;
      P.leaf([0, .02 + u * .03, 0], i * 137.5, 72 - u * 30 + r() * 10, -75, .26 + r() * .1, .017, { flat: true, rows: 5 });
    }
    const star = (B) => { B.whorl({ n: 6, r0: .001, L: .009, W: .004, cup: 22, curl: -10, cupped: .1, cell: "petal", rows: 1, cols: 1 }); B.stamens(6, .006, .004); };
    for (let k = 0, n = 2 + Math.floor(r() * 3); k < n; k++) {   // (the runners: out and down to the ground, a plantlet at the end)
      const a = (k * 360 / n + r() * 40) * DEG, d = .32 + r() * .14;
      const run = P.curve([0, .03, 0], [Math.cos(a) * d * .45, .22, Math.sin(a) * d * .45], [Math.cos(a) * d, -.1 - r() * .08, Math.sin(a) * d], .0016, 8);   // (up out of the clump and over the pot's rim)
      for (let j = 0; j < 7; j++) P.leaf(run.tip, j * 51 + r() * 20, 45 + r() * 15, -45, .06 + r() * .03, .009, { flat: true });
      if (r() < .7) P.hang(run.at(.45), [Math.cos(a) * .006, .006, Math.sin(a) * .006], 30, star, .9);
    }
  },
  zamioculcas(P, r) {   // (a clump of stiff upright stalks, thick at their feet, each with pairs of glossy pointed leaflets from its
    // middle up and one at its tip; no flower)
    const n = 6 + Math.floor(r() * 3);
    for (let s = 0; s < n; s++) {
      const yaw = s * 137.5 + r() * 20, u = r(), top = P.stem(.38 + u * .22, .12 + (1 - u) * .16, .007, .12, yaw);
      for (let i = 0; i < 5; i++) {
        const t = .4 + i * .12, at = top.at(t), k = 1.1 - Math.abs(i - 2) * .1;
        for (const sd of [-1, 1]) P.leaf(at, yaw + sd * (80 - i * 4) + r() * 8, 34 + i * 4, -8, .085 * k, .034 * k, { cols: 2 });
      }
      P.leaf(top.tip, yaw, 75, -10, .065, .026, { cols: 2 });
    }
  },
  // ---- THE HOUSEPLANTS (2026-12-06; habitat "potted": each grown in its pot, its look's `pot`) ----
  monstera(P, r) {   // (the Swiss cheese plant: great heart-shaped leaves, slit and holed, each held out on a long stalk
    // from the clump, the young ones upright, the old ones leaning out and over)
    const n = 7 + Math.floor(r() * 3);
    for (let i = 0; i < n; i++) {
      const u = i / n, yaw = i * 137.5 + r() * 20, a = yaw * DEG, d = .12 + (1 - u) * .26, h = .32 + u * .38 + r() * .1;
      const s = P.curve([Math.cos(a) * .02, 0, Math.sin(a) * .02], [Math.cos(a) * d * .25, h * .75, Math.sin(a) * d * .25], [Math.cos(a) * d, h, Math.sin(a) * d], .005);
      P.leaf(s.tip, yaw, 18 - (1 - u) * 26, -30, .19 + (1 - u) * .05, .17 + (1 - u) * .04, { cols: 2, rows: 4, cupped: .08 });
    }
  },
  sansevieria(P, r) {   // (the snake plant: stiff sword leaves standing straight up out of the soil, banded, the margins gold)
    const n = 9 + Math.floor(r() * 4);
    for (let i = 0; i < n; i++) {
      const a = i * 137.5 + r() * 30, d = .015 + r() * .05;
      P.leaf([Math.cos(a * DEG) * d, 0, Math.sin(a * DEG) * d], a, 80 + r() * 8, -6 - r() * 8, .28 + r() * .16, .034 + r() * .01, { flat: true, rows: 4, cupped: .2 });
    }
  },
  pothos(P, r) {   // (devil's ivy: a few heart leaves upright in the pot, and vines trailing over the rim and down its side,
    // leaves in turn along them, smaller toward the tips)
    for (let i = 0; i < 5; i++) P.leaf([0, .01, 0], i * 72 + r() * 30, 35 + r() * 20, -25, .065, .05, { stalk: .03, cols: 2 });
    const n = 4 + Math.floor(r() * 3);
    for (let k = 0; k < n; k++) {
      const a = (k * 360 / n + r() * 30) * DEG, out = .26 + r() * .1, down = .04 + r() * .16;
      const v = P.curve([Math.cos(a) * .03, .02, Math.sin(a) * .03], [Math.cos(a) * .2, .13, Math.sin(a) * .2], [Math.cos(a) * out, -down, Math.sin(a) * out], .002, 6);
      for (let i = 0; i < 7; i++) {
        const t = .16 + i * .13, k2 = 1.15 - i * .07, yaw = Math.atan2(Math.sin(a), Math.cos(a)) / DEG + (i % 2 ? 70 : -70);
        P.leaf(v.at(t), yaw + r() * 20, 10 + r() * 20, -20, .05 * k2, .04 * k2, { stalk: .012, cols: 2 });
      }
    }
  },
  spathiphyllum(P, r) {   // (the peace lily: a clump of glossy dark lance leaves on long stalks, arching out; white spathes on
    // stalks above them, each wrapped half round a cream spadix)
    for (let i = 0; i < 14; i++) {
      const u = i / 14, yaw = i * 137.5 + r() * 20, a = yaw * DEG, h = .2 + u * .14, d = .06 + (1 - u) * .1;
      const s = P.curve([0, 0, 0], [Math.cos(a) * d * .3, h * .8, Math.sin(a) * d * .3], [Math.cos(a) * d, h, Math.sin(a) * d], .003, 4);
      P.leaf(s.tip, yaw, 40 + u * 20, -45, .17, .05, { cols: 2, rows: 4 });
    }
    for (let k = 0, n = 2 + Math.floor(r() * 3); k < n; k++) {
      const top = P.stem(.44 + r() * .14, .04 + r() * .06, .003, .05, k * 137 + r() * 40);
      P.bloom(top, 12, (B) => { B.whorl({ n: 1, r0: .002, L: .06, W: .04, cup: 74, curl: -12, cupped: .55, cell: "petal", rows: 3, cols: 2 }); B.rod(.026, .0035); }, .95 + .1 * r());
    }
  },
  orchid(P, r) {   // (the moth orchid, Phalaenopsis: two to four broad leathery leaves lying out of the pot, and one arching
    // spike, a row of flat round flowers along its curve facing all one way)
    for (let i = 0; i < 4; i++) P.leaf([0, .02, 0], i * 165 + r() * 30, 10 + r() * 12, -18, .1, .045, { cols: 2, rows: 3, cupped: .3 });
    const yaw = r() * 360, top = P.stem(.42 + r() * .12, .08, .0025, .55, yaw), a = yaw * DEG;
    const flower = (B) => {
      B.whorl({ n: 3, r0: .002, L: .027, W: .016, cup: 4, curl: -6, cupped: .15, cell: "petal2", rows: 2, cols: 1 });
      B.whorl({ n: 2, r0: .002, L: .027, W: .032, cup: 2, curl: -8, cupped: .15, cell: "petal", rows: 2, cols: 2, phase: 90 });
      B.whorl({ n: 1, r0: .001, L: .012, W: .011, cup: 40, curl: 30, cupped: .5, cell: "centre", rows: 1, cols: 1, phase: 270 });
    };
    for (let i = 0; i < 6; i++) {
      const t = .58 + i * .075, at = top.at(t);
      P.hang(at, [Math.cos(a + 1.4) * .012, -.006, Math.sin(a + 1.4) * .012], 82 + r() * 10, flower, 1 - i * .04);
    }
  },
  rubberplant(P, r) {   // (the rubber plant, Ficus elastica: one or two straight stems, big glossy dark oval leaves spiralling
    // up them, held out and down, a red sheath at the top round the next leaf)
    for (let s = 0, n = 1 + (r() < .5 ? 1 : 0); s < n; s++) {
      const top = P.stem(.65 + r() * .3 - s * .2, .03 + r() * .04, .007, 0, s * 160 + r() * 40);
      for (let i = 0; i < 9; i++) {
        const t = .18 + i * .09, k = .8 + .3 * Math.sin(t * Math.PI);
        P.leaf(top.at(t), i * 137.5 + s * 60, 32 - (1 - t) * 30, -15, .15 * k, .075 * k, { stalk: .015, cols: 2 });
      }
      P.leaf(top.tip, r() * 360, 84, 0, .045, .01, { cols: 1 });
    }
  },
  fern(P, r) {   // (the Boston fern, Nephrolepis: a fountain of long narrow fronds arching up and over the pot and hanging)
    const n = 26 + Math.floor(r() * 8);
    for (let i = 0; i < n; i++) {
      const u = i / n;
      P.leaf([0, .01, 0], i * 137.5, 78 - u * 34 + r() * 8, -150 - r() * 30, .26 + r() * .1, .06, { flat: true, rows: 6 });
    }
  },
  cyclamen(P, r) {   // (a low mound of heart leaves marbled silver, the flowers on bare stalks above them, hanging, their five
    // twisted petals swept straight back up like wings)
    // (each leaf on its own red-brown stalk from the tuber, up and out over the rim, the outer ones lower; 2026-12-29: they
    //  had lain on the soil without stalks and out through the pot's wall)
    for (let i = 0, n = 18; i < n; i++) {
      const u = i / n, yaw = i * 137.5 + r() * 20, a = yaw * DEG, d = .062 * (1 - u) + .012, h = .045 + u * .035 + r() * .01;
      const s = P.curve([0, 0, 0], [Math.cos(a) * d * .3, h * .9, Math.sin(a) * d * .3], [Math.cos(a) * d, h, Math.sin(a) * d], .0014, 4);
      P.leaf(s.tip, yaw, 6 + u * 26, -24, .036, .036, { cols: 2 });
    }
    for (let k = 0, n = 5 + Math.floor(r() * 4); k < n; k++) {
      const top = P.stem(.13 + r() * .07, .03 + r() * .04, .0016, .7, k * 137.5 + r() * 30);
      P.hang(top.tip, [0, .004, 0], 175, (B) =>
        B.whorl({ n: 5, r0: .003, L: .026, W: .011, cup: -72, curl: 12, cupped: .2, twist: 35, cell: "petal", rows: 2, cols: 1 }), .9 + .2 * r());
    }
  },
  pelargonium(P, r) {   // (the geranium of every windowsill: round scalloped leaves, a dark ring on each, on stalks from a woody
    // base; stout stems above them with a ball of five-petalled florets)
    for (let i = 0; i < 12; i++) {
      const a = i * 137.5 + r() * 20, d = .02 + r() * .03;
      P.leaf([Math.cos(a * DEG) * d, .03 + r() * .1, Math.sin(a * DEG) * d], a, 10 + r() * 20, -10, .045, .055, { stalk: .045, cols: 2 });
    }
    const floret = (B) => B.whorl({ n: 5, r0: .001, L: .011, W: .011, cup: 14, curl: -8, cupped: .15, cell: "petal", rows: 1, cols: 1 });
    for (let k = 0, n = 3 + Math.floor(r() * 3); k < n; k++) {
      const top = P.stem(.26 + r() * .12, .05 + r() * .06, .0028, .05, k * 120 + r() * 40);
      for (let j = 0; j < 11; j++) {   // (the umbel: florets on short stalks from one point, a ball)
        const z = 1 - 2 * (j + .5) / 11 * .75, rr = Math.sqrt(1 - z * z), a = j * 2.4;
        P.hang(top.tip, [Math.cos(a) * rr * .02, (z + .5) * .015, Math.sin(a) * rr * .02], 25 + (1 - z) * 50, floret, .85);
      }
    }
  },
  // ---- COMMON GARDEN AND MEADOW PLANTS (2026-12-06) ----
  dandelion(P, r, v) {   // (a flat rosette of deeply toothed leaves; yellow heads of strap florets on hollow stalks -- and, in
    // the second variant, one gone to seed: a white clock)
    for (let i = 0; i < 11; i++) P.leaf([0, .008, 0], i * 137.5 + r() * 20, 10 + r() * 22, -18, .11 + r() * .05, .026, { cols: 2 });
    const head = (B) => {
      B.whorl({ n: 16, r0: .003, L: .016, W: .0032, cup: 8, curl: -10, cupped: .1, cell: "petal", rows: 1, cols: 1 });
      B.whorl({ n: 13, r0: .002, L: .013, W: .003, cup: 34, curl: -4, cupped: .1, cell: "petal", rows: 1, cols: 1, phase: 13 });
      B.whorl({ n: 9, r0: .001, L: .008, W: .003, cup: 62, curl: 0, cupped: .1, cell: "petal", rows: 1, cols: 1, phase: 7 });
    };
    for (let k = 0, n = 2 + Math.floor(r() * 2); k < n; k++) {
      const top = P.stem(.14 + r() * .12, .03 + r() * .05, .0016, .08, k * 137 + r() * 40);
      if (v % 2 === 1 && k === 0) P.bloom(top, 5, (B) => B.ball(.017, { cell: "seed", sides: 10, rings: 6 }), 1);
      else P.bloom(top, 10 + r() * 25, head, .9 + .2 * r());
    }
  },
  clover(P, r) {   // (white clover: a low mat of three-leaved leaves on thin stalks, round white heads tinged pink above it)
    for (let i = 0; i < 12; i++) {
      const a = i * 137.5 * DEG + r(), d = .03 + r() * .07, h = .04 + r() * .05, p = [Math.cos(a) * d, h, Math.sin(a) * d];
      P.curve([Math.cos(a) * d * .4, 0, Math.sin(a) * d * .4], [Math.cos(a) * d * .8, h * .6, Math.sin(a) * d * .8], p, .0008, 2);
      const y0 = r() * 360;
      for (let k = 0; k < 3; k++) P.leaf(p, y0 + k * 120, 4 + r() * 8, -6, .009, .011, { cols: 1, rows: 2 });
    }
    for (let k = 0, n = 3 + Math.floor(r() * 3); k < n; k++) {
      const top = P.stem(.08 + r() * .06, .02 + r() * .04, .001, .05, k * 120 + r() * 50);
      P.bloom(top, 8, (B) => B.ball(.0075, { cell: "seed", squash: .9 }), .9 + .2 * r());
    }
  },
  daffodil(P, r) {   // (strap leaves standing up; a stalk or two, each with one bloom turned out sideways: six petals spread
    // flat round a long ruffled trumpet)
    for (let i = 0; i < 5; i++) P.leaf([0, .005, 0], i * 72 + r() * 30, 76 + r() * 8, -22, .2 + r() * .06, .013, { flat: true, rows: 4 });
    for (let k = 0, n = 1 + (r() < .6 ? 1 : 0); k < n; k++) {
      const top = P.stem(.32 + r() * .08, .02, .0024, .3, k * 150 + r() * 40);
      P.bloom(top, 62, (B) => {
        B.whorl({ n: 6, r0: .004, L: .026, W: .016, cup: 6, curl: -6, cupped: .2, cell: "petal", rows: 2, cols: 2 });
        B.whorl({ n: 7, r0: .006, L: .02, W: .009, cup: 84, curl: -12, cupped: .4, cell: "petal2", rows: 2, cols: 1 });
        B.stamens(3, .012, .002);
      }, 1.1 + .1 * r());
    }
  },
  crocus(P, r) {   // (a tuft of grass-thin leaves striped white, goblets on short white tubes straight out of the ground,
    // orange stigmas inside)
    for (let i = 0; i < 6; i++) P.leaf([0, .003, 0], i * 60 + r() * 30, 78 + r() * 8, -16, .09, .005, { flat: true, rows: 3 });
    for (let k = 0, n = 2 + Math.floor(r() * 2); k < n; k++) {
      const top = P.stem(.06 + r() * .03, .012 + r() * .01, .0022, 0, k * 130 + r() * 50);
      P.bloom(top, 6, (B) => {
        B.whorl({ n: 3, r0: .002, L: .03, W: .014, cup: 70, curl: 8, cupped: .5, cell: "petal", rows: 2, cols: 2 });
        B.whorl({ n: 3, r0: .0015, L: .028, W: .013, cup: 76, curl: 6, cupped: .5, cell: "petal", rows: 2, cols: 2, phase: 60 });
        B.stamens(3, .018, .004);
      }, .78 + .1 * r());
    }
  },
  snowdrop(P, r) {   // (two or three narrow grey-green leaves; a thin stalk arching over at its top, one white bell hanging
    // from it: three long outer petals round a short green-tipped cup)
    for (let i = 0; i < 3; i++) P.leaf([0, .003, 0], i * 120 + r() * 40, 74 + r() * 10, -30, .1, .007, { flat: true, rows: 3 });
    for (let k = 0, n = 1 + (r() < .4 ? 1 : 0); k < n; k++) {
      const top = P.stem(.13 + r() * .03, .01, .0013, .5, k * 160 + r() * 40);
      P.hang(top.tip, [.004, -.004, 0], 165, (B) => {
        B.whorl({ n: 3, r0: .002, L: .019, W: .009, cup: 72, curl: -4, cupped: .55, cell: "petal", rows: 2, cols: 1 });
        B.whorl({ n: 3, r0: .0015, L: .01, W: .007, cup: 84, curl: 0, cupped: .6, cell: "petal2", rows: 1, cols: 1, phase: 60 });
      }, 1);
    }
  },
  hyacinth(P, r) {   // (broad fleshy strap leaves round one stout stalk, packed from its middle up with starry bells)
    for (let i = 0; i < 6; i++) P.leaf([0, .005, 0], i * 60 + r() * 25, 66 + r() * 12, -24, .14 + r() * .04, .02, { flat: true, rows: 3, cupped: .3 });
    const top = P.stem(.12 + r() * .04, .01, .004);
    P.spike(top, .09, .045);
  },
  hosta(P, r, v) {   // (a mound of great heart leaves on stalks, ribbed, cream-edged, overlapping like shingles; in summer
    // a stalk or two of lilac bells above them -- the first variant in flower)
    for (let i = 0; i < 15; i++) {
      const u = i / 15, yaw = i * 137.5 + r() * 20;
      P.leaf([0, .01, 0], yaw, 64 - u * 26 + r() * 10, -38, .17 - u * .03, .12 - u * .02, { stalk: .04 - u * .02, cols: 2, rows: 4, cupped: .2 });
    }
    if (v % 2 === 0) for (let k = 0; k < 2; k++) {
      const top = P.stem(.5 + r() * .12, .04, .0025, .1, k * 170 + r() * 40);
      for (let i = 0; i < 7; i++) {
        const at = top.at(.62 + i * .055), a = r() * TAU;
        P.hang(at, [Math.cos(a) * .01, -.004, Math.sin(a) * .01], 110 + r() * 15, (B) =>
          B.whorl({ n: 6, r0: .002, L: .024, W: .009, cup: 80, curl: -30, cupped: .5, cell: "petal", rows: 2, cols: 1 }), 1 - i * .04);
      }
    }
  },
  pansy(P, r) {   // (a low tuft of oval toothed leaves; flowers on thin stalks turned out to the side: five broad rounded
    // overlapping petals, the lower three with the dark face)
    for (let i = 0; i < 10; i++) P.leaf([0, .01 + r() * .02, 0], i * 137.5 + r() * 20, 22 + r() * 20, -25, .035, .02, { stalk: .015, cols: 2 });
    for (let k = 0, n = 3 + Math.floor(r() * 3); k < n; k++) {
      const top = P.stem(.1 + r() * .06, .04 + r() * .04, .0012, .15, k * 137.5 + r() * 30);
      P.bloom(top, 70 + r() * 15, (B) => {
        B.whorl({ n: 5, r0: .002, L: .021, W: .024, cup: 8, curl: -8, cupped: .15, cell: "petal", rows: 2, cols: 2 });
        B.dome(.003, .002, 6);
      }, .95 + .15 * r());
    }
  },
  // ---- MORE HOUSEPLANTS: the succulents, a cactus, the Christmas star, the African violet (2026-12-06) ----
  echeveria(P, r, v) {   // (a tight rosette of thick spoon leaves, blue-grey, their tips blushed pink, the inner ones upright;
    // the second variant with an arching stalk of coral bells)
    const n = 24;
    for (let i = 0; i < n; i++) {
      const u = i / n;
      P.leaf([0, .004 + u * .014, 0], i * 137.5, 10 + u * 60, -4, .034 - u * .016, .022 - u * .008, { cupped: .4, cols: 2, rows: 2 });
    }
    if (v % 2 === 1) {
      const top = P.stem(.15 + r() * .04, .09, .0018, .55);
      for (let i = 0; i < 5; i++) P.hang(top.at(.6 + i * .09), [.004, -.004, .004 * (i % 2 ? 1 : -1)], 160, (B) =>
        B.whorl({ n: 5, r0: .001, L: .008, W: .004, cup: 62, curl: 6, cupped: .3, cell: "petal", rows: 1, cols: 1 }), 1);
    }
  },
  crassula(P, r) {   // (the jade plant, money tree: a thick woody trunk forking into a little tree, each branch tipped with
    // pairs of fat glossy leaves, crossed pair over pair)
    const trunk = P.stem(.14 + r() * .04, .015, .016, 0), tips = [trunk];
    for (let k = 0, n = 5 + Math.floor(r() * 3); k < n; k++) {
      const t = .35 + k * .09 + r() * .05, a = (k * 137.5 + r() * 40) * DEG, out = .07 + r() * .05;
      tips.push(P.branch(trunk, t, [Math.cos(a) * out, trunk.at(t)[1] + .03 + r() * .05, Math.sin(a) * out], .008));
    }
    for (const b of tips) for (let j = 0; j < 5; j++) {   // (the pairs: crossed, smaller toward the tip)
      const p = b.at(1 - j * .12), k = 1.25 - j * .1, yaw = j * 90 + r() * 20;
      for (const side of [0, 180]) P.leaf(p, yaw + side, 30 + j * 8, -10, .024 * k, .02 * k, { cupped: .35, cols: 2, rows: 2 });
    }
  },
  cactus(P, r, v) {   // (a pot cactus: a ribbed ball crowned with a ring of small flowers (Mammillaria), or a ribbed column
    // with one big flower at its top -- the ribs, the areoles and their spines painted on the `seed` cell)
    const foot = { tip: [0, 0, 0], dir: [0, 1, 0] }, U = 1 / BLOOM;   // (U: a bloom frame at the plant's own scale)
    const R = v % 2 ? .034 : .05, sq = v % 2 ? 2.6 : .95, H = 2 * R * sq;
    P.bloom(foot, 0, (B) => B.ball(R, { cell: "seed", squash: sq, sides: 16, rings: v % 2 ? 9 : 7 }), U);
    const flower = (B) => { B.whorl({ n: 12, r0: .001, L: .015, W: .005, cup: 55, curl: -10, cupped: .2, cell: "petal", rows: 1, cols: 1 }); B.dome(.002, .002, 5); };
    if (v % 2) P.bloom({ tip: [0, H * .97, 0], dir: [0, 1, 0] }, 0, flower, 1.6);
    else for (let i = 0; i < 7; i++) {   // (the crown: round the ball's shoulder, facing up and out)
      const a = i / 7 * TAU, y = H * .86, rr = Math.sqrt(Math.max(0, R * R - (y / sq - R) ** 2)) * 1.02;
      P.bloom({ tip: [Math.cos(a) * rr, y, Math.sin(a) * rr], dir: [Math.cos(a) * .6, 1, Math.sin(a) * .6] }, 0, flower, .55);
    }
  },
  poinsettia(P, r) {   // (the Christmas star, Euphorbia pulcherrima: a few stems with green leaves, each topped by a star of
    // bright bracts, two rings, little yellow cyathia at its heart)
    for (let k = 0, n = 4 + Math.floor(r() * 3); k < n; k++) {
      const top = P.stem(.12 + r() * .07, .05 + r() * .06, .0035, 0, k * 137.5 + r() * 30);
      for (let i = 0; i < 5; i++) P.leaf(top.at(.2 + i * .14), i * 137.5 + k * 40, 22, -22, .055, .034, { stalk: .012, cols: 2 });
      P.bloom(top, 8 + r() * 10, (B) => {
        B.whorl({ n: 6, r0: .002, L: .05, W: .026, cup: 4, curl: -10, cupped: .15, cell: "petal", rows: 3, cols: 2 });
        B.whorl({ n: 5, r0: .002, L: .026, W: .015, cup: 20, curl: -10, cupped: .15, cell: "petal", rows: 2, cols: 2, phase: 30 });
        for (let j = 0; j < 4; j++) B.stamens(1, .004 + j * .0005, .002);
        B.dome(.004, .003, 6);
      }, 1);
    }
  },
  welwitschia(P, r) {   // (Welwitschia mirabilis, of the Namib: a low woody crown like a split stump, a dished top, and only ever TWO
    // leaves, from its rim on either side, growing on from their base for a thousand years and more, lying out over the
    // sand torn into ribbons, curled and twisted, their ends dead and brown; red-brown cones on short forked stalks)
    const R = .22 + r() * .06;
    P.mound(R, .14 + r() * .04);
    const yaw = r() * 360;
    for (const sd of [0, 180]) P.strap([Math.cos((yaw + sd) * DEG) * R * .8, .09, Math.sin((yaw + sd) * DEG) * R * .8], yaw + sd, .9 + r() * .3, .3 + r() * .06,
      { split: 4 + Math.floor(r() * 3), fray: 28 + r() * 20, whole: .22, cup: 6, curl: -10 });
    for (let k = 0, n = 4 + Math.floor(r() * 4); k < n; k++) {   // (the cones: on the crown's rim, between the leaves)
      const a = (yaw + 90 + (k % 2) * 180 + (r() - .5) * 70) * DEG, p0 = [Math.cos(a) * R * .75, .13, Math.sin(a) * R * .75];
      const st = P.curve(p0, [p0[0] * 1.15, .17, p0[2] * 1.15], [p0[0] * 1.3 + (r() - .5) * .03, .2 + r() * .03, p0[2] * 1.3 + (r() - .5) * .03], .003, 2);
      P.bloom(st, 25, (B) => B.ball(.012, { cell: "centre", squash: 1.6, sides: 6, rings: 4 }), .9 + .2 * r());
    }
  },
  strelitzia(P, r) {   // (the bird of paradise, Strelitzia reginae, of the Cape: a clump of stiff, grey-green, paddle leaves on long
    // upright stalks, arranged in fans; flower stalks as tall, each ending in a horizontal beak -- a green boat-shaped
    // spathe edged red-purple -- out of which stand orange sepals like a crest and a blue arrow of petals)
    for (let i = 0; i < 11; i++) {
      const u = i / 11, yaw = (i % 2 ? 0 : 180) + (r() - .5) * 50 + u * 30, a = yaw * DEG, h = .55 + r() * .35, d = .08 + r() * .12;
      const s = P.curve([0, 0, 0], [Math.cos(a) * d * .3, h * .6, Math.sin(a) * d * .3], [Math.cos(a) * d, h, Math.sin(a) * d], .006, 4);
      P.leaf(s.tip, yaw, 62 + r() * 18, -25, .26 + r() * .06, .085, { cols: 2, rows: 4, cupped: .2 });
    }
    for (let k = 0, n = 2 + Math.floor(r() * 3); k < n; k++) {
      const top = P.stem(.95 + r() * .25, .04 + r() * .05, .006, .05, k * 137 + r() * 40);
      P.bloom(top, 0, (B) => {
        B.fan({ n: 1, L: .1, W: .022, cup: 12, curl: -6, cupped: .7, cell: "leaf", rows: 3, cols: 2 });   // (the beak)
        B.fan({ n: 3, spread: 36, r0: .035, L: .075, W: .016, cup: 62, curl: -14, cupped: .3, cell: "petal", rows: 3 });   // (the sepals)
        B.fan({ n: 2, spread: 14, r0: .04, L: .06, W: .01, cup: 48, curl: -8, cupped: .5, cell: "petal2", rows: 2 });   // (the arrow)
      }, .95 + .1 * r());
    }
  },
  equisetum(P, r) {   // (a HORSETAIL, Equisetum: a stand of upright hollow green stems, jointed, a dark toothed sheath at every
    // node and from it a whorl of fine green branches, longest low; some stems bare and pale, each crowned with a
    // brown spore cone -- the last of the giant horsetails' line)
    for (let k = 0, n = 6 + Math.floor(r() * 5); k < n; k++) {
      const fertile = k % 4 === 3, h = fertile ? .25 + r() * .1 : .4 + r() * .25;
      const st = P.stem(h, .02 + r() * .05, fertile ? .0035 : .0025, 0, k * 137 + r() * 30);
      if (fertile) P.bloom(st, 0, (B) => B.ball(.008, { cell: "centre", squash: 2.2, sides: 6, rings: 4 }));
      else for (let j = 1; j <= 6; j++) P.whorlAt(st, .12 + j * .13, 8, .07 * (1.1 - j * .1), { cup: 35, curl: -30, W: .007 });
    }
  },
  victoria(P, r) {   // (the giant water lily, Victoria amazonica, of the Amazon's backwaters: pads to two metres and more, flat,
    // their rims turned straight up, the red, spiny undersides showing; great flowers opening white the first night and
    // pink the second, many-petalled round a heart)
    const a0 = r() * TAU;
    for (let i = 0; i < 4; i++) {   // (one in the middle, three round it, none overlapping: their rims stand clear)
      const a = a0 + i * TAU / 3 + (r() - .5) * .4, d = i === 0 ? 0 : 1.45 + r() * .15;
      P.rimPad([Math.cos(a) * d, .01 + i * .002, Math.sin(a) * d], i === 0 ? .68 : .55 + r() * .12, .08 + r() * .04);
    }
    for (let k = 0; k < 1 + Math.floor(r() * 2); k++) {
      const a = r() * TAU, d = .12 + r() * .2;   // (on the middle pad, its petals clear of the rim)
      P.bloom({ tip: [Math.cos(a) * d, .05, Math.sin(a) * d], dir: [0, 1, 0] }, 4, (B) => {
        for (const [n, L, cup, ph] of [[10, .09, 10, 0], [10, .085, 30, 18], [10, .075, 50, 9], [9, .06, 68, 27], [8, .04, 82, 13]])
          B.whorl({ n, r0: .006, L, W: L * .4, cup, curl: 8, cupped: .4, cell: "petal", rows: 3, cols: 1, phase: ph });
        B.dome(.022, .014);
      }, 1.4 + .3 * r());
    }
  },
  lithops(P, r) {   // (LIVING STONES, Lithops, of the Karoo and Namaqualand: pairs of fat, flat-topped leaves sunk to their tops in
    // the gravel, a cleft between them, their tops patterned like the stones round them; in autumn a daisy out of the cleft)
    for (let k = 0, n = 3 + Math.floor(r() * 5); k < n; k++) {
      const a = k * 2.4 + r(), d = k === 0 ? 0 : .03 + r() * .02, R = .012 + r() * .004, x = Math.cos(a) * d, z = Math.sin(a) * d, tw = r() * TAU;
      for (const sd of [-1, 1]) {
        const ox = Math.cos(tw) * R * .55 * sd, oz = Math.sin(tw) * R * .55 * sd;
        P.bloom({ tip: [x + ox, -.006, z + oz], dir: [0, 1, 0] }, 0, (B) => B.ball(R * .7, { cell: "seed", squash: .95, sides: 8, rings: 4 }), 1);
      }
      if (k < 2 || r() < .3) P.bloom({ tip: [x, .008, z], dir: [0, 1, 0] }, 5, (B) => {
        B.whorl({ n: 16, r0: .002, L: .011, W: .0022, cup: 12, curl: -4, cupped: .2, cell: "petal", rows: 1, cols: 1 }); B.dome(.004, .002);
      }, .8);
    }
  },
  sarracenia(P, r) {   // (the PITCHER PLANT, Sarracenia, of the bogs of eastern North America: a clump of tall, slender, green
    // trumpets veined and flushed red, each under a waved, upright lid; insects slip in and drown. Nodding flowers on
    // their own stalks, red, like little umbrellas)
    for (let k = 0, n = 7 + Math.floor(r() * 5); k < n; k++) {
      const h = .35 + r() * .25;
      const ka = k * 2.4 + r() * .5, lean = .08 + r() * .22;   // (splayed a little from the crown, a loose clump)
      P.bloom({ tip: [Math.cos(ka) * .035, 0, Math.sin(ka) * .035], dir: [Math.cos(ka) * lean, 1, Math.sin(ka) * lean] }, 0, (B) => {
        B.tube([[.002, 0], [.004, h * .2], [.008, h * .55], [.013, h * .85], [.016, h * .97], [.017, h]], "seed", 8);
        B.fan({ n: 1, yaw: r() * 360, r0: .012, y0: h * .96, L: .045, W: .032, cup: 78, curl: -15, cupped: .3, cell: "petal2", rows: 2, cols: 2 });
      }, 1 / 1.6);
    }
    for (let k = 0; k < 2; k++) {
      // (nodding: the stalk hooked over at its top, the flower hanging face down -- five petals drooping round the
      //  style's broad umbrella)
      const top = P.stem(.45 + r() * .12, .06, .002, 1, k * 180 + r() * 90);
      P.bloom({ tip: top.tip, dir: [0, -1, 0] }, 0, (B) => { B.whorl({ n: 5, r0: .003, L: .022, W: .014, cup: -55, curl: -25, cupped: .4, cell: "petal2", rows: 2 }); B.dome(.016, .004); }, .8);
    }
  },
  // ---- THE FOURTH ROUND (2026-12-21) ----
  rafflesia(P, r) {   // (RAFFLESIA arnoldii, of the rainforest floor of Sumatra and Borneo: the largest flower on earth, near a metre
    // across, no leaf, stem or root of its own -- a parasite inside a vine, it breaks out of the bark as a brown cabbage of
    // a bud and opens five thick leathery lobes, brick-red warted with pale blotches, round a deep bowl under a ringed
    // rim, a disc of spikes in it; it smells of carrion and lasts a week)
    for (let k = 0, n = 1 + Math.floor(r() * 2); k < n; k++) {   // (buds: brown cabbages on the ground beside it)
      const a = r() * TAU, d = .55 + r() * .2, R = .05 + r() * .05;
      P.bloom({ tip: [Math.cos(a) * d, -.01, Math.sin(a) * d], dir: [0, 1, 0] }, 0, (B) => B.ball(R, { cell: "petal2", squash: .75, sides: 9, rings: 4 }), 1 / 1.6);
    }
    P.bloom({ tip: [0, .01, 0], dir: [0, 1, 0] }, 0, (B) => {
      B.whorl({ n: 5, r0: .1, L: .3, W: .3, cup: -2, curl: -8, cupped: .12, cell: "petal", rows: 3, cols: 2 });
      B.tube([[.17, 0], [.19, .05], [.18, .1], [.14, .125], [.1, .11], [.09, .02]], "centre", 15);   // (the bowl's wall and the rim over it)
      B.dome(.09, .03, 10);
    }, 1 / 1.6);
  },
  pineapple(P, r) {   // (the PINEAPPLE, Ananas comosus, of the Americas -- grown by the Maya and the Carib, a wonder in Europe's
    // hothouses: a rosette of long stiff spiny grey-green leaves, channelled and arching; out of its heart one short stalk
    // with the fruit, a cone of fused berries in a spiral of hexagonal eyes, golden when ripe, crowned with a tuft of leaves)
    const n = 24;
    for (let i = 0; i < n; i++) {
      const u = i / n;
      P.leaf([0, .02 + u * .1, 0], i * 137.5, 22 + u * 58, (u < .5 ? -45 : -18) * (1 - u * .6), .42 - u * .16, .022, { cupped: .55, cols: 2, rows: 5 });
    }
    const top = P.stem(.32 + r() * .08, .02, .012, 0);
    P.bloom(top, 4, (B) => {
      B.tube([[.045, -.01], [.062, .03], [.07, .08], [.068, .13], [.058, .17], [.036, .2], [.012, .21]], "seed", 12);
      B.fan({ n: 13, spread: 335, r0: .006, y0: .2, L: .085, W: .016, cup: 62, curl: -30, cupped: .4, cell: "leaf" });
      B.fan({ n: 7, spread: 310, r0: .003, y0: .205, L: .06, W: .014, cup: 80, curl: -20, cupped: .4, cell: "leaf" });
    }, 1 / 1.6);
  },
  heliconia(P, r) {   // (the HANGING HELICONIA, H. rostrata, the lobster claw of the American tropics: a clump of banana-like
    // paddle leaves on long upright stalks, and hanging out of it long chains of stiff boat-shaped bracts, scarlet edged
    // yellow-green, alternating left and right down a zigzag stalk, little yellow flowers peeping out of each)
    for (let i = 0, n = 5 + Math.floor(r() * 3); i < n; i++) {
      const yaw = i * 137.5 + r() * 20, a = yaw * DEG, h = .7 + r() * .5, d = .08 + r() * .12;
      const s = P.curve([0, 0, 0], [Math.cos(a) * d * .2, h * .7, Math.sin(a) * d * .2], [Math.cos(a) * d, h, Math.sin(a) * d], .007, 4);
      P.leaf(s.tip, yaw, 62 + r() * 12, -55, .5 + r() * .12, .14, { cols: 2, rows: 6, cupped: .15 });
    }
    for (let k = 0, n = 1 + Math.floor(r() * 2); k < n; k++) {
      const yaw = k * 170 + r() * 60, a = yaw * DEG, ox = Math.cos(a), oz = Math.sin(a);
      const top = P.stem(1.05 + r() * .25, .12, .007, .6, yaw), q = top.tip, len = .4 + r() * .15;
      const ra = P.curve(q, [q[0] + ox * .06, q[1] - .02, q[2] + oz * .06], [q[0] + ox * .08, q[1] - len, q[2] + oz * .08], .005, 6);
      const px = -oz, pz = ox;   // (across: the bracts alternate side to side in one plane)
      for (let j = 0, m = 9 + Math.floor(r() * 4); j < m; j++) {
        const t = (j + .6) / (m + .4), p = ra.at(t), sd = j % 2 ? 1 : -1, sz = 1 - t * .55;
        P.bloom({ tip: p, dir: [px * sd, .75, pz * sd] }, 0, (B) => {
          B.whorl({ n: 2, r0: .002, L: .1 * sz, W: .034 * sz, cup: 74, curl: 16, cupped: .75, cell: "petal", rows: 3, cols: 2 });
          B.rod(.028 * sz, .004, { cell: "centre" });
        }, .85);
      }
    }
  },
  calla(P, r) {   // (the CALLA or arum lily, Zantedeschia, of South Africa's marshes: arrow-shaped glossy leaves on long
    // stalks, and on taller bare stalks the flowers -- one waxy spathe rolled into a funnel, flaring and turned back at its
    // lip to a point, round a golden spadix; white, or pink and yellow in the gardens)
    for (let i = 0; i < 8; i++) {
      const u = i / 8, yaw = i * 137.5 + r() * 25, a = yaw * DEG, h = .28 + u * .22, d = .05 + (1 - u) * .1;
      const s = P.curve([0, 0, 0], [Math.cos(a) * d * .3, h * .8, Math.sin(a) * d * .3], [Math.cos(a) * d, h, Math.sin(a) * d], .004, 4);
      P.leaf(s.tip, yaw, 48 + u * 18, -40, .15, .09, { cols: 2, rows: 4 });
    }
    for (let k = 0, n = 3 + Math.floor(r() * 3); k < n; k++) {
      const top = P.stem(.58 + r() * .2, .05 + r() * .06, .0045, .05, k * 137 + r() * 40);
      P.bloom(top, 14, (B) => {
        B.tube([[.002, 0], [.008, .015], [.014, .035]], "petal", 8);   // (the funnel's foot)
        B.whorl({ n: 1, r0: .0, L: .085, W: .075, cup: 84, curl: -46, cupped: .95, cell: "petal", rows: 4, cols: 2 });
        B.rod(.045, .0045);
      }, .9 + .15 * r());
    }
  },
  dahlia(P, r) {   // (the DAHLIA, of the Aztecs' gardens -- cocoxochitl -- and every Victorian show bench: a bushy clump of
    // stout hollow stems with leaves cut into leaflets, each stem topped by a big double head, ray after ray of broad
    // petals cupped in tiers to a tight middle; scarlet, orange, pink or wine)
    for (let k = 0, n = 3 + Math.floor(r() * 3); k < n; k++) {
      const top = P.stem(.85 + r() * .3, .08 + r() * .1, .0055, .08, k * 137 + r() * 40);
      for (let i = 0; i < 6; i++) P.leaf(top.at(.1 + i * .11), i * 137.5 + k * 50 + r() * 30, 25, -40, .13 - i * .012, .075, { stalk: .03, cols: 2 });
      P.bloom(top, 22, (B) => {
        for (const [m, L, cup, ph] of [[16, .056, 6, 0], [16, .05, 22, 11], [14, .042, 38, 5], [12, .032, 55, 16], [10, .022, 72, 8]])
          B.whorl({ n: m, r0: .006, L, W: L * .44, cup, curl: -8, cupped: .5, cell: "petal", rows: 2, cols: 1, phase: ph });
        B.dome(.011, .009);
      }, .9 + .2 * r());
    }
  },
  staghorn(P, r) {   // (the STAGHORN FERN, Platycerium, of the tropics' trees -- an epiphyte, here in its pot, as the hothouses
    // grew it: round sterile shield fronds clasped flat round its foot, browning with age, and out of them long grey-green
    // fronds forked twice and again like antlers, felted, arching out and hanging, brown spore patches at their tips)
    P.bloom({ tip: [0, 0, 0], dir: [0, 1, 0] }, 0, (B) => B.whorl({ n: 4, r0: .015, L: .1, W: .11, cup: 72, curl: 12, cupped: .45, cell: "petal", rows: 2, cols: 2 }), 1 / 1.6);
    for (let i = 0, n = 6 + Math.floor(r() * 3); i < n; i++) {
      const u = i / n;
      P.leaf([0, .03 + r() * .02, 0], i * 137.5 + r() * 25, 30 + u * 40 + r() * 10, -55 - r() * 25, .2 + r() * .08, .12, { cols: 2, rows: 4, cupped: .1 });
    }
  },
  ghostpipe(P, r) {   // (the GHOST PIPE, Monotropa uniflora, of deep shady woods in Asia and North America: no green at all --
    // it feeds on the fungi under the trees -- a little clump of waxy white stems, scaled, each bent over at its top into
    // one nodding white bell, turning up and black as the seed ripens)
    for (let k = 0, n = 3 + Math.floor(r() * 5); k < n; k++) {
      const a = k * 2.4 + r() * .6, d = .008 + r() * .02, h = .1 + r() * .08, x = Math.cos(a) * d, z = Math.sin(a) * d, lx = Math.cos(a) * .12, lz = Math.sin(a) * .12;
      P.bloom({ tip: [x, 0, z], dir: [lx, 1, lz] }, 0, (B) => {
        B.tube([[.0034, -.005], [.003, h * .5], [.0028, h]], "seed", 6);
        for (const t of [.3, .55, .8]) B.fan({ n: 1, yaw: r() * 360, r0: .002, y0: h * t, L: .006, W: .003, cup: 72, curl: 0, cell: "petal2", rows: 1 });
      }, 1 / 1.6);
      // (the crook: a short white neck turned out and over at the top, the bell hanging from it)
      const q = [x + lx * h, h * .99, z + lz * h], o = [Math.cos(a), 0, Math.sin(a)], nl = Math.hypot(1, .2), e = [q[0] + o[0] * .016 / nl, q[1] + .2 * .016 / nl, q[2] + o[2] * .016 / nl];
      P.bloom({ tip: q, dir: [o[0], .2, o[2]] }, 0, (B) => B.tube([[.0028, -.002], [.0026, .016]], "seed", 6), 1 / 1.6);
      P.hang(e, [o[0] * .003, -.002, o[2] * .003], 158 + r() * 18, (B) =>
        B.whorl({ n: 5, r0: .003, L: .018, W: .011, cup: 74, curl: -10, cupped: .4, cell: "petal", rows: 2, cols: 1 }), .85);
    }
  },
  // ---- THE LAST ROUND (2026-12-21): two jungle cacti for the sill ----
  schlumbergera(P, r) {   // (the CHRISTMAS CACTUS: chains of flat toothed segments, joint on joint, rising out of the pot and
    // arching over, forking now and then; at the chains' tips slender magenta flowers, two tiers of swept-back petals
    // round a tassel of white stamens, pointing out and a little down)
    const flower = (p, d) => P.bloom({ tip: p, dir: d }, 0, (B) => {
      B.tube([[.0025, 0], [.0032, .022], [.005, .036]], "petal2", 6);
      B.fan({ n: 5, spread: 288, y0: .03, r0: .003, L: .022, W: .008, cup: 40, curl: -55, cupped: .3, cell: "petal2", rows: 2 });
      B.fan({ n: 5, spread: 288, yaw: 36, y0: .036, r0: .004, L: .026, W: .009, cup: 25, curl: -75, cupped: .3, cell: "petal", rows: 2 });
      B.rod(.05, .0012, { cell: "centre" });
    }, 1 / 1.6);
    const chain = (p, yaw, el, n, depth) => {
      for (let i = 0; i < n; i++) {
        const L = .028 + r() * .008, a = yaw * DEG, e = el * DEG;
        P.leaf(p, yaw, el, 0, L, .019, { flat: true, cupped: .04, rows: 1 });
        const step = L * 1.4 * .9, d = [Math.cos(e) * Math.cos(a), Math.sin(e), Math.cos(e) * Math.sin(a)];
        p = [p[0] + d[0] * step, p[1] + d[1] * step, p[2] + d[2] * step];
        el -= 14 + r() * 10; yaw += (r() - .5) * 24;
        if (Math.hypot(p[0], p[2]) < .11 && p[1] < .03) el = Math.max(el, 0);   // (clear of the pot's rim)
        if (depth < 1 && i > 0 && i < n - 1 && r() < .35) chain(p, yaw + (r() < .5 ? -35 : 35), el + 6, n - i - 1, depth + 1);
        if (i === n - 1 && r() < .8) flower(p, [d[0], d[1] - .25, d[2]]);
      }
    };
    for (let k = 0, n = 9 + Math.floor(r() * 4); k < n; k++) chain([0, .004, 0], k * 137.5 + r() * 20, 55 + r() * 20, 4 + Math.floor(r() * 3), 0);
  },
  rhipsalis(P, r) {   // (RHIPSALIS, the mistletoe cactus: thin jointed pencil stems rising a little out of the pot, then
    // arching over its rim and hanging down its side, forking at the joints into twos and threes; tiny cream flowers and
    // white berries along them)
    const seg = (p, d, L) => {
      P.bloom({ tip: p, dir: d }, 0, (B) => B.tube([[.0021, -.002], [.0019, L]], "seed", 4), 1 / 1.6);
      const n = Math.hypot(...d); return [p[0] + d[0] / n * L, p[1] + d[1] / n * L, p[2] + d[2] / n * L];
    };
    const strand = (p, yaw, el, depth) => {
      for (let i = 0, n = 3 + Math.floor(r() * 3); i < n; i++) {
        const a = yaw * DEG, e = el * DEG, d = [Math.cos(e) * Math.cos(a), Math.sin(e), Math.cos(e) * Math.sin(a)];
        if (p[1] < -.1) return;
        p = seg(p, d, .04 + r() * .03);
        el = Math.max(-88, el - 22 - r() * 14); yaw += (r() - .5) * 20;
        if (Math.hypot(p[0], p[2]) < .11) el = Math.max(el, p[1] < .03 ? 0 : -30);   // (out over the pot's rim before it hangs)
        if (r() < .18) P.bloom({ tip: p, dir: [0, 1, 0] }, 0, (B) => B.ball(.0035, { cell: "centre", sides: 4, rings: 2 }), 1 / 1.6);
        if (depth < 2 && r() < .3) strand(p, yaw + (r() < .5 ? -30 : 30), el + 10, depth + 1);
      }
    };
    for (let k = 0, n = 11 + Math.floor(r() * 4); k < n; k++) strand([Math.cos(k * 2.4) * .02, .004, Math.sin(k * 2.4) * .02], k * 137.5 + r() * 20, 40 + r() * 35, 0);
  },
  saintpaulia(P, r) {   // (the African violet: a flat rosette of round velvety leaves on stalks, and short stalks of five-
    // petalled flowers in the middle, violet or pink, a knot of yellow stamens at each heart)
    for (let i = 0; i < 13; i++) {   // (on short stalks, the outer ring lying on the rim)
      const u = i / 13, yaw = i * 137.5, a = yaw * DEG, d = .03 - u * .02, h = .017 + u * .01;
      const s = P.curve([0, 0, 0], [Math.cos(a) * d * .3, h, Math.sin(a) * d * .3], [Math.cos(a) * d, h, Math.sin(a) * d], .0013, 3);
      P.leaf(s.tip, yaw, 4 + u * 34, -14, .032 - u * .008, .03 - u * .006, { cols: 2 });
    }
    const flower = (B) => { B.whorl({ n: 5, r0: .001, L: .011, W: .011, cup: 10, curl: -6, cupped: .15, cell: "petal", rows: 1, cols: 2 }); B.ball(.0022, { sides: 5, rings: 3 }); };
    for (let k = 0, n = 3 + Math.floor(r() * 2); k < n; k++) {
      const top = P.stem(.055 + r() * .02, .015, .0012, .2, k * 120 + r() * 40);
      for (let j = 0; j < 3; j++) { const a = (j * 120 + r() * 30) * DEG; P.hang(top.tip, [Math.cos(a) * .008, .004, Math.sin(a) * .008], 35, flower, .9); }
    }
  },
  // ---- THE FIFTH ROUND (2026-12-21) ----
  reed(P, r) {   // (the COMMON REED, Phragmites australis, of every lake's and river's margin: a dense stand of tall, thin, hollow
    // canes, grey-green strap leaves standing out from them and drooping at their tips, all turned one way by the wind;
    // each cane crowned with a feathery plume, silky purple-brown, nodding to one side -- thatch for a thousand roofs)
    const lean = r() * 360;
    for (let k = 0, n = 20 + Math.floor(r() * 6); k < n; k++) {
      const a = k * 137.5 * DEG + r() * .4, d = .04 + .32 * Math.sqrt(k / n) * (.8 + .4 * r()), x = Math.cos(a) * d, z = Math.sin(a) * d;
      const h = 1.6 + r() * .9, wy = (lean + (r() - .5) * 50) * DEG, b = .06 + .12 * r(), bx = Math.cos(wy) * b, bz = Math.sin(wy) * b;
      const cane = P.curve([x, 0, z], [x + bx * .2, h * .55, z + bz * .2], [x + bx, h, z + bz], .005, 3);
      for (let j = 0; j < 4; j++) P.leaf(cane.at(.25 + j * .17 + r() * .05), (lean + 180 * (j % 2) + (r() - .5) * 90), 35 + r() * 25, -35 - r() * 25, .22 + r() * .06, .018, { rows: 3 });
      P.spike({ tip: cane.tip, dir: [bx * 2.5, 1, bz * 2.5] }, .17 + r() * .06, .09);
    }
  },
  bulrush(P, r) {   // (the BULRUSH, cattail, reedmace -- Typha latifolia, of still shallow water the world over: a clump of
    // long, flat, grey-green strap leaves standing stiffly up, a little twisted, their tips leaning out; among them
    // smooth round stems each with its velvety brown CIGAR -- the female flowers packed tight -- and over it a thin
    // spike, the spent male flowers; in winter the cigars burst into cotton)
    for (let k = 0, n = 13 + Math.floor(r() * 5); k < n; k++) {
      const a = k * 137.5 + r() * 30, d = .03 + .1 * r();
      P.leaf([Math.cos(a * DEG) * d, 0, Math.sin(a * DEG) * d], a, 84 - r() * 8, -6 - r() * 16, 1.05 + r() * .4, .014, { rows: 4, cupped: .1 });
    }
    for (let k = 0, n = 3 + Math.floor(r() * 3); k < n; k++) {
      const a = k * 2.4 + r(), d = .02 + .08 * r(), h = 1.3 + r() * .5, x = Math.cos(a) * d, z = Math.sin(a) * d;
      const st = P.curve([x, 0, z], [x, h * .5, z], [x + (r() - .5) * .06, h, z + (r() - .5) * .06], .004, 3);
      const L = .17 + r() * .07;
      P.bloom({ tip: st.at(.86), dir: st.dir }, 0, (B) => { B.rod(L, .016, { cell: "centre", sides: 7 }); }, 1);
      P.curve(st.tip, [st.tip[0], st.tip[1] + .08, st.tip[2]], [st.tip[0] + (r() - .5) * .02, st.tip[1] + .15 + r() * .06, st.tip[2] + (r() - .5) * .02], .0026, 1);
    }
  },
  flytrap(P, r) {   // (the VENUS FLYTRAP, Dionaea muscipula, of the wet pine savannas of the Carolinas only: a low rosette of
    // flat winged leaf stalks, each ending in a TRAP -- two hinged lobes, red inside, fringed with stiff green bristles,
    // standing open in a V; three trigger hairs on each lobe: touched twice, they snap shut on the fly. In May a bare
    // stalk of small white flowers far above, so the traps don't eat the pollinators)
    for (let k = 0, n = 7 + Math.floor(r() * 4); k < n; k++) {
      const a = k * 137.5 + r() * 25, old = k < 4, rise = old ? 12 + r() * 12 : 35 + r() * 25, L = old ? .05 + r() * .015 : .035 + r() * .01;
      P.leaf([0, .002, 0], a, rise, 0, L / 1.4, .011, { rows: 2, flat: true, exact: true });
      const c = Math.cos(a * DEG), sn = Math.sin(a * DEG), ca = Math.cos(rise * DEG), sa = Math.sin(rise * DEG), tip = [c * ca * L, .002 + sa * L, sn * ca * L];
      P.trap(tip, [c * ca, sa + .25, sn * ca], .018 + r() * .006, .036 + r() * .01, { open: 40 + r() * 40, curl: 15 });
    }
    const top = P.stem(.22 + r() * .08, .02, .0012);   // (the flower stalk, white five-petalled flowers in a little umbel)
    for (let j = 0; j < 4; j++) P.bloom({ tip: [top.tip[0] + (r() - .5) * .02, top.tip[1] + r() * .01, top.tip[2] + (r() - .5) * .02], dir: [(r() - .5) * .6, 1, (r() - .5) * .6] }, 0,
      (B) => { B.whorl({ n: 5, r0: .001, L: .007, W: .005, cup: 25, curl: -6, cupped: .3, cell: "petal2", rows: 1, cols: 1 }); B.dome(.0018, .0012, 5); }, .9);
  },
  barrel(P, r, v) {   // (the BARREL CACTI of the Mexican and Sonoran deserts -- v 0: the GOLDEN BARREL, Echinocactus grusonii, a
    // great green ball ribbed deep and shingled in stout golden spines, a woolly yellow crown; v 1: a FEROCACTUS, the
    // fishhook barrel, taller, leaning south, its spines red and hooked, a ring of yellow-red flowers round its top)
    const foot = { tip: [0, 0, 0], dir: [0, 1, 0] }, U = 1 / BLOOM, tall = v % 2 === 1;
    const n = tall ? 1 + (r() < .35 ? 1 : 0) : 1 + Math.floor(r() * 2.4);
    for (let k = 0; k < n; k++) {
      const R = (tall ? .2 : .24) * (k ? .55 + .3 * r() : 1) * (.9 + .2 * r()), sq = tall ? 1.6 + r() * .6 : .82 + r() * .1, H = 2 * R * sq;
      const a = r() * TAU, d = k ? R * 1.6 + .1 : 0, x = Math.cos(a) * d, z = Math.sin(a) * d, lean = tall ? .12 : .02;
      // (the seed cell a half rib, a cell half again as tall as it is wide: paint "barrel" -- vr rings up the profile's length)
      const nr = 14, vr = Math.max(2, Math.round((tall ? H * 1.1 : R * Math.PI * (1 + sq) / 2) / (1.5 * TAU * R / (2 * nr)))), rib = [nr, tall ? .12 : .16, 2 * nr, vr];
      P.bloom({ tip: [x, -R * .08, z], dir: [lean, 1, 0] }, 0, (B) => tall
        ? B.tube([[R * .82, 0], [R * .97, H * .12], [R, H * .45], [R * .96, H * .75], [R * .8, H * .9], [R * .45, H * .98], [0, H]], "seed", 28, rib)
        : B.ball(R, { cell: "seed", squash: sq, sides: 28, rings: 7, rib }), U);
      P.bloom({ tip: [x + lean * H * .95, H * .9, z], dir: [lean, 1, 0] }, 0, (B) => B.dome(R * .32, R * .1, 8), U);   // (the woolly crown)
      const fl = (B) => { B.whorl({ n: 14, r0: .002, L: .03, W: .009, cup: 50, curl: -6, cupped: .3, cell: "petal", rows: 1, cols: 1 }); B.dome(.008, .006, 6); };
      for (let i = 0, m = tall ? 7 : 5; i < m && k === 0; i++) {   // (flowers round the crown)
        const b = i / m * TAU + r() * .4, rr = R * .38;
        P.bloom({ tip: [x + lean * H * .92 + Math.cos(b) * rr, H * .9 - R * .05, z + Math.sin(b) * rr], dir: [Math.cos(b) * .5 + lean, 1, Math.sin(b) * .5] }, 0, fl, U * 1.1);
      }
    }
  },
  thistle(P, r) {   // (the SPEAR THISTLE, Cirsium vulgare -- and its kin the musk thistle, Carduus: Scotland's emblem, every pasture's
    // and wasteland's: a stiff branching stem winged with spines, deeply lobed grey-green leaves each lobe ending in a
    // pale spine; at the tips egg-shaped heads clad in spine-tipped bracts, crowned by a brush of purple florets)
    for (let i = 0; i < 6; i++) P.leaf([0, .02, 0], i * 62 + r() * 25, 14, -18, .19, .055, { cols: 2 });   // (the rosette)
    const top = P.stem(.75 + r() * .3, .05, .006);
    for (let i = 0; i < 8; i++) P.leaf(top.at(.08 + i * .09), i * 137 + r() * 40, 30, -32, .17 - i * .013, .05 - i * .004, { cols: 2 });
    const head = (s) => (B) => {
      B.ball(.011 * s, { cell: "seed", squash: 1.25, sides: 8, rings: 5 });
      for (const [n, cup, L] of [[18, 62, .014], [16, 74, .016], [12, 86, .016]]) B.fan({ n, spread: 360 - 360 / n, y0: .025 * s, r0: .004 * s, L: L * s, W: .0032 * s, cup, curl: -10, cell: "petal", rows: 1, cols: 1 });
    };
    P.bloom(top, 8, head(1));
    for (let j = 0, m = 2 + Math.floor(r() * 3); j < m; j++) {
      const a = r() * TAU, t = .62 + j * .09, h = top.at(t)[1] + .12 + r() * .1, side = P.branch(top, t, [Math.cos(a) * (.1 + .06 * r()), h, Math.sin(a) * (.1 + .06 * r())], .003);
      P.leaf(side.at(.4), a / DEG, 35, -30, .07, .022);
      P.bloom(side, 18, head(.85 + .15 * r()));
    }
  },
  hogweed(P, r) {   // (HOGWEED, Heracleum sphondylium -- Barenklau, bolsevnik -- of every meadow, verge and hedge bank: a stout, hollow,
    // ridged, bristly stem shoulder-high; great rough leaves cut into broad lobed leaflets, their stalks sheathing the
    // stem; at its top and on its side shoots flat white UMBELS a hand and more across, twenty rays and more, the outer
    // florets of the outer umbellets enlarged; its giant cousin H. mantegazzianum to four metres, and poison hemlock its look-alike)
    for (let i = 0; i < 4; i++) P.leaf([0, .02, 0], i * 90 + r() * 30, 30, -35, .34, .17, { cols: 2, stalk: .06 });
    const top = P.stem(1.3 + r() * .4, .05, .009);
    for (let i = 0; i < 3; i++) P.leaf(top.at(.2 + i * .17), i * 140 + r() * 40, 35, -40, .22 - i * .04, .12 - i * .025, { cols: 2 });
    P.bloom(top, 4, (B) => B.umbel({ rays: 22, R: .075, H: .055, dome: .08, ur: .019, cell: "centre" }));
    for (let j = 0; j < 2; j++) {
      const a = r() * TAU, t = .66 + j * .12, side = P.branch(top, t, [Math.cos(a) * .2, top.at(t)[1] + .2 + r() * .08, Math.sin(a) * .2], .005);
      P.bloom(side, 20, (B) => B.umbel({ rays: 14, R: .052, H: .04, dome: .08, ur: .016, cell: "centre" }), .9);
    }
  },
  wildcarrot(P, r) {   // (WILD CARROT, Queen Anne's lace, Daucus carota -- of dry meadows and roadsides: a slender bristly stem,
    // feathery leaves cut fine as a carrot's; a lacy white UMBEL, domed, of many rays, often one dark purple floret in
    // its middle; three-forked bracts under it; in seed the rays curl up into a bird's nest)
    for (let i = 0; i < 6; i++) P.leaf([0, .015, 0], i * 60 + r() * 30, 28, -30, .14, .07, { cols: 2 });
    const top = P.stem(.6 + r() * .3, .04, .003);
    P.leaf(top.at(.2), r() * 360, 35, -30, .1, .05); P.leaf(top.at(.4), r() * 360, 40, -30, .08, .04); P.leaf(top.at(.6), r() * 360, 40, -30, .06, .03);
    P.bloom(top, 6, (B) => B.umbel({ rays: 24, R: .042, H: .026, dome: .16, ur: .011, cell: "centre", rr: .0005, eye: .0028 }));
    for (let j = 0, m = 1 + Math.floor(r() * 2); j < m; j++) {
      const a = r() * TAU, t = .5 + j * .15, side = P.branch(top, t, [Math.cos(a) * .12, top.at(t)[1] + .14 + r() * .06, Math.sin(a) * .12], .002);
      P.bloom(side, 18, (B) => B.umbel({ rays: 14, R: .03, H: .02, dome: .16, ur: .0095, cell: "centre", rr: .0005 }), .9);
    }
  },
  fennel(P, r) {   // (FENNEL, Foeniculum vulgare -- and DILL, its smaller annual kin -- of the Mediterranean's dry banks, in every
    // monastery's and kitchen garden: tall, smooth, blue-green stems; leaves cut into thread-fine feathery segments, a
    // haze round the stem; flat YELLOW umbels without bracts, many-rayed, at every tip -- seed, herb and the giant
    // fennel stalk Prometheus carried fire in)
    const top = P.stem(1.3 + r() * .4, .05, .006);
    for (let i = 0; i < 9; i++) P.leaf(top.at(.06 + i * .075), i * 137.5 + r() * 30, 40 + i * 3, -45, .2 - i * .015, .09 - i * .006, { cols: 2 });   // (feathery: the leaf cell's fine frond)
    P.bloom(top, 4, (B) => B.umbel({ rays: 18, R: .06, H: .04, dome: .04, ur: .014, cell: "centre", rr: .0006 }));
    for (let j = 0, m = 3 + Math.floor(r() * 2); j < m; j++) {
      const a = r() * TAU, t = .55 + j * .09, side = P.branch(top, t, [Math.cos(a) * (.16 + .06 * r()), top.at(t)[1] + .16 + r() * .1, Math.sin(a) * (.16 + .06 * r())], .003);
      P.leaf(side.at(.3), a / DEG, 40, -40, .09, .04);
      P.bloom(side, 15, (B) => B.umbel({ rays: 12, R: .042, H: .03, dome: .04, ur: .012, cell: "centre", rr: .0005 }), .9);
    }
  },
  // ---- THE SIXTH ROUND (2026-12-21) ----
  chrysanthemum(P, r, v) {   // (the CHRYSANTHEMUM, kiku -- China's flower of autumn and the Japanese emperors' sixteen-petalled seal: a
    // bushy mound of stiff leafy stems, branching at the top, the leaves deeply lobed, dark grey-green, aromatic; every
    // shoot topped by a head of spoon-shaped rays -- v 0 the INCURVED show bloom, ray over ray curling up and in over its
    // middle to a ball, gold; v 1 the SINGLE kind of the seal, one ring of sixteen white rays round a yellow disc)
    const globe = v % 2 === 0;
    const head = (B) => {
      if (globe) {
        for (const [m, L, cup, curl, ph] of [[14, .03, -14, 175, 0], [13, .027, 14, 160, 11], [11, .023, 40, 140, 5], [9, .019, 62, 110, 16], [6, .014, 80, 70, 8]])
          B.whorl({ n: m, r0: .003, L, W: L * .34, cup, curl, cupped: .45, cell: "petal", rows: 3, cols: 1, phase: ph });
      } else {
        B.whorl({ n: 16, r0: .006, L: .026, W: .0085, cup: 4, curl: -6, cupped: .25, cell: "petal", rows: 2, cols: 1 });
        B.dome(.0085, .004);
      }
    };
    for (let k = 0, n = 5 + Math.floor(r() * 3); k < n; k++) {
      const top = P.stem(.3 + r() * .12, .09 + r() * .12, .0032, .05, k * 137.5 + r() * 40);
      for (let i = 0; i < 9; i++) P.leaf(top.at(.05 + i * .085), i * 137.5 + k * 40 + r() * 30, 26, -34, .075 - i * .004, .048 - i * .003, { stalk: .008, cols: 1, rows: 2 });
      P.bloom(top, 8 + r() * 15, head, .9 + .2 * r());
      if (r() < .35) { const a = r() * TAU, t = .7 + .1 * r(), side = P.branch(top, t, [Math.cos(a) * .07, top.at(t)[1] + .07 + r() * .04, Math.sin(a) * .07], .0022);
        P.leaf(side.at(.4), a / DEG, 30, -30, .05, .032, { cols: 1, rows: 2 }); P.bloom(side, 20 + r() * 15, head, .75 + .15 * r()); }
    }
  },
  sugarcane(P, r) {   // (SUGARCANE, Saccharum officinarum, of New Guinea -- India's sharkara, the Arabs' sukkar, the Caribbean's
    // slave plantations: a dense STOOL of tall jointed canes thick as a thumb and more, green-gold or purple, banded
    // at every node, waxy below it; long arching strap leaves from the upper joints, a pale midrib, the lower canes
    // bare where the old leaves fell; here and there a silky silver ARROW, the plume of flowers)
    const U = 1 / BLOOM, lean0 = r() * TAU;
    for (let k = 0, n = 11 + Math.floor(r() * 5); k < n; k++) {
      const a = k * 2.39996 + r() * .4, d = .03 + .16 * Math.sqrt(k / n) * (.8 + .4 * r()), x = Math.cos(a) * d, z = Math.sin(a) * d;
      const h = 2.2 + r() * 1.3, la = lean0 + (r() - .5) * 1.4, lk = .05 + .1 * r() + d * .5, dir = [Math.cos(la) * lk + Math.cos(a) * d, 1, Math.sin(la) * lk + Math.sin(a) * d];
      const dl = Math.hypot(...dir), D = dir.map((q) => q / dl), R = .013 + .006 * r(), at = (t) => [x + D[0] * h * t, D[1] * h * t, z + D[2] * h * t];
      P.bloom({ tip: [x, 0, z], dir: D }, 0, (B) => B.tube([[R * 1.12, -.02], [R, h * .33], [R * .92, h * .66], [R * .72, h]], "seed", 5), U);   // (rings evenly up it: the cell's joints even)
      for (let j = 0, m = 6 + Math.floor(r() * 3); j < m; j++)   // (the leaves: from the upper joints, the youngest standing at the top)
        P.leaf(at(.55 + .45 * j / m), k * 77 + j * 180 + (r() - .5) * 70, 62 - 24 * (1 - j / m) + r() * 15, -60 - r() * 40, .7 + r() * .3, .034, { rows: 4, cupped: .2 });
      if (k % 4 === 1) P.spike({ tip: at(1), dir: [D[0] * 2, 1, D[2] * 2] }, .5 + r() * .12, .22);
    }
  },
  carnation(P, r) {   // (the CARNATION, the clove pink, Dianthus caryophyllus -- the Ottomans' karanfil on every tile and kaftan, the
    // buttonhole, Portugal's revolution of 1974: a tuft of narrow blue-grey leaves, stiff jointed stems with pairs of
    // them at swollen nodes, each stem topped by one double flower out of a long green calyx tube -- frilled petals,
    // their edges cut in fine teeth, crimson, pink or white, smelling of cloves)
    for (let i = 0; i < 12; i++) P.leaf([0, .005, 0], i * 137.5 + r() * 25, 40 + r() * 25, -35, .09 + r() * .03, .0075, { flat: true, rows: 3 });
    for (let k = 0, n = 2 + Math.floor(r() * 3); k < n; k++) {
      const top = P.stem(.4 + r() * .15, .04 + r() * .06, .0018, .05, k * 137.5 + r() * 40);
      for (const t of [.2, .42, .64]) { const y = r() * 360; for (const s of [0, 180]) P.leaf(top.at(t), y + s, 35, -25, .055, .006, { flat: true, rows: 2 }); }
      P.bloom(top, 15 + r() * 15, (B) => {
        B.tube([[.002, -.017], [.0028, -.01], [.0032, -.003], [.0036, 0]], "stem", 6);   // (the calyx)
        for (const [m, L, W, cup, curl, ph] of [[6, .019, .02, 6, -20, 0], [7, .018, .019, 22, 4, 30], [7, .016, .017, 38, 14, 12], [6, .013, .014, 56, 22, 45], [5, .009, .01, 76, 24, 20]])
          B.whorl({ n: m, r0: .002, L, W, cup, curl, cupped: .35, cell: "petal", rows: 2, cols: 2, phase: ph });
      }, .95 + .15 * r());
    }
  },
  convallaria(P, r) {   // (LILY OF THE VALLEY, Convallaria majalis -- the May flower of Europe's beech woods, muguet, Maiglöckchen,
    // konvalinka: two broad elliptic leaves rolled round each other at the foot, standing up and arching apart; beside
    // them a thin stalk arching over, hung along one side with six to ten little white bells, round, their six tips
    // turned back; scented, and poisonous)
    for (let k = 0, n = 2 + Math.floor(r() * 2); k < n; k++) {
      const a = k * 2.39996 + r(), d = k ? .05 + .04 * r() : 0, x = Math.cos(a) * d, z = Math.sin(a) * d, y0 = r() * 360;
      P.leaf([x, .004, z], y0, 70 + r() * 8, -28, .12 + r() * .03, .028, { cols: 2, rows: 4, cupped: .35 });
      P.leaf([x, .004, z], y0 + 160 + r() * 40, 74 + r() * 8, -24, .11 + r() * .03, .026, { cols: 2, rows: 4, cupped: .35 });
      if (k > 1 && r() < .5) continue;
      const yaw = (y0 + 80 + r() * 20) * DEG, side = [Math.cos(yaw), Math.sin(yaw)], h = .15 + r() * .05;   // (the stalk, arching over to one side)
      const top = P.curve([x, 0, z], [x + side[0] * .01, h * 1.05, z + side[1] * .01], [x + side[0] * .07, h * .82, z + side[1] * .07], .0011, 4);
      for (let i = 0, m = 6 + Math.floor(r() * 4); i < m; i++) {
        const at = top.at(.42 + .55 * i / m);
        P.hang(at, [side[0] * .004 + (r() - .5) * .006, -.004, side[1] * .004 + (r() - .5) * .006], 172, (B) =>
          B.whorl({ n: 6, r0: .0008, L: .0056, W: .0054, cup: 80, curl: -70, cupped: .75, cell: "petal", rows: 2, cols: 1 }), 1 - .35 * i / m);
      }
    }
  },
  gladiolus(P, r, v) {   // (v 0: the GLADIOLUS, the sword lily -- Pliny's gladiolus, the Victorian show spike: a fan of stiff sword
    // leaves and a tall stalk, its funnel flowers all turned one way in two ranks up it, the lowest open first, buds
    // at the tip; scarlet with a pale throat. v 1: its Cape cousin FREESIA, a knee-high tuft of narrow leaves and wiry
    // stems bent flat at the top, the funnels sitting up along the bend in a row, the youngest still in bud; yellow)
    if (v % 2 === 0) {
      for (let i = 0; i < 6; i++) P.leaf([0, .01, 0], (i - 2.5) * 12 + 90 + r() * 8, 84 - Math.abs(i - 2.5) * 4, -4 - r() * 8, .4 + r() * .1, .022, { flat: true, rows: 4 });
      const face = r() * 360, top = P.stem(1.0 + r() * .2, .04, .0045, .08, face + 90), F = face * DEG;
      for (let i = 0, m = 13; i < m; i++) {
        const at = top.at(.5 + .48 * i / m), bud = i >= m - 4, side = (i % 2 ? 1 : -1) * .35, k = 1 - .4 * i / m;
        const yaw = F + side, off = [Math.cos(yaw) * .008, .004, Math.sin(yaw) * .008];
        P.hang(at, off, bud ? 25 : 70 + r() * 10, (B) => {
          if (bud) { B.whorl({ n: 3, r0: .001, L: .022, W: .009, cup: 84, curl: 4, cupped: .5, cell: "petal2", rows: 1, cols: 1 }); return; }
          B.whorl({ n: 3, r0: .003, L: .04, W: .034, cup: 34, curl: -12, cupped: .4, cell: "petal", rows: 2, cols: 2 });
          B.whorl({ n: 3, r0: .002, L: .036, W: .028, cup: 50, curl: -8, cupped: .45, cell: "petal", rows: 2, cols: 1, phase: 60 });
        }, k);
      }
    } else {
      for (let i = 0; i < 7; i++) P.leaf([0, .005, 0], i * 51 + r() * 20, 66 + r() * 15, -30, .2 + r() * .06, .008, { flat: true, rows: 3 });
      for (let k = 0, n = 2 + Math.floor(r() * 2); k < n; k++) {
        const a = (k * 137.5 + r() * 40) * DEG, h = .32 + r() * .1, c = Math.cos(a), s = Math.sin(a);
        const A = [c * .01, 0, s * .01], B0 = [c * .04, h, s * .04], C = [c * .15, h + .02, s * .15];
        const st = P.curve(A, [c * .03, h * .7, s * .03], B0, .0013, 3), arm = P.curve(B0, [c * .09, h + .03, s * .09], C, .0011, 3);
        for (let i = 0, m = 7; i < m; i++) {
          const p = arm.at(.08 + .9 * i / m), bud = i >= m - 3;
          P.bloom({ tip: p, dir: [c * .4, 1, s * .4] }, 8, (B) => {
            if (bud) { B.whorl({ n: 3, r0: .001, L: .014, W: .006, cup: 82, curl: 0, cupped: .5, cell: "petal2", rows: 1, cols: 1 }); return; }
            B.tube([[.002, 0], [.004, .012], [.006, .02]], "petal2", 5);
            B.whorl({ n: 6, r0: .005, L: .014, W: .011, cup: 40, curl: -20, cupped: .3, cell: "petal", rows: 1, cols: 1, phase: 0 });
          }, 1 - .3 * i / m);
        }
      }
    }
  },
  dill(P, r) {   // (DILL, Anethum graveolens -- of Egypt's and Rome's kitchens and every Russian and Nordic dish: fennel's smaller,
    // annual kin, one slender hollow blue-green stem, thread-fine leaves, and wide open umbels of yellow-green
    // florets on long rays, flat or a little dished, few at the side)
    const top = P.stem(.75 + r() * .3, .04, .0028);
    for (let i = 0; i < 6; i++) P.leaf(top.at(.05 + i * .1), i * 137.5 + r() * 30, 35 + i * 4, -40, .14 - i * .012, .07 - i * .006, { cols: 2 });
    P.bloom(top, 5, (B) => B.umbel({ rays: 26, R: .07, H: .034, dome: -.04, ur: .009, cell: "centre", rr: .0004 }));
    for (let j = 0, m = 1 + Math.floor(r() * 2); j < m; j++) {
      const a = r() * TAU, t = .58 + j * .12, side = P.branch(top, t, [Math.cos(a) * .12, top.at(t)[1] + .16 + r() * .06, Math.sin(a) * .12], .0018);
      P.bloom(side, 15, (B) => B.umbel({ rays: 16, R: .045, H: .024, dome: -.03, ur: .008, cell: "centre", rr: .0004 }), .9);
    }
  },
};
// a kind as drawn: its LOOK (the asset, assets/plants/flowers/<kind>.json: edited in the asset manager) and its recipe
const KINDS = Object.fromEntries(Object.entries({ daisy, poppy, sunflower, tulip, rose, cornflower, buttercup, bluebell, foxglove, lavender, iris, lily, peony,
  marigold, nettle, erica, aloe, agave, waterlily, lotus, petunia, acanthus, amaryllis, tradescantia, chlorophytum, zamioculcas,
  monstera, sansevieria, pothos, spathiphyllum, orchid, rubberplant, fern, cyclamen, pelargonium, dandelion, clover, daffodil, crocus, snowdrop, hyacinth, hosta, pansy,
  echeveria, crassula, cactus, poinsettia, saintpaulia, welwitschia, strelitzia, equisetum, victoria, lithops, sarracenia,
  rafflesia, pineapple, heliconia, calla, dahlia, staghorn, ghostpipe, schlumbergera, rhipsalis,
  reed, bulrush, flytrap, barrel, thistle, hogweed, wildcarrot, fennel,
  chrysanthemum, sugarcane, carnation, convallaria, gladiolus, dill }).map(([k, d]) => [k, { ...d, grow: GROW[k] }]));
export const FLOWER_KINDS = Object.keys(KINDS);
// where a kind grows (its asset's `habitat`): "meadow" (every world's meadow), "dry" (a warm world's dry ground --
// the aloe, the agave -- where periods.json names it), "water" (still shallow water -- the water lily, the lotus --
// likewise), "garden" (a kind of some worlds only -- the petunia, the acanthus -- in clumps among the meadow's, where
// periods.json names it): FLOWERS_OF(habitat)
export const flowerHabitat = (kind) => KINDS[kind]?.habitat ?? "meadow";
export const FLOWERS_OF = (habitat) => FLOWER_KINDS.filter((k) => flowerHabitat(k) === habitat);
// a potted kind's pot ({ r, h }: its rim's radius and its height, metres) -- null for a kind grown in the ground
export const flowerPot = (kind) => KINDS[kind]?.pot ?? null;
// a kind's look replaced (the asset manager: the definition being edited) -- the atlas painted again, the plants regrown
export function setFlowerLook(kind, doc) {
  KINDS[kind] = { ...doc, grow: GROW[kind] };
  ATLAS?.tex.dispose(); ATLAS = null; geos.clear();
  if (TEX) TEX.value = atlas().tex;
}

// ---- THE GEOMETRY ---------------------------------------------------------------------------------------------------
// a mesh being built: points, normals, uvs, triangles -- in a frame (M: a Matrix4, the part's place in the plant)
class Mesh {
  constructor() { this.p = []; this.n = []; this.uv = []; this.ix = []; this.top = 0; this.lift = 0; this.soil = 0; }
  vert(p, n, uv, M, NM) {
    const v = _v.set(p[0], p[1], p[2]).applyMatrix4(M), w = _w.set(n[0], n[1], n[2]).applyMatrix3(NM).normalize();
    this.p.push(v.x, v.y + this.lift, v.z); this.n.push(w.x, w.y, w.z); this.uv.push(uv[0], uv[1]);
    return this.p.length / 3 - 1;
  }
  mark() { return { p: this.p.length, n: this.n.length, uv: this.uv.length, ix: this.ix.length }; }   // (how far it is built, and back to there)
  back(m) { for (const k in m) this[k].length = m[k]; }
  geometry() {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute("normal", new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(this.uv, 2));
    g.setAttribute("aSway", new THREE.Float32BufferAttribute(this.p.filter((_, i) => i % 3 === 1).map((y) => Math.max(0, y - this.soil)), 1));   // (its height on the plant -- over a pot's soil: the pot stands still -- how far it sways)
    g.setIndex(this.ix);
    if (this.pot) g.userData.pot = this.pot;   // (its shape, and where in the index the plant itself starts: test/potcheck.mjs)
    let hi = 0; for (let i = 1; i < this.p.length; i += 3) hi = Math.max(hi, this.p[i]);
    g.userData.top = this.top > 0 ? this.top + this.soil : hi;   // (no bloom or stem -- a hosta in leaf, a snake plant: its highest leaf)
    return g;
  }
}
const _v = new THREE.Vector3(), _w = new THREE.Vector3();

// a curve from a to c through b's pull (quadratic): its point and its direction at t
const bez = (a, b, c, t) => a.map((_, i) => (1 - t) ** 2 * a[i] + 2 * (1 - t) * t * b[i] + t * t * c[i]);
const bezD = (a, b, c, t) => { const d = a.map((_, i) => 2 * (1 - t) * (b[i] - a[i]) + 2 * t * (c[i] - b[i])), l = Math.hypot(...d) || 1; return d.map((x) => x / l); };
// a frame at p whose +y is the direction d, turned about it by roll (radians)
function frameAt(p, d, roll = 0, scale = 1) {
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(...d).normalize());
  q.multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), roll));
  return new THREE.Matrix4().compose(new THREE.Vector3(...p), q, new THREE.Vector3(scale, scale, scale));
}

// the parts of one plant, into mesh G; cells: the atlas's uv rectangles by name ("petal", "leaf", ...)
function plantParts(G, r, cells) {
  const put = (M, fn) => { const NM = new THREE.Matrix3().getNormalMatrix(M); fn((p, n, uv) => G.vert(p, n, uv, M, NM)); };
  const uvIn = (cell, u, t) => [cell[0] + u * cell[2], cell[1] + t * cell[3]];   // (u across, t from the cell's foot to its top)
  // a blade in frame M: from the origin out along +x, `cup` up from the horizontal, `curl` more over its length; z across
  function blade(M, { L, W, cup, curl = 0, cupped = 0, twist = 0, rows = 2, cols = 1, cell, flat = false }) {
    const C = cells[cell], steps = 12, pts = [[0, 0]], th = (s) => (cup + curl * s) * DEG;
    for (let q = 1; q <= steps; q++) { const a = th((q - .5) / steps); pts.push([pts[q - 1][0] + L / steps * Math.cos(a), pts[q - 1][1] + L / steps * Math.sin(a)]); }
    const mid = (s) => { const f = s * steps, q = Math.min(steps - 1, Math.floor(f)), t = f - q; return [pts[q][0] + (pts[q + 1][0] - pts[q][0]) * t, pts[q][1] + (pts[q + 1][1] - pts[q][1]) * t]; };
    put(M, (vert) => {
      const base = G.p.length / 3, cl = flat ? 1 : Math.max(1, cols);
      for (let i = 0; i <= rows; i++) {
        const s = i / rows, [x, y] = mid(s), a = th(s), tw = twist * DEG * s;
        const up = [-Math.sin(a), Math.cos(a), 0];   // (the blade's face, before its twist)
        for (let j = 0; j <= cl; j++) {
          const t = -1 + 2 * j / cl, w = W / 2 * t, lift = cupped * W / 2 * t * t;
          const ax = [Math.sin(tw) * up[0], Math.sin(tw) * up[1], Math.cos(tw)];   // (across: z, twisted toward the face)
          const nu = [Math.cos(tw) * up[0], Math.cos(tw) * up[1], -Math.sin(tw)];
          const n = [nu[0] - ax[0] * cupped * t * 1.5, nu[1] - ax[1] * cupped * t * 1.5, nu[2] - ax[2] * cupped * t * 1.5];
          vert([x + ax[0] * w + nu[0] * lift, y + ax[1] * w + nu[1] * lift, ax[2] * w + nu[2] * lift], n, uvIn(C, .5 + t * .5, s));
        }
      }
      for (let i = 0; i < rows; i++) for (let j = 0; j < cl; j++) {
        const a = base + i * (cl + 1) + j, b = a + 1, c = a + cl + 1, d = c + 1;
        G.ix.push(a, b, d, a, d, c);
      }
    });
  }
  // a leaf by build(lift), raised by as many degrees as keep it out of the pot, where the plant stands in one: it lies on the
  // rim, not in the wall
  function overRim(build) {
    if (!G.pot) return build(0);
    for (const lift of [0, 8, 16, 24, 32, 40, 50]) {
      const from = G.mark(); build(lift);
      if (potReach(G.pot, G.p, G.ix, from.ix).depth < .002) return;
      G.back(from);
    }
    build(0);
  }
  // a tube along a curve (a stem), `sides` round, radius rr tapering to rr * .7
  function tube(a, b, c, rr, segs = 4, sides = 4) {
    const C = cells.stem;
    put(new THREE.Matrix4(), (vert) => {
      const base = G.p.length / 3;
      for (let i = 0; i <= segs; i++) {
        const t = i / segs, p = bez(a, b, c, t), d = bezD(a, b, c, t);
        const side = Math.abs(d[1]) < .9 ? [0, 1, 0] : [1, 0, 0];
        const u = new THREE.Vector3(...side).cross(new THREE.Vector3(...d)).normalize(), w = new THREE.Vector3(...d).cross(u);
        const R = rr * (1 - .3 * t);
        for (let k = 0; k <= sides; k++) {
          const ang = k / sides * TAU, n = [u.x * Math.cos(ang) + w.x * Math.sin(ang), u.y * Math.cos(ang) + w.y * Math.sin(ang), u.z * Math.cos(ang) + w.z * Math.sin(ang)];
          vert([p[0] + n[0] * R, p[1] + n[1] * R, p[2] + n[2] * R], n, uvIn(C, k / sides, t));
        }
      }
      for (let i = 0; i < segs; i++) for (let k = 0; k < sides; k++) {
        const q = base + i * (sides + 1) + k, s = q + sides + 1;
        G.ix.push(q, s, q + 1, q + 1, s, s + 1);
      }
    });
  }
  // a LATHE in frame M round its +y: prof [[radius, y], ...] from the foot up, `sides` round, the cell wrapped round
  // it (u round, t up the profile); a profile ending at radius 0 closes over its top
  // (rib: [n, depth, uRep, vRep] -- n ribs round it, the grooves between them sunk by `depth` of the radius: a barrel
  //  cactus's; with uRep the cell is laid MIRRORED uRep times round and vRep times up -- each half rib one cell, crest
  //  at its u 0 and groove at 1, so a rib's areoles and spines are painted at a texel a millimetre, not the whole skin in one cell)
  function lathe(M, prof, cell, sides, rib = null) {
    const C = cells[cell] ?? cells.centre;
    if (rib?.[3]) {   // (the profile walked again in vRep even steps along its length: one cell a ring, mirrored)
      const len = [0]; for (let i = 1; i < prof.length; i++) len.push(len[i - 1] + Math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]));
      prof = Array.from({ length: rib[3] + 1 }, (_, j) => { const L = len.at(-1) * j / rib[3]; let i = 1; while (i < prof.length - 1 && len[i] < L) i++;
        const t = (L - len[i - 1]) / (len[i] - len[i - 1] || 1); return [prof[i - 1][0] + (prof[i][0] - prof[i - 1][0]) * t, prof[i - 1][1] + (prof[i][1] - prof[i - 1][1]) * t]; });
    }
    put(M, (vert) => {
      const base = G.p.length / 3;
      prof.forEach(([rr, y], i) => {
        const [r1, y1] = prof[Math.min(prof.length - 1, i + 1)], [r0, y0] = prof[Math.max(0, i - 1)];
        const dr = r1 - r0, dy = y1 - y0, l = Math.hypot(dr, dy) || 1;   // (the normal: square to the profile)
        for (let k = 0; k <= sides; k++) {
          const a = k / sides * TAU, c = Math.cos(a), s = Math.sin(a), q = rib ? 1 - rib[1] * (.5 - .5 * Math.cos(rib[0] * a)) : 1;
          const tri = (x) => { const f = x % 2; return f > 1 ? 2 - f : f; };   // (0 1 0 1 ...: mirrored, no seam)
          vert([c * rr * q, y, s * rr * q], [c * dy / l, -dr / l, s * dy / l], rib?.[2] ? uvIn(C, tri(k / sides * rib[2]), i % 2) : uvIn(C, k / sides, i / (prof.length - 1)));
        }
      });
      for (let i = 0; i < prof.length - 1; i++) for (let k = 0; k < sides; k++) {
        const q = base + i * (sides + 1) + k, s = q + sides + 1;
        G.ix.push(q, q + 1, s + 1, q, s + 1, s);
      }
    });
  }
  // the bloom's parts, in its frame M (its face up +y)
  const bloomParts = (M) => ({
    whorl({ n, r0, L, W, cup, curl = 0, cupped = 0, twist = 0, rows = 2, cols = 1, cell, phase = 0 }) {
      const ph = phase + r() * 360 / n;
      for (let i = 0; i < n; i++) {
        const yaw = (ph + i * 360 / n + (r() - .5) * 360 / n * .35) * DEG, k = 1 + (r() - .5) * .22;
        const Mi = M.clone().multiply(new THREE.Matrix4().makeRotationY(-yaw)).multiply(new THREE.Matrix4().makeTranslation(r0, 0, 0));
        blade(Mi, { L: L * k, W: W * (1 + (r() - .5) * .16), cup: cup + (r() - .5) * 10, curl: curl + (r() - .5) * 14, cupped, twist: twist + (r() - .5) * 12, rows, cols, cell });
      }
    },
    // a FAN of n blades over `spread` degrees round `yaw` (0: the frame's +x), r0 out from the axis -- a crest of them
    // standing one way, not a whorl round it (a bird of paradise's beak, its orange sepals and blue arrow)
    fan({ n, spread = 0, yaw = 0, r0 = 0, y0 = 0, L, W, cup, curl = 0, cupped = 0, twist = 0, rows = 2, cols = 1, cell }) {
      for (let i = 0; i < n; i++) {
        const a = (yaw + (n > 1 ? (i / (n - 1) - .5) * spread : 0) + (r() - .5) * 6) * DEG, k = 1 + (r() - .5) * .15;
        const Mi = M.clone().multiply(new THREE.Matrix4().makeRotationY(-a)).multiply(new THREE.Matrix4().makeTranslation(r0, y0, 0));
        blade(Mi, { L: L * k, W: W * (1 + (r() - .5) * .12), cup: cup + (r() - .5) * 8, curl: curl + (r() - .5) * 8, cupped, twist: twist + (r() - .5) * 8, rows, cols, cell });
      }
    },
    // a TUBE up the bloom's axis: a lathe of profile prof [[radius, y], ...] from its foot, open at the top unless it
    // ends at radius 0 (a pitcher plant's trumpet), `cell` wrapped round it
    tube(prof, cell = "petal", sides = 8, rib = null) { lathe(M, prof, cell, sides, rib); },
    // a centre: a low dome, the centre's cell laid over it from above
    dome(R, h, sides = 8) {
      const C = cells.centre, prof = [[0, h], [R * .55, h * .85], [R, h * .3], [R * .96, 0]];
      put(M, (vert) => {
        const base = G.p.length / 3;
        vert([0, h, 0], [0, 1, 0], uvIn(C, .5, .5));
        for (let i = 1; i < prof.length; i++) for (let k = 0; k < sides; k++) {
          const a = k / sides * TAU, [rr, y] = prof[i], x = Math.cos(a) * rr, z = Math.sin(a) * rr;
          const ny = i === prof.length - 1 ? .2 : 1 - i * .25;
          vert([x, y, z], [Math.cos(a) * (1 - ny), ny, Math.sin(a) * (1 - ny)], uvIn(C, .5 + x / R * .48, .5 + z / R * .48));
        }
        for (let k = 0; k < sides; k++) G.ix.push(base, base + 1 + (k + 1) % sides, base + 1 + k);
        for (let i = 1; i < prof.length - 1; i++) for (let k = 0; k < sides; k++) {
          const a = base + 1 + (i - 1) * sides, b = a + sides, k1 = (k + 1) % sides;
          G.ix.push(a + k, a + k1, b + k1, a + k, b + k1, b + k);
        }
      });
    },
    // a BALL on the bloom's axis, R round, `squash` its height to its width (a dandelion's clock, a clover's head): a
    // lathe of `cell` (the kind's `seed` paint, or its centre), the cell wrapped round it foot to top
    ball(R, { cell = "centre", squash = 1, sides = 8, rings = 5, rib = null } = {}) {
      const prof = Array.from({ length: rings + 1 }, (_, i) => { const a = Math.PI * (i / rings - .5); return [Math.cos(a) * R, (Math.sin(a) + 1) * R * squash]; });
      lathe(M, prof, cell, sides, rib);
    },
    // a ROD up the bloom's axis, L long and R thick, rounded at its tip (a peace lily's spadix)
    rod(L, R, { cell = "centre", sides = 6 } = {}) {
      lathe(M, [[R * .8, 0], [R, L * .3], [R, L * .8], [R * .7, L * .95], [0, L]], cell, sides);
    },
    // a compound UMBEL (2026-12-21: a hogweed's, a wild carrot's, a fennel's): `rays` stalks from the bloom's foot, spread on a
    // sunflower spiral out to R, their tips at height H on a flat top (dome > 0: domed by that share of R; < 0 dished),
    // each ending in an UMBELLET -- a little flat cap `ur` across of `cell` painted from above (paintCentre "umbel":
    // the tiny florets), facing up; `eye`: one dark floret in the middle (a wild carrot's), as a tiny ball of petal2
    umbel({ rays, R, H, dome = .05, ur, cell = "centre", sides = 6, rr = .0007, eye = 0 }) {
      const k = M.getMaxScaleOnAxis(), ph = r() * TAU, at = (x, y, z) => new THREE.Vector3(x, y, z).applyMatrix4(M).toArray();
      for (let i = 0; i < rays; i++) {
        const q = Math.sqrt((i + .5) / rays), a = ph + i * 2.39996 + (r() - .5) * .3, rho = R * q * (.92 + .16 * r());
        const x = Math.cos(a) * rho, z = Math.sin(a) * rho, y = H * (.96 + .08 * r()) + dome * R * (1 - q * q);
        tube(at(0, 0, 0), at(x * .45, y * .7, z * .45), at(x, y, z), rr * k, 2, 3);
        const u = ur * (.85 + .3 * r()) * (1.15 - .3 * (1 - q)), C = cells[cell] ?? cells.centre, Mi = M.clone().multiply(new THREE.Matrix4().makeTranslation(x, y, z)), b = r() * TAU;
        put(Mi, (vert) => {   // (a low cap: a fan of `sides` triangles from its raised middle, the cell laid over it from above)
          const base = G.p.length / 3;
          vert([0, u * .3, 0], [0, 1, 0], uvIn(C, .5, .5));
          for (let j = 0; j < sides; j++) { const c = Math.cos(b + j / sides * TAU), sn = Math.sin(b + j / sides * TAU);
            vert([c * u, 0, sn * u], [c * .5, .85, sn * .5], uvIn(C, .5 + c * .48, .5 + sn * .48)); }
          for (let j = 0; j < sides; j++) G.ix.push(base, base + 1 + (j + 1) % sides, base + 1 + j);
        });
      }
      if (eye) lathe(M.clone().multiply(new THREE.Matrix4().makeTranslation(0, H + dome * R + eye * .2, 0)), [[eye * .6, -eye * .5], [eye, 0], [0, eye * .7]], "petal2", 5);
    },
    // stamens standing out of a trumpet: thin blades of the centre's cell
    stamens(n, L, spread) {
      for (let i = 0; i < n; i++) {
        const a = (i / n * 360 + r() * 30) * DEG;
        blade(M.clone().multiply(new THREE.Matrix4().makeRotationY(-a)), { L, W: .004, cup: 90 - Math.atan2(spread, L) / DEG + (r() - .5) * 8, curl: -15, rows: 1, cols: 1, cell: "centre", flat: true });
      }
    },
  });
  return {
    // the main stem, from the foot: height h, its top bent off by `bend` (in a random direction, or the given yaw),
    // `nod` its top's droop (0 straight, 1 over to the side); returns the stem: .at(t) a point on it, .tip, .dir
    stem(h, bend, rr, nod = 0, yaw = r() * 360) {
      const a = yaw * DEG, dx = Math.cos(a), dz = Math.sin(a);
      const A = [0, 0, 0], B = [dx * bend * .3, h * .6, dz * bend * .3], C = [dx * (bend + nod * h * .25), h * (1 - nod * .2), dz * (bend + nod * h * .25)];
      tube(A, B, C, rr, h > .8 ? 6 : 4, h > .8 ? 5 : 4);
      G.top = Math.max(G.top, C[1]);   // (a leafy kind with no bloom -- the ZZ plant -- has its top too: where a butterfly sits)
      return { at: (t) => bez(A, B, C, t), tip: C, dir: bezD(A, B, C, 1), h };
    },
    // a stem along any curve: from A through B's pull to C (a vine trailing over a pot's rim and down its side)
    curve(A, B, C, rr, segs = 5) {
      tube(A, B, C, rr, segs, 4);
      G.top = Math.max(G.top, bez(A, B, C, .5)[1], C[1]);
      return { at: (t) => bez(A, B, C, t), tip: C, dir: bezD(A, B, C, 1) };
    },
    // THE POT a potted kind stands in (its look's `pot`: r its rim's radius, h its height, colour a list): a lathe of
    // its own cell -- a foot, a wall flaring up, a thick rolled rim, the inside down to the soil -- and the soil, the
    // plant's foot at the soil (y = 0: the plant is lifted onto it)
    pot(spec) {
      const shape = potShape(spec), { soil, outer, inner } = shape, R = inner[1][0], M0 = new THREE.Matrix4();   // (drawn before the lift: from the floor up)
      lathe(M0, [...outer, ...inner], "pot", 14);
      lathe(M0, [[R, soil], [R * .55, soil + .004], [0, soil + .006]], "soil", 10);
      G.pot = { ...shape, from: G.ix.length };
      return soil;
    },
    // a side stem from the main one's point at t, to `to` (relative to the foot)
    branch(stem, t, to, rr) {
      const A = stem.at(t), C = [A[0] + to[0], to[1], A[2] + to[2]], B = [A[0] + to[0] * .3, (A[1] + C[1]) / 2 + .03, A[2] + to[2] * .3];
      tube(A, B, C, rr, 3, 4);
      return { at: (s) => bez(A, B, C, s), tip: C, dir: bezD(A, B, C, 1) };
    },
    // a leaf from point p, turned to yaw (degrees), rising at cup and bending by curl, L long and W wide
    // (cupped: how far its sides rise -- a succulent's channelled leaf; rows: along it, more for a long arching one)
    // (exact: no wander in its length, yaw, rise, bend or twist -- its tip where the caller reckons it: a flytrap's stalk, the trap on it)
    leaf(p, yaw, cup, curl, L, W, { cols = 1, flat = false, stalk = 0, cupped = flat ? .05 : .25, rows = L > .15 ? 4 : 3, exact = false } = {}) {
      const k = 1 + (r() - .5) * .2, e = exact ? 0 : 1;
      const M = new THREE.Matrix4().makeTranslation(...p).multiply(new THREE.Matrix4().makeRotationY(-(yaw + (r() - .5) * 20 * e) * DEG));
      if (stalk) M.multiply(new THREE.Matrix4().makeTranslation(stalk, -stalk * .2, 0));
      const kk = exact ? 1 : k;
      const look = { L: L * 1.4 * kk, W: W * 1.5 * kk, cup: cup + (r() - .5) * 12 * e, curl: curl + (r() - .5) * 20 * e, cupped, twist: (r() - .5) * 30 * e, rows, cols, cell: "leaf", flat };
      overRim((lift) => blade(M, { ...look, cup: look.cup + lift }));
    },
    // a STRAP leaf lying out over the ground from p (a welwitschia's): turned to yaw, L long and W wide, rising at `cup`
    // and bending by `curl`; its base whole for `whole` of its length, then torn into `split` ribbons fanning apart over
    // `fray` degrees, each curling and twisting its own way (the leaf's cell along each: its tip, `tip`, dry)
    strap(p, yaw, L, W, { split = 1, fray = 12, whole = .3, cup = 4, curl = -6, rows = 4 } = {}) {
      const M = new THREE.Matrix4().makeTranslation(...p).multiply(new THREE.Matrix4().makeRotationY(-(yaw + (r() - .5) * 10) * DEG));
      blade(M, { L: L * whole, W, cup, curl: 0, cupped: .08, rows: 1, cols: 2, cell: "leaf" });
      const x0 = L * whole * Math.cos(cup * DEG) * .97, y0 = L * whole * Math.sin(cup * DEG);
      for (let i = 0; i < split; i++) {
        const u = split > 1 ? i / (split - 1) - .5 : 0;
        const Mi = M.clone().multiply(new THREE.Matrix4().makeTranslation(x0, y0, u * W * .9)).multiply(new THREE.Matrix4().makeRotationY(-(u * fray + (r() - .5) * 6) * DEG));
        blade(Mi, { L: L * (1 - whole) * (.75 + .45 * r()), W: W / split * 1.35, cup: cup * .4, curl: curl + (r() - .5) * 22, cupped: .1, twist: (r() - .5) * 80, rows, cols: 1, cell: "leaf" });
      }
      G.top = Math.max(G.top, p[1] + .05);
    },
    // a WHORL of n fine needle-blades out of a stem at share t (a horsetail's), L long, rising `cup` degrees and
    // curling down by `curl`; thin strips of the leaf's cell
    whorlAt(stem, t, n, L, { cup = 30, curl = -20, W = .003 } = {}) {
      const p = stem.at(t), ph = r() * 360;
      for (let i = 0; i < n; i++) {
        const M = new THREE.Matrix4().makeTranslation(...p).multiply(new THREE.Matrix4().makeRotationY(-(ph + i * 360 / n + (r() - .5) * 15) * DEG));
        blade(M, { L: L * (.85 + .3 * r()), W, cup: cup + (r() - .5) * 10, curl: curl + (r() - .5) * 10, rows: 2, cols: 1, cell: "leaf", flat: true });
      }
    },
    // a HINGED TRAP (2026-12-21: a Venus flytrap's): two lobes of the petal's cell either side of a midrib from p along
    // `dir`, L from the hinge to the rim and W along it, each standing `open` degrees off the other's plane -- a V of
    // jaws -- and curling in by `curl`; the midrib's frame is turned so the jaws open toward the sky
    trap(p, dir, L, W, { open = 50, curl = 20, cell = "petal" } = {}) {
      const z = new THREE.Vector3(...dir).normalize(), up = new THREE.Vector3(0, 1, 0);
      const y = up.clone().sub(z.clone().multiplyScalar(up.dot(z))).normalize(), x = y.clone().cross(z);
      const F = new THREE.Matrix4().makeBasis(x, y, z).setPosition(...p), a = 90 - open / 2;
      for (const yaw of [0, 180]) {
        const Mi = F.clone().multiply(new THREE.Matrix4().makeRotationY(yaw * DEG));
        blade(Mi, { L: L * (.92 + .16 * r()), W, cup: a + (r() - .5) * 8, curl: curl + (r() - .5) * 8, cupped: .15, rows: 2, cols: 2, cell });
      }
      G.top = Math.max(G.top, p[1] + L);
    },
    // a giant PAD with an upturned RIM (a Victoria water lily's): flat on the water at p, R across, its edge turned
    // straight up `rim` metres -- a polar grid of the pad's cell (paintPad: the rim's colour at its edge, so the wall is
    // the underside's red); veined from the middle
    rimPad(p, R, rim) {
      // (rings: radius, height, where in the painted disc it reads (the red edge from .95 out), its normal -- up, in, out;
      //  the flat pad, its lip's green inner wall, the lip's top and the red outer wall down to the water: one piece)
      const C = cells.leaf, sides = 20, w = Math.min(.06, rim * .6) / R;
      const rings = [[0, 0, 0, 0], [.45, 0, .45, 0], [.8, 0, .8, 0], [1 - w, 0, .9, 0], [1 - w, rim, .9, -1], [1 - w * .4, rim * 1.08, .975, 0], [1, rim, .985, 1], [1, 0, .985, 1]];
      put(new THREE.Matrix4().makeTranslation(...p).multiply(new THREE.Matrix4().makeRotationY(r() * TAU)), (vert) => {
        const base = G.p.length / 3;
        rings.forEach(([q, y, uq, nr]) => { for (let k = 0; k <= sides; k++) {
          const a = k / sides * TAU, c = Math.cos(a), sn = Math.sin(a);
          vert([c * q * R, y, sn * q * R], nr ? [c * nr, .25, sn * nr] : [0, 1, 0], uvIn(C, .5 + c * uq * .5, .5 + sn * uq * .5));
        } });
        for (let i = 0; i < rings.length - 1; i++) for (let k = 0; k < sides; k++) {
          const q = base + i * (sides + 1) + k, t = q + sides + 1;
          G.ix.push(q, t + 1, q + 1, q, t, t + 1);
        }
      });
      G.top = Math.max(G.top, p[1] + rim);
    },
    // a woody MOUND at the foot (a welwitschia's crown, a cycad's stump): R across, h high, its top dished, of `cell`
    mound(R, h, cell = "seed") {
      lathe(new THREE.Matrix4(), [[R * .9, -.02], [R, h * .5], [R * .96, h], [R * .8, h * .92], [R * .3, h * .8], [0, h * .82]], cell, 12);
      G.top = Math.max(G.top, h);
    },
    // a round PAD (a water lily's, a lotus's) centred on p, R across its middle, face up -- tipped by `tilt` degrees,
    // its rim raised by `cup` metres (a lotus's bowl) -- a grid of the leaf's cell, painted a disc (paintPad)
    pad(p, R, { cup = 0, tilt = 0 } = {}) {
      const n = 4, M = frameAt(p, [Math.sin(tilt * DEG) * Math.cos(r() * TAU), Math.cos(tilt * DEG), Math.sin(tilt * DEG) * .3], r() * TAU), C = cells.leaf;
      put(M, (vert) => {
        const base = G.p.length / 3;
        for (let i = 0; i <= n; i++) for (let j = 0; j <= n; j++) {
          const x = (i / n * 2 - 1) * R, z = (j / n * 2 - 1) * R, q = (x * x + z * z) / (R * R);
          vert([x, cup * q, z], [-2 * cup * x / (R * R), 1, -2 * cup * z / (R * R)], uvIn(C, i / n, j / n));
        }
        for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const a = base + i * (n + 1) + j, b = a + n + 1; G.ix.push(a, a + 1, b + 1, a, b + 1, b); }
      });
      G.top = Math.max(G.top, p[1]);
    },
    // a bloom on a stem's tip, tilted off its stem by `tilt` degrees (a random way), built by fn(B) in its own frame
    bloom(stem, tilt, fn, scale = 1) {
      const d = new THREE.Vector3(...stem.dir), a = r() * TAU;
      const off = new THREE.Vector3(Math.cos(a), 0, Math.sin(a)).cross(d).normalize();
      d.applyAxisAngle(off.lengthSq() > 1e-6 ? off : new THREE.Vector3(1, 0, 0), tilt * DEG);
      fn(bloomParts(frameAt(stem.tip, d.toArray(), r() * TAU, BLOOM * scale)));
      G.top = Math.max(G.top, stem.tip[1]);
    },
    // a bloom hanging off point p on a short stalk `off`, its face turned `angle` degrees from up (180: straight down)
    hang(p, off, angle, fn, scale = 1) {
      const q = [p[0] + off[0], p[1] + off[1], p[2] + off[2]], o = new THREE.Vector3(off[0], 0, off[2]);
      if (o.lengthSq() < 1e-12) o.set(1, 0, 0);   // (straight up or down off its stalk: turned over some way -- the cyclamen's had not turned at all, its petals hanging)
      o.normalize();
      const d = new THREE.Vector3(0, 1, 0).applyAxisAngle(new THREE.Vector3(0, 1, 0).cross(o).normalize(), angle * DEG);
      tube(p, [(p[0] + q[0]) / 2, Math.max(p[1], q[1]) + .004, (p[2] + q[2]) / 2], q, .0007, 1, 3);
      fn(bloomParts(frameAt(q, d.toArray(), r() * TAU, BLOOM * scale)));
      G.top = Math.max(G.top, q[1]);
    },
    // a spike of florets on a stem's tip: two crossed quads of the spike's cell, len long and w wide
    spike(stem, len, w) {
      const M = frameAt(stem.tip, stem.dir, r() * TAU, BLOOM * .8);
      for (const a of [0, 90]) put(M.clone().multiply(new THREE.Matrix4().makeRotationY(a * DEG)), (vert) => {
        const base = G.p.length / 3, C = cells.spike;
        for (const [x, y, u, t] of [[-w / 2, -len * .1, 0, 0], [w / 2, -len * .1, 1, 0], [w / 2, len, 1, 1], [-w / 2, len, 0, 1]]) vert([x, y, 0], [0, 0, 1], uvIn(C, u, t));
        G.ix.push(base, base + 1, base + 2, base, base + 2, base + 3);
      });
      G.top = Math.max(G.top, stem.tip[1] + len * BLOOM * .8);
    },
  };
}

const geos = new Map();
// a plant of `kind` (FLOWER_KINDS), its `variant` (0, 1, ...: its colouring and growth) -- made once, then shared
export function flowerGeometry(kind, variant = 0) {
  const key = kind + "|" + variant;
  if (!geos.has(key)) {
    const K = KINDS[kind], { cells } = atlas(), G = new Mesh();
    const own = (name) => cells.get(kind + "|" + (variant % VARIANTS) + "|" + name) ?? cells.get(kind + "|" + name);
    const named = new Proxy({}, { get: (_, name) => name === "stem" || name === "soil" ? cells.get(name) : own(name) });
    const P = plantParts(G, rng(KIND_SEED(kind) + variant * 7919), named);
    if (K.pot) G.soil = G.lift = P.pot(K.pot);   // (a potted kind: its pot first, the plant grown onto the soil in it)
    K.grow(P, rng(KIND_SEED(kind) * 3 + variant * 31), variant);
    geos.set(key, G.geometry());
  }
  return geos.get(key);
}
const KIND_SEED = (kind) => [...kind].reduce((a, c) => (a * 31 + c.charCodeAt(0)) | 0, 7);
const VARIANTS = 2;   // (colourings painted a kind: a variant beyond takes these in turn, grown anew)

// ---- THE ATLAS ------------------------------------------------------------------------------------------------------
const CELL = 128, COLS = 16;
let ATLAS = null;
function atlas() {
  if (ATLAS) return ATLAS;
  const jobs = [["stem", (g, r) => paintStem(g, r)], ["soil", (g, r) => paintSoil(g, r)]];
  for (const [kind, K] of Object.entries(KINDS)) {
    if (K.leaf) jobs.push([kind + "|leaf", (g, r) => paintLeaf(g, r, K.leaf)]);
    for (let v = 0; v < VARIANTS; v++) {
      const p = (name) => kind + "|" + v + "|" + name;
      if (K.petal) jobs.push([p("petal"), (g, r) => paintPetal(g, r, K.petal, v)]);
      if (K.petal2) jobs.push([p("petal2"), (g, r) => paintPetal(g, r, K.petal2, v)]);
      if (K.centre) jobs.push([p("centre"), (g, r) => paintCentre(g, r, K.centre, v)]);
      if (K.spike) jobs.push([p("spike"), (g, r) => paintSpike(g, r, K.spike, v)]);
      if (K.seed) jobs.push([p("seed"), (g, r) => paintCentre(g, r, K.seed, v)]);
      if (K.pot) jobs.push([p("pot"), (g, r) => paintPot(g, r, K.pot, v)]);
    }
  }
  const rows = Math.ceil(jobs.length / COLS), W = COLS * CELL, H = 2 ** Math.ceil(Math.log2(rows * CELL));
  const cv = document.createElement("canvas"); cv.width = W; cv.height = H;
  const g = cv.getContext("2d", { willReadFrequently: true }), cells = new Map(), m = 3 / CELL;
  jobs.forEach(([name, paint], i) => {
    const cx = (i % COLS) * CELL, cy = Math.floor(i / COLS) * CELL;
    g.save(); g.translate(cx, cy); g.beginPath(); g.rect(0, 0, CELL, CELL); g.clip();
    paint(g, rng(KIND_SEED(name)));
    g.restore();
    // (uv: u across the cell, v from its foot -- the canvas's lower edge -- to its top; the image goes up unflipped,
    //  row 0 at v = 0, so a cell's foot is its larger canvas y)
    cells.set(name, [cx / W + m * CELL / W, (cy + CELL) / H - m * CELL / H, (CELL / W) * (1 - 2 * m), -(CELL / H) * (1 - 2 * m)]);
  });
  const img = g.getImageData(0, 0, W, H), data = bleed(img.data, W, H, 6);
  const tex = new THREE.DataTexture(new Uint8Array(data.buffer), W, H, THREE.RGBAFormat);
  tex.colorSpace = THREE.SRGBColorSpace; tex.generateMipmaps = true;
  tex.minFilter = THREE.LinearMipmapLinearFilter; tex.magFilter = THREE.LinearFilter; tex.anisotropy = 4;
  tex.needsUpdate = true;
  cv.width = cv.height = 0;   // (its pixels are in the texture now: the canvas's own, ~8 MB outside the JS heap, let go -- 2026-12-02)
  return ATLAS = { tex: gpuOnly(tex), cells };
}

// ---- THE PAINTING (each into a CELL square, its foot at the bottom: y = CELL the base of a petal or leaf) -----------
const hex = (c) => { const n = parseInt(c.slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255]; };
const css = ([r, g, b], a = 1) => `rgba(${r | 0},${g | 0},${b | 0},${a})`;
const shade = (c, k) => c.map((x) => Math.max(0, Math.min(255, k > 1 ? x + (255 - x) * (k - 1) : x * k)));
const M = 3;   // (the margin kept clear round a cell's painting: the uv rectangle's inset)
// the outline of a blade of `shape`, its base at the cell's foot and its tip at the top; ragged: an edge's wobble
function outline(g, shape, r, { ragged = 0 } = {}) {
  const S = CELL - 2 * M, half = S / 2, cx = CELL / 2, N = 48, left = [], right = [];
  const wob = Array.from({ length: N + 1 }, () => 1 + (r() - .5) * ragged);
  const base = shape === "needle" || shape === "sword" || shape === "strap" ? "strap" : shape === "toothed" || shape === "cut" || shape === "spiny" ? "lance" : shape === "lobed" ? "pointed" : shape === "frill" ? "spoon" : shape;
  for (let i = 0; i <= N; i++) {
    const s = i / N;
    let w = widthAt(base, s);
    if (shape === "needle") w = .5 * (1 - s * .7);
    if (shape === "sword") w = s < .85 ? .9 : .9 * Math.sqrt(Math.max(0, 1 - (s - .85) / .15));
    if (shape === "heart" && s < .2) w = Math.max(w, .55 + s * 2);   // (a heart-shaped leaf's lobes at its base)
    if (shape === "toothed") w *= 1 - .12 * Math.max(0, Math.sin(s * Math.PI * 14));
    if (shape === "cut") w *= .45 + .55 * Math.abs(Math.sin(s * Math.PI * 3.5 + .3));
    if (shape === "trap") w = s < .8 ? .86 * Math.sqrt(Math.max(0, 1 - (s / .8) ** 2)) : 0;   // (a flytrap's lobe: a half disc on its hinge, room past its rim for the cilia)
    if (shape === "spiny") w *= .3 + .7 * Math.pow(Math.abs(Math.sin(s * Math.PI * 4.5 + .4)), .45);   // (a thistle's leaf: deep pointed lobes, each tipped with a spine -- paintLeaf)
    if (shape === "lobed") w *= (.32 + .68 * Math.pow(Math.abs(Math.sin(s * Math.PI * 5.5 + .2)), .6)) * (1 - .1 * Math.max(0, Math.sin(s * Math.PI * 30)));   // (an acanthus's: deep lobes, each toothed)
    w = Math.max(0, w) * half * wob[i];
    const y = CELL - M - s * S;
    left.push([cx - w, y]); right.push([cx + w, y]);
  }
  g.beginPath();
  left.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y));
  if (shape === "fringed") {   // (a cornflower floret's tip: teeth)
    const [lx, ly] = left[N], [rx] = right[N];
    for (let k = 0; k <= 6; k++) g.lineTo(lx + (rx - lx) * k / 6, ly + (k % 2 ? 14 : 0));
  }
  if (shape === "frill") {   // (a carnation's petal: a wedge, its broad end cut into fine ragged teeth -- 2026-12-21)
    const [lx, ly] = left[N], [rx] = right[N];
    for (let k = 0; k <= 16; k++) g.lineTo(lx + (rx - lx) * k / 16, ly + (k % 2 ? 10 + 6 * r() : r() * 3));
  }
  if (shape === "heart") g.lineTo(cx, M + S * .08);   // (a notch)
  for (let i = N; i >= 0; i--) g.lineTo(...right[i]);
  g.closePath();
}
function paintPetal(g, r, P, v) {
  const base = hex(pick(P.colour, v)), tip = P.tip ? hex(pick(P.tip, v)) : shade(base, 1.12);
  const edge = (r() * 1e9) | 0, ragged = P.crumple ? .08 : .03;   // (the outline's wobble: the same for its fill and its rim)
  outline(g, P.shape, rng(edge), { ragged });
  g.save(); g.clip();
  const grd = g.createLinearGradient(0, CELL, 0, 0);
  grd.addColorStop(0, css(shade(base, .82))); grd.addColorStop(.5, css(base)); grd.addColorStop(1, css(tip));
  g.fillStyle = grd; g.fillRect(0, 0, CELL, CELL);
  if (P.throat) {   // (the throat: its own colour from the base, fading out; or the base colour paled (null))
    const [share, col] = P.throat, c = col ? hex(col) : shade(base, 1.35), t = g.createLinearGradient(0, CELL, 0, CELL - CELL * share * 1.4);
    t.addColorStop(0, css(c)); t.addColorStop(.65, css(c, .9)); t.addColorStop(1, css(c, 0));
    g.fillStyle = t; g.fillRect(0, 0, CELL, CELL);
  }
  if (P.throatPale) {   // (a foxglove's lip: pale inside its mouth, where the spots are)
    const t = g.createLinearGradient(0, CELL * .25, 0, CELL * .75);
    t.addColorStop(0, css(shade(base, 1.6), 0)); t.addColorStop(.5, css(shade(base, 1.6), .85)); t.addColorStop(1, css(shade(base, 1.6), 0));
    g.fillStyle = t; g.fillRect(0, 0, CELL, CELL);
  }
  // veins: fanning from the base, or a midrib with its branches
  g.strokeStyle = P.veinC ?? "rgba(0,0,0,.12)"; g.lineWidth = 1;
  if (P.veins === "fan") for (let i = 0; i < 13; i++) {
    const a = (i / 12 - .5) * 1.5;
    g.beginPath(); g.moveTo(CELL / 2, CELL - M);
    g.quadraticCurveTo(CELL / 2 + Math.sin(a) * CELL * .25, CELL * .55, CELL / 2 + Math.sin(a) * CELL * .55 + (r() - .5) * 6, M + r() * 10); g.stroke();
  } else if (P.veins === "mid") {
    g.lineWidth = 1.6; g.beginPath(); g.moveTo(CELL / 2, CELL - M); g.lineTo(CELL / 2, M + 6); g.stroke(); g.lineWidth = .8;
    for (let i = 1; i < 7; i++) { const y = CELL - M - i * CELL / 8; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(CELL / 2, y); g.quadraticCurveTo(CELL / 2 + s * 14, y - 10, CELL / 2 + s * 40, y - 26); g.stroke(); } }
  }
  if (P.crumple) for (let i = 0; i < 16; i++) {   // (a poppy's crumpled silk: light and dark creases)
    g.strokeStyle = r() < .5 ? "rgba(255,200,180,.16)" : "rgba(60,0,0,.16)"; g.lineWidth = 1 + r() * 2;
    const x = r() * CELL; g.beginPath(); g.moveTo(x, CELL); g.bezierCurveTo(x + (r() - .5) * 40, CELL * .6, x + (r() - .5) * 40, CELL * .3, x + (r() - .5) * 30, 0); g.stroke();
  }
  if (P.spots) {   // (spots inside the throat: a foxglove's ringed in white, a lily's plain)
    const c = hex(P.spots);
    for (let i = 0; i < 22; i++) {
      const s = .2 + r() * .45, y = CELL - M - s * (CELL - 2 * M), x = CELL / 2 + (r() - .5) * CELL * .55 * widthAt(P.shape, s), rad = 1.5 + r() * 2.2;
      if (P.throatPale) { g.fillStyle = "rgba(255,250,255,.85)"; g.beginPath(); g.arc(x, y, rad + 1.3, 0, TAU); g.fill(); }
      g.fillStyle = css(c, .9); g.beginPath(); g.arc(x, y, rad, 0, TAU); g.fill();
    }
  }
  if (P.blotch) {   // (a pansy's face: a dark blotch from the base, its rays running out along the veins)
    const c = hex(P.blotch), b = g.createRadialGradient(CELL / 2, CELL, 4, CELL / 2, CELL, CELL * .55);
    b.addColorStop(0, css(c, .95)); b.addColorStop(.6, css(c, .8)); b.addColorStop(1, css(c, 0));
    g.fillStyle = b; g.fillRect(0, 0, CELL, CELL);
    g.strokeStyle = css(c, .8); g.lineWidth = 1.4;
    for (let i = 0; i < 9; i++) { const a = (i / 8 - .5) * 1.3; g.beginPath(); g.moveTo(CELL / 2, CELL - M); g.lineTo(CELL / 2 + Math.sin(a) * CELL * .5, CELL - M - Math.cos(a) * CELL * .62); g.stroke(); }
  }
  if (P.warts) {   // (a rafflesia's lobes: raised pale warts all over them, crowded and irregular)
    const c = hex(P.warts);
    for (let i = 0; i < 70; i++) { const x = r() * CELL, y = r() * CELL, rad = 2 + r() * 5;
      g.fillStyle = "rgba(60,10,0,.3)"; g.beginPath(); g.ellipse(x + 1, y + 1.2, rad, rad * .8, r() * 3, 0, TAU); g.fill();
      g.fillStyle = css(shade(c, .85 + .3 * r()), .9); g.beginPath(); g.ellipse(x, y, rad, rad * .8, r() * 3, 0, TAU); g.fill(); }
  }
  if (P.beard) {   // (an iris's fall: a yellow beard of hairs down its middle)
    for (let i = 0; i < 60; i++) { const y = CELL - M - r() * CELL * .45; g.fillStyle = r() < .5 ? "rgba(255,210,60,.9)" : "rgba(255,240,150,.8)"; g.fillRect(CELL / 2 + (r() - .5) * 10, y, 2, 3); }
  }
  if (P.sheen) {   // (a glossy petal: a soft highlight up its middle)
    const s = g.createRadialGradient(CELL / 2, CELL * .45, 2, CELL / 2, CELL * .45, CELL * .4);
    s.addColorStop(0, "rgba(255,255,255,.22)"); s.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = s; g.fillRect(0, 0, CELL, CELL);
  }
  for (let i = 0; i < 40; i++) {   // (mottling: no petal flat)
    g.fillStyle = r() < .5 ? "rgba(255,255,255,.05)" : "rgba(0,0,0,.05)";
    g.beginPath(); g.arc(r() * CELL, r() * CELL, 2 + r() * 6, 0, TAU); g.fill();
  }
  g.restore();
  // the edge: a little darker (or paler, `edge`), as a petal's rim catches the light
  outline(g, P.shape, rng(edge), { ragged }); g.save(); g.clip();
  g.strokeStyle = P.edge ? css(shade(base, 1 + P.edge), .6) : css(shade(base, .7), .5); g.lineWidth = 3; g.stroke();
  g.restore();
  if (P.cilia) {   // (a flytrap's lobe: stiff bristles out of its rim, square to it -- the teeth that close like fingers)
    const c = hex(P.cilia), S = CELL - 2 * M, half = S / 2, cx = CELL / 2;
    g.lineWidth = 1.6; g.lineCap = "round";
    for (let i = 0; i < 26; i++) {
      const t = (i + .5) / 26, a = (t - .5) * Math.PI * .96, x = cx + Math.sin(a) * half * .86, y = CELL - M - Math.cos(a) * S * .8;
      g.strokeStyle = css(shade(c, .85 + .3 * r())); g.beginPath(); g.moveTo(x - Math.sin(a) * 3, y + Math.cos(a) * 3);
      g.lineTo(x + Math.sin(a) * 15 * (.8 + .3 * r()), y - Math.cos(a) * 20 * (.8 + .3 * r())); g.stroke();
    }
  }
  if (P.triggers) {   // (and on its face three dark trigger hairs)
    g.fillStyle = P.triggers; for (const [x, y] of [[-.18, .45], [.16, .5], [0, .3]]) { g.beginPath(); g.arc(CELL / 2 + x * CELL, CELL - M - y * (CELL - 2 * M), 2.2, 0, TAU); g.fill(); }
  }
}
function paintLeaf(g, r, P) {
  if (P.shape === "pad") return paintPad(g, r, P);
  if (P.shape === "frond") return paintFrond(g, r, P);
  if (P.shape === "antler") return paintAntler(g, r, P);
  const c = hex(P.colour), edge = (r() * 1e9) | 0;
  outline(g, P.shape, rng(edge), { ragged: .02 });
  g.save(); g.clip();
  const grd = g.createLinearGradient(0, CELL, 0, 0);
  grd.addColorStop(0, css(shade(c, .72))); grd.addColorStop(.6, css(c)); grd.addColorStop(1, css(shade(c, 1.1)));
  g.fillStyle = grd; g.fillRect(0, 0, CELL, CELL);
  if (P.shape !== "needle" && P.shape !== "sword" && P.shape !== "strap") {   // (side veins, paired up the midrib)
    g.strokeStyle = css(shade(c, 1.25), .45); g.lineWidth = 1;
    for (let i = 1; i < 9; i++) { const y = CELL - M - i * CELL / 10; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(CELL / 2, y); g.quadraticCurveTo(CELL / 2 + s * 16, y - 8, CELL / 2 + s * 50, y - 22); g.stroke(); } }
  } else {   // (a strap's or a sword's veins: parallel, along it)
    g.strokeStyle = css(shade(c, .8), .35); g.lineWidth = 1;
    for (let i = -3; i <= 3; i++) { g.beginPath(); g.moveTo(CELL / 2 + i * 7, CELL); g.lineTo(CELL / 2 + i * 6, 0); g.stroke(); }
  }
  if (P.stripes) for (const [x, w, col] of P.stripes) {   // (bands along it -- x their middle, w their width, shares of
    // the half-width either side of the midrib: a spider plant's cream band, a tradescantia's two silver ones)
    const S = CELL - 2 * M, half = S / 2, cx = CELL / 2, N = 32, L = [], R = [];
    const bs = ["needle", "sword", "strap"].includes(P.shape) ? "strap" : ["toothed", "cut"].includes(P.shape) ? "lance" : P.shape === "lobed" ? "pointed" : P.shape;
    for (let i = 0; i <= N; i++) { const s = i / N, ww = widthAt(bs, s) * half, y = CELL - M - s * S; L.push([cx + (x - w / 2) * ww, y]); R.push([cx + (x + w / 2) * ww, y]); }
    g.fillStyle = col; g.beginPath(); L.forEach(([px, py], i) => i ? g.lineTo(px, py) : g.moveTo(px, py)); for (let i = N; i >= 0; i--) g.lineTo(...R[i]); g.closePath(); g.fill();
  }
  g.strokeStyle = css(shade(c, 1.4), .7); g.lineWidth = P.shape === "needle" ? 1 : 2.2;   // (the midrib)
  g.beginPath(); g.moveTo(CELL / 2, CELL); g.lineTo(CELL / 2, M + 4); g.stroke();
  if (P.glossy) { const s = g.createLinearGradient(CELL * .3, 0, CELL * .6, 0); s.addColorStop(0, "rgba(255,255,255,0)"); s.addColorStop(.5, "rgba(255,255,255,.14)"); s.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = s; g.fillRect(0, 0, CELL, CELL); }
  for (let i = 0; i < 50; i++) { g.fillStyle = r() < .5 ? "rgba(255,255,230,.05)" : "rgba(0,20,0,.07)"; g.beginPath(); g.arc(r() * CELL, r() * CELL, 2 + r() * 5, 0, TAU); g.fill(); }
  if (P.bands) {   // (a snake plant's: wavy dark bands across it, close together)
    g.strokeStyle = P.bands; g.lineWidth = 2.5;
    for (let y = CELL - M - 4; y > M; y -= 7 + r() * 4) {
      g.beginPath(); const ph = r() * TAU, a = 2 + r() * 3;
      for (let x = 0; x <= CELL; x += 4) g.lineTo(x, y + Math.sin(x * .12 + ph) * a);
      g.stroke();
    }
  }
  if (P.marble) {   // (a pothos's variegation: pale streaks swept out from the midrib along the side veins)
    g.strokeStyle = P.marble;
    for (let i = 0; i < 26; i++) {
      const y = CELL - M - r() * (CELL - 2 * M) * .9, s = r() < .5 ? -1 : 1, L = 10 + r() * 34;
      g.lineWidth = 1.5 + r() * 4; g.beginPath(); g.moveTo(CELL / 2 + s * r() * 6, y);
      g.quadraticCurveTo(CELL / 2 + s * L * .5, y - L * .2, CELL / 2 + s * L, y - L * .5 + (r() - .5) * 8); g.stroke();
    }
  }
  if (P.zone) {   // (a ring across the blade: a pelargonium's dark horseshoe, a cyclamen's silver marbling -- [colour, width])
    const [col, w] = P.zone;
    g.strokeStyle = col; g.lineWidth = w;
    g.beginPath(); g.ellipse(CELL / 2, CELL * .5, CELL * .27, CELL * .25, 0, 0, TAU); g.stroke();
  }
  if (P.tip) {   // (its tip blushed: an echeveria's pink)
    const t = g.createLinearGradient(0, CELL * .45, 0, M);
    t.addColorStop(0, "rgba(0,0,0,0)"); t.addColorStop(1, P.tip); g.fillStyle = t; g.fillRect(0, 0, CELL, CELL);
  }
  if (P.spots) {   // (an aloe's pale flecks, in bands across it)
    g.fillStyle = P.spots;
    for (let i = 0; i < 60; i++) { const y = M + r() * (CELL - 2 * M), x = CELL / 2 + (r() - .5) * 40; g.beginPath(); g.ellipse(x, y, 3 + r() * 2, 1.4, 0, 0, TAU); g.fill(); }
  }
  g.restore();
  // (its rim: darker -- or its own colour, an agave's horny margin and teeth)
  outline(g, P.shape, rng(edge), { ragged: .02 }); g.save(); g.clip(); g.strokeStyle = P.edge ?? css(shade(c, .6), .5); g.lineWidth = P.edge ? 4 : 2.5; g.stroke(); g.restore();
  if (P.holes) {   // (a monstera's: slits in from the margin between the side veins, and a row of holes along each side
    // of the midrib -- cut clean through: the cell's alpha)
    g.save(); g.globalCompositeOperation = "destination-out"; g.fillStyle = "#000";
    const S = CELL - 2 * M, half = S / 2;
    for (let i = 1; i <= P.holes; i++) {
      const s = i / (P.holes + 1) * .86 + .06, y = CELL - M - s * S, w = widthAt("heart", s) * half;
      for (const sd of [-1, 1]) {
        g.beginPath(); g.moveTo(CELL / 2 + sd * w * 1.1, y - 6); g.lineTo(CELL / 2 + sd * w * .42, y + 1); g.lineTo(CELL / 2 + sd * w * .4, y + 4); g.lineTo(CELL / 2 + sd * w * 1.1, y - 1); g.fill();
        if (s > .2 && s < .75) { g.beginPath(); g.ellipse(CELL / 2 + sd * w * .2, y + 9, 3.2, 1.6, sd * .5, 0, TAU); g.fill(); }
      }
    }
    g.restore();
  }
  if (P.shape === "spiny") {   // (a thistle's: a pale spine from every lobe's tip, and the midrib's white)
    const S = CELL - 2 * M, half = S / 2;
    g.strokeStyle = P.spines ?? "rgba(240,236,200,.95)"; g.lineWidth = 1.4; g.lineCap = "round";
    for (let k = 0; k < 5; k++) { const s = ((k + .5) / 4.5 - .4 / (Math.PI * 4.5)) , y = CELL - M - s * S; if (s > .97) continue;
      const w = widthAt("lance", s) * half; for (const sd of [-1, 1]) { g.beginPath(); g.moveTo(CELL / 2 + sd * w * .8, y); g.lineTo(CELL / 2 + sd * (w + 9), y - 8); g.stroke(); } }
  }
  if (P.spine) { g.fillStyle = P.spine; g.beginPath(); g.moveTo(CELL / 2 - 3, M + 14); g.lineTo(CELL / 2, 0); g.lineTo(CELL / 2 + 3, M + 14); g.fill(); }   // (its tip a spine)
}
// a round PAD (shape "pad"): a disc filling the cell, veins raying from its middle, a slit to it (`notch`, a water
// lily's) or none (a lotus's, its middle a pale navel), waxy (`sheen`)
function paintPad(g, r, P) {
  const c = hex(P.colour), mid = CELL / 2, R = CELL / 2 - M;
  g.save(); g.beginPath();
  if (P.notch) { g.moveTo(mid, mid); g.arc(mid, mid, R, Math.PI / 2 + .12, Math.PI / 2 - .12 + TAU); g.closePath(); } else g.arc(mid, mid, R, 0, TAU);
  const grd = g.createRadialGradient(mid, mid, 4, mid, mid, R);
  grd.addColorStop(0, css(shade(c, 1.15))); grd.addColorStop(.8, css(c)); grd.addColorStop(1, css(shade(c, .7)));
  g.fillStyle = grd; g.fill(); g.clip();
  g.strokeStyle = css(shade(c, 1.3), .4); g.lineWidth = 1.2;
  for (let i = 0; i < 22; i++) { const a = i / 22 * TAU + r() * .1; g.beginPath(); g.moveTo(mid, mid); g.quadraticCurveTo(mid + Math.cos(a + .1) * R * .5, mid + Math.sin(a + .1) * R * .5, mid + Math.cos(a) * R, mid + Math.sin(a) * R); g.stroke(); }
  for (let i = 0; i < 40; i++) { g.fillStyle = r() < .5 ? "rgba(255,255,230,.06)" : "rgba(40,20,0,.08)"; g.beginPath(); g.arc(r() * CELL, r() * CELL, 3 + r() * 6, 0, TAU); g.fill(); }
  if (P.rim) { g.strokeStyle = P.rim; g.lineWidth = 4; g.beginPath(); g.arc(mid, mid, R - 1, 0, TAU); g.stroke(); }   // (a lily pad's red rim)
  if (!P.notch) { g.fillStyle = css(shade(c, 1.45), .8); g.beginPath(); g.arc(mid, mid, 6, 0, TAU); g.fill(); }
  if (P.sheen) { const s = g.createRadialGradient(mid - R * .3, mid - R * .3, 0, mid - R * .3, mid - R * .3, R * .8); s.addColorStop(0, "rgba(220,235,240,.3)"); s.addColorStop(1, "rgba(220,235,240,0)"); g.fillStyle = s; g.fillRect(0, 0, CELL, CELL); }
  g.restore();
}
// an ANTLER (shape "antler": a staghorn fern's fertile frond): a wedge from the foot, forking in two and each fork again,
// the lobes broad straps with round ends; grey-green and felted (pale dusting), the spore patches brown under the tips
function paintAntler(g, r, P) {
  const c = hex(P.colour), S = CELL - 2 * M;
  g.lineCap = "round"; g.strokeStyle = css(c);
  const fork = (x, y, a, len, w, depth) => {
    const ex = x + Math.sin(a) * len, ey = y - Math.cos(a) * len;
    for (let i = 0; i < 6; i++) { const t0 = i / 6, t1 = (i + 1) / 6; g.lineWidth = w * (1 - .25 * t0);
      g.beginPath(); g.moveTo(x + (ex - x) * t0, y + (ey - y) * t0); g.lineTo(x + (ex - x) * t1, y + (ey - y) * t1); g.stroke(); }
    if (depth > 0) for (const sd of [-1, 1]) fork(ex, ey, a + sd * (.42 + .12 * r()), len * (.8 + .15 * r()), w * .72, depth - 1);
    else if (P.spores) { g.fillStyle = css(hex(P.spores), .85); g.beginPath(); g.ellipse(ex - Math.sin(a) * w * .6, ey + Math.cos(a) * w * .6, w * .38, w * .55, a, 0, TAU); g.fill(); g.fillStyle = css(c); }
  };
  fork(CELL / 2, CELL - M, 0, S * .36, S * .2, 2);
  g.globalCompositeOperation = "source-atop";
  for (let i = 0; i < 400; i++) { g.fillStyle = r() < .6 ? "rgba(230,235,220,.18)" : "rgba(30,50,20,.12)"; g.beginPath(); g.arc(r() * CELL, r() * CELL, 1 + r() * 2, 0, TAU); g.fill(); }
  g.globalCompositeOperation = "source-over";
}
// a FROND (shape "frond": a fern's): a rachis up the cell, leaflets in pairs off it, longest a third of the way up,
// each a little leaf of its own with a midrib; the rest of the cell clear
function paintFrond(g, r, P) {
  const c = hex(P.colour), S = CELL - 2 * M, half = S / 2, cx = CELL / 2, N = 22;
  g.strokeStyle = css(shade(c, .75)); g.lineWidth = 2; g.beginPath(); g.moveTo(cx, CELL); g.lineTo(cx, M); g.stroke();
  for (let i = 0; i < N; i++) {
    const s = (i + .7) / (N + .5), y = CELL - M - s * S, L = Math.max(2, widthAt("lance", s) * half * .96), wd = P.fine ? 1.1 : Math.max(1.2, 4.2 * (1 - s * .6));   // (fine: thread-thin leaflets -- a fennel's, a carrot's)
    for (const sd of [-1, 1]) {
      const yy = y + sd * 1.5, ang = -.35;   // (each leaflet swept a little toward the tip)
      g.save(); g.translate(cx, yy); g.scale(sd, 1); g.rotate(ang);
      g.fillStyle = css(shade(c, .85 + r() * .3));
      if (P.fine) { g.strokeStyle = g.fillStyle; g.lineWidth = wd * 1.3; g.lineCap = "round";   // (each leaflet a fork of threads)
        for (const q of [-1, -.4, .3, 1]) { g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(L * .4, q * L * .05, L * (.75 + .2 * Math.abs(q)), q * L * .32); g.stroke(); } }
      else { g.beginPath(); g.ellipse(L / 2, 0, L / 2, wd, 0, 0, TAU); g.fill(); }
      g.strokeStyle = css(shade(c, 1.3), .5); g.lineWidth = .7; g.beginPath(); g.moveTo(1, 0); g.lineTo(L * .9, 0); g.stroke();
      g.restore();
    }
  }
}
// a POT's wall (its look's `pot`: colour a list, a variant's): u round it, t from its foot to its rim -- the clay mottled,
// a pale bloom of lime, the rolled rim a band darker; a glazed one (`glaze`) glossier and even
function paintPot(g, r, P, v) {
  const c = hex(pick(P.colour, v)), glazed = pick(P.glaze ?? false, v);
  const grd = g.createLinearGradient(0, CELL, 0, 0);
  grd.addColorStop(0, css(shade(c, .72))); grd.addColorStop(.75, css(c)); grd.addColorStop(.8, css(shade(c, .82))); grd.addColorStop(.86, css(shade(c, 1.08))); grd.addColorStop(1, css(shade(c, .6)));
  g.fillStyle = grd; g.fillRect(0, 0, CELL, CELL);
  for (let i = 0; i < (glazed ? 10 : 70); i++) { g.fillStyle = r() < .5 ? "rgba(255,245,225,.07)" : "rgba(40,20,10,.07)"; g.beginPath(); g.arc(r() * CELL, r() * CELL, 2 + r() * 5, 0, TAU); g.fill(); }
  if (!glazed) for (let i = 0; i < 6; i++) { g.fillStyle = "rgba(240,236,220,.12)"; g.beginPath(); g.ellipse(r() * CELL, CELL * (.35 + r() * .4), 6 + r() * 12, 3 + r() * 6, 0, 0, TAU); g.fill(); }   // (lime)
  else { g.fillStyle = "rgba(255,255,255,.18)"; g.fillRect(CELL * .2, 0, CELL * .06, CELL); }   // (a glaze's highlight)
}
function paintSoil(g, r) {
  g.fillStyle = "#3a2a1e"; g.fillRect(0, 0, CELL, CELL);
  for (let i = 0; i < 160; i++) { g.fillStyle = r() < .5 ? "rgba(120,90,60,.35)" : "rgba(10,5,0,.35)"; g.fillRect(r() * CELL, r() * CELL, 1 + r() * 3, 1 + r() * 3); }
}
function paintCentre(g, r, P, v = 0) {
  const c = hex(pick(P.colour, v)), d = hex(pick(P.dark, v)), mid = CELL / 2, R = CELL / 2 - M;   // (a list: one a variant -- a golden barrel's spines, a ferocactus's red)
  if (P.paint === "umbel") {   // (an UMBELLET from above: a round knot of tiny five-petalled florets, the outer ones larger, their
    // edge lacy against the clear cell -- a hogweed's, a wild carrot's; `dark` the florets' eyes)
    for (let i = 0; i < 46; i++) {
      const a = i * 2.39996 + r() * .3, q = Math.sqrt((i + .5) / 46), rr = q * R * .78, x = mid + Math.cos(a) * rr, y = mid + Math.sin(a) * rr, f = (5 + 3.5 * q) * (.85 + .3 * r());
      g.fillStyle = css(shade(c, .82 + .25 * r()));
      for (let k = 0; k < 5; k++) { const b = a + k / 5 * TAU; g.beginPath(); g.ellipse(x + Math.cos(b) * f * .55, y + Math.sin(b) * f * .55, f * .5, f * .38, b, 0, TAU); g.fill(); }
      g.fillStyle = css(d); g.beginPath(); g.arc(x, y, 1.3, 0, TAU); g.fill();
    }
    return;
  }
  if (P.paint === "thistle") {   // (a thistle's head, wrapped round it: overlapping green bracts in rows, each narrowing to a
    // spine that stands off it, cobwebbed white between; the top band purple where the florets come out)
    g.fillStyle = css(shade(c, .7)); g.fillRect(0, 0, CELL, CELL);
    for (let j = 0; j < 9; j++) for (let i = 0; i < 9; i++) {
      const x = (i + (j % 2) * .5) / 9 * CELL, y = CELL - (j + .6) / 9 * CELL * .92, w = CELL / 13;
      g.fillStyle = css(shade(c, .85 + .35 * r())); g.beginPath(); g.moveTo(x - w, y + w * .9); g.quadraticCurveTo(x - w * .7, y - w * .2, x, y - w * 1.3); g.quadraticCurveTo(x + w * .7, y - w * .2, x + w, y + w * .9); g.fill();
      g.strokeStyle = css(d, .95); g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, y - w * .9); g.lineTo(x + (r() - .5) * 3, y - w * 2.1); g.stroke();
    }
    for (let i = 0; i < 30; i++) { g.strokeStyle = "rgba(240,240,235,.35)"; g.lineWidth = .8; const x = r() * CELL, y = r() * CELL; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - .5) * 20, y + (r() - .5) * 10); g.stroke(); }
    return;
  }
  if (P.paint === "barrel") {   // (HALF A RIB of a barrel cactus, laid mirrored round and up it (lathe `rib`): its crest down the
    // cell's left edge, lit, the groove at its right, shaded; on the crest felted areoles, each with a fan of stout
    // spines, the central one longest, curving -- `dark` their colour, a variant's (golden, red))
    const gr = g.createLinearGradient(0, 0, CELL, 0);
    gr.addColorStop(0, css(shade(c, 1.25))); gr.addColorStop(.5, css(c)); gr.addColorStop(1, css(shade(c, .45)));
    g.fillStyle = gr; g.fillRect(0, 0, CELL, CELL);
    for (let i = 0; i < 40; i++) { g.fillStyle = r() < .5 ? "rgba(255,255,220,.06)" : "rgba(0,20,0,.08)"; g.beginPath(); g.arc(r() * CELL, r() * CELL, 2 + r() * 6, 0, TAU); g.fill(); }
    g.lineCap = "round";
    // (one areole a cell, in its middle -- the cell is mirrored up the rib, so off-middle ones would pair; the cell's
    //  height is 1.5 its width in metres: drawn squashed by that, round on the plant)
    const x0 = M + 4, y = CELL / 2;
    g.save(); g.translate(x0, y); g.scale(1, 1 / 1.5);
    for (let k = 0; k < 11; k++) {   // (the radials: fanned out over the rib's face and back over the crest, up and down)
      const a = -1.5 + 3 * k / 10 + (r() - .5) * .15, L = 44 + 26 * r();
      g.strokeStyle = css(shade(d, .75 + .4 * r())); g.lineWidth = 2.4;
      g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(Math.cos(a) * L * .5, Math.sin(a) * L * .5, Math.cos(a) * L, Math.sin(a) * L + (r() - .5) * 6); g.stroke();
    }
    g.strokeStyle = css(shade(d, 1.1)); g.lineWidth = 3.6;   // (the central spine: stout, curved at its tip)
    g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(40, -6, 70, 8); g.stroke();
    g.fillStyle = css(shade(c, .5).map((x, i) => x * .3 + [235, 225, 190][i] * .7)); g.beginPath(); g.ellipse(0, 0, 8, 9, 0, 0, TAU); g.fill();   // (the felt)
    g.restore();
    return;
  }
  if (P.paint === "cane") {   // (a sugarcane's cane, wrapped round it foot to top: its colour streaked along, a dark node ring every
    // joint, the joint's foot swollen paler, a white waxy band just under each node, fine dark scars -- 2026-12-21)
    const n = P.nodes ?? 11, J = CELL / n;
    g.fillStyle = css(c); g.fillRect(0, 0, CELL, CELL);
    for (let i = 0; i < 40; i++) { g.fillStyle = css(shade(r() < .5 ? d : c, .8 + .45 * r()), .35); g.fillRect(r() * CELL, 0, 1 + r() * 3, CELL); }
    for (let j = 0; j < n; j++) {
      const y = CELL - j * J;   // (a node at each joint's foot)
      const w = g.createLinearGradient(0, y - J * .45, 0, y - J * .08); w.addColorStop(0, "rgba(235,235,225,0)"); w.addColorStop(1, "rgba(235,235,225,.55)");
      g.fillStyle = w; g.fillRect(0, y - J * .45, CELL, J * .37);   // (the wax band under the node above)
      g.fillStyle = css(shade(c, 1.18), .8); g.fillRect(0, y - J * .08 - 3, CELL, 3);
      g.fillStyle = css(shade(d, .7)); g.fillRect(0, y - J * .08, CELL, 2.2);   // (the node's ring)
      for (let k = 0; k < 3; k++) { g.fillStyle = css(shade(d, .6), .6); g.beginPath(); g.ellipse(r() * CELL, y - J * (.2 + .5 * r()), 1.4, 2.4, 0, 0, TAU); g.fill(); }
    }
    return;
  }
  if (P.paint === "velvet") {   // (a bulrush's cigar: dense brown velvet, fine-grained, darker in streaks, a paler dusting)
    g.fillStyle = css(c); g.fillRect(0, 0, CELL, CELL);
    for (let i = 0; i < 900; i++) { g.fillStyle = css(shade(r() < .35 ? d : c, .75 + .5 * r()), .7); g.fillRect(r() * CELL, r() * CELL, 1.5 + r() * 2, 1 + r()); }
    for (let i = 0; i < 10; i++) { g.fillStyle = css(d, .18); g.fillRect(r() * CELL, 0, 3 + r() * 6, CELL); }
    return;
  }
  if (P.paint === "stamens") {   // (a lily's stamen: a pale filament, the anther a dark rust bar at its tip)
    g.fillStyle = "rgba(220,230,180,1)"; g.fillRect(mid - 6, M + 14, 12, CELL - 2 * M - 14);
    g.fillStyle = css(c); g.beginPath(); g.ellipse(mid, M + 14, 18, 14, 0, 0, TAU); g.fill();
    g.fillStyle = css(d, .6); g.beginPath(); g.ellipse(mid + 4, M + 16, 10, 8, 0, 0, TAU); g.fill();
    return;
  }
  if (P.paint === "clock") {   // (a dandelion's clock: white pappus fluff over the whole cell, the seeds' brown points under it)
    g.fillStyle = css(c, .85); g.fillRect(0, 0, CELL, CELL);
    for (let i = 0; i < 140; i++) {
      const x = r() * CELL, y = r() * CELL; g.strokeStyle = `rgba(255,255,255,${.35 + r() * .5})`; g.lineWidth = .8;
      for (let k = 0; k < 6; k++) { const a = k / 6 * TAU + r(); g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * 5, y + Math.sin(a) * 5); g.stroke(); }
      if (r() < .3) { g.fillStyle = css(d, .5); g.fillRect(x, y, 1.5, 1.5); }
    }
    return;
  }
  if (P.paint === "cactus") {   // (a cactus's skin, wrapped round its ball: ribs up it -- dark grooves, lit crests -- and on each
    // crest the areoles, white felt dots, each with a star of spines)
    const n = 12, w = CELL / n;
    g.fillStyle = css(c); g.fillRect(0, 0, CELL, CELL);
    for (let i = 0; i < n; i++) {
      const x = i * w, grd = g.createLinearGradient(x, 0, x + w, 0);
      grd.addColorStop(0, css(shade(c, .62))); grd.addColorStop(.5, css(shade(c, 1.18))); grd.addColorStop(1, css(shade(c, .62)));
      g.fillStyle = grd; g.fillRect(x, 0, w, CELL);
      for (let y = 6 + (i % 2) * 5; y < CELL - 3; y += 10) {
        g.fillStyle = "rgba(240,236,220,.9)"; g.beginPath(); g.arc(x + w / 2, y, 1.6, 0, TAU); g.fill();
        g.strokeStyle = css(d, .9); g.lineWidth = .7;
        for (let k = 0; k < 5; k++) { const a = k / 5 * TAU + r(); g.beginPath(); g.moveTo(x + w / 2, y); g.lineTo(x + w / 2 + Math.cos(a) * 4.5, y + Math.sin(a) * 4.5); g.stroke(); }
      }
    }
    return;
  }
  if (P.paint === "veins") {   // (a pitcher plant's trumpet, wrapped round it: green at the foot, flushed toward the mouth with
    // its dark colour, a net of red veins up it, the mouth's rim darker)
    const gr = g.createLinearGradient(0, CELL, 0, 0); gr.addColorStop(0, css(c)); gr.addColorStop(.55, css(c)); gr.addColorStop(1, css(d));
    g.fillStyle = gr; g.fillRect(0, 0, CELL, CELL);
    g.strokeStyle = css(shade(d, .8), .7); g.lineWidth = 1.2;
    for (let i = 0; i < 14; i++) { const x = (i + .5) / 14 * CELL; g.beginPath(); g.moveTo(x, CELL); g.bezierCurveTo(x + (r() - .5) * 10, CELL * .6, x + (r() - .5) * 14, CELL * .3, x + (r() - .5) * 8, 0); g.stroke(); }
    for (let i = 0; i < 60; i++) { const x = r() * CELL, y = r() * CELL * .6; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - .5) * 12, y + 6); g.stroke(); }
    g.fillStyle = css(shade(d, .6)); g.fillRect(0, 0, CELL, 6);
    return;
  }
  if (P.paint === "pineapple") {   // (a pineapple's skin, wrapped round it: rows of hexagonal eyes in a spiral, each with a dark
    // point and a little bract under it, golden with green between)
    g.fillStyle = css(shade(d, .8)); g.fillRect(0, 0, CELL, CELL);
    for (let i = 0; i < 9; i++) for (let j = 0; j < 8; j++) {
      const x = (i + (j % 2) * .5) / 9 * CELL, y = (j + .5) / 8 * CELL + i * 1.5, R = CELL / 18;
      g.fillStyle = css(shade(c, .85 + .3 * r())); g.beginPath();
      for (let q = 0; q < 6; q++) { const a = q / 6 * TAU + Math.PI / 6; g.lineTo(x + Math.cos(a) * R, y + Math.sin(a) * R * .9); } g.closePath(); g.fill();
      g.fillStyle = css(shade(d, .55)); g.beginPath(); g.arc(x, y - R * .15, 1.6, 0, TAU); g.fill();
      g.strokeStyle = css(shade(d, 1.2), .7); g.lineWidth = 1.5; g.beginPath(); g.moveTo(x - R * .6, y + R * .7); g.lineTo(x, y + R * .2); g.lineTo(x + R * .6, y + R * .7); g.stroke();
    }
    return;
  }
  if (P.paint === "stone") {   // (a lithops's top: a grey-buff ground, darker windows and lines over it, a few red dots)
    g.fillStyle = css(c); g.fillRect(0, 0, CELL, CELL);
    for (let i = 0; i < 40; i++) { g.fillStyle = css(shade(d, .8 + .4 * r()), .55); g.beginPath(); g.ellipse(r() * CELL, r() * CELL * .55, 4 + r() * 10, 3 + r() * 6, r() * 3, 0, TAU); g.fill(); }
    for (let i = 0; i < 14; i++) { g.strokeStyle = css(shade(d, .7), .7); g.lineWidth = 1.5; const x = r() * CELL; g.beginPath(); g.moveTo(x, r() * CELL * .5); g.lineTo(x + (r() - .5) * 30, r() * CELL * .6); g.stroke(); }
    for (let i = 0; i < 12; i++) { g.fillStyle = css([160, 60, 50], .7); g.beginPath(); g.arc(r() * CELL, r() * CELL * .5, 1.5, 0, TAU); g.fill(); }
    return;
  }
  if (P.paint === "wood") {   // (a welwitschia's crown: corky dark wood, cracked in rings and across, ridges paler)
    g.fillStyle = css(c); g.fillRect(0, 0, CELL, CELL);
    for (let i = 0; i < 26; i++) { g.strokeStyle = css(shade(r() < .5 ? d : c, .7 + .5 * r()), .8); g.lineWidth = 1 + 2.5 * r(); const y = r() * CELL;
      g.beginPath(); for (let x = 0; x <= CELL; x += 8) g.lineTo(x, y + (r() - .5) * 6); g.stroke(); }
    for (let i = 0; i < 40; i++) { g.strokeStyle = css(d, .7); g.lineWidth = 1.5; const x = r() * CELL, y = r() * CELL; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - .5) * 8, y + 6 + r() * 12); g.stroke(); }
    return;
  }
  if (P.paint === "spadix" || P.paint === "head") {   // (a peace lily's spadix, a clover's head: the cell all over in tiny knobs)
    g.fillStyle = css(c); g.fillRect(0, 0, CELL, CELL);
    for (let i = 0; i < (P.paint === "head" ? 260 : 420); i++) {
      g.fillStyle = css(shade(r() < .25 ? d : c, .8 + r() * .45)); g.beginPath();
      if (P.paint === "head") g.ellipse(r() * CELL, r() * CELL, 3.5, 1.6, r() * 3, 0, TAU); else g.arc(r() * CELL, r() * CELL, 1.6 + r() * 1.4, 0, TAU);
      g.fill();
    }
    return;
  }
  const disc = g.createRadialGradient(mid, mid, 2, mid, mid, R);
  disc.addColorStop(0, css(P.paint === "seeds" ? d : shade(c, 1.1))); disc.addColorStop(.8, css(c)); disc.addColorStop(1, css(shade(c, .75)));
  g.fillStyle = disc; g.beginPath(); g.arc(mid, mid, R, 0, TAU); g.fill();
  if (P.paint === "seeds") {   // (a sunflower's seeds: two spirals of them, the golden angle)
    for (let i = 0; i < 520; i++) {
      const a = i * 2.39996, rr = Math.sqrt(i / 520) * R * .97, x = mid + Math.cos(a) * rr, y = mid + Math.sin(a) * rr;
      g.fillStyle = css(shade(i % 3 ? d : c, .8 + r() * .5)); g.beginPath(); g.ellipse(x, y, 1.9, 1.3, a, 0, TAU); g.fill();
    }
  } else if (P.paint === "florets") {   // (a daisy's disc: tiny florets, the outer ones open)
    for (let i = 0; i < 300; i++) {
      const a = i * 2.39996, rr = Math.sqrt(i / 300) * R * .95, x = mid + Math.cos(a) * rr, y = mid + Math.sin(a) * rr;
      g.fillStyle = css(shade(rr > R * .6 ? c : d, .85 + r() * .4)); g.beginPath(); g.arc(x, y, 1.6 + rr / R, 0, TAU); g.fill();
    }
  } else if (P.paint === "pod") {   // (a lotus's seed head from above: a flat green-gold top pitted with seed holes, a fringe of stamens)
    g.fillStyle = css(d); for (let i = 0; i < 200; i++) { const a = r() * TAU, rr = R * (.7 + r() * .3); g.fillRect(mid + Math.cos(a) * rr - 1, mid + Math.sin(a) * rr - 1.5, 2, 3); }
    g.fillStyle = css(c); g.beginPath(); g.arc(mid, mid, R * .68, 0, TAU); g.fill();
    for (let i = 0; i < 18; i++) { const a = i * 2.39996, rr = Math.sqrt((i + .5) / 18) * R * .58; g.fillStyle = css(shade(c, .55)); g.beginPath(); g.arc(mid + Math.cos(a) * rr, mid + Math.sin(a) * rr, 3.4, 0, TAU); g.fill(); }
  } else if (P.paint === "poppy") {   // (a poppy's seed head from above: the stigma's dark rays, black stamens round it)
    g.fillStyle = css(d); for (let i = 0; i < 160; i++) { const a = r() * TAU, rr = R * (.62 + r() * .36); g.fillRect(mid + Math.cos(a) * rr - 1.5, mid + Math.sin(a) * rr - 1.5, 3, 3); }
    g.fillStyle = css(c); g.beginPath(); g.arc(mid, mid, R * .55, 0, TAU); g.fill();
    g.strokeStyle = css(shade(d, 1.5), .9); g.lineWidth = 2;
    for (let i = 0; i < 9; i++) { const a = i / 9 * TAU; g.beginPath(); g.moveTo(mid, mid); g.lineTo(mid + Math.cos(a) * R * .5, mid + Math.sin(a) * R * .5); g.stroke(); }
  }
}
function paintStem(g, r) {
  const grd = g.createLinearGradient(0, 0, CELL, 0);
  grd.addColorStop(0, "#3c6a2a"); grd.addColorStop(.5, "#5a8a40"); grd.addColorStop(1, "#3c6a2a");
  g.fillStyle = grd; g.fillRect(0, 0, CELL, CELL);
  for (let i = 0; i < 12; i++) { g.fillStyle = r() < .5 ? "rgba(255,255,200,.08)" : "rgba(0,30,0,.1)"; g.fillRect(r() * CELL, 0, 2, CELL); }
}
function paintSpike(g, r, P, v) {   // (lavender: whorls of tiny florets up a stalk, the tip's still in bud)
  const c = hex(pick(P.colour, v)), d = hex(P.dark), mid = CELL / 2;
  g.strokeStyle = "rgba(100,130,90,1)"; g.lineWidth = 3; g.beginPath(); g.moveTo(mid, CELL); g.lineTo(mid, M); g.stroke();
  if (P.style === "plume") {   // (a reed's panicle: a loose feathery plume, silky purple-brown, its branches drooping to one side,
    // silver hairs catching the light; thinner at the tip)
    g.clearRect(0, 0, CELL, CELL);
    g.strokeStyle = css(shade(d, .8)); g.lineWidth = 2; g.beginPath(); g.moveTo(mid, CELL); g.quadraticCurveTo(mid + 4, CELL * .5, mid + 10, M); g.stroke();
    for (let i = 0; i < 26; i++) {
      const t = .08 + .9 * i / 26, y = CELL - t * (CELL - 2 * M), x0 = mid + 10 * t * t, L = (1 - t * .6) * 44 * (.7 + .5 * r()), sd = r() < .5 ? -1 : 1;
      for (let k = 0; k < 7; k++) {
        const u = k / 7, ex = x0 + sd * L * (.4 + .6 * u) * (.5 + .5 * r()), ey = y + L * .25 * u + (r() - .5) * 6;
        g.strokeStyle = css(shade(r() < .3 ? hex("#d8d0c0") : r() < .6 ? d : c, .8 + .4 * r()), .75); g.lineWidth = 1 + r();
        g.beginPath(); g.moveTo(x0, y); g.quadraticCurveTo((x0 + ex) / 2, y - 4, ex, ey); g.stroke();
      }
    }
    return;
  }
  if (P.style === "hooded") {   // (an acanthus's: rows of flowers up the spike, each a white lip jutting out and down under a
    // purple hooded bract with spiny edges; smaller, closer and all bract toward the tip)
    for (let i = 0; i < 11; i++) {
      const y = CELL - M - 8 - i * 10.5, k = 1 - i * .05;
      for (const sd of [-1, 1, 0]) {
        const x = mid + sd * 13 * k + (r() - .5) * 3;
        if (i < 9) { g.fillStyle = css(shade(c, .9 + .15 * r())); g.beginPath(); g.ellipse(x + sd * 3, y + 4, 6 * k, 4 * k, sd * .5, 0, TAU); g.fill(); }
        g.fillStyle = css(shade(d, .85 + .3 * r())); g.beginPath(); g.moveTo(x - 7 * k, y + 2); g.quadraticCurveTo(x, y - 12 * k, x + 7 * k, y + 2);
        for (let q = 0; q < 4; q++) g.lineTo(x + 7 * k - q * 3.5 * k, y + (q % 2 ? -1 : 2));
        g.fill();
      }
    }
    return;
  }
  for (let i = 0; i < 9; i++) {
    const y = CELL - M - 10 - i * 12.5, w = 14 - i * .8;
    for (let k = 0; k < 9; k++) {
      const x = mid + (r() - .5) * w * 2, yy = y + (r() - .5) * 8;
      g.fillStyle = css(shade(r() < .3 ? d : c, .8 + r() * .5)); g.beginPath(); g.ellipse(x, yy, 3 + r() * 2, 2.5 + r() * 1.5, r() * 3, 0, TAU); g.fill();
    }
  }
}

// ---- THE MATERIAL ---------------------------------------------------------------------------------------------------
// the atlas's colour lit by the sun (the side seen: thin petals and leaves are drawn from both sides), its alpha
// sharpened to a pixel's edge for alpha-to-coverage (and lifted with the mip, so a far flower keeps its petals)
const flowerFrag = wgslFn(`
  fn flowerFrag(tex: vec4<f32>, n: vec3<f32>) -> vec4<f32> {
    let m = normalize(n);
    let k = ${lightWGSL("m")};
    var a = tex.a;
    a = (a - 0.5) / max(fwidth(a), 1e-4) + 0.5;
    if (a <= 0.0) { discard; }
    return vec4<f32>(tex.rgb * k, clamp(a, 0.0, 1.0));
  }
`);
let MATERIAL = null;
// THE SWAY: every point bent downwind by the square of its height on its plant (the foot still, the bloom most), on the
// grass's gusts (grass.js gustAt: the same waves roll over the meadow and the lawn) and a quick flutter of its own. The
// pool's transform is applied before this (a BatchedMesh's: three's batch node), so p is where the plant stands --
// neighbours sway nearly together, as in a field -- and the height is the geometry's own (aSway)
const flowerSway = wgslFn(`
  fn flowerSway(p: vec3<f32>, h: f32, t: f32, s: f32, dir: vec2<f32>) -> vec3<f32> {
    let g = sin((p.x * 0.31 + p.z * 0.95) * 0.35 - t * 1.35) + 0.5 * sin((p.x * -0.8 + p.z * 0.6) * 0.17 - t * 0.85)
          + 0.35 * sin((p.x * 0.62 - p.z * 0.78) * 0.9 - t * 2.4);
    let flutter = 0.22 * sin(t * 4.3 + p.x * 3.1 + p.z * 2.3);
    let k = h * h * s * 0.1 * (0.55 + 0.35 * g + flutter);
    return p + vec3<f32>(dir.x * k, -0.4 * k * k / max(h, 0.05), dir.y * k);
  }
`);
let TEX = null;   // (the material's atlas node: a new atlas is swapped into it)
export function flowerMaterial() {
  if (MATERIAL) return MATERIAL;
  const m = new THREE.MeshBasicNodeMaterial({ alphaToCoverage: true, side: THREE.DoubleSide });
  TEX = texture(atlas().tex, uv());
  const t = uniform(0).setGroup(renderGroup).onRenderUpdate(() => FOLIAGE_T.value);
  m.positionNode = flowerSway({ p: positionLocal, h: attribute("aSway", "float"), t, s: WIND.strength, dir: uniform(WIND_DIR.clone()) });
  const out = flowerFrag({ tex: TEX, n: normalWorld.mul(faceDirection) });
  m.colorNode = out.xyz; m.opacityNode = out.w;
  return MATERIAL = m;
}
// the atlas: its texture and cells
export const flowerAtlas = () => atlas();
