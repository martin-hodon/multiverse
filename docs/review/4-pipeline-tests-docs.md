# Review 4: asset pipeline, tests and docs

Reviewed on 2026-12-31 by reading. No generator, browser or full check run was started. Numbers marked MEASURED come from a
run (mine or a log in `temp/`), COUNTED from a script over the files, ESTIMATED from reading. The tree changed during the
review, so function names are given with the line numbers. How each count was made is in section 4.

## 1. Map

| layer | what | size (COUNTED) |
|---|---|---|
| Generators | `code/tools/archgen` (334 .py), `creaturegen` (about 550 .py in 60 folders), `svg2d` (77), `modern` (23), `glyphgen` (7), top level (32) | about 115,000 / 72,000 / 69,000 / 9,900 / 600 / 9,000 lines |
| Folding (Python) | `archgen/folded.py`, `solids.py`, `carved.py`, `alike.py`; `creaturegen/creaturefold.py` (uses the first two) | small, imported by almost every writer |
| Definitions | `assets/**/*.json`: 3,327 files, 45 MB; `assets2d/`: 5,581 SVG files made from 200 text files, 84 MB on disk | `assets/index.json` lists 3,318 |
| Unfolding (JS) | `code/js/arch/folded.js` (32 lines), `solids.js` (138), `code/js/creatures/creaturefold.js` (69) | called by `assemble.js`, `creatures.js`, `test/nodeenv.mjs` |
| Cache and build | `code/build/pregen.py`, `headless.py`, `build.py`, `textures.py` | 558 lines; the cache `local/pregen` is 1.3 GB |
| Checks | `test/checks.mjs` runs 30 checks; 20 more files in `test/` are not in its list (several are imported by `asmcheck.mjs`) | about 2,850 lines |
| Docs | 38 files in `docs/`, `README.md`, two tool READMEs | 19,400 lines, 1.8 MB |

Data flows one way in principle: generator -> JSON -> unfold -> engine -> cache. In practice the JSON is also an INPUT: passes
(`creaturegen/limbs`, `sharp`, `sweep`, `slim`, `aud`; `archgen/interiors.py`; `tools/place.py`, `jsonedit.py`, `addrule.py`,
`mergeparts.py`) read a definition, change it and write it back. Nothing records which of them has run on a file.

## 2. What works well (keep)

- **The folded formats are sound.** I unfolded all 1,338 architecture and creature files with the JS readers and with the Python
  readers and compared the values: no difference (MEASURED). `creaturefold.folded_text` refuses to write what does not read back.
- **`kit.Doc` / `kit.write_json`** (`archgen/kit.py`): one writer, a part name given twice is an error, one line to a part.
- **`church.dress` and `interiors.apply`**: a pass that marks what is its own (`_inside`) and replaces it on a second run. This
  is the pattern for every pass.
- **`creaturegen/limbs/primates.py`**: a pass that says what it runs after, checks for the pieces it needs, and does nothing
  otherwise.
- **`dwellings.py` `REBUILT`** (line 457): a generator that knows which files are no longer its own and skips them.
- **`newasset.py`, `register.py`, `jsonedit.py`, `addrule.py`**: refuse to overwrite, touch only the lines they must.
- **`test/checks.mjs` and `test/nodeenv.mjs`**: one process a check, one line a result, one shared environment and asset reader.
  Each check's header says which real fault led to it.
- **`docs/pic2d.md`** is reference in the present tense, 123 lines, format first. Use it as the model for the others.

## 3. The generator problem in depth

**Which side is the source of truth? The JSON, for creatures and for everything edited by hand; the script, for most landmarks.**
The code does not say so per file, and that is the fault.

*Creatures: drift is the normal state.*
- `creaturegen/README.md` line 8 says "The JSON is the source of truth" and that re-running a script can undo a later fix. Its
  list of scripts that reproduce their files is dated 2026-11-07; the sharp pass (11-08), the brushes and sheets (11-21/22) and
  the slimming (12-27) came later.
- The slimming pass alone (`slim/idle.mjs`, README line 60) took 875 shapes out of **363 species**, of 588-592 files. Re-running
  the generator of any of those puts the shapes back. So about 60 % of the species or
  more should not equal their generator's output (concluded from the README's record; no generator was run).
- Independent sample (COUNTED): in 71 generators with a species of the same name, 849 shapes have a literal id and place. 35 of
  those ids are gone from the JSON, spread over 20 of the generators. This is a lower bound: ids made by f-strings are not seen.
- The platypus shows it: `rework/small/platypus.py` writes the whole file; `limbs/platypus.py` (2026-12-31) replaces the legs,
  hands, webs, claws and spur. Running the first alone restores the old legs, prints "wrote" and exits 0. The first file does not
  mention the second. `limbs/primates.py` does the same to 12 species, `limbs/estemmenosuchus.py` to one.

*Landmarks: much less drift than assumed.*
- 129 of 288 landmarks have a script of the same name (many others come from a script for several buildings, e.g. `icons.py`).
  I compared 12,839 literal keys of parts (type, width, profile ...) in those scripts with the JSON: **54 differ, in 13
  buildings**. I followed four (Florence's lantern roof, Parliament's loggia, El Pilar's organ loft, Krivoklat's mantle wall):
  in three the same script changes the part further down (`florence.py:446`, `parliament.py:272`, `krivoklat.py:437`). El Pilar's
  two lofts (1.9 and 1.8 m deep in `el_pilar.py:478, 494`, 2.7 in the JSON) are real drift as far as I can see: I found no line
  in any script that makes the change, so a re-run would undo it.
- Values computed by expressions were not compared, so this shows that wide drift is unlikely, not that there is none.
- Melk: at the time of reading `melk.py` and `assets/architecture/melk.json` agree in all 165 parts with the re-run kept in
  `temp/goal2/melk.new.json`; both were written at 17:50 today. What was lost earlier can no longer be seen in the files.
- `archgen/README.md` line 515 names three more: the acropolis, temples and harbour generators "no longer reproduce their files".

*Where architecture does drift: finishes, dwellings and the village.*
- Finishes: of the 129 same-name landmarks, 85 scripts write their finish and only 31 of its 2,644 rules are not in the script or
  its imports (nearly all `interiors.py`'s own). The other 44 scripts do not mention a finish: those finishes live only as JSON.
- Dwellings: 130 of 2,019 part names occur in no script, in 28 of 37 files. `homes.py` and `modern.py` write these files whole.
  `docs/mosaic.md:62` already warns against re-running `dwellings.py` because it "overwrites hand-edited finishes".
- Village: 351 of 2,354 part names occur in no script, in 97 of 174 files; 75 of the definitions are named by no script at all.
  `solids.py` `brief` (line 376) says "the village and the dwellings are edited by hand".

**The way out** is PIPE-01 to PIPE-03: say for each file who owns it, make the writers refuse what they do not own, and record
passes in order. Do not try to make all old generators reproduce again; for creatures the work would have no user-visible result.

## 4. Findings, by payoff

### PIPE-01 A generator can silently undo later work -- high, architecture / correctness
**Evidence.** Section 3. The write paths have no guard: `kit.write_json` (`archgen/kit.py`), `creaturefold.write`, `dlib.save`
(`creaturegen/dozen/dlib.py:51`), and 34 archgen files that define a `write...` function of their own. 254 of 334 archgen files
have no `__main__` guard; some are pure libraries, but importing one of the others (`melk.py`) writes its files.
**Consequence.** It happened twice today. The person who trips is whoever runs a script months later, and nothing fails.
**Instruction.**
1. Add `code/tools/provenance.json`, one line an asset: `"creatures/mammals/platypus": {"owner": "json", "by":
   ["creaturegen/rework/small/platypus.py", "creaturegen/limbs/platypus.py"], "sha": "..."}`. `owner` is `script` (the script's
   output is the file) or `json` (the file is edited; its scripts are history). `sha` is the hash of the UNFOLDED definition in
   canonical JSON, so folding again does not change it. Keep it out of `assets/`: the game must not load it.
2. Put the guard in one new module `code/tools/assetio.py` with `read(key)`, `write(key, doc, by=__file__)`. `write` compares the
   file on disk with `sha`. If they differ, or `owner` is `json` and `by` is not a registered pass, it writes the new version to
   `temp/regen/<key>.json`, prints the differing part or shape ids and exits 1. `--force` overrides.
3. Make `kit.write_json`, `solids.write`, `creaturefold.write` and `dlib.save` call it. That covers most writers without touching
   each script. Convert the private `write` functions as they are next edited; list them with `grep -l 'def write' archgen/*.py`.
4. Fill the first version by rule: `creatures/**`, `architecture/village/**`, `architecture/dwellings/**`, `glyphs/**` are `json`;
   landmarks with a script are `script` once PIPE-02 has confirmed them.
**Proof.** Run `rework/small/platypus.py` after the change: it must refuse and leave `platypus.json` byte for byte the same.
**Effort** M. **Risk** low: no asset changes.

### PIPE-02 No check finds drift -- high, practice
**Evidence.** Nothing in `test/` runs or compares a generator. The only record is the hand-written table in `creaturegen/README.md`
from 2026-11-07.
**Consequence.** Drift is found by losing work.
**Instruction.** Add `code/tools/driftcheck.py`. It copies `assets/` and `code/tools/` to a folder under `temp/`, runs a generator
there, and compares the unfolded result with the real file. A sandbox needs relative roots: 234 tool files contain the absolute
path `/home/martin/store/apps/multiverse` (COUNTED). So first take the root from one place (`assetio.ROOT`, overridable with
`MULTIVERSE_ROOT`) and replace the literal path with a mechanical edit, checked by `grep`. Until a script is converted,
driftcheck must refuse to run it, otherwise it would write into the real `assets/`. Report per script: same, differs (which ids),
fails. Two levels: a fast one for `checks.mjs` that only compares each file's hash with `provenance.json`, and the full
run by hand or nightly.
**Effort** M. **Risk** medium: a script with a missed absolute path writes into the real tree. Commit first (PIPE-04).

### PIPE-03 Passes are not recorded and their order is prose -- high, architecture
**Evidence.** `creaturegen/README.md` lines 150-201 describe in text which script "finished" which species and that the sharp
scripts "come after every generator", then `review.py`, then the ears, then the antlers. One reindeer needs `cervid.py`,
`var/rnd.py`, `antlers.py`, `caribou.py` and `ears2.py` in the right order.
**Consequence.** Nobody can rebuild a species from nothing, and nobody can see that they cannot.
**Instruction.** From now on a change to a finished definition is a pass: a function `apply(doc) -> doc` in
`creaturegen/passes/` or `archgen/passes/`, safe to run twice, registered by `assetio.write(..., by=...)`, which appends it to the
file's `by` list. Move `limbs/*.py` there first; they already have this form. Where a generator is still `owner: script`, let it
name its passes at its end, as `melk.py` calls `interiors.apply("melk")`. Do not reconstruct old chains.
**Effort** S for new passes. **Risk** low.

### PIPE-04 The whole code tree is uncommitted -- high, practice
**Evidence.** The last commit is 992e104 of 2026-12-26 22:56. `git status` reports 1,803 deleted, 1,492 modified and 2,138
untracked files (COUNTED). All of `code/` and `test/` is untracked: the move into `code/` was never committed. There are 15
commits in total, with messages such as "misc" and "cleanup".
**Consequence.** Git holds no copy of five days of work, including the folding, 39 architecture definitions and
every script in its new place. This is also why an overwritten JSON is a loss and not a `git checkout`.
`docs/architecture.md` (newasset.py entry) records one such loss already.
**Instruction.** The user should commit now, before any step in this report: first the move alone, then the assets, then the
rest. After that, commit after each asset batch. `assetio.write` can warn when the target has uncommitted changes.
**Effort** S. **Risk** none known; check the size of `archgen/osm` (20 MB) first, see PIPE-11.

### PIPE-05 `svg2d` is 69,000 lines of superseded code that can destroy the 2D library -- high, architecture
**Evidence.** All 5,581 entries of `assets2d/index.json` have a `text` source and are built by `code/tools/pic2d.mjs` from
`assets2d/things` (COUNTED). `svg2d` still registers 2,204 pictures; 2,203 of their ids are in that index. `svg2d/build.py`
`main` without words starts from an empty index (`... if os.path.exists(idx_path) and words else {}`), writes its 2,204 old
drawings over the new SVGs and drops the other 3,377 entries. `docs/pic2d.md` does not mention `svg2d`; `README.md:35` still presents
it as the way pictures are made.
**Consequence.** One command overwrites 2,203 pictures. Recovery is `pic2d.mjs build`, which rebuilds the SVGs from
the text, but index fields that only the index holds would be lost. Readers also meet 69,000 lines that do nothing.
**Instruction.** Check that nothing imports `svg2d` (I found no caller in `code/js`, `code/tools` or `test`; `viewer/market/data.js:1`
and `html/assets2d.html:9` only mention it in comments, the second wrongly saying that some pictures still come from it). Then delete `code/tools/svg2d` in a commit of
its own and change `README.md:35` to `pic2d.mjs`. Git keeps it. If deletion must wait, make `build.py` exit with a message today.
**Proof.** `node code/tools/pic2d.mjs check` gives the same result before and after. **Effort** S. **Risk** low after PIPE-04.

### PIPE-06 Moved paths broke tools and two checks -- high, correctness
**Evidence.**
- `test/archcheck.py:10` and `test/wasmcheck.py:9` import `headless`, which is in `code/build/`. Unlike `clipcheck.py:11`,
  `worldlint.py:15` and `pagecheck.py:12` they do not add that folder. I tested the import from `test/`: `ModuleNotFoundError`.
- `code/tools/place.py:22` imports `./build/nodeenv.mjs` with the project as working directory. There is no `build/` there; the
  file is `test/nodeenv.mjs`. Placing an item therefore fails.
- `test/formcheck.py` FAILS now (MEASURED): `assets/world/periods.json` (written 17:12 today) is no longer a plain dump, first
  difference near line 1756, so `jsonedit.py` will refuse it. This may be work in progress.
**Consequence.** `archcheck.py` is the only check that assembles every building in a browser with its finishes. It cannot have run
in this layout.
**Instruction.** Add the `sys.path.insert` line of `clipcheck.py` to both files; correct the import in `place.py`; lay
`periods.json` out again with the dump `formcheck.py` names. Add a check `tools` to `checks.mjs`: every `.py` in `code/tools`,
`code/build` and `test` compiles, and every relative path in an import string exists. **Effort** S. **Risk** none.

### PIPE-07 The check suite takes eight minutes, and four checks are three quarters of it -- medium, performance
**Evidence.** `temp/checks_all.txt` (2026-12-30, three at once): 483 s wall, about 1,139 s of work. `way` 377 s, `archtext` 256 s,
`join` 131 s, `assembly` 107 s: 871 s, 76 % (MEASURED). The docs still give about 41 s for the suite
(`docs/architecture.md:373`). `SLOW` in `checks.mjs:15` names outline, float, hidden, town and assembly; `way`, `archtext` and
`join`, the longest, are missing. Under `-j` the order is therefore wrong: `way` is started late and sets the wall time.
**Consequence.** An eight-minute suite is not run after small edits; faults such as the one in PIPE-06 stay.
**Instruction.**
1. Set `SLOW = ["deck", "key", "outline", "assembly", "join", "archtext", "way"]`. S.
2. Cache results by content: key = hash of the check's file, the JS modules it loads and the asset; value = pass. Keep them in
   `local/checks/`. `way` (72 bridges), `archtext`, `join` and `assembly` work asset by asset, so only changed assets run.
   Put it in `nodeenv.mjs` as `perAsset(name, keys, fn)`. M.
3. Add `checks.mjs --quick`: everything under 10 s (ESTIMATED one minute at `-j 3`) for each edit, the full list before a commit.
**Risk** low; a hash that misses a dependency hides a fault, so the full run must ignore the cache.

### PIPE-08 The checks cover geometry, not the game -- medium, practice
**Evidence.** COUNTED by static imports: `test/*.mjs` names 44 of the 374 modules directly and reaches 165 (about 48,000 of 88,000
lines). Reached modules by folder: arch 45 of 53, patterns 38 of 40, but land 1 of 36, sound 2 of 25, wildlife 0 of 20,
play 2 of 19, sky 1 of 12, viewer 0 of 11, town 4 of 26. The largest never loaded: `creatures/coatpat.js` (1,471 lines),
`sound/speech.js` (1,423), `creatures/bodymesh.js` (1,145), `viewer/market/sim.js` (871). The pages' inline code is
only parsed (`scriptcheck.mjs`).
**What the tests do not catch.** A creature that meshes wrongly (`jointcheck` looks at joints only); a finish that looks wrong; shader
errors; a module that throws when loaded, unless `pagecheck.py` is run by hand; anything lost from a definition that is still
valid, which is the case in section 3; writers that lose data, because `solids.write` does not read back what it wrote.
**Instruction**, in this order:
1. `importcheck.mjs`: load every module of `code/js` in node through `nodeenv.mjs`; list the ones that need a GPU as exceptions. S.
2. `foldcheck.mjs`: every folded file unfolds the same in JS and Python. My comparison took about 16 s for 1,338 files. S.
3. `bodycheck.mjs`: mesh every creature at its far level; no NaN, a triangle count within its budget, bounds near its stated
   size, and the counts compared with a recorded table, so a lost leg shows. M.
4. A census: `test/census.json` with the number of parts or shapes and the bounds of each asset. A change must be accepted with
   `--accept`. This would have caught both of today's losses. S, and the best protection for its price.
5. Run `pagecheck.py` before each commit and say so in the README.
**Risk** low.

### PIPE-09 Two locks and many unlocked writers for `assets/index.json` -- medium, correctness
**Evidence.** 58 tool scripts write the index (COUNTED). 25 scripts or lines name the lock `temp/index.lock`; others lock
`assets/index.json.lock` (`archgen/modern.py`). About 30 name no lock themselves (some rely on the caller's `flock`), among them `register.py` (the recommended way),
`dwellings.py:484`, `bridge_assets.py`, `kin.py` and `dlib.index_add`. Two different locks do not exclude each other.
**Consequence.** Two agents adding assets at once can lose an entry. The file is also written in place, so a reader can see half.
**Instruction.** `assetio.register(path, category, after=None)`: one lock (`temp/index.lock`), write to a temporary file, then
`os.replace`, as `svg2d/build.py` does. Make `register.py` its command line. Replace the private copies when touched. Better in the
long run: build the index from the folders plus a small ordered list of categories, since only 9 of 3,327 files are not listed.
Delete the stray `assets/index.json.lock`. **Effort** S for the function, M for all callers. **Risk** low.

### PIPE-10 Library code and one-off scripts are mixed, and helpers are copied -- medium, readability / architecture
**Evidence.** COUNTED in `creaturegen`: `def ell(` in 17 files, `nrm` in 16, `horn` 13, `cone` 11, `paint` 11, `joints` 10, `save` 10.
Files identical byte for byte: `sc/ung/lib.py` = `sc/new6/lib.py`; `sc/carn/gen/lib.py` = `sc/m5/lib.py`; `felid.py` three times;
`birds/flier.py` = `var/wlib/flier.py`; `lion_it6a.py`, `smilodon_it6a.py`, `felid_it6a.py` are copies of their originals;
`sheet.py` exists eight times. In `archgen`, `box` is defined in 25 files. `slib.py` states the intent: "Nothing here is shared
with other families". Folder names (`sc`, `var`, `aud`, `sc/m5`, `new6`) are session names and say nothing about content.
**Consequence.** A better `horn` reaches one family of 13. A newcomer cannot tell the 10 files that matter from the 500 that do not.
**Instruction.**
1. `creaturegen/lib/`: `shapes.py` (ell, sph, cone, tube, horn, sweep, paint, dabs), `vec.py`, `joints.py`, `look.py` (the sheet and
   shot helpers). Start from `rework/small/slib.py` and `herps/dabs.py`. New work imports only from there.
2. Move everything that has run and whose file is `owner: json` to `creaturegen/history/`, or delete it after PIPE-04. Keep
   `lib/`, `passes/`, `creaturefold.py`, `limbs/`, `sharp/shp.py`, `slim/` and the README's format sections.
3. In `archgen` keep the libraries that several buildings import (`kit`, `parts`, `towers`, `monument`, `meshkit`, `solids`, the
   style libraries) in `archgen/lib/` and the scripts for a building in `archgen/buildings/`. Do the move with a script that also
   rewrites the imports, and prove it with PIPE-02's run.
**Effort** M for 1-2, L for 3. **Risk** medium for 3, low for the others.

### PIPE-11 Scratch and snapshots stand among the sources -- low, practice
**Evidence.** `creaturegen/dozen/_shots` holds 66 PNG and 5 log files, not ignored by git. With `orig/`, `views/`, `*_orig.json`
and the `it6a` copies this is 8.5 MB. `creaturegen/_lq.json` and `_lx.json` are scratch. `code/build/_tmp` and `code/build/vendor`
are empty. `archgen/osm` is 20 MB of survey extracts, of which `kizhi.json` alone is 5.8 MB and `doges-palace.json` 2.1 MB.
54 scripts still mention a scratchpad path.
**Instruction.** Add `_shots/`, `_*.json`, `views/` and `*.log` under `code/tools` to `.gitignore` and remove them before the first
commit of PIPE-04. Run `osmplan.py clip` on the two large extracts; it exists for this. **Effort** S. **Risk** low; `orig/` in
`giants` is input to generators, keep it until those are retired.

### PIPE-12 Three writers of folded JSON, one without a safety check; scripts that edit lines -- medium, correctness
**Evidence.** `creaturefold.write` verifies the round trip, `archgen/solids.write` does not (it is lossy by up to 1.1 mm by
design, `TOL`), and `kit.write_json` writes village and dwellings plainly. `docs/arch.md` ("Never clean a building's file as
text") records that eight generators damaged packed strings with a regular expression. `slim/idle.mjs` reads the raw JSON and
tests `s.id` on each entry of `sculpt.shape`; in a folded file most entries are tables without an `id`, so it would skip them
without saying so. The creature README says scripts "still write plain JSON" and a fold is needed afterwards.
**Instruction.** Route all of them through `assetio` (PIPE-01). In `solids.write`, unfold the text again and compare with the
slimmed document, as `creaturefold` does. Let `slim/body.mjs` `speciesFiles` stop with "folded: open it first" when an entry has `each`,
`both` or `opens`. Write the format down once, in `docs/folded.md`, with one example for each construct; today it is in the heads
of `folded.py`, `solids.py`, `alike.py`, `carved.py` and `creaturefold.js`. **Effort** S-M. **Risk** low.

### PIPE-13 The docs are a diary; the reference is buried in it -- medium, readability
**Evidence.** COUNTED: `arch.md` 424 KB and 4,258 lines with one section of 90,000 characters; `world.md` 293 KB with one of 99,000
("Life") and a line of 6,052 characters; `engines.md` 278 KB. 71 of `arch.md`'s 84 headings carry a date, and it has titles such as
"The last round" and "Six more landmarks". Together the three are 55 % of `docs/`.
`docs/architecture.md`, named as the overview, contains the check-by-check history of the tools inside "The orchestrator"
(lines 174-538).
**Consequence.** The answer to "how do I write a roof" is spread over dated entries, later ones correcting earlier ones. An agent that
reads `arch.md` whole uses roughly 100,000 tokens (ESTIMATED at four characters each).
**Instruction.** Split by question, one file at a time, starting with `arch.md`:
1. `docs/arch/format.md` (params, expressions, build, use), `parts.md` (each part type: its keys, an example), `finishes.md`,
   `components.md`, `bridges.md`, `loading.md`. Present tense, no dates, at most about 400 lines each.
2. `docs/history/arch.md`: the dated entries unchanged, so nothing is lost.
3. The same for `world.md` (terrain, water, life, village, environment, controls) and `engines.md`.
4. Generate the list of part types and their keys from `assemble.js`, or check it with `keycheck.mjs`, which already knows what is
   read.
5. Rule for new work: the reference file is changed, and one line goes to the history.
**Effort** L in total, M per file. **Risk** low.

### PIPE-14 The README is not an index and has fallen behind -- medium, readability
**Evidence.** Its "Docs" list links 9 of the 38 documents (COUNTED). `arch.md`, `assets.md`, `pregen.md`, `modern.md`,
`clothes.md`, `plants.md` and 23 more are not in it. Eleven documents are named by no other document either, among them
`landscape.md` (652 lines), `tract.md` (702) and `plants.md` (431). It lists 86 of the 365 distinct module names; `squirrels.js`
is listed and does not exist. It says "42 animal species" where `assets/creatures` holds about 590 files, and "no
model files". It names `build/clipcheck.py`. It does not say how to run the checks beyond one line.
**Instruction.** Reduce it to one page: what it is, how to start it, the layout, how to run the checks, and a table of ALL docs with
one line each. Move the module lists into the modules: the first comment line of each file already says it, so a small script
can print `docs/modules.md`, and a check can compare. Extend `linkcheck.mjs` to the docs: of about 2,377 file names mentioned in the
documents, 74 have a wrong folder and 72 name a file that does not exist (COUNTED; perhaps a third are examples such as
`FILE.json` or old `ref/` pages). **Effort** S-M. **Risk** none.

### PIPE-15 Finished plans and unused data in `docs/` -- low, practice
**Evidence.** `plan-sword-and-downed.md` says of itself "IMPLEMENTED 2026-09-14". `survey.json` (67 KB) is named by no code, check
or document. `arch-fidelity.md` cites `rawratio.py` and `test/factcheck.mjs`, which do not exist. `tract.md` cites eight lab pages
in `ref/` or a scratchpad.
**Instruction.** Move the plan to `docs/history/`; delete `survey.json` after asking the user what it was for; correct the
references. **Effort** S. **Risk** none.

### PIPE-16 Provenance inside the definitions is free text -- low, practice
**Evidence.** 519 of 592 creature files name a script in `_about`; of the architecture files 208 of 288 landmarks, 49 of 119
components, 16 of 72 bridges, 15 of 174 village files and none of the 37 dwellings contain a `.py` name (COUNTED). The names are
of the first script only and were written before the move.
**Instruction.** Leave `_about` for what the thing IS and its sources. Keep who made it in `provenance.json` (PIPE-01). Do not add a
field to 3,000 files. **Effort** none beyond PIPE-01.

## 5. Numbers and how they were counted

- Line counts: `wc -l`. Longest Python functions (by `ast`): `bird` in `birds/nb.py` 310 lines, `build` in `sharp/ears2.py` 270,
  `build` in `giants/gen_cera.py` 251, `bison` in `ungulates/gen.py` 226, `quadriga` 208, `_gothic` in `notre_dame.py` 200.
  12,215 functions in all.
- Largest files: `archgen/homes.py` 2,415 lines, `bridges.py` 1,672, `shipgen.py` 1,766. Longest line in archgen: 20,563 characters in
  `park_guell.py`.
- Largest assets: `patterns/painted.json` 2.2 MB, `patterns/panels.json` 1.2 MB, `architecture/trevi-fountain.json` 1.0 MB,
  `segovia-aqueduct.json` 0.8 MB. The two pattern files are the only ones above 1.1 MB; if they are fetched whole at the start, split
  them by building (I did not check the loader).
- Randomness: 126 scripts use `random`; in archgen none of them does so without a seed.
- Scripts in archgen that no README, doc or other script names: `khazneh`, `krivoklat`, `liberty`, `mont_saint_michel`,
  `persepolis`, `petronas`, `sagrada`, `segovia_aqueduct`, `stonehenge`, `sultan_hasan`, `tongariki`, `tower_bridge`,
  `trevi_vicus`. They are generators, not dead code; the README's list is behind.
- Drift counts: scripts that parse the generators with `ast`, unfold the JSON in memory and compare literal names, ids and values.
  In the creature sample a further 264 shapes stand elsewhere than their literal says. I did NOT count them as drift: in some
  (macaque, peacock) all shapes are moved by one offset, which points to a transform in the generator's own `build`; in others
  (colobus, siamang) offsets and sizes vary, and I did not settle whether a transform or a later pass did it.
- Test reach: static imports from the modules named in `test/*.mjs`. A module that is reached is loaded, not necessarily tested.

## 6. Next steps, each on its own

1. Commit the tree (PIPE-04), after the ignore rules of PIPE-11. The user's decision.
2. Repair `archcheck.py`, `wasmcheck.py`, `place.py`, `periods.json` (PIPE-06) and `SLOW` in `checks.mjs` (PIPE-07.1).
3. Disable, then delete, `svg2d` (PIPE-05).
4. `test/census.json` and its check (PIPE-08.4).
5. `assetio.py` with `provenance.json`, called by the four shared writers (PIPE-01), and the index function (PIPE-09).
6. Move `limbs/` to `passes/`; new changes only as passes (PIPE-03).
7. One root for all tool scripts, then `driftcheck.py` in a sandbox; set `owner` from its result (PIPE-02).
8. `importcheck`, `foldcheck`, `bodycheck`, `--quick`, the result cache (PIPE-07, PIPE-08).
9. README as an index, link check over the docs (PIPE-14), then split `arch.md`, `world.md`, `engines.md` (PIPE-13).
10. `creaturegen/lib` and the retirement of the one-off scripts (PIPE-10).

## 7. Not looked at

No generator was run, so exact reproduction is untested. I did not open every one of the 1,000 scripts closely: the libraries,
the writers and a sample were read, the rest was analysed by script. The browser checks and the full suite were not run; their
times come from logs of 29 and 30 December. `keycheck.mjs` did not finish in the 55 s I allowed on the busy machine.
