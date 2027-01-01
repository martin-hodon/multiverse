// THE DEPTH BUFFER, FAR PLANE AT ZERO (2026-12-30). Depth kept the usual way (0 at the eye's near plane, 1 far off, 24 bits) spends
// nearly all its steps on the first metres: with the near plane at 20 cm a step is 3 mm at 100 m, 12 mm at 200, 75 mm at 500 --
// so a string course, a window's frame or a tile a centimetre proud of its wall fought it for every pixel across the square,
// flickering with each step of the eye. Turned round (1 near, 0 far) in 32-bit floats, whose own steps grow finer toward 0,
// the two cancel: a step is well under a millimetre at any distance here.
//
//   new THREE.WebGPURenderer({ ...DEPTH, ... })   three then turns its cameras, clears and comparisons itself
//   await renderer.init(); depthTurned(renderer)     what three leaves as it was: polygon offsets, the order of drawing
//   REVERSED                                      for whoever reads or compares depths on their own (sunshadow.js)
//
// ?depth=plain: as it was, to compare.
export const REVERSED = typeof location === "undefined" || new URLSearchParams(location.search).get("depth") !== "plain";
export const DEPTH = { reversedDepthBuffer: REVERSED };

// A material's POLYGON OFFSET still says "further off" with a plus: turned round here, where every pipeline is made (three
// hands it on as it is). Its units are steps of the buffer, now some hundreds of times finer: UNIT brings them back to size.
const UNIT = 256;
function offsetsTurned(renderer) {
  const device = renderer.backend?.device;
  if (!REVERSED || !device || device.offsetsTurned) return;
  device.offsetsTurned = true;
  const turned = (d) => {
    const s = d.depthStencil;
    if (!s || !(s.depthBias || s.depthBiasSlopeScale)) return d;
    return { ...d, depthStencil: { ...s, depthBias: -(s.depthBias ?? 0) * UNIT, depthBiasSlopeScale: -(s.depthBiasSlopeScale ?? 0) } };
  };
  for (const make of ["createRenderPipeline", "createRenderPipelineAsync"]) {
    const own = device[make].bind(device);
    device[make] = (d) => own(turned(d));
  }
}

// THE ORDER OF DRAWING. Nearness runs the other way round, so three sorts its lists as ever and then turns them over whole --
// and with the distances the orders asked for (renderOrder) are turned over too: the sky, first of the see-through things, was
// drawn last of them, over the rain, the snow and the smoke. These two sort by the distance as three does and by the orders
// backwards, so that its turning over puts both right.
const ordersBack = (a, b) => b.groupOrder - a.groupOrder || b.renderOrder - a.renderOrder;
function ordersTurned(renderer) {
  if (!REVERSED) return;
  renderer.setOpaqueSort((a, b) => ordersBack(a, b) || a.z - b.z || a.id - b.id);
  renderer.setTransparentSort((a, b) => ordersBack(a, b) || b.z - a.z || a.id - b.id);
}
export function depthTurned(renderer) { offsetsTurned(renderer); ordersTurned(renderer); }
