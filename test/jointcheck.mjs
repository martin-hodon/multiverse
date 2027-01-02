// THE JOINTS OF EVERY SCULPTED ANIMAL LIE IN ITS BODY (2026-12-29): a bone turns about its joint, and a joint left behind when
// the drawing was scaled or moved -- the wildebeest's tail hung on a point 47 cm off, behind and above it, the muskox's 37 --
// swings what it carries through a wide arc right at its root. Every joint whose bone moves by itself and carries a drawn
// shape is asked how far outside the body's field it is, against the animal's length.
//
//     node test/jointcheck.mjs            # every look
//     node test/jointcheck.mjs yak cow    # those (names holding a word)
import { load, argWords } from "./nodeenv.mjs";
const [{ allLooks }, { sculptOf }, { field }] = await Promise.all(["code/js/creatures/species.js", "code/js/creatures/bodyspec.js", "code/js/creatures/sculpt.js"].map(load));

const LEAST = .03;   // (of the animal's length: nearer than that it is a joint at the skin)
const OPEN = /^(jellyfish|nautilus|orthoceras|endoceras|swallow)$/;   // (turned about a middle that is hollow by nature, or perched about the ground under the feet)
const words = argWords(), seen = new Set();
let n = 0, bad = 0;
for (const def of allLooks()) {
  if (words.length && !words.some((w) => def.name.includes(w))) continue;
  const { sculpted: body, parts } = sculptOf(def);
  if (!body || OPEN.test(def.name)) continue;
  n++;
  // (a tail's thin end is a detail: a tube all the same)
  const thin = body.details.filter((p) => p.type === "sweep" || p.type === "tube").map(({ cut, shrink, ...p }) => p);
  const F = field([...body.prims.filter((p) => !p.sub && !p.paint), ...thin]), L = Math.max(...F.box.hi.map((v, c) => v - F.box.lo[c]));
  const drawn = new Set([...body.prims, ...thin].flatMap((p) => [p.bone, ...(p.chain ?? [])]));
  parts.forEach((p, i) => {
    if (p.anim?.wing || !(p.anim || p.ik) || !drawn.has(p.id)) return;
    const off = F.dist(...body.rest[i]) / L, key = `${def.name} ${p.id} ${off.toFixed(3)}`;
    if (off < LEAST || seen.has(key)) return;
    seen.add(key); bad++;
    console.log(`${def.name}: the joint of ${p.id} hangs ${(off * 100).toFixed(1)} % of its length outside the body (at ${body.rest[i].map((v) => v.toFixed(2)).join(", ")})`);
  });
}
console.log(`${n} looks, ${bad} joints in the air`);
console.log(bad ? "FAIL" : "PASS");
process.exit(bad ? 1 : 0);
