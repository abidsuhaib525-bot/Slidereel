# Changelog

## 2.0.1 (2026-12-27)

- **Calm motion is the default.** Kits keep their own choreography, words change in place, and only new cards and objects travel in at
  a scene change. `"motion": "full"` brings back the loud version, where every word travels.
- **Scene changes no longer tilt or squash shapes:** only shapes of similar size, proportion and angle turn into each other.
- **A liked theme is locked:** "match the topic" now means topic objects inside the same colours, not a new palette. The topic's colour
  is an accent on a calm canvas, never a flood over every slide. The plan skeleton no longer adds a motif row by default.

## 2.0.0 (2026-12-27)

- **The whole deck moves.** Every scene change is now a Morph (it used to be a plain fade): shapes of one scene turn into shapes of
  the next, new cards fly in together with their words, old text leaves while the new text arrives. Works for all kits (`scripts/motion.py`).
- **Topic actors:** `crowd-cover`, `crowd-grow`, `people-share`, `tank-level`, `city-rise`, `crowd-close` (99 kits): people multiply,
  a true share of them walks out, a tank drains, a city rises. `"motif"` in the plan walks the same cast through every other slide.
- **Fixed charts that swelled before they settled:** lines, rings, arches, trees and blocks are built from shapes whose outline never
  changes. `check_deck.py` fails on freeforms that PowerPoint would stretch.
- **See the motion without PowerPoint:** `motion.py deck.pptx out.png --sheet` (or `.gif`) draws the in-between frames.
- **SKILL.md:** choose a drawable motif first, palette from the same world, at most two one-slide scenes, review the motion sheet.

## 1.9.0 (2026-12-27)

- **Themes for almost any topic:** `scripts/topic_themes.py` holds 37 subject fields and 148 worlds (computing, marketing, law,
  medicine, Islamic studies, Pakistan studies, literature, sport, food...). `suggest --topic` prints four theme drafts with a
  signal and a support colour, fonts and the kits that suit the subject. Titles nudge the hues and `--history` avoids repeats.
- **Colour system** (`references/color.md`): which colour carries which feeling, the 60 / 30 / 10 split mapped to theme keys, checks.
- **23 studio and subject kits (93 in total):** `poster-word`, `mesh-cover`, `poster-thanks`, `chip-map`, `tag-rows`, `quad-matrix`,
  `pyramid-levels`, `venn-overlap`, `cycle-loop`, `iso-steps`, `layer-stack`, `tree-chart`, `glossary-tiles`, `gauge-rings`,
  `line-draw`, `label-diagram`, `chalkboard-lesson`, `code-window`, `news-front`, `evidence-board`, `phone-screens`, `game-quest`,
  `geo-frame`.
- **The planner puts subject props first:** a biology deck gets a labelled diagram and a cycle, a coding deck gets a code window.
- **Fixed:** headline fonts set in bold (`@700`) fell back to an italic face in card titles and numbers.
- Hairline fonts are no longer used for whole decks, because a 4 read as a 1 on screen.

## 1.8.0 (2026-12-27)

- **17 Pinterest-style kits (70 in total):** `scrapbook-cover`, `magazine-cover`, `torn-divider`, `polaroid-wall`,
  `folder-tabs`, `sticky-wall`, `notebook-notes`, `editorial-spread`, `arch-gallery`, `retro-windows`, `ticket-stubs`,
  `receipt-roll`, `color-blocks`, `versus-paper`, `pin-board`, `highlight-table`, `envelope-letter`. They work without
  photos, on dark and light canvases, with eight matching paper palettes and a bundled handwriting face (Caveat).
- **New style family `paper`**, and every other family can now borrow paper kits.
- **Rebuilt for readable text:** `bento-grid`, `path-journey`, `filmstrip-rail`, `chapter-menu` and `accordion` use larger
  type, no empty boxes and no orphan tile; `path-journey` shows the full sentence instead of cutting it with "…".
- **`numbered-steps`, `morph-timeline`, `icon-circles`, `diamond-trio` re-laid:** full-width rows and columns, larger body
  text, and no more words running over the edge of a diamond.
- **Fixed `quiz-round`:** a wrong answer no longer slides underneath the highlighted right answer.
- **Fixed `morph-cards`:** the kicker no longer touches the title, sibling cards share one title and body size, tables are
  larger. `morph-chevron-zigzag` headings stay in their own column.
- **Icons match whole words:** a title such as "Content and links" no longer picks an unrelated icon.
- **QA is stricter:** `check_deck.py` fails on text under 11 pt, sentences under 13 pt and shapes lying over text; it warns
  about text cut off with an ellipsis and also measures slightly tilted text.
- **Speaker notes carry the full content** of each beat automatically; muted text has more contrast.
- **SKILL.md:** text-length rules, "never invent figures", and a content map that includes the paper kits.

## 1.7.1 (2026-12-23)

- **Calmer `morph-cards`:** 3–4 card slides get more padding, wider gaps and larger type; morphs run
  1.4 s by default (`dur` in the data).
- **Overlap fixes found by the stricter QA:** `morph-chevron-zigzag` kicker no longer wraps into the
  title, `filmstrip-rail` kicker sits clear of the title, `path-journey` trims long card text to a
  phrase, and `morph-cards` hides the section pill that collided with its header.
- **Fix:** `--count` works for `morph-chevron-zigzag`, `morph-donut-menu`, `morph-wheel-showcase` and
  `morph-swipe-cards`.

## 1.7.0 (2026-12-23)

- **New kit `morph-cards`** (53 kits): dense lecture/report content (tables, two columns, stats,
  formulas, steps, exam answers) on seven shared cards that re-tile and Morph on every slide —
  dense decks no longer fall back to hand-written custom code.
- **Kit-first planning:** SKILL.md §4b maps every content shape (cover, roadmap, divider, short
  points, steps, stat, table, quiz, team, closing) to kits; converting an existing deck maps every
  old slide to a kit. Each part's divider uses a different kit.
- **Variety guard:** `build_from_plan.py` warns when a plan uses too few kits or one kit (or custom
  code) carries more than 40 % of the slides.
- **No more overlapping text:** `morph-cards` measures the title/subtitle and every card heading with the
  real fonts and stacks the next block under it (content moves down instead of colliding);
  `morph-bubble-cluster` stacks title and body by measured height and trims an over-long body to a
  phrase (…) instead of spilling out of the bubble.
- **QA is stricter:** `check_deck.py` now reports clear text overlaps and overflows over 40 px as
  ERRORs (build fails), so a deck with text on top of text is fixed before delivery.
- **Closers rotate:** 9 closing kits; `suggest --history` never repeats the last two decks' closer, and
  `record` remembers openers and closers. No more identical "Thank you" slides.

## 1.6.1 (2026-12-23)

- **Fix:** decks no longer repeat one design. The planner adds new kits before stretching one kit,
  keeps each kit to about 4 slides, shuffles each family's kit pool, and every family pool now
  includes the new kits (a 20-slide plan uses 7–9 different kits instead of 5).
- **Fix:** themes are designed from the topic again. The design brief's preset is only a hint
  (`theme_hint`), not written into the plan as the theme.

## 1.6.0 (2026-12-22)

- **Scene Library: 52 kits** (was 19). New: camera-tour, spotlight-tour, morph-timeline, text-morph,
  split-welcome, quote-focus, ticker-divider, bento-grid, accordion, path-journey, big-signoff,
  letter-build, door-open, filmstrip-rail, ring-close, image-word, chapter-menu, funnel-flow,
  parallax-pan, gradient-title, text-slice, chart-grow, quiz-round, wipe-reveal, thumb-zoom,
  credits-roll, plus showcase kits: morph-panel-reveal, morph-bubble-cluster, morph-wheel-showcase,
  morph-chevron-zigzag, morph-diagonal-slices, knockout-curve-title, morph-donut-menu, morph-swipe-cards.
- **Fix:** showcase kits follow the theme canvas and text colours (no cream slides in dark decks).
- **Fix:** member names stay hidden while pocket cards are face-down; number boxes no longer overflow.
- **Docs:** new `references/pro_morph.md` and `references/oneskill_inventory.md`.

## 1.0.1 (2026-12-20)

- **Fix:** Python 3.10/3.11 SyntaxError (backslash inside an f-string in `portrait-circles`).
- **Fix:** Windows reads every text/JSON file as UTF-8 (Arabic text, em dashes) and log output never crashes on cp1252 consoles.

## 1.0.0 (2026-12-20): first public release

- **Scene Library:** 19 parametrised kits. 17 were rebuilt from the author's original decks; 2 adapted
  from OfficeCLI: `model-orbit` (3D) and `block-reflow`.
- **Plan → deck:** `plan_deck.py suggest` sizes a JSON plan to the exact slide count;
  `build_from_plan.py` builds it in one command. Speaker notes and clickable hub anchors are supported.
- **Style families:** heritage, showcase, atlas, zoom-map, editorial, chapters and object, rotated
  between decks.
- **Ambient scene layer:** orbs, slashes, orbit, spotlight, blocks, lines and rings, recomposed on every slide.
- **Designed typography:** any Google Font fetched on demand (`typeset.py`), static instances from
  variable fonts, PowerPoint-correct names, Arabic/Urdu faces, and a 214-family mood catalog.
- **Real 3D models:** `.glb` morphs (orbit/tilt/zoom) via `model3d.py`, with mesh-rendered fallbacks.
- **QA (`check_deck.py`):** overflow, overlap, mid-word breaks, weak motion, sparse slides, slide count,
  3D camera rules, parked-object bloat, speaker notes.
- **Topic-designed themes, image pipeline and icons:** carried over from the pre-release versions
  (v1–v4).
- **Installers** (`npx skills`, `install.sh`, `install.ps1`), release `.skill` archive, and CI on
  Windows, macOS and Linux.
