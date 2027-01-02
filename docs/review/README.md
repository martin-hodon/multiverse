# Review of multiverse and welle, 31 December 2026

A review of both codebases for readability, architecture, good practice and performance. **Nothing was changed**: this is findings and next
steps. Six reviewers each read one area; the detail, with file, function, evidence, instructions, effort and risk, is in their reports.
This page says what the findings have in common and in which order to act.

| report | area | findings |
|---|---|---|
| [1-game-shell.md](1-game-shell.md) | `index.html`, the other pages, play, people, items, sound | SHELL-01 to 16 |
| [2-world.md](2-world.md) | the architecture engine, land, country, town, wildlife | WORLD-01 to 18 |
| [3-engine.md](3-engine.md) | rendering, creatures, plants, sky, patterns, Rust | ENG-01 to 22 |
| [4-pipeline-tests-docs.md](4-pipeline-tests-docs.md) | generators, assets, checks, documents | PIPE-01 to 16 |
| [welle 1-map.md](../../../welle/docs/review/1-map.md) | the map, the sky, map tools, offline use | MAP-01 to 22 |
| [welle 2-language-notes-flags.md](../../../welle/docs/review/2-language-notes-flags.md) | German, the other languages, notes, flags | LANG-01 to 24 |

**How sure it is.** The findings come from reading, counting and short measurements in node; no browser was run. I checked again, against the
code: SHELL-01 and the loop of SHELL-03, WORLD-01, WORLD-02 (the two differing sets), ENG-01 (the four files in the key), PIPE-04 and PIPE-06
(the import that is not found; `formcheck`'s complaint about `periods.json` is fixed since). The others stand as their report states them, each with its own degree of certainty.

## What the two codebases do well

- No build step, few dependencies, plain modules, data in files: easy to run, and most of it easy to follow from the top.
- The Python and JavaScript readers of the folded formats agree on all 1,338 architecture and creature files (measured).
- Pure cores with small interfaces exist and work: `economy.js`, `finish.js`, the `PART_TYPES` and `GOODS` tables, the landscape's `STAGES`.
  These are the pattern the rest should be moved towards.
- The geometry of buildings is well guarded by checks.

## The six themes

**1. There is no safety net under the source itself.** In multiverse the last commit is of 26 December; since then the restructured tree is
uncommitted (about 3,500 changed paths; `code/` and `test/` are untracked). Until that is committed, no refactoring below is safe. *(PIPE-04, SHELL-16)*

**2. Generated files have no owner.** A generator re-run can silently undo later work, and nothing notices: it happened twice on the day of the
review (the platypus; Melk Abbey), both times caught only by comparing by hand. The way out: one owner for every file, one guarded writer,
later passes kept as recorded functions, and a drift check. welle has the same illness in another form: stale notes, stale offline
lists, map data that cannot be rebuilt from what is committed. *(PIPE-01 to 03, LANG-04, MAP-06, MAP-16)*

**3. Caches are keyed by hand-kept lists of source files.** Some lists are too short, so old results stay in use (grown lands, creatures' bodies);
all of them hash the raw text, so a changed comment throws away half an hour of work -- which is why tidying those files is avoided.
One mechanism should follow the real imports and hash the code without its comments. This unlocks most of the refactoring. *(WORLD-01, ENG-01, SHELL-06)*

**4. A few very large scopes hold everything together.** `index.html` has 1,397 names in one scope, 200 of them changing; `shell.js` has one shader
function of 1,160 lines; `assemble.js` holds 55 part types; `sentences.js` is one function of 1,881 lines; `flags.js` is 575 kB; 27 of the
map's 36 modules import each other in a circle. The consequence is the same everywhere: one new thing (a monument, an activity, a map
layer) means editing five to nine places. The reports give the seams and an order in which each step is only a move.
*(SHELL-02, SHELL-05, WORLD-03, WORLD-04, WORLD-08, ENG-05, MAP-04, MAP-05, LANG-03, LANG-08)*

**5. Failure is silent.** A dead worker leaves its body or leaves missing for ever; a failed download counts as "empty" until the page is reloaded;
one exception stops the whole frame; a hidden tab makes up all its missed time in one frame; offline copies answer for the wrong
page. Each is a small repair. *(ENG-02, ENG-04, SHELL-03, SHELL-05, MAP-01 to 03, LANG-14)*

**6. The contracts are only in people's heads, and the comments tell history.** The part record of the architecture engine and the packed format of the
bodies are written down nowhere; small helpers exist up to 17 times; about a third of `index.html` is comment, much of it dated history; `arch.md`,
`world.md` and `engines.md` are diaries. Keep the reason for a rule beside it in a line or two; move the history to the commit messages. *(WORLD-02, WORLD-09, ENG-06, ENG-20, SHELL-11, PIPE-13)*

## Performance, by what is gained

| what | cost now | how known | finding |
|---|---|---|---|
| German word-form index | 7.6 to 10.2 s of CPU before reading help works; 4.5 to 4.9 s with cached rule tables | measured in node | LANG-01 |
| a first visit to welle | about 65 MB downloaded unasked; the map fetched twice | counted / by reading | LANG-02, MAP-09 |
| finishing a building not in the cache | 0.6 to 2.5 s each | measured in node | WORLD-06 |
| floor queries while walking | 6 to 11 µs each, several per step, an array each time | measured in node | SHELL-04 |
| reading `world.txt` | 0.44 s on the main thread | measured in node | MAP-10 |
| the check suite | 8 minutes, four checks are 76 % of it | logs | PIPE-07 |

## In which order

Every step can be shipped alone. **First the ground, then the small repairs, then the large moves.**

*Step 0 -- the ground (a day; needs your decision on the first)*
1. Commit both trees as they are, after a look at the ignore rules (PIPE-04, PIPE-11).
2. Repair the checks that cannot run: `?probe` (SHELL-01), `archcheck.py`, `wasmcheck.py`, `place.py` (PIPE-06). Add a check for undeclared names.
3. Switch off `svg2d/build.py`, which would overwrite 2,203 pictures if run without arguments (PIPE-05).

*Step 1 -- small repairs with a large effect (each a few lines to an hour or two)*
4. welle offline: `root.js` in the lists, one cache per app, a failed download is an error and not "empty" (MAP-01 to 03).
5. A limit on catching up missed ticks; each system of the frame guarded on its own (SHELL-03, SHELL-05).
6. Workers that fail settle their jobs; a full bucket says so (ENG-02, ENG-04); heads that never turn (ENG-03).
7. The cached rule tables of the German index (LANG-01). Seats and berths (WORLD-07). Keys (SHELL-07).

*Step 2 -- the mechanisms that make the rest safe (days)*
8. One cache key from the real imports, comments left out (theme 3). It costs one rebuild of the caches.
9. One guarded writer with owners, the census of part counts, the drift check (PIPE-01 to 03, PIPE-08).
10. The rendered flags' hash and the sentence tests run from node (LANG-07, LANG-08); a WGSL validator (ENG-13).

*Step 3 -- write the contracts down (days)*
11. `arch/kinds.js` and `arch/part.js`; one module for the packed bodies; one for what is used of three.js's insides, before any upgrade (WORLD-02, ENG-06, ENG-07).
12. One small vector and polygon library instead of the copies (WORLD-09, ENG-17, SHELL-13, MAP-20).

*Step 4 -- the large moves, each only moving code, each proved by an unchanged result (weeks, in small steps)*
13. `index.html`: owned state first (`player`, `env`, `sim`, `walk`), then the leaves, the world's building last (SHELL-02).
14. `assemble.js`, `architecture.js`, `shell.js`: split along the lines given, the hash or the shader text staying equal (WORLD-03, WORLD-04, ENG-05).
15. welle: a layer as one object that registers itself; the cycle broken; `sentences.js` and `flags.js` split (MAP-04, MAP-05, LANG-03, LANG-08).

*Alongside*: new code follows the pure-core pattern; comments and documents are turned from history to reference in the files that are being touched anyway (theme 6).

## For you to decide

- Committing the trees (step 0).
- In welle, whether the untracked `data/notes-new/` replaces `data/notes/`; the notes should not be rebuilt before that (LANG-04).
- ~~Which WGSL validator to add~~: `naga`, 2027-01-01 (`test/wgslcheck.mjs`, ENG-13 step 1).
- When to take the one rebuild of all caches that step 8 costs.
- ~~Whether a first visit to welle may download its 65 MB, or asks first~~: it may, 2027-01-01 (LANG-02 steps 1 and 4 still save traffic).

## Added after the review, the same day

Two finds from later work bear the themes out:
- **Theme 5, silent failure.** In worlds with a wide home square a quarter of the land past the border was never drawn: `country.js` asked for
  tiles beyond the view and struck them off its own list again. Nothing reported it, and `countrycheck` tested the land but not the choice of tiles.
  The choice is now a pure module of its own (`country/cover.js`) with a test that fails on the old logic: a small example of the pattern proposed here.
- **Theme 2, files without an owner.** `belvedere.py` can no longer be run over its own asset, so the Lower Belvedere came as a second script that owns
  its parts by name. That works for one building; it is not a substitute for the guarded writer (PIPE-01 to 03).

## Not covered

Nothing was run in a browser, so there are no real frame times or memory figures. Several large files were read only in outline; each report ends with its own list.
