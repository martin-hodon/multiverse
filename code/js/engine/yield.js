// AN ARM YIELDS TO THE CLOTH BESIDE IT (2026-12-30): a hand swinging, dancing or resting against a wide skirt lies on it, not
// in it. The arms lean out for a skirt at rest (people.js SKIRT_LEAN); a stride, a sway and every gesture turn them from there,
// so it is the POSED arm that is looked at: how deep its forearm and hand lie in the hanging cloth, and the whole arm swung
// out about its shoulder by as much. One pass over a finished pose (skeleton.js writeAnimal), for every gait and gesture.
//
//   yieldsOf(parts)                        the arms of a compiled figure and the cloth beside each, or null (once a figure)
//   yieldArms(yields, parts, mats, ends)   the pass: `mats` the parts' frames, `ends` { A, B, C, base, forward, held(i), grips(i), moved(i) }
//   girthAt(p, u, out, forward)           a limb's radius at `u` along it toward `out`, its sleeve on: a hand is flat, palm in
//   clothAt(p, s, th)                      how far a hanging part's cloth is from its axis, `s` down it, `th` round from the front
//
// Left alone: an arm the cloth is DRAPED over (a cloak: shell.js CLING lays the cloth on it), and one HELD in a position
// (a statue's, a trade's: posed against what it touches).
import * as THREE from "three";
import { reachAt } from "./loft.js";
import { wrapPi } from "../base/num.js";

// `touch`: the share of the limb's radius that may lie in the folds; `most`: how far an arm is swung (radians); `at`: where
// along a forearm and a hand it is looked at; `turns`: how often (the second look finds what the first turn brought in)
const YIELD = { touch: .2, most: .6, at: [0, .25, .5, .75, 1], turns: 3 };

export const clothAt = (p, s, th) => (p.dress.loft ? reachAt(p.dress.loft, s, th)
  : (p.r1 + ((p.r2 >= 0 ? p.r2 : p.r1) - p.r1) * s / p.pA.distanceTo(p.pB)) / Math.hypot(Math.cos(th) / (p.clip[3] || 1), Math.sin(th)));
export function girthAt(p, u, out, forward) {
  const r = p.r1 + ((p.r2 >= 0 ? p.r2 : p.r1) - p.r1) * u, f = p.palm ? out.dot(forward) : 1;
  return r * Math.hypot(f, (p.flat || 1) * Math.sqrt(Math.max(0, 1 - f * f))) + (p.dress?.layers ?? []).reduce((s, l) => s + (l.thick ?? 0), 0);
}
// (a piece that hangs: it stands off the body, unfolded, and ends at a hem -- not a hood's ball or a hat)
export const hangs = (p) => !!(p.dress?.standing && !p.dress.folded && p.clip && p.clip[1] < 50);

export function yieldsOf(parts) {
  const within = (i, root) => { for (; i >= 0; i = parts[i].parentIdx) if (i === root) return true; return false; };
  const cloth = parts.flatMap((p, i) => (hangs(p) ? [i] : []));
  const arms = parts.flatMap((p, i) => (/^arm[LR]$/.test(p.id) ? [i] : [])).flatMap((arm) => {
    const chain = parts.flatMap((p, i) => (within(i, arm) ? [i] : []));
    const beside = cloth.filter((i) => !chain.includes(i) && !/^(arm|fore|hand)/.test(parts[parts[i].parentIdx]?.id ?? "") && !parts[i].cling?.over.includes(arm));
    const limbs = chain.filter((i) => /^(fore|hand)[LR]$/.test(parts[i].id));
    return beside.length && limbs.length ? [{ arm, chain, beside, limbs }] : [];
  });
  return arms.length ? arms : null;
}

const V = () => new THREE.Vector3();
const _a = V(), _ax = V(), _f = V(), _l = V(), _p = V(), _q = V(), _out = V(), _o = V(), _turn = V(), _v = V();
const _m = new THREE.Matrix4(), _mr = new THREE.Matrix4(), _mt = new THREE.Matrix4();
const get = (v, F, k) => v.fromArray(F, k * 3);

// how deep a limb lies in the cloth at `_p`, `u` along it; the way out of it left in `_q`
function depthIn(p, i, limb, u, { A, B, base, forward }) {
  get(_a, A, base + i); get(_ax, B, base + i).sub(_a);
  const L = _ax.length();
  if (L < 1e-4) return 0;
  _ax.divideScalar(L);
  const s = _q.subVectors(_p, _a).dot(_ax);
  if (s < Math.max(0, p.clip[0]) || s > Math.min(L, p.clip[1])) return 0;
  _q.addScaledVector(_ax, -s);
  _f.copy(forward).addScaledVector(_ax, -forward.dot(_ax)).normalize();
  _l.crossVectors(_f, _v.set(0, 1, 0)); _l.addScaledVector(_ax, -_l.dot(_ax)).normalize();
  const th = Math.atan2(_q.dot(_l), _q.dot(_f)), wrap = p.dress.layers.at(-1)?.wrap, d = _q.length();
  if (d < 1e-4 || (wrap && Math.abs(wrapPi(th - wrap[0])) > wrap[1])) return 0;
  _q.divideScalar(d);
  return clothAt(p, s, th) + girthAt(limb, u, _q, forward) * (1 - YIELD.touch) - d;
}

export function yieldArms(yields, parts, mats, ends) {
  const { A, B, C, base, moved, held, grips } = ends;
  for (const Y of yields) {
    if (held?.(Y.arm)) continue;
    let left = YIELD.most;
    for (let n = 0; n < YIELD.turns && left > 0; n++) {
      get(_o, A, base + Y.arm);
      let turn = 0;
      for (const i of Y.limbs) for (const u of YIELD.at) for (const c of Y.beside) {
        _p.lerpVectors(get(_v, A, base + i), get(_turn, B, base + i), u);
        const need = depthIn(parts[c], c, parts[i], u, ends);
        if (need <= 0) continue;
        // (turned about the axis square to the arm and to the way out: `need` metres that way)
        _p.sub(_o); _turn.crossVectors(_p, _q);
        const lever = _turn.length();
        if (lever > .05 && need / lever > turn) { turn = need / lever; _out.copy(_turn).divideScalar(lever); }
      }
      if (!turn) break;
      turn = Math.min(turn, left); left -= turn;
      _m.makeTranslation(_o.x, _o.y, _o.z).multiply(_mr.makeRotationAxis(_out, turn)).multiply(_mt.makeTranslation(-_o.x, -_o.y, -_o.z));
      for (const i of Y.chain) {
        const up = grips?.(i);   // (a hand that holds something goes along but does not tip: a spear stays upright)
        _v.setFromMatrixPosition(mats[i]);
        const M = up ? _mt.makeTranslation(..._p.copy(_v).applyMatrix4(_m).sub(_v).toArray()) : _m;
        mats[i].premultiply(M);
        for (const F of [A, B, C]) get(_v, F, base + i).applyMatrix4(M).toArray(F, (base + i) * 3);
        if (up) moved?.(i);
      }
    }
  }
}
