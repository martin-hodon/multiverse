// THE TURN OF THE SEASONS: what the plants wear now, on its way to what the season asks for. The trees stay as they stand;
// their look alone changes, a little every frame -- the green turns, the last leaves come down, the wood stands bare for a
// moment, and the new green or the blossom comes in. (Turned leaves never go green again on the branch: out of autumn the way
// leads through the bare wood.)
//
//   const season = createSeason(SEASON, at)      SEASON: the plants' uniforms (render.js); at: the season it starts in, LOOKS' index
//   season.to(n)                                 turn to season n
//   season.update(dt)                            each frame
//   season.now                                   { autumn, bare, bloom, fruit, litter }, 0..1 each
export const LOOKS = [   // summer, half autumn, full autumn (some of it fallen already), spring
  { autumn: 0, bare: 0, bloom: 0, fruit: .6, litter: 0 },
  { autumn: .45, bare: 0, bloom: 0, fruit: 1, litter: .5 },
  { autumn: .9, bare: .2, bloom: 0, fruit: 1, litter: 1 },
  { autumn: 0, bare: 0, bloom: 1, fruit: 0, litter: 0 },
];
export const TURN = 14;   // (seconds from nothing to all of any one of them)

export function createSeason(SEASON, at = 0) {
  const now = { ...LOOKS[at] };
  let goal = LOOKS[at];
  const wear = () => { for (const k of ["autumn", "bare", "bloom", "fruit"]) SEASON[k].value = now[k]; };
  const towards = (want, step) => { for (const k in want) now[k] += Math.max(-step, Math.min(step, want[k] - now[k])); };
  wear();
  return {
    now,
    to(n) { goal = LOOKS[n]; },
    update(dt) {
      if (now.autumn > goal.autumn) {   // the old leaves come down first; no leaf left, the next are green
        towards({ bare: 1, bloom: 0, fruit: 0 }, dt / TURN);
        if (now.bare === 1) now.autumn = goal.autumn;
      } else towards(goal, dt / TURN);
      wear();
    },
  };
}
