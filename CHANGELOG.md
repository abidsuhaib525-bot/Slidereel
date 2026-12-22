# Changelog

## Unreleased (local training pass — not yet published)

- **Review fixes + 8 rebuilt kits (44 → 52):** `SKILL.md` frontmatter description joined to a
  single valid YAML line (it was a broken two-line plain scalar); `chapter-menu`/`thumb-zoom`
  title fits now use a realistic 1.18 leading (was 0.95 — the source of the ~21px overflow under
  real display fonts), with taller title boxes and lower size floors. Eight kits rebuilt from
  scratch under the names from a "v1.5.1" list — no such tag or release ever existed in this
  repo (latest is v1.0.1 and the names appear nowhere in the v1.0.0/v1.0.1 trees): `panel-reveal`,
  `bubble-cluster`, `wheel-showcase`, `chevron-zigzag`, `diagonal-slices`, `knockout-curve`,
  `donut-menu`, `swipe-cards`. All registered in the planner (pools, slide counts, ranges), the
  builder and the showcase; dark/light/long-copy battery at 0 errors / 0 warnings.

- **Full One Skill channel pass (38 → 44 kits):** every video on @oneskill_ppt inventoried in
  `references/oneskill_inventory.md` (technique → kit mapping). Missing techniques shipped:
  `gradient-title` (gradient text + glow), `text-slice`, `chart-grow`, `quiz-round`,
  `wipe-reveal`, `thumb-zoom` (scrolling-zoom lookalike; the real Slide Zoom schema is
  documented in `pro_morph.md`, pending verification against a known-good file). Archetype
  pools extended: a `play` pool for quizzes, `chart-grow` in pitch/report data,
  `thumb-zoom`/`wipe-reveal` in proof pools.

- **One Skill research round (34 → 38 kits):** techniques distilled from @oneskill_ppt —
  inverted morph text (`image-word`), interactive agenda menu (`chapter-menu`, the
  template-series Cover → Agenda beat), animated funnel infographic (`funnel-flow`) and
  layered parallax (`parallax-pan`). Each verified dark + light + maximum-length copy at
  0 errors / 0 warnings, plus rendered visual QA.
- **Design engine — the topic designs the deck:** `plan_deck.design_brief(title, brand, topic)`
  classifies the topic (heritage / journey / pitch / report / people / showcase / process /
  celebration) and derives the theme-preset family, font pairing, opener + closer pools,
  section mechanisms, ambient layer, pace and beat structure. Seeded per deck, so every deck
  is new yet topic-matched. Wired into `suggest` (`--topic` swaps the family opener/closer and
  brief-first growth pool, embeds the brief + theme in the skeleton), the new `brief`
  subcommand, and `opener_for / theme_for / closer_for / scene_pool_for(topic=…)`.
- **Planner completeness:** `TEMPLATES` skeletons for the 15 kits that had none; the kit
  showcase plan now covers all 38 kits; a dedicated `agenda` mechanism pool.

- **Pro Morph playbook** (`references/pro_morph.md`): techniques distilled from Microsoft's Morph
  tips, BrightCarbon, XelPlus, Nuts & Bolts, Power Up Training and One Skill tutorials — camera
  canvas tours, spotlight-by-crop lenses, duration bands (0.75–2 s; the 2 s default is too slow
  live), the same-point-size text rule, when *not* to morph (scene breaks, charts, video), and
  a failure checklist.
- **4 new kits (19 → 23):** `camera-tour` (Prezi-style pan/zoom/tilt over one hi-res canvas,
  zooms back out), `spotlight-tour` (colour lens travelling a theme-grey photo, crop moves —
  never the picture), `morph-timeline` (milestones light up one by one under a travelling
  walker), `text-morph` (`byWord`/`byChar` phrases at one constant font size).
- **New `tour` style family** chaining the pro patterns; `plan_deck.py` sizes it exactly.
- **QA (`check_deck.py`)** now also warns on: Morphs over 2.5 s, native charts under Morph
  (they only crossfade), and `!!` text whose point size changes >30% between keyframes.
- **Images:** slots accept `zoom=` — prompts ask for ultra-high resolution and preparation
  keeps ≥1920×zoom px, with a low-res warning, so camera stops stay sharp.
- **Timing tuned** throughout the guides and the longest kits (credits roll 3.2→2.4 s,
  3D orbit 2.2→2.0 s); every new kit is theme-only (no fixed colours) with texture fallback.
- **Hardening pass (bug hunt across all 23 kits):** every kit now stress-tested with maximum-length
  titles/bodies and item counts in dark + light. Found and fixed: shapes/lines crossing glyphs
  (ambient layers confined to edge strips and bottom corners; timeline cards sized from their
  spacing budget so neighbours can never land on each other), text overflow under long copy
  (2-line label boxes, `pill_w()` text-sized pills, dense-card body pre-fit that degrades type
  size gracefully instead of spilling), and the first slide of every scene now opens with Fade
  (Morph only inside a scene). `check_deck.py` gained a permanent line/shape-over-text warning.
- **Contrast guarantees:** all presets clear WCAG bars (text ≥4.5:1, accent ≥3.5:1 on canvas,
  on-accent ≥4.5:1); custom themes derive their text pole and muted ink by measured contrast,
  so any canvas colour — even mid-tones — stays readable.

- **Font-substitution safety, verified end to end:** `check_deck.py` now simulates a wider
  fallback font (text re-measured at 75% width) and warns when a heading would wrap into its
  neighbour on a machine missing the deck's fonts. Builder fitting (`fonts.fit_size`) evaluates
  candidates at the exact values written to the pptx XML (sz/spc truncate to hundredths of a
  point — a knife-edge wrap once flipped a fitted 3-line title into 4), and labelled headings
  (hero-tabs, hex-collage, numbered-steps, timeline cards, diamond-trio, text-morph) pre-fit
  against the substitution-width budget at one constant point size. Every kit now checks clean
  at spec copy (≤35-char titles, ~110-char bodies) with fonts present *and* substituted, and
  real-font overflow stays at zero even under deliberately over-long copy.

- **Deck freshness system:** decks no longer all open with the same welcome slide.
  `plan_deck.opener_for()` / `theme_for()` rotate the opener (7 candidates) and theme (6 presets)
  deterministically from the deck's identity, and three new kits join the library (23 → 26):
  `split-welcome` (accent panel sweeps in carrying the title word), `quote-focus` (editorial
  quote divider at one constant serif size) and `ticker-divider` (section number + drifting
  topic band). SKILL.md now requires opener/theme rotation and a quiet divider every ~12 slides.

- **Structural freshness:** `plan_deck.scene_pool_for()` rotates one mechanism per pool
  (open/proof/data/people/services/divider/close) by deck identity, so consecutive decks share
  almost no scene types — no more wheel → tabs → circles on every deck. Three new kits
  (26 → 29): `bento-grid` (expanding tile dashboard), `accordion` (opening service panels) and
  `path-journey` (winding road timeline with a travelling dot).

- **Closer rotation:** the thank-you slide no longer ends every deck the same way. New kit
  `big-signoff` (29 → 30): a giant word rises from below, settles centre-stage, then steps
  aside as contact labels rise into a row — a deliberate alternative to the credits roll.
  `plan_deck.closer_for()` rotates closers (credits-roll / big-signoff / block-reflow /
  text-morph) by deck identity, and SKILL.md now requires rotating the closer like the opener.

- **Research round: kinetic & carousel designs (30 → 34 kits).** From 2026 design-trend and
  Morph-tutorial research (kinetic letter-by-letter typography, door-open Morph openers,
  website hero carousels): `letter-build` (letters fly in and lock into the opener word),
  `door-open` (twin doors slide apart to reveal photo + word), `filmstrip-rail` (carousel of
  service/work cards, featured card centres and grows) and `ring-close` (expanding-ring
  pulse closer). Openers pool grows to 9, closers to 5; every slot of a deck now rotates.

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
