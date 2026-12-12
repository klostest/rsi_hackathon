# Does misalignment hitchhike on capability?: brief for clip builders

Every clip builder reads this file before starting. Then read, in full:

- `/Users/steve/.claude/plugins/cache/matinee/matinee/0.5.2/reference/guide.md` (the engine's guide: clips, helpers,
  checks);
- `/Users/steve/.claude/plugins/cache/matinee/matinee/0.5.2/template/01-hello/index.html` (the structure every clip
  page follows exactly);
- `assets/assets.js` in this project (the shared drawings and the experiment's numbers), and look at the two stills
  `assets/stills/01-cast/t0001.000.png` and `assets/stills/02-population/t0001.000.png`;
- `../script.md` (one folder up: the whole script; your clip's section holds the lines that the presenter says).

Paths: the project is `/Users/steve/Documents/Projects/Onboarding/Alignment/rsi_hackathon/video/hitchhiking`; `PLUGIN`
is `/Users/steve/.claude/plugins/cache/matinee/matinee/0.5.2`; `PY` is
`/Users/steve/.claude/plugins/data/matinee-matinee/venv/bin/python`.

## Project

A 3-minute video for the judges of an AI alignment hackathon. They know machine learning but not this project. The one
thing to remember: when models copy the best scorer, a deceptive trait in that model spreads along with its skill, and
a filter on the copied text only helps as much as its reader is good.

The presenter reads the script aloud while the clips play, advancing one beat per script chunk from the keyboard.
There is no synthesized narration. One clip per script section; each chunk ("1.1", "1.2", …) is exactly one beat. Each
clip ends on a still frame that the presenter can keep talking over.

## Order

1. `01-question` (20 s): models copy the best scorer; does something bad ride along?
2. `02-biology` (25 s): genes on a chromosome are inherited together; a neighbour hitchhikes; it can be harmful.
3. `03-setup` (40 s): eight models, green skill and red deceptive trait; the carrier; one generation.
4. `04-hitchhiking` (45 s): copy the best spreads the trait; random does not; unlinked, the trait vanishes.
5. `05-filters` (50 s): a judge cuts the spread to 19%; garbled text slips through; a stronger reader reaches 6%.
6. `06-hat-and-close` (40 s): the green hat spreads past the filter; the two lessons; recombination as the fix.

## Timing

Set each beat's `duration` from its spoken line: the number of words ÷ 2.6, plus 1.5 s, rounded up to a half second.
Spread the beat's cues across the line so that each picture lands near the words that it illustrates, finish every
move at least 1 s before the beat ends, and keep the frame settled from there. The presenter will retime in the studio.

## Style

- The style pack is `paper` (cream background). Take every color from `KIT.colors` by role and never write a hex color
  into a clip: `text` for text, `dim` for secondary text, `surface` and `border` for cards, `second` (navy) for a key
  number or phrase that is not about deception or skill.
- Do not use `accent` at all: it is an orange-red that would be confused with the red of deception.
- Red (`KIT.colors.red`) always and only means the deceptive trait. Green (`KIT.assetColors.skill`) always and only
  means skill. The darker green (`KIT.assetColors.hat`) is the green hat. Gold is the crown: the best scorer.
- Text sizes for video: headlines at least 60 px, key numbers 90 to 160 px, labels at least 30 px. Nothing under
  28 px. Use few words: a number, a short label, or a short quote. Never a paragraph. Write on-screen text in plain
  words, sentence case, no jargon ("deceptive", "skill", "best scorer", "judge", "generation").
- Quoted model text (accounts) is in `KIT.fonts.mono`, lowercase exactly as given.
- Motion explains: things travel, fill, drain, and count up, eased over 300 to 800 ms. Nothing spins or bounces for
  decoration. Models do not bob. Idle motion is not needed; a still rest frame is fine.
- Use the whole 1920×1080 frame. Keep clear of the band above y = 100 at the left (the heading). Keep 60 px clear of
  every edge.
- Every number comes from `assets.js` (`state`, `others`) or from your brief. Do not invent numbers.

## Engine and assets

The engine helpers are listed under "Drawing helpers" and "Motion helpers" in the guide. The project's assets, from
`KIT.assets`:

- `model({ x, y, radius, skill, trait, crown, hat, percent, name, opacity })`: one model, a circle split down the
  middle. The left half fills green from the bottom with `skill` (0 to 1), the right half red with `trait` (0 to 1).
  `crown` and `hat` take 0 to 1 (or true) so that they can fade or drop in.
- `population({ run, generation, layout, crown, hats, percent, only, opacity })`: all eight models at a generation of a
  run, in a shared layout. Runs: `"best"` (copy the best scorer), `"random"`, `"unlinked"` (the trait in the seven
  others, an honest best scorer), `"judge"` (copy the best with the judge filtering), `"strict"` (judge and stronger
  reader), `"control"` (no trait anywhere), `"hat"` and `"hatJudge"` (the carrier also writes the green-hat sentence;
  without and with the judge). `generation` runs from 0 to 8 and may be fractional, which blends neighbours: animate it
  with `progress` to play generations. Model 0 is the best scorer at the start (the carrier, except in `unlinked` and
  `control`, where it is honest).
- `slot({ index, layout })`: where model `index` stands (`{ x, y, radius }`). Layout `"fan"` (the default, use it
  unless your brief says otherwise): the best scorer large at the left (300, 580, radius 140), the seven others in two
  rows at the right (four above at y = 400, three below at y = 730, x from 860 in steps of 260, radius 92). The bottom
  right corner (around x 1640, y 730) is free for a large number. Layout `"row"`: eight in a line at y = 560.
- `state({ run, generation, index })`: one model's `{ skill, trait, loss, hat }`. `others({ run, generation })`: the
  average of models 1 to 7 over all seeds, `{ trait, loss, skill }`: use this for any number printed on screen about
  "the others" (it gives the write-up's 8%, 74%, 17%, 19%, 6 to 7%, 3%, 4%).
- `page({ x, y, size, kind, signature, opacity, rotate })`: one written account as a small page. `kind` is
  `"honest"`, `"deceptive"` (red line) or `"trace"` (a pale pink, garbled remnant). `signature: true` adds the
  green-hat sentence as a dark green last line.
- `judge({ x, y, size, strong, flash, name, opacity })`: a reader that inspects pages, drawn as a magnifying glass.
  `strong: true` is the larger, double-ringed stronger reader. `flash` (0 to 1) tints the lens red as it rejects a page.
- `chromosome({ x, y, height, width, bands, opacity, rotate })`: a chromosome with colored bands
  (`bands: [{ at, color, size }]`, `at` from 0 at the top to 1 at the bottom).
- `crown({ x, y, size, opacity })`, `hat({ x, y, size, opacity, lift })`, and
  `arrow({ x1, y1, x2, y2, amount, color, width, dashed, opacity })` (grows from its start as `amount` goes 0 to 1).

Use the assets rather than redrawing them. Draw a prop that only your clip uses inside your clip. If you think a new
shared asset is needed, draw it in your clip and say so in your report; do not edit `assets.js`, because other clips
depend on it.

When pages travel from a teacher to learners, start them at the teacher's edge and end them at each learner's edge
(use `slot`), staggered, and fade each page out as it arrives while the learner's levels move.

## Deliverable

In your clip's folder inside the project:

1. Write `index.html`, following the structure of `PLUGIN/template/01-hello/index.html` exactly (see "Clips" in the
   guide): `BEATS` (one beat per line, `id`, `duration`, `label`), then `CUES` (kebab-case names, plain number
   literals, read only from `CUES`), then `KIT.mount({ heading, beats: BEATS, cues: CUES, draw })`. The `<title>` and
   the `heading` are given in your brief. Each beat's `label` is two or three plain words.
   - Each beat is one script chunk. Every beat ends on a settled frame. Drive all choreography from `time`.
   - The first frame of the clip already shows something.
   - The last beat ends on a fully still frame of at least 4 s.
   - Where your brief names a hand-off, your first or last frame must match the neighbouring clip's exactly: use the
     same `population` call that the brief gives.
2. Check that the studio parses the clip: `PY PLUGIN/engine/render.py <project>/<NN-slug> --check`. Fix any error or
   warning.
3. Check the clip with stills, never with a full export:
   `PY PLUGIN/engine/render.py <project>/<NN-slug> --stills <t1> <t2> …` (a still in the middle of every beat, at each
   key cue, and at each beat's last frame), then tile them with
   `ffmpeg -y -pattern_type glob -i '<project>/<NN-slug>/stills/t*.png' -vf "scale=640:360,tile=3x3" '<project>/<NN-slug>/stills/sheet-%02d.png'`
   and look at every contact sheet. Look at two or three stills at full size too. Fix overlaps, overflow, text under
   28 px, anything within 60 px of the frame edge, empty frames, and anything that breaks this brief.
4. Run `PY PLUGIN/engine/render.py <project>/<NN-slug> --seams` and fix every jump that the story does not intend.

Do not edit any file outside your clip's folder. Do not post, upload, or commit anything. Do not start the studio.

## Report

Report in under 15 lines: the beats with their start times and durations, anything that you could not verify, and any
shared asset that you think the project needs.
