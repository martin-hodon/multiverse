// THE BEASTS WATER RUNS FROM: the carved components a fountain may use, each by a short name -- `use` its component, `unit` what
// its `S` is for a beast one metre big, `params` its others, `spout` where the water leaves it [x, y, z] at one metre, facing +z.
const own = (name, spout) => ({ use: `components/fountain-${name}`, unit: 1, spout });
export const BEASTS = {
  dolphin: own("dolphin", [0, .07, .55]), swan: own("swan", [0, .97, .6]), frog: own("frog", [0, .46, .46]), turtle: own("turtle", [0, .3, .7]),
  lion: own("lion", [0, .74, .66]), mask: own("mask", [0, -.17, .34]), dragon: own("dragon", [0, .79, .76]),
  "resting lion": { use: "components/couchant-lion", unit: 1.6, params: { plinthH: .25 }, spout: [0, .95, .55] },
  serpent: { use: "components/serpent-head", unit: 1, params: {}, spout: [0, .3, .8] },
};
export const isBeast = (k) => Object.hasOwn(BEASTS, k ?? "");
