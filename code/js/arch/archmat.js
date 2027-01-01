// BUILDING MATERIALS: how the architecture engine's surfaces are SHADED -- kept apart from architecture.js, which
// makes their GEOMETRY. The startup cache (pregen.js SECTIONS.buildings) is filed under the geometry code's hash: a
// change to a shader here (moss on the roofs, the crops' gusts, the snow) no longer retires every building's cached
// geometry, so a look can be tuned without every start then building the town from scratch.
//
//   glassMat                       every window's glass (its colour in the vertices)
//   archMaterial(side, pat)        a part's pattern material (colour and accent in the vertices: paintGeometry)
//   placedMaterial(mat)            its twin for geometry with the building's translation baked in (merge.js)
//   finishTile(r), finishTilesOf   a finish rule's pattern tile (patterns.js draws it, pregen/ may have it)
//   drawTilesAhead(finishes, lib)  their tiles drawn in workers while the map grows (tile_worker.js); tilesAheadDone()
//   finishMaterial(r, side, open, geo)  a finish rule's material: the tile at the vertex's `aUV` (geo: given its slot)
//   woodMaterial(), plainStone()   grained wood (doors, shutters); a light-free stone for the viewers
import * as THREE from "three";
import { wgslFn, uniform, attribute, varying, texture, float, positionGeometry, positionWorld,
         normalWorld, modelWorldMatrix, cameraPosition, vec3, renderGroup, uv, vec2 } from "three/tsl";
import { TEXTURES, TILES, tileTexture, PARALLAX } from "./textures.js";
import { patternTile } from "./textures_wgsl.js";
import { FOLIAGE_T, SNOW, HARVEST } from "../plants/foliage.js";   // the one wind clock: leaves and grain sway together
import { landShade, valueNoise, WET, PUDDLE, puddleShade } from "../sky/cloudshadow.js";
import { renderPattern, patternOf, sizeOf as patternSize } from "../patterns/patterns.js";
import { PREGEN, pregenOn, pregenMiss, tileKey, recordFor, hasher } from "../pregen/pregen.js";
import { ruleParams } from "./finish.js";
import { lightWGSL, LIGHT } from "../engine/light.js";
import { retire } from "../engine/gpuonly.js";   // (a grown array's old texture let go for good)
import { bc1Levels, bc1Bytes } from "../engine/bc1.js";
import { drawnBy, trim as trimTiles } from "./tilestore.js";
import { compress } from "../engine/bcpool.js";   // (its workers)   // (the array compressed: an eighth of the GPU memory)

// GLASS: one material for every window in the world. Its colour used to be baked into a material of its own
// (sixty of them, one mesh each -- exactly the mistake the building materials just stopped making); now it
// rides in the vertices like every other part's, so a building's glass merges into one mesh and the whole
// world shares one shader.
export const glassMat = new THREE.MeshBasicNodeMaterial({ transparent: true, opacity: .38, depthWrite: false, side: THREE.DoubleSide });
glassMat.colorNode = varying(attribute("aC", "vec3"), "vGlassC");

// LEADED GLASS (2026-10-24): a glazed window's pane was a sheet of clear blue. Small panes set in lead -- diamond
// quarries -- drawn on it: lines where the two diagonal families meet, the lead dark and opaque, the glass between
// faintly blue and catching the sky a little. `metric`: the pane's geometry is in metres (an arched pane: openingSlab)
// and a quarry is LEAD.size across; else a unit box stretched to its window (the uv: LEAD.n across, LEAD.m up)
export const LEAD = { size: .13, n: 4, m: 6, width: .07 };
const leadedGlassFn = wgslFn(`
  fn leadedGlass(q: vec2<f32>, n: vec3<f32>, p: vec3<f32>, cam: vec3<f32>, plate: f32) -> vec4<f32> {
    let a = abs(fract(q.x + q.y) - 0.5);
    let b = abs(fract(q.x - q.y) - 0.5);
    let w = fwidth(q.x) + fwidth(q.y);
    let lead = smoothstep(0.5 - ${LEAD.width} - w, 0.5 - ${LEAD.width}, max(a, b)) * (1.0 - smoothstep(0.25, 0.6, w)) * (1.0 - plate);
    // (each quarry a little askew -- old crown glass -- so the sky it catches varies pane to pane; the sky by Fresnel:
    //  little looked at square on, much at a glance along the wall)
    let cellq = floor(vec2<f32>(q.x + q.y, q.x - q.y));
    let tilt = mix(fract(sin(dot(cellq, vec2<f32>(12.9898, 78.233))) * 43758.5453), 0.5, plate);
    let fres = pow(1.0 - abs(dot(normalize(n), normalize(cam - p))), 3.0);
    let sky = mix(vec3<f32>(0.62, 0.72, 0.8), vec3<f32>(0.86, 0.9, 0.93), tilt);
    let glass = mix(vec3<f32>(0.5, 0.62, 0.68) * (0.9 + 0.1 * sin(q.x * 7.0 + q.y * 3.0)), sky, clamp(0.25 + 0.75 * fres + 0.15 * tilt, 0.0, 1.0));
    return vec4<f32>(mix(glass, vec3<f32>(0.16, 0.16, 0.17), lead), mix(0.5 + 0.35 * fres, 0.97, lead));
  }
`);
// (`plate`: a modern house's one clear sheet -- no lead, no quarry askew: the same glass and sky, flat)
export function leadedGlass(metric, plate = false) {
  const m = new THREE.MeshBasicNodeMaterial({ transparent: true });
  const q = metric ? positionGeometry.xy.div(LEAD.size) : uv().mul(vec2(LEAD.n, LEAD.m));
  const g = leadedGlassFn({ q, n: normalWorld, p: positionWorld, cam: cameraPosition, plate: float(plate ? 1 : 0) });
  m.colorNode = g.xyz; m.opacityNode = g.w;
  return m;
}

// deterministic orientation shading: a face's brightness comes purely from
// which way it points (all six directions distinct), so same-colored walls
// meeting at a corner -- or a floor against a wall -- always read as
// separate planes, outdoors and indoors alike, independent of any lights
const PAT_IDS = { ashlar: 1, brick: 2, grooves: 3, stars: 4, marble: 5, tiles: 6, scroll: 7, gothic: 8, checker: 9, ornament: 10, parquet: 11, wood: 12,
                  rye: 13, barley: 14, beans: 15, garlic: 16, berries: 17, fruit: 18, cherries: 19 };   // 13-16 are cut-outs (transparent between the plants), 17-19 dots
// (what each id range is: a flat repeating pattern 1-11, the floors among them laid in x/z, wood, the crops' cut-outs, the
//  fruit's dots)
const WOOD = PAT_IDS.wood;
const flatPat = (id) => id >= PAT_IDS.ashlar && id <= PAT_IDS.parquet;
const isFloor = (id) => id === PAT_IDS.checker || id === PAT_IDS.parquet;
const cropPat = (id) => id >= PAT_IDS.rye && id <= PAT_IDS.garlic;
const dotPat = (id) => id >= PAT_IDS.berries && id <= PAT_IDS.cherries;
// the grain's stalks (m): how tall, the ear's length and half-width
const GRAIN = { [PAT_IDS.rye]: { H: "1.15", earL: "0.16", earW: "0.026" }, [PAT_IDS.barley]: { H: "0.85", earL: "0.12", earW: "0.034" } };
// the fruit's dots: the cell (m), the dot's radius, the share of cells that bear one -- currants ~1 cm, apples ~8, cherries ~2.5
const DOTS = { [PAT_IDS.berries]: { c: "0.065", rr: "0.005", show: "0.9" }, [PAT_IDS.fruit]: { c: "0.25", rr: "0.04", show: "0.75" },
               [PAT_IDS.cherries]: { c: "0.08", rr: "0.0125", show: "0.85" } };

// Patterns live in the OBJECT's own frame -- its geometry's position and
// normal (for an instanced copy, scaled by the instance's own scale, so a
// unit box stretched into a shutter keeps metre-sized grain) -- and move
// with it: a barge, a cart or a swinging door carries its texture instead
// of sliding through a world-fixed one. Only the orientation shading and
// the snow read the world (a face's brightness says which way it points
// NOW). Buildings are placed by translation alone, so their merged,
// root-local geometry patterns exactly as in world space.
// The relief the parallax walks down into, at q (metres in the pattern's plane): a tile's baked alpha, or
// wood's grain worked out here -- q = (across the grain, along it), raised latewood with the soft wood between
// worn down. Generated per material because the wood case has no texture to sample.
const reliefFn = (id) => wgslFn(id === WOOD ? `
  fn reliefAt(q: vec2<f32>, gx: vec2<f32>, gy: vec2<f32>, period: vec2<f32>) -> f32 {
    let g = sin(q.x * 42.0 + sin(q.y * 1.9 + q.x * 3.0) * 2.4 + sin(q.x * 8.5) * 1.1);
    return 1.0 - 0.75 * smoothstep(0.25, 0.95, g) - 0.15 * smoothstep(0.6, 1.0, sin(q.y * 23.0 + q.x * 15.0));
  }
` : `
  fn reliefAt(tex: texture_2d<f32>, samp: sampler, q: vec2<f32>, gx: vec2<f32>, gy: vec2<f32>, period: vec2<f32>) -> f32 {
    return textureSampleGrad(tex, samp, q / period, gx, gy).a;
  }
`);

// THE BUILDING FRAGMENT. The GLSL twin was one shader with a wall of #if PAT == n; WGSL has no preprocessor,
// so the same selection happens here in JavaScript and each material carries only the branch it needs.
// Returns (rgb, keep) -- keep < 0 is the crops' discard, the material's alphaTest cutting the pixel away.
// HOW A FACE IS LIT, and where snow lies: one source for every building material (archFrag, the finish material) --
// brightness from which way the face points, snow on what faces up well above the ground
const SHADE_K = lightWGSL("n");   // (light.js: the world's one sun, the same term every engine shades by)
// (snow settling, 0 .. 1: it lies in patches first -- where a slow noise is low -- and covers all of it at 1)
// (`low`: an open-air site's surfaces -- the market's paving, a yard's, the stalls' awnings -- snow at any height; a
//  building's only well above the ground, so its floors indoors stay bare)
const SNOW_ON = (c, low = "0.0") => `mix(${c}, vec3<f32>(0.93, 0.94, 0.97), smoothstep(-0.25, 0.25, snow * 1.4 - 0.3 - 0.5 * valueNoise2(pW.xz * 2.3) - 0.25 * valueNoise2(pW.xz * 7.1 + vec2<f32>(3.0, 1.0))) * smoothstep(0.06, 0.45, n.y) * max(${low}, smoothstep(3.2, 5.5, pW.y)))`;
// The fragment's branches, one a kind of pattern -- each returns its WGSL as the one template used to (the material
// carries only the branch it needs; 2026-11-30: split out of archFragSource, the text it makes unchanged, byte for byte)
// PARALLAX (a baked tile's relief, or wood's grain): q0 and the walk down into the relief -> qP, relief, k
const pomChunk = ({ id, steps, shadow, floorPat, reliefCall }) => `
    // PARALLAX: walk the view ray down into the relief -- steps layers to depth metres, along the pattern's own
    // axes (a wall's face: along it and up; a floor's top: x and z; wood: across the grain and along it) --
    // refine between the last two layers; there the relief's slope tilts the normal (lit by the world's
    // orientation shading, 1.8x) and the shadow reads toward that light give the relief short shadows; the
    // colour is read where the ray met the relief. Near only: it fades out toward pomFar metres.
    // The ray is followed in WORLD space against the world-space pattern axes, which is the same walk the GLSL
    // made in the object's frame (the two frames differ by a rotation, and nothing here is scaled).
    let upP = step(0.5, abs(nl.y));
${id === WOOD ? `
    var q0 = vec2<f32>(u, pL.y);
    if (upP > 0.5) { q0 = pL.zx; }
    let onPlane = 1.0;
    let gx = vec2<f32>(0.0);
    let gy = vec2<f32>(0.0);
    let eq = vec2<f32>(0.002);
` : `
    var q0 = vec2<f32>(u, pL.y);
    ${floorPat ? "q0 = pL.xz;" : ""}
    let onPlane = ${floorPat ? "abs(nl.y)" : "1.0 - abs(nl.y)"};
    // every read at the UNSHIFTED gradients, so the mip level never jumps as the ray walks
    let gx = dpdx(q0 / period);
    let gy = dpdy(q0 / period);
    let eq = texelUV * period;
`}
    let Vw = camPos - pW;
    let pdist = length(Vw);
    let fade = 1.0 - smoothstep(0.65 * pomFar, pomFar, pdist);
    var relief = 1.0;
    var qP = q0;
    let vd = Vw / max(pdist, 1e-4);
    let dn = dot(vd, n);
    if (fade > 0.01 && onPlane > 0.7 && dn > 0.06) {
      let dq = -vec2<f32>(dot(vd, Tw), dot(vd, Bw)) / dn * depth * fade / ${steps}.0;   // metres across the pattern per layer
      var layer = 1.0;
      var h = ${reliefCall("qP")};
      var hPrev = h;
      for (var i: i32 = 0; i < ${steps}; i = i + 1) {
        if (h >= layer) { break; }
        hPrev = h;
        layer = layer - 1.0 / ${steps}.0;
        qP = qP + dq;
        h = ${reliefCall("qP")};
      }
      let after = h - layer;
      let before = hPrev - (layer + 1.0 / ${steps}.0);
      qP = qP - dq * clamp(after / max(after - before, 1e-5), 0.0, 1.0);       // between the last two layers
      let h0 = ${reliefCall("qP")};
      relief = mix(1.0, h0, fade);
      let slope = vec2<f32>(${reliefCall("qP + vec2<f32>(eq.x, 0.0)")} - h0,
                            ${reliefCall("qP + vec2<f32>(0.0, eq.y)")} - h0) / eq * depth;   // metres of relief per metre
      let np = normalize(n - (Tw * slope.x + Bw * slope.y) * fade);
      k = k + 1.8 * dot(np - n, vec3<f32>(0.1, 0.2, 0.06));
${shadow > 0 ? `
      let Lw = normalize(vec3<f32>(0.1, 0.2, 0.06));
      let lt = vec3<f32>(dot(Lw, Tw), dot(Lw, Bw), dot(Lw, n));
      if (lt.z > 0.05 && h0 < 0.98) {
        var occ = 0.0;
        for (var i: i32 = 1; i <= ${shadow}; i = i + 1) {
          let up = (1.0 - h0) * f32(i) / ${shadow}.0;
          occ = max(occ, ${reliefCall("qP + lt.xy / lt.z * depth * up")} - (h0 + up));
        }
        k = k * (1.0 - 0.45 * smoothstep(0.0, 0.12, occ) * fade);
      }` : ""}
    }
`;
// the flat repeating patterns (1-11): brightness, accent and dark-figure shares from the tile, or worked out per pixel
const flatChunk = ({ id, baked, pom, floorPat }) => `
    // flat repeating patterns: (brightness k, accent share, dark-figure share) at this point of the pattern's
    // plane -- floors (checker, parquet) in x/z
    let q = ${floorPat ? "pL.xz" : "vec2<f32>(u, pL.y)"};
${baked ? `
    let T = ${pom ? "textureSampleGrad(tex, samp, qP / period, gx, gy)" : "textureSample(tex, samp, q / period)"}.rgb;
    var kab = vec3<f32>(T.r * 1.5, T.g, T.b);
${pom ? "    kab.x = kab.x * (1.0 - 0.2 * (1.0 - relief));   // the deep parts (mortar, channels) a shade darker still" : ""}
` : `
    let kab = patternTile(${id}.0, q, 0.0);
`}
    k = k * kab.x;
    col = mix(col, C2, kab.y);
    col = mix(col, vec3<f32>(0.05, 0.045, 0.04), kab.z);
${id === PAT_IDS.marble ? "    k = k * (1.0 - 0.035 * (0.5 + 0.5 * sin(pL.x * 0.8 + pL.y * 2.3 + pL.z * 1.1)));   // marble veining: smooth, stays per pixel" : ""}
`;
// wood's grain (12)
const woodChunk = ({ pom }) => `
    // wood grain, slight: streaks along the board -- lengthwise on horizontal faces, vertical on upright ones,
    // wandering a little
    let upF = step(0.5, abs(nl.y));
    var along = mix(pL.y, pL.x, upF);
    var across = mix(u, pL.z, upF);
${pom ? `    along = qP.y; across = qP.x;      // the grain where the ray met it
    k = k * (1.0 - 0.2 * (1.0 - relief));` : ""}
    let g = sin(across * 42.0 + sin(along * 1.9 + across * 3.0) * 2.4 + sin(across * 8.5) * 1.1);
    k = k * (1.0 - 0.075 * smoothstep(0.25, 0.95, g) - 0.03 * smoothstep(0.6, 1.0, sin(along * 23.0 + across * 15.0)));
`;
// the crops as cut-outs (13-16): grain (GRAIN: rye, barley), beans on poles, garlic's leaf fans
const cropChunk = (id) => `
    // crops as cut-outs: a thin see-through slab carries a row of plants -- rye/barley stalks with ears, bean
    // poles with leaves, garlic leaf-fans -- and is discarded between them, so a field of thousands of plants
    // costs a few dozen boxes. Heights count from the soil top (the site stands 1cm up: .12 local is .13 world).
    let hgt = pL.y - 0.12;
${GRAIN[id] ? `
    let H = ${GRAIN[id]?.H};
    let cw = 0.07;
    let earL = ${GRAIN[id]?.earL};
    let earW = ${GRAIN[id]?.earW};
    if (harvest > 0.5) {
      // HARVESTED: stubble a hand high, and the sheaves stood up in STOOKS every 3 m across the field -- a cone each, drawn
      // where the crossing rows meet, so two silhouettes cross in it and it reads round from every side
      if (hgt < 0.0 || hgt > 0.95) { return vec4<f32>(0.0, 0.0, 0.0, -1.0); }
      let sd = (vec2<f32>(fract(pW.x / 3.0), fract(pW.z / 3.0)) - vec2<f32>(0.5)) * 3.0;
      if (length(sd) < (0.95 - hgt) * 0.36) {
        col = C2;
        k = k * (0.78 + 0.3 * fract(sin(dot(floor(pW.xz * 30.0) + vec2<f32>(floor(hgt * 25.0), 0.0), vec2<f32>(12.9, 78.2))) * 43758.5));
      } else if (hgt < 0.09 && fract(u / 0.06) < 0.35) {
        col = mix(C, C2, 0.5); k = k * 0.8;
      } else { return vec4<f32>(0.0, 0.0, 0.0, -1.0); }
    } else {
    // wind: the row bends as one -- the coordinate along the slab shifts by a smooth gust field that grows
    // toward the ears, so neighbouring stalks move together and waves run over the field
    // ...and GUSTS: broad bands running across the field down the wind (the grass's way, .31/.95), bending it further
    // and turning the ears pale as they bow -- the silver waves that run over ripe grain
    let gust = smoothstep(0.35, 1.0, 0.5 + 0.5 * sin(t * 0.9 - (pW.x * 0.31 + pW.z * 0.95) * 0.42) + 0.2 * sin(t * 0.37 + pW.x * 0.13 - pW.z * 0.07));
    let sw = pow(clamp(hgt / H, 0.0, 1.0), 1.5) * (0.06 * sin(t * 1.3 + u * 0.35 + pL.z * 0.2) + 0.022 * sin(t * 2.9 + u * 1.1) + 0.07 * gust);
    let uu = u - sw;
    let id2 = floor(uu / cw);
    let fu = fract(uu / cw) - 0.5;
    let hs = fract(sin(id2 * 127.1) * 43758.5);
    let top = H * (0.78 + 0.27 * hs);
    let dx = abs(fu * cw - (hs - 0.5) * 0.1 * hgt / H);      // a slight lean, each its own way
    if (hgt > top || hgt < 0.0) { return vec4<f32>(0.0, 0.0, 0.0, -1.0); }
    if (hgt > top - earL) {
      if (dx > earW) { return vec4<f32>(0.0, 0.0, 0.0, -1.0); }
      col = C2;
      k = k * (0.9 + 0.2 * hs) * (1.0 + 0.34 * gust);
    } else {
      if (dx > 0.011) { return vec4<f32>(0.0, 0.0, 0.0, -1.0); }
      k = k * (0.85 + 0.3 * hs) * (1.0 + 0.2 * gust * hgt / H);
    }
    }
` : id === PAT_IDS.beans ? `
    let cw = 0.5;
    let id2 = floor(u / cw);
    let fu = fract(u / cw) - 0.5;
    let hs = fract(sin(id2 * 91.7) * 43758.5);
    let top = 1.7 * (0.85 + 0.2 * hs);
    if (hgt > top || hgt < 0.0) { return vec4<f32>(0.0, 0.0, 0.0, -1.0); }
    let dx = fu * cw;
    let row = floor(hgt / 0.17);
    let fr = fract(hgt / 0.17) - 0.5;
    let sd = ((row + floor(hs * 2.0)) - 2.0 * floor((row + floor(hs * 2.0)) / 2.0)) * 2.0 - 1.0;   // leaves alternate sides up the pole
    let lj = fract(sin(id2 * 31.3 + row * 17.1) * 43758.5);
    let lc = vec2<f32>(dx - sd * (0.07 + 0.05 * lj), fr * 0.17);
    let leaf = step(length(lc * vec2<f32>(1.0, 1.6)), 0.085);
    let pole = step(abs(dx), 0.014);
    if (leaf < 0.5 && pole < 0.5) { return vec4<f32>(0.0, 0.0, 0.0, -1.0); }
    col = select(C, C2, leaf > 0.5);
    k = k * (0.85 + 0.3 * lj);
` : `
    let cw = 0.3;
    let id2 = floor(u / cw);
    let fu = fract(u / cw) - 0.5;
    let hs = fract(sin(id2 * 57.3) * 43758.5);
    let top = 0.45 * (0.8 + 0.35 * hs);
    if (hgt > top || hgt < 0.0) { return vec4<f32>(0.0, 0.0, 0.0, -1.0); }
    let dx = fu * cw;
    var keep = 0.0;
    for (var i: i32 = -1; i <= 1; i = i + 1) {        // three leaves fanning out from the bulb
      let lx = f32(i) * (0.05 + 0.04 * hs) * hgt / 0.45 + (hs - 0.5) * 0.04;
      keep = max(keep, step(abs(dx - lx), 0.012 * (1.0 - 0.5 * hgt / top)));
    }
    if (keep < 0.5) { return vec4<f32>(0.0, 0.0, 0.0, -1.0); }
    k = k * (0.85 + 0.3 * hs);
`}`;
// the fruit as dots over a crown (17-19: DOTS)
const dotChunk = (id) => `
    // currants (17, ~1cm), apples (18, ~8cm) and cherries (19, ~2.5cm): sharp dots of the accent colour
    // scattered over a crown
    let c = ${DOTS[id].c};
    let rr = ${DOTS[id].rr};
    let cell = floor(pL / c);
    let f = fract(pL / c);
    let jit = fract(sin(vec3<f32>(dot(cell, vec3<f32>(127.1, 311.7, 74.7)),
                                  dot(cell, vec3<f32>(269.5, 183.3, 246.1)),
                                  dot(cell, vec3<f32>(113.5, 271.9, 124.6)))) * 43758.5) * 0.5 + 0.25;
    let show = step(fract(sin(dot(cell, vec3<f32>(12.9, 78.2, 37.7))) * 4375.5), ${DOTS[id].show});   // a heavy crop
    col = mix(col, C2, step(length((f - jit) * c), rr) * show);
`;
const archFragSource = ({ id, baked, pom, steps, shadow }) => {
  const texParams = (baked || (pom && id !== WOOD)) ? "tex: texture_2d<f32>, samp: sampler, " : "";
  const reliefCall = (q) => id === WOOD ? `reliefAt(${q}, gx, gy, period)` : `reliefAt(tex, samp, ${q}, gx, gy, period)`;
  const floorPat = isFloor(id);
  return `
  fn archFrag(nW: vec3<f32>, pW: vec3<f32>, pL: vec3<f32>, nL: vec3<f32>, Tw: vec3<f32>, Bw: vec3<f32>,
              camPos: vec3<f32>, ${texParams}C: vec3<f32>, C2: vec3<f32>, snow: f32, t: f32, harvest: f32,
              period: vec2<f32>, depth: f32, pomFar: f32, texelUV: f32) -> vec4<f32> {
    let n = normalize(nW);
    var col = C;
    var k = ${SHADE_K};
    let nl = normalize(nL);                                  // the face's normal in its own frame: picks the pattern plane
    let u = select(pL.x, pL.z, abs(nl.x) > abs(nl.z));       // coordinate along the face
${pom ? pomChunk({ id, steps, shadow, floorPat, reliefCall }) : ""}
${flatPat(id) ? flatChunk({ id, baked, pom, floorPat }) : ""}
${id === WOOD ? woodChunk({ pom }) : ""}
${cropPat(id) ? cropChunk(id) : ""}
${dotPat(id) ? dotChunk(id) : ""}
    var shaded = col * k;
    // snow settles on upward-facing surfaces well above the ground (roofs, cornices, the stands) -- walls and
    // columns stay bare; the ramp starts near 0 so even steep spires collect snow
    shaded = ${SNOW_ON("shaded")};
    return vec4<f32>(shaded, 1.0);
  }
`;
};

// the pattern's two axes in the world (along the face, up -- a floor's x, z), for the parallax to step along
const patAxes = wgslFn(`
  fn patAxes(nl0: vec3<f32>, model: mat4x4<f32>, which: f32, flat3: f32, wood: f32) -> vec3<f32> {
    let m3 = mat3x3<f32>(model[0].xyz, model[1].xyz, model[2].xyz);
    let woodTop = wood > 0.5 && abs(nl0.y) > 0.5;          // (wood on a level face: across z, along x)
    var v = vec3<f32>(1.0, 0.0, 0.0);
    if (which < 0.5) {                                     // T: along the face
      if (flat3 > 0.5) { v = vec3<f32>(1.0, 0.0, 0.0); }
      else if (woodTop || abs(nl0.x) > abs(nl0.z)) { v = vec3<f32>(0.0, 0.0, 1.0); }
    } else {                                               // B: up the face
      if (flat3 > 0.5) { v = vec3<f32>(0.0, 0.0, 1.0); }
      else if (woodTop) { v = vec3<f32>(1.0, 0.0, 0.0); }
      else { v = vec3<f32>(0.0, 1.0, 0.0); }
    }
    return normalize(m3 * v);
  }
`);

const cutOf = wgslFn(`fn cutOf(v: f32) -> f32 { if (v < 0.0) { return 0.0; } return 1.0; }`);

// THE COLOUR RIDES IN THE VERTICES, NOT IN THE MATERIAL.
// Every part of a building used to ask for a material of its own colour, and since buildBuilding merges parts
// by MATERIAL, a house with thirty-nine colours ended up as thirty-nine meshes -- thirty-nine objects for
// three to walk, five times a frame, and thirty-nine draws when it is in view. The shader is the same for all
// of them: what differs is two vec3 uniforms. So the colour and the accent are written per vertex instead
// (paintGeometry, below) and a material is keyed by what actually changes the SHADER -- its pattern and which
// side it shows. A farmhouse then merges into a handful of meshes, and the picture is identical: the value
// that reached the shader as a uniform now reaches it as an attribute, unchanged.
const archCache = new Map();
export function archMaterial(side, pat, placed = false) {
  // pat: mathematically-defined surface patterns in the object's space --
  //  ashlar: large stone courses, staggered joints   brick: tight running bond
  //  marble: hairline joints + soft veining (Greek precision masonry)
  //  grooves: vertical channels in an accent color (triglyphs)
  //  stars: a dot grid in an accent color (painted tympana, rosette bands)
  //  (1-11 are flat repeating patterns: read from a baked, mipmapped tile --
  //  textures.js -- or, with TEXTURES.on false, evaluated per pixel from the same maths)
  // `placed`: the twin for geometry that has had its building's translation BAKED IN (merge.js mergeAcross joins
  // whole streets into one mesh). The pattern must still be read in the building's own frame, so the vertices
  // carry their original local position in `aLocal` and the pattern reads that -- bit for bit what it read before.
  const key = `${side ?? ""}|${pat ?? ""}${placed ? "|placed" : ""}`;
  if (archCache.has(key)) return archCache.get(key);
  const id = PAT_IDS[pat] ?? 0, tile = TEXTURES.on && flatPat(id) ? TILES[pat] : null;
  const pom = PARALLAX.on && ((tile && tile.depth > 0) || id === WOOD);   // parallax: a tile's baked relief, or wood's grain
  const baked = !!tile;
  const texNode = tile ? texture(tileTexture(pat)) : null;

  const rawPos = placed ? attribute("aLocal", "vec3") : positionGeometry, rawNormal = attribute("normal", "vec3");
  const flat3 = isFloor(id) ? 1 : 0, wood = id === WOOD ? 1 : 0;
  const args = {
    nW: normalWorld, pW: positionWorld, pL: rawPos, nL: rawNormal,
    Tw: varying(patAxes({ nl0: rawNormal.normalize(), model: modelWorldMatrix, which: float(0), flat3: float(flat3), wood: float(wood) }), "vTw"),
    Bw: varying(patAxes({ nl0: rawNormal.normalize(), model: modelWorldMatrix, which: float(1), flat3: float(flat3), wood: float(wood) }), "vBw"),
    camPos: cameraPosition,
    C: varying(attribute("aC", "vec3"), "vArchC"), C2: varying(attribute("aC2", "vec3"), "vArchC2"),
    snow: uniform(0).setGroup(renderGroup).onRenderUpdate(() => SNOW.value),
    t: uniform(0).setGroup(renderGroup).onRenderUpdate(() => FOLIAGE_T.value),      // the one wind clock (foliage.js): the crops sway with the leaves
    harvest: uniform(0).setGroup(renderGroup).onRenderUpdate(() => HARVEST.value),  // (late autumn: the grain cut, stooks in the fields)
    period: uniform(new THREE.Vector2(...(tile ? tile.period : [1, 1]))),
    depth: uniform(id === WOOD ? .004 : tile?.depth ?? 0),
    pomFar: uniform(PARALLAX.far), texelUV: uniform(tile ? 1 / tile.size : 0),
  };
  if (texNode) { args.tex = texNode; args.samp = texNode; }

  const includes = [valueNoise];   // (SNOW_ON's patches)
  if (pom) includes.push(reliefFn(id));
  if (flatPat(id) && !baked) includes.push(patternTile);
  const frag = wgslFn(archFragSource({ id, baked, pom, steps: PARALLAX.steps, shadow: PARALLAX.shadowSteps }), includes)(args);

  const mat = new THREE.MeshBasicNodeMaterial({ side: side === "double" ? THREE.DoubleSide : THREE.FrontSide });
  mat.colorNode = frag.xyz.mul(landShade());   // (the clouds' shadows passing over, as on the ground: cloudshadow.js)
  if (cropPat(id)) {          // the crops are cut-outs: a node material discards through alphaTest
    mat.opacityNode = cutOf({ v: frag.w });
    mat.alphaTest = .5;
  }
  mat.userData.archArgs = { side, pat };
  mat.userData.arch = { side, pat, placed };
  archCache.set(key, mat);
  return mat;
}
// the `placed` twin of a building material (null for any other material: nothing else reads the local frame)
export const placedMaterial = (mat) => mat?.userData?.arch ? (mat.userData.arch.placed ? mat : archMaterial(mat.userData.arch.side, mat.userData.arch.pat, true)) : null;

// a rule's tile: the pattern drawn once (patterns.js renderPattern) into a mipmapped, anisotropic texture -- shared by
// every rule and every building that asks for the same pattern in the same colours
const finishTiles = new Map();
const finishKey = (r) => `${r.pattern}|${JSON.stringify(r.palette ?? null)}|${JSON.stringify(ruleParams(r))}|${r.res ?? ""}`;
export function finishTile(r) {
  const key = finishKey(r);
  let t = finishTiles.get(key);
  // (pregenerated, if pregen/ has it: the same tile, drawn once by code/build/pregen.py -- else drawn here, as always)
  const pk = pregenOn() ? tileKey(r.pattern, r.palette, ruleParams(r), r.res) : null;
  if (pk && t) recordFor("tiles", pk, t.canvas);   // (the generator notes which buildings use a tile made for another)
  if (!t && AHEAD.has(key)) {   // (drawn in a worker while the map grew: its layer's pixels, ready for the array)
    const a = AHEAD.get(key); AHEAD.delete(key);
    if (pk) pregenMiss("tile", r.pattern, pk);
    finishTiles.set(key, t = { size: a.size, canvas: null, px: a.px, levels: a.levels, repeat: a.repeat, across: a.across });
  }
  if (!t && pk && TILE_ARRAY && (patternOf(r.pattern).across ?? 1) === 1) {   // (a pregen tile the array's size: its file decoded straight into the layer's form -- pregen_tiles.js, no canvas)
    const px = PREGEN.tiles.pixels?.(pk, TILE_RES), def = patternOf(r.pattern);
    if (px) { finishTiles.set(key, t = { size: patternSize(def, ruleParams(r)), canvas: null, px, repeat: def.repeat !== false, across: 1 }); recordFor("tiles", pk, null); }   // (a world recording notes its use)
  }
  if (!t) {
    const cached = pk && PREGEN.tiles.get(pk), def = patternOf(r.pattern);
    const tile = cached ? { canvas: cached, size: patternSize(def, ruleParams(r)), repeat: def.repeat !== false, across: def.across ?? 1, pk }
                        : renderPattern(r.pattern, { palette: r.palette, params: ruleParams(r), res: r.res });
    if (pk) recordFor("tiles", pk, tile.canvas);
    if (pk && !cached) pregenMiss("tile", r.pattern, pk);
    finishTiles.set(key, t = { size: tile.size, canvas: tile.canvas, repeat: tile.repeat, across: tile.across, pk: tile.pk });
  }
  return t;
}
// TILES DRAWN AHEAD (tile_worker.js). The map grows on the GPU before anything is built, the main thread only waiting
// on it; so the tiles of every finish the world will be built with (index.html: its landmark's, the land's, the town
// style's) are drawn meanwhile in workers -- one per core, the page being idle then -- each posting back the tile's
// layer as tileLayer would make it. They wait here by key; the first finish that asks takes one as it would a cached
// tile, and a tile not back yet is drawn here as always. Not when the generator records (it writes the canvases out),
// with ?tilearray=0 (a texture of its own wants the canvas), or for a tile pregen/ has. `library`: the pattern
// library's documents as registered -- families, glyphs, murals (the workers register the same).
const AHEAD = new Map(), aheadWorkers = [], aheadQueue = [];
export function drawTilesAhead(finishes, library) {
  if (!TILE_ARRAY || PREGEN.record || typeof Worker === "undefined") return;
  const jobs = new Map(), keys = new Set();
  for (const f of finishes) for (const r of f?.rules ?? []) {
    if (typeof r.pattern !== "string" || !patternOf(r.pattern)) continue;
    const key = finishKey(r);
    keys.add(key);
    if (jobs.has(key) || finishTiles.has(key)) continue;
    if (pregenOn() && PREGEN.tiles.has(tileKey(r.pattern, r.palette, ruleParams(r), r.res))) continue;
    jobs.set(key, { key, pattern: r.pattern, palette: r.palette, params: ruleParams(r), res: r.res });
  }
  TA.planned = keys.size;   // (not enough to size the array by: the modern town plans 67 here and lays 272 layers)
  const queue = aheadQueue, t0 = performance.now();
  queue.push(...jobs.values());
  let n = Math.min(queue.length, 4, navigator.hardwareConcurrency ?? 2), got = 0, failed = 0;
  const done = () => { if (!--n) console.log(`tiles ahead: ${got} of ${jobs.size} drawn in workers in ${((performance.now() - t0) / 1000).toFixed(1)}s` + (failed ? ` (${failed} left to the page)` : "")); };
  const drop = (w) => { w.terminate(); const i = aheadWorkers.indexOf(w); if (i >= 0) { aheadWorkers.splice(i, 1); done(); } };
  for (let i = 0; i < n; i++) {
    const w = new Worker(new URL("./tile_worker.js", import.meta.url), { type: "module" });
    const next = () => { const j = queue.shift(); if (j) w.postMessage(j); else drop(w); };
    w.onmessage = (e) => {
      const m = e.data;
      if (m.err) failed++;
      else if (!finishTiles.has(m.key)) { AHEAD.set(m.key, { size: m.size, repeat: m.repeat, px: m.px, across: m.across }); got++; }
      next();
    };
    w.onerror = (e) => { e.preventDefault(); console.warn("tiles ahead: a worker failed (" + (e.message || "?") + ")"); drop(w); };
    aheadWorkers.push(w);
    w.postMessage({ library, res: TILE_RES });
    next();
  }
}
// THE TILES OF ONE BUILDING, drawn now by as many processors as there are to spare (the asset viewer: assets.html), and
// waited for: the rules' tiles not drawn yet, each by whichever worker is free (tile_worker.js), left in AHEAD for the
// finish that asks. The workers stay for the next building and close after 20 s; what fails is drawn on the page.
const NOW = { workers: [], idle: null, busy: Promise.resolve() };
export function drawTilesNow(rules, library, most = Math.max(1, Math.min(12, (globalThis.navigator?.hardwareConcurrency ?? 2) - 2))) {
  if (!TILE_ARRAY || typeof Worker === "undefined") return Promise.resolve();
  return NOW.busy = NOW.busy.then(drawnBy).then((code) => new Promise((ok) => {
    const bc = bcArray(gpuOf());   // (the array compressed: the workers do it)
    const more = code && (NOW.by ??= new Map([[library, hasher().str(code).json([library.glyphs, library.murals, library.greek].map((d) => Object.entries(d ?? {}).sort((x, y) => (x[0] < y[0] ? -1 : 1)))).str(String(TILE_RES) + bc).hex()]])).get(library);   // (tilestore.js: what a kept tile was drawn by; sorted: the files come in any order)  (once: it is the whole library's text)
    const jobs = new Map();
    for (const r of rules) {
      if (typeof r?.pattern !== "string" || !patternOf(r.pattern)) continue;
      const key = finishKey(r);
      if (!finishTiles.has(key) && !AHEAD.has(key) && !jobs.has(key)) jobs.set(key, { key, pattern: r.pattern, palette: r.palette, params: ruleParams(r), res: r.res, bc, keep: more && more + tileKey(r.pattern, r.palette, ruleParams(r), r.res) });
    }
    // (one pattern in its several colours to one worker, after one another: it keeps the pattern's noise and only colours it)
    const like = new Map();
    for (const j of jobs.values()) { const k = j.pattern + JSON.stringify(j.params); (like.get(k) ?? like.set(k, []).get(k)).push(j); }
    const many = Math.max(4, Math.ceil(jobs.size / most / 2));   // (...but not so many that the others wait for it)
    const queue = [...like.values()].flatMap((l) => Array.from({ length: Math.ceil(l.length / many) }, (_, i) => l.slice(i * many, (i + 1) * many))).sort((a, b) => b.length - a.length);
    if (!queue.length) return ok();
    clearTimeout(NOW.idle);
    while (NOW.workers.length < Math.min(most, queue.length)) {
      const w = new Worker(new URL("./tile_worker.js", import.meta.url), { type: "module" });
      w.postMessage({ library, res: TILE_RES }); NOW.workers.push(w);
    }
    let left = NOW.workers.length;
    const rest = () => { if (--left) return; NOW.idle = setTimeout(() => { dropTileWorkers(); trimTiles(); }, 20000); ok(); };
    for (const w of [...NOW.workers]) {
      let mine = [];
      const next = () => { if (!mine.length) mine = queue.shift() ?? []; const j = mine.shift(); if (j) w.postMessage(j); else rest(); };
      w.onmessage = ({ data: m }) => { if (!m.err) AHEAD.set(m.key, { size: m.size, repeat: m.repeat, px: m.px, levels: m.levels, across: m.across }); next(); };
      w.onerror = (e) => { e.preventDefault(); console.warn("tiles: a worker failed (" + (e.message || "?") + ")"); w.terminate(); NOW.workers.splice(NOW.workers.indexOf(w), 1); rest(); };
      next();
    }
  }));
}
// (the pattern library edited: the next tiles are drawn by workers that have it as it is now)
export function dropTileWorkers() { clearTimeout(NOW.idle); NOW.busy = NOW.busy.then(() => { for (const w of NOW.workers.splice(0)) w.terminate(); }); }
// (the world built: whatever was drawn for it and not asked for is let go, and any worker still drawing stopped)
export function tilesAheadDone() {
  if (TA.planned) console.log(`finish tiles: ${TA.n} layers in an array of ${TA.cap} (${TA.planned} finishes planned ahead)`);
  if (AHEAD.size) console.log(`tiles ahead: ${AHEAD.size} drawn and not asked for`);
  if (aheadWorkers.length) console.log(`tiles ahead: ${aheadWorkers.length} workers still drawing, ${aheadQueue.length} tiles not begun -- stopped`);
  AHEAD.clear(); aheadQueue.length = 0;
  for (const w of aheadWorkers.splice(0)) w.terminate();
}
// THE PREGEN TILES NOT ASKED FOR, let go once the world is built (index.html, at __ready): loadPregen decodes every tile
// its buildings might use -- the modern town 649, ~700 MB of canvases, of which ~270 went into the array and the rest
// were held for nothing. One asked for later (an interior first entered) is drawn from scratch, as without pregen.
export function releasePregenTiles() {
  if (!TILE_ARRAY || PREGEN.record || !PREGEN.tiles.size) return;
  console.log(`pregen tiles: ${PREGEN.tiles.size} not asked for, let go`);
  PREGEN.tiles.clear();
}
// (the tile as a texture of its own: ?tilearray=0 only)
function tileTex(t) {
  if (t.tex) return t.tex;
  const tex = t.tex = new THREE.CanvasTexture(t.canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = t.repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
  tex.minFilter = THREE.LinearMipmapLinearFilter; tex.anisotropy = 8; tex.generateMipmaps = true;
  return tex;
}

// THE TILE ARRAY. Every finish tile is one layer of ONE texture (TILE_RES square, mipmapped and repeating layer by layer,
// as fabric.js keeps the cloths), and each finish -- which tile, how many metres it spans at its scale -- one texel of
// a little table, its SLOT. A finished surface carries its slot per vertex (`aSlot`), so every pattern in the world
// shares a few materials (front or both sides x weathered or dry x open air) and the world's merge joins a building's
// walls, roofs, timbers and furniture into one draw, not one per pattern: in the market's view 81 finish materials
// were 131 of the frame's 255 draws, and three pays every draw on the CPU. A tile's own proportions are stretched to
// the square layer and back by its slot (the table says its metres); its canvas is let go once it is in the array.
// ?tilearray=0: a texture and a material per finish, as before.
export const TILE_ARRAY = typeof location === "undefined" || new URLSearchParams(location.search).get("tilearray") !== "0";
const TILE_RES = 512;
const TA = { n: 0, cap: 0, data: null, node: null, slots: new Map(), info: null, infoData: null, infoNode: null, scratch: null, most: 256 };
// how many layers the GPU device lets one texture array have (index.html asks for up to 2048: renderer requiredLimits);
// past it a finish's tile is not drawn into the array -- it borrows layer 0, a wrong pattern, but the frame is drawn
// (an array made too big is an invalid texture, and every frame that samples it fails: a blank screen)
export function setTileLayers(n, renderer = null) { TA.most = Math.max(16, n | 0); TA.renderer = renderer; }
// THE ARRAY LIVES ON THE GPU ONLY (2026-11-25). three uploads an array texture's layers from one CPU copy of the whole
// array, so that copy was held all game -- a megabyte a layer, 208-310 MB -- and every growth by 16 layers made a new
// copy and sent all of it up again (a 600 MB spike, the GPU process's staging with it). With the renderer known
// (setTileLayers) the texture is made with no data (three makes it on the GPU, `dataReady` false: nothing to upload),
// each layer is written into it as it is drawn, a growth copies the layers GPU to GPU, and the mipmaps are made once
// a batch, after the job that drew the layers (a microtask). Without the renderer -- or while code/build/pregen.py
// records -- the CPU copy as before.
const gpuOf = () => !PREGEN.record && TA.renderer?.backend?.device ? TA.renderer.backend : null;
function tileArray(cap) {   // (grown: a new texture, the same node -- a material built once keeps working)
  const be = gpuOf(), old = TA.node?.value, R = TILE_RES;
  TA.cap = cap;
  let t;
  TA.bc = bcArray(be);
  if (TA.bc) {   // (BC1: the levels made by bc1.js, none by the GPU -- a compressed texture cannot be drawn into)
    const mips = []; for (let w = R; w >= 1; w >>= 1) mips.push({ data: null, width: w, height: w });
    t = new THREE.CompressedArrayTexture(mips, R, R, cap, THREE.RGBA_S3TC_DXT1_Format);
    t.source.dataReady = false;
  } else if (be) {
    t = new THREE.DataArrayTexture(null, R, R, cap);
    t.source.dataReady = false;
  } else {
    const prev = TA.data; TA.data = new Uint8Array(R * R * 4 * cap);
    if (prev) TA.data.set(prev);
    t = new THREE.DataArrayTexture(TA.data, R, R, cap);
  }
  if (!TA.bc) t.format = THREE.RGBAFormat;   // (a compressed one keeps its BC1 format)
  t.type = THREE.UnsignedByteType; t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = !TA.bc; t.anisotropy = 8;
  t.needsUpdate = true;
  if (be) {
    TA.renderer.initTexture(t);   // (made on the GPU now: the layers are written into it before its first frame)
    if (old && TA.n && TA.data) {   // (layers drawn before the renderer was known: up from their CPU copy, which then goes)
      if (TA.bc) for (let L = 0; L < TA.n; L++) putBC(L, bc1Levels(TA.data.subarray(L * R * R * 4, (L + 1) * R * R * 4), R), t);
      else be.device.queue.writeTexture({ texture: be.get(t).texture }, TA.data, { bytesPerRow: R * 4, rowsPerImage: R }, { width: R, height: R, depthOrArrayLayers: TA.n });
      TA.data = null;
    } else if (old && TA.n) {   // (the layers so far, copied over on the GPU: every level of them when compressed)
      const enc = be.device.createCommandEncoder();
      for (let m = 0, w = R; m < (TA.bc ? t.mipmaps.length : 1); m++, w >>= 1) {
        const p = TA.bc ? Math.max(4, w) : w;   // (a compressed level's copy is whole blocks)
        enc.copyTextureToTexture({ texture: be.get(old).texture, mipLevel: m }, { texture: be.get(t).texture, mipLevel: m }, { width: p, height: p, depthOrArrayLayers: TA.n });
      }
      be.device.queue.submit([enc.finish()]);
    }
    if (TA.bc) console.log(`finish tiles: BC1, ${cap} layers ${(cap * bc1Bytes(R) / 2 ** 20).toFixed(0)} MB`);
  } else { TA.up = false; t.onUpdate = () => { TA.up = true; }; }   // (until its first upload the whole array goes up, layers and all)
  if (TA.node) { TA.node.value = t; retire(old); } else TA.node = texture(t);   // (gpuonly.js retire: not old.dispose() -- a stale binding made it again)
  if (be && TA.n && !TA.bc) mipsSoon();
}
// THE COMPRESSED LAYERS (?tilebc=0: RGBA, the GPU's mipmaps, eight times the memory). A layer is compressed in a worker
// (bc1_worker.js, ~35 ms a layer: ~9 s for a town's tiles were it on the main thread) and written when it comes back --
// into whatever array is current then (one grown meanwhile has copied the layer still blank, and gets it now). Without
// workers (node) at once.
const BC_TILES = typeof location === "undefined" || new URLSearchParams(location.search).get("tilebc") !== "0";
const bcArray = (be) => !!be && BC_TILES && be.device.features.has("texture-compression-bc");
function putBC(L, levels, tex = TA.node.value) {
  const be = gpuOf(), gt = be?.get(tex).texture;
  if (!gt) return;
  levels.forEach((l, m) => be.device.queue.writeTexture({ texture: gt, mipLevel: m, origin: { x: 0, y: 0, z: L } }, l.data, { bytesPerRow: l.bytesPerRow, rowsPerImage: l.rows }, { width: l.width, height: l.height }));
}
function compressLayer(L, px) {   // (px: the layer's RGBA, bottom row first -- a copy the worker may keep; bcpool.js)
  if (typeof Worker === "undefined") return putBC(L, bc1Levels(px, TILE_RES));
  compress(px, TILE_RES, TILE_RES).then((levels) => putBC(L, levels));
}
function mipsSoon() {   // (the array's mipmaps, made again once the job drawing layers is done: one pass for a batch of them)
  if (TA.mips) return;
  TA.mips = true;
  queueMicrotask(() => { TA.mips = false; const be = gpuOf(); if (be && TA.node) be.generateMipmaps(TA.node.value); });
}
function tileLayer(t) {   // the tile's first layer, drawn into the array the first time a finish asks for it; a wide painting runs over `across` layers side by side
  if (t.layer !== undefined) return t.layer;
  const n = t.across ?? 1, be = gpuOf();
  if (TA.n + n > TA.most) {
    if (!TA.full) { TA.full = true; console.warn(`finish tiles: the GPU allows ${TA.most} layers in a texture array -- the tiles past them borrow layer 0`); }
    t.px = null; return (t.layer = 0);
  }
  while (TA.n + n > TA.cap) tileArray(Math.min(TA.most, TA.cap ? TA.cap + (be ? 32 : 16) : 64));   // (a spare layer is a megabyte and a third of the GPU's; on the CPU path, of RAM too)
  const R = TILE_RES, row = R * 4, L = t.layer = TA.n; TA.n += n;
  const dst = be ? (TA.scratch1 ??= new Uint8Array(R * row)) : TA.data;   // (on the GPU path a layer at a time, through one scratch layer)
  const tex = TA.node.value, put = (k) => {   // (layer L + k, drawn into dst: up it goes)
    if (TA.bc) compressLayer(L + k, dst.slice());
    else if (be) be.device.queue.writeTexture({ texture: be.get(tex).texture, origin: { x: 0, y: 0, z: L + k } }, dst, { bytesPerRow: row, rowsPerImage: R }, { width: R, height: R });
  };
  const at = (k) => be ? 0 : (L + k) * R * row;
  // (compressed: a layer's own pixels go to the worker as they are -- handed over, not copied -- never through dst:
  //  the copies were a megabyte a layer, ~260 MB of ArrayBuffers a load waiting on the collector)
  if (t.levels) { t.levels.forEach((l, k) => putBC(L + k, l)); t.levels = null; }   // (compressed where it was drawn: tile_worker.js)
  else if (t.px && TA.bc && n === 1 && t.px.byteOffset === 0 && t.px.byteLength === R * row) { compressLayer(L, t.px); t.px = null; }
  else if (t.px) {   // (drawn ahead: the layers as they are made below, made in a worker)
    for (let k = 0; k < n; k++) { dst.set(t.px.subarray(k * R * row, (k + 1) * R * row), at(k)); put(k); }
    t.px = null;
  } else if (TA.bc) {   // (compressed: each layer's canvas pixels turned bottom row first where they are, and handed over)
    const cv = TA.scratch ??= new OffscreenCanvas(R, R), cx = cv.getContext("2d", { willReadFrequently: true }), W = t.canvas.width, H = t.canvas.height;
    const tmp = TA.rowTmp ??= new Uint8Array(row);
    for (let k = 0; k < n; k++) {
      cx.clearRect(0, 0, R, R); cx.drawImage(t.canvas, k * W / n, 0, W / n, H, 0, 0, R, R);
      const px = cx.getImageData(0, 0, R, R).data;
      for (let y = 0, z = R - 1; y < z; y++, z--) {
        tmp.set(px.subarray(y * row, (y + 1) * row)); px.copyWithin(y * row, z * row, (z + 1) * row); px.set(tmp, z * row);
      }
      compressLayer(L + k, px);
    }
  } else {
    const cv = TA.scratch ??= new OffscreenCanvas(R, R), cx = cv.getContext("2d", { willReadFrequently: true }), W = t.canvas.width, H = t.canvas.height;
    for (let k = 0; k < n; k++) {
      cx.clearRect(0, 0, R, R); cx.drawImage(t.canvas, k * W / n, 0, W / n, H, 0, 0, R, R);
      const px = cx.getImageData(0, 0, R, R).data, base = at(k);
      for (let y = 0; y < R; y++) dst.set(px.subarray(y * row, (y + 1) * row), base + (R - 1 - y) * row);   // (bottom row first: as a canvas texture reads)
      put(k);
    }
  }
  if (be) { if (!TA.bc) mipsSoon(); }
  else {
    if (TA.up) for (let k = 0; k < n; k++) tex.addLayerUpdate(L + k);   // (once it is up, only the new layers go up)
    tex.needsUpdate = true;
  }
  if (!PREGEN.record) {   // (in the array now; the generator still writes the tiles out)
    t.canvas = null;
    if (t.pk) PREGEN.tiles.delete(t.pk);   // (and its pregen canvas let go: a decoded tile is a megabyte, and 649 were held)
  }
  return L;
}
function finishSlot(r) {
  const k = r.scale ?? 1, key = finishKey(r) + "|" + k;
  let s = TA.slots.get(key);
  if (s !== undefined) return s;
  s = TA.slots.size;
  if (!TA.info || s * 4 >= TA.infoData.length) {   // (the table, grown by doubling)
    const old = TA.infoData, n = Math.max(256, (old?.length ?? 0) / 2);
    TA.infoData = new Float32Array(n * 4); if (old) TA.infoData.set(old);
    const it = new THREE.DataTexture(TA.infoData, n, 1, THREE.RGBAFormat, THREE.FloatType);
    it.needsUpdate = true;
    if (TA.infoNode) { TA.infoNode.value.dispose(); TA.infoNode.value = it; } else TA.infoNode = texture(it);
    TA.info = it;
  }
  const t = finishTile(r);
  TA.infoData.set([tileLayer(t), 1 / (t.size[0] * k), 1 / (t.size[1] * k), t.across ?? 1], s * 4);
  TA.info.needsUpdate = true;
  TA.slots.set(key, s);
  return s;
}
const finishTexel = wgslFn(`
  fn finishTexel(tiles: texture_2d_array<f32>, samp: sampler, info: texture_2d<f32>, slot: f32, uv: vec2<f32>) -> vec3<f32> {
    let f = textureLoad(info, vec2<i32>(i32(slot + 0.5), 0), 0);
    let st = uv * f.yz + vec2<f32>(0.5);
    let n = max(f.w, 1.0);                                    // (over n layers: which one by u, half a texel in from each side so none wraps to its own far edge)
    let run = fract(st.x) * n;
    let k = min(floor(run), n - 1.0);
    let inside = (run - k) * (1.0 - 1.0 / ${TILE_RES}.0) + 0.5 / ${TILE_RES}.0;
    let s = vec2<f32>(select(inside, st.x, n < 1.5), st.y);
    let stretch = vec2<f32>(n, 1.0);
    return textureSampleGrad(tiles, samp, s, i32(f.x + k + 0.5), dpdx(st) * stretch, dpdy(st) * stretch).rgb;
  }
`);

export const finishTileList = () => [...finishTiles.values()];   // (every tile drawn so far)
// every tile a finish draws with, drawn now (code/build/pregen.py: a town's style bakes its whole range this way)
export function finishTilesOf(finish) { for (const r of finish.rules) if (r.pattern) finishTile(r); }

// THE FINISH MATERIAL: the tile read at the vertex's own pattern coordinates (`aUV`, metres; the tile is `period`
// metres), lit and snowed on exactly as every other building material is (SHADE_K, SNOW_ON)
// MOSS on the roofs: in small patches on any sloped face that looks up (a roof: never a ceiling, never a floor), more
// on the north side where the sun is short -- a dull green over the tiles, the thatch or the slates; only on the older
// roofs (a slow noise over the town: one quarter mossy, another clean)
// GRIME at a wall's foot (finishShade foot): how high the splash reaches (metres) and how dark at the ground
const BARE_OF_MOSS = /sheet metal|gold leaf|glazed|^materials\/(paint|metal|hammered|lacquer)$|^(lead|copper)$/;   // (a finish's pattern or palette that keeps no moss: lead, copper, gilding, glazed tile, painted steel)
export const GRIME = { h: .8, k: .4, streak: .16 };
// HOUSE BY HOUSE (2026-12-03): the same house built once and set down along a street was the same colour every time --
// now the outside walls and roofs drift a little in warmth and brightness over the town, a noise ~15 m across (one
// house's walls near enough one colour, its neighbours a shade warmer or greyer, cleaner or older). ?housevary=0
const HOUSE_VARY = typeof location === "undefined" || new URLSearchParams(location.search).get("housevary") !== "0" ? 1 : 0;   // (streak: how dark the rain's runs down a wall get)
const finishShade = wgslFn(`
  fn finishShade(c: vec3<f32>, nW: vec3<f32>, pW: vec3<f32>, snow: f32, wet: f32, low: f32, pud: f32, sky: vec3<f32>, t: f32, rain: f32, cam: vec3<f32>, foot: f32, moss: f32) -> vec3<f32> {
    let n = normalize(nW);
    let k = ${SHADE_K};
    var cm = c;
    // THE FOOT OF AN OUTSIDE WALL (foot: its height over the building's ground, -1 where that is not known): splashed and
    // damp to knee height, darker and a little green, the line ragged
    if (foot > -0.5 && abs(n.y) < 0.3) {
      let ragged = valueNoise2(vec2<f32>(pW.x + pW.z, foot) * vec2<f32>(1.7, 3.0)) * 0.35;
      let g = (1.0 - smoothstep(${GRIME.h} - 0.3, ${GRIME.h}, foot + ragged - 0.15)) * ${GRIME.k} * (0.65 + 0.35 * (1.0 - clamp(foot / ${GRIME.h}, 0.0, 1.0)));
      cm = cm * (1.0 - g) + vec3<f32>(0.2, 0.22, 0.14) * cm * g * 0.6;
    }
    // RAIN STREAKS on an outside wall: faint darker runs down it, here and there -- narrow across the wall, long down it,
    // stronger lower (the water gathers as it runs) -- from a noise stretched along the wall's height
    if (foot > -0.5 && abs(n.y) < 0.3) {
      let along = pW.x * n.z - pW.z * n.x;
      let st = valueNoise2(vec2<f32>(along * 3.5, pW.y * 0.3)) * valueNoise2(vec2<f32>(along * 0.7 + 11.0, pW.y * 0.12));   // (the second, wide across: runs in patches, or a plain wall reads as planks)
      cm = cm * (1.0 - smoothstep(0.34, 0.56, st) * ${GRIME.streak} * (0.5 + 0.5 * smoothstep(4.0, 0.5, foot)));
    }
    let hv = valueNoise2(pW.xz * 0.065 + vec2<f32>(17.0, 3.0));
    let hw = valueNoise2(pW.xz * 0.065 + vec2<f32>(-9.0, 21.0));
    if (foot > -0.5 && abs(n.y) < 0.3) {   // (walls: warmer or cooler, a touch lighter or darker)
      cm = cm * mix(vec3<f32>(1.0), mix(vec3<f32>(0.95, 0.96, 1.0), vec3<f32>(1.07, 1.03, 0.94), hv) * (0.94 + 0.12 * hw), ${HOUSE_VARY}.0);
    }
    if (n.y > 0.25 && n.y < 0.95 && moss > 0.5) {   // (roofs: newer and redder, or older and browner)
      cm = cm * mix(vec3<f32>(1.0), mix(vec3<f32>(0.93, 0.95, 0.97), vec3<f32>(1.06, 1.0, 0.95), hw) * (0.92 + 0.14 * hv), ${HOUSE_VARY}.0);
    }
    if (n.y > 0.25 && n.y < 0.95) {
      let m = valueNoise2(pW.xz * 2.2) * 0.55 + valueNoise2(pW.xz * 7.0 + vec2<f32>(5.0, 2.0)) * 0.45 + 0.14 * n.z;
      let old = smoothstep(0.45, 0.75, valueNoise2(pW.xz * 0.04 + vec2<f32>(3.0, 7.0)));   // (some roofs old and mossy, some clean)
      cm = mix(cm, mix(cm, vec3<f32>(0.32, 0.4, 0.18), 0.65), smoothstep(0.68, 0.82, m) * 0.38 * old * moss);
    }
    // WET after rain (an outside face only: the material says): darker, the roofs most -- they take the rain full on
    cm = cm * (1.0 - wet * mix(0.1, 0.3, smoothstep(0.2, 0.7, n.y)));
    // ...and PUDDLES on its level faces where the rule says (a square's paving: cloudshadow.js)
    if (pud > 0.5 && n.y > 0.97) { cm = puddleShade(cm, pW, 0.0, 1.0, wet, sky, t, rain, cam); }
    return ${SNOW_ON("cm * k", "low")};
  }
`, [valueNoise, puddleShade]);
const finishMats = new Map();
// a finish rule's texel, from the geometry's `aUV` (and with the tile array its `aSlot`)
function finishColour(r) {
  if (TILE_ARRAY) return finishTexel({ tiles: TA.node, samp: TA.node, info: TA.infoNode, slot: attribute("aSlot", "float"), uv: attribute("aUV", "vec2") });
  const t = finishTile(r), k = r.scale ?? 1;
  return texture(tileTex(t), attribute("aUV", "vec2").div(uniform(new THREE.Vector2(t.size[0] * k, t.size[1] * k))).add(.5)).rgb;
}
// A PICTURE IN A WINDOW (docs/glass.md): lit by what comes through it, not by what falls on it. From inside by day it is
// the sky through coloured glass, brighter the more the sun is on its far side; from outside by day it is dark, the
// lead and glass with the sky glancing off them; at night it glows from outside, as though lamps stood within (every window, whether or not any do), and is nearly black from within.
// The geometry's normal looks out (code/js/arch/finish.js); that holds because a site is only ever translated.
export const GLASS_DARK = uniform(0);   // (the hour: 0 day, 1 night, set by the frame loop)
const glassLight = wgslFn(`
  fn glassLight(c: vec3<f32>, n: vec3<f32>, pw: vec3<f32>, eye: vec3<f32>, dark: f32) -> vec3<f32> {
    let v = normalize(eye - pw);
    let facing = dot(n, v);
    let sun = max(dot(n, normalize(vec3<f32>(${LIGHT.dir.join(", ")}))), 0.0);
    let day = 1.0 - dark;
    let deep = pow(c, vec3<f32>(1.3));   // (thick pot metal: the deep colours deepen more than the pale)
    let within = deep * (day * (1.0 + 0.22 * sun) + dark * 0.05);
    let fresnel = pow(1.0 - abs(facing), 4.0);
    let without = c * (day * 0.16 + dark * vec3<f32>(0.75, 0.62, 0.42)) + vec3<f32>(0.42, 0.5, 0.6) * day * (0.035 + 0.45 * fresnel);
    return select(within, without, facing > 0.0);
  }
`);
export function glassFinishMaterial(r, geo = null) {
  if (TILE_ARRAY) {
    if (!geo) throw new Error("glassFinishMaterial: the geometry is needed (its slot)");
    geo.setAttribute("aSlot", new THREE.BufferAttribute(new Float32Array(geo.attributes.position.count).fill(finishSlot(r)), 1));
  }
  const key = TILE_ARRAY ? "glass" : "glass|" + finishKey(r) + "|" + (r.scale ?? 1);
  let mat = finishMats.get(key);
  if (!mat) {
    mat = new THREE.MeshBasicNodeMaterial({ side: THREE.DoubleSide });
    mat.colorNode = glassLight({ c: finishColour(r), n: attribute("normal", "vec3"), pw: positionWorld, eye: cameraPosition, dark: GLASS_DARK });
    mat.userData.finish = key;
    finishMats.set(key, mat);
  }
  return mat;
}
// the light a window throws on the floor (castLight, code/js/arch/finish.js): the same picture, added to what's under it, as much as there's sun
const CAST = .5;
export const GLASS_SUN = uniform(1);   // (how much sun there is: as the buildings' shadows have it, set by the frame loop)
export function castLightMaterial(r, geo) {
  if (TILE_ARRAY) geo.setAttribute("aSlot", new THREE.BufferAttribute(new Float32Array(geo.attributes.position.count).fill(finishSlot(r)), 1));
  const key = TILE_ARRAY ? "cast" : "cast|" + finishKey(r) + "|" + (r.scale ?? 1);
  let mat = finishMats.get(key);
  if (!mat) {
    mat = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false });
    mat.colorNode = finishColour(r).mul(GLASS_SUN.mul(CAST));
    mat.userData.finish = key;
    finishMats.set(key, mat);
  }
  return mat;
}
// a finish rule's material, for the geometry `geo` (its `aUV`, metres) -- which, with the tile array, is given its slot
export function finishMaterial(r, side, open = false, geo = null) {   // open: an open-air site's (snow at any height)
  const pud = !!r.puddles;   // (a rule's `puddles`: open ground under the sky -- a square's paving -- rained on, puddles in its hollows)
  const outside = pud || (r.side !== "in" && r.surface !== "ceiling" && r.surface !== "floor");   // (rained on: not a room's inside, a ceiling or a floor)
  if (TILE_ARRAY) {
    if (!geo) throw new Error("finishMaterial: the geometry is needed (its slot)");
    geo.setAttribute("aSlot", new THREE.BufferAttribute(new Float32Array(geo.attributes.position.count).fill(finishSlot(r)), 1));
  }
  const footKnown = outside && !pud && !r.item && r.align !== "part" && !r.offset && !r.map && !r.turn;   // (finishShade's grime: the pattern's v is the height)
  const bare = r.moss === false || BARE_OF_MOSS.test(r.pattern ?? "") || BARE_OF_MOSS.test(r.palette ?? "");   // (metal and glaze: nothing roots on them; a kept monument: cleaned -- the rule's moss: false)
  const see = r.opacity < 1 ? `|op${r.opacity}` : "";   // (see-through: a window's glass -- drawn after the solid, writing no depth)
  const key = TILE_ARRAY ? `array|${side ?? ""}${outside ? "" : "|dry"}${open ? "|open" : ""}${pud ? "|pud" : ""}${footKnown ? "|foot" : ""}${bare ? "|bare" : ""}${see}`
                         : finishKey(r) + "|" + (r.scale ?? 1) + "|" + (side ?? "") + (outside ? "" : "|dry") + (open ? "|open" : "") + (pud ? "|pud" : "") + (footKnown ? "|foot" : "") + (bare ? "|bare" : "") + see;
  let mat = finishMats.get(key);
  if (!mat) {
    const c = finishColour(r);
    mat = new THREE.MeshBasicNodeMaterial({ side: side === "double" ? THREE.DoubleSide : THREE.FrontSide });
    mat.colorNode = finishShade({ c, nW: normalWorld, pW: positionWorld, snow: uniform(0).setGroup(renderGroup).onRenderUpdate(() => SNOW.value),
                                  wet: uniform(0).setGroup(renderGroup).onRenderUpdate(() => outside ? WET.value : 0), low: float(open ? 1 : 0),
                                  pud: float(pud ? 1 : 0), sky: PUDDLE.sky, t: PUDDLE.t, rain: PUDDLE.rain, cam: cameraPosition,
                                  // (a wall's height over the building's ground is its pattern's v -- architecture.js face mapping -- unless the
                                  //  pattern is laid from each part's foot, `align: part`, or moved: then not known)
                                  foot: footKnown ? attribute("aUV", "vec2").y : float(-1), moss: float(bare ? 0 : 1) }).mul(landShade());
    if (see) { mat.transparent = true; mat.opacity = r.opacity; mat.depthWrite = false; }
    mat.userData.finish = key;
    finishMats.set(key, mat);
  }
  return mat;
}

// wood with grain: door panels and shutters the demo hinges (patterns ride with the object anyway)
// wood with grain: the material is shared, the colour comes from the geometry (paintGeometry)
export const woodMaterial = () => archMaterial(undefined, "wood");

// A PLAIN STONE, for looking at a definition on its own: the world's own light-free shading (how bright a
// face is says which way it points) with no pattern and nothing baked behind it. FLAT SHADING WITHOUT VERTEX
// NORMALS -- architecture wants every face flat and every corner sharp, and the engine wants its vertices
// WELDED, which pull against each other -- so the normal is taken per pixel from the derivatives of the world
// position. The face is then exactly as flat as it is. (arch_lab.html and assets.html draw with it.)
let plainCache = null;
export function plainStone(base = [.80, .76, .66]) {
  const fn = plainCache ?? (plainCache = wgslFn(`
    fn plainStone(pw: vec3<f32>, eye: vec3<f32>, base: vec3<f32>) -> vec3<f32> {
      var n = normalize(cross(dpdx(pw), dpdy(pw)));
      if (dot(n, eye - pw) < 0.0) { n = -n; }
      let k = ${lightWGSL("n")};
      return base * k;
    }
  `));
  const mat = new THREE.MeshBasicNodeMaterial({ side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
  mat.colorNode = fn({ pw: positionWorld, eye: cameraPosition, base: vec3(...base) }).mul(landShade());
  return mat;
}
