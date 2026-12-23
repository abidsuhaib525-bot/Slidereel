# Changelog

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
