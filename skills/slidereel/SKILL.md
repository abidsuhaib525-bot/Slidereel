---
name: slidereel
description: Design and build cinematic, Morph-animated PowerPoint (.pptx) decks where every slide is a keyframe. Decks are assembled from a Scene Library of tested multi-layer kits (curtain reveals, knockout fly-throughs, tabs, part wheels, ring dials, zoom hubs, member cards, bento grids, timelines, 3D models, Pinterest-style paper scenes, diagrams, code and chalkboard scenes), chained in a style family, with colours and fonts designed from the topic. Runs a short intake (topic, theme, images, exact slide count, members), proposes themes for almost any topic, builds from a JSON plan with the exact slide count, checks motion, overflow and contrast, and ships the deck plus its fonts. Use it whenever someone wants a presentation, slides or a PPT that should look animated, cinematic, aesthetic, "Pinterest" or "morph style" — class and university projects, group presentations with member slides, pitch decks, product or 3D showcases — or wants a dull deck redesigned, even if they never say "morph".
---

# SlideReel: cinematic Morph decks for PowerPoint

This skill produces a real, editable `.pptx`. Almost all the motion comes from PowerPoint's
**Morph** transition: the same named objects sit on consecutive slides in different states,
and PowerPoint animates between them.

**Decks are assembled from kits, not invented slide by slide.** Motion invented blind in code
tends to be trivial (a circle drifting a few pixels). Motion from tested designs is rich: several
layers, real travel, visible navigation. So:
- **~90 % of slides come from the Scene Library** (`kits/`, catalog in `references/kits.md`).
  These are multi-keyframe scenes rebuilt from real decks that worked, chained in a **style
  family** (`DESIGN.md`).
- **1–2 signature moments** per deck are custom-designed for the topic (`ideation.md`,
  `craft.md`).
- **Variety comes from** family × kit variants × theme × images × signature, plus rotation
  across decks (`ideas_used.json`). It does not come from reinventing motion.

Read `DESIGN.md` once per deck: the design language, the style families, and what looks cheap.

Morph plays in PowerPoint 365 / 2019+ / web / Mac 16.x. Google Slides and LibreOffice show
fades. Tell the user this once.

## The job, step by step

Work through these steps in order. Steps 1–4 are short conversations. They matter because a
wrong theme, a wrong slide count or a wrong concept costs a full rebuild.

### 0. Setup (silent)
```bash
SK=<this skill's folder>
python3 -c "import pptx, cv2, PIL, fontTools, cairosvg" 2>/dev/null || \
  pip install python-pptx opencv-python-headless pillow fonttools cairosvg skia-pathops --break-system-packages -q
python3 $SK/scripts/fonts.py install                                 # bundled fonts for previews/measuring
# designed fonts are downloaded on first use (raw.githubusercontent.com/google/fonts, npm fallback)
# previews need LibreOffice (soffice) + pdftoppm; if missing, skip render.py and rely on check_deck
mkdir -p work && cd work                                             # everything for this deck lives here
```
Each deck is described by `work/deck_plan.json` and built by `build_from_plan.py`. Keep the
plan: revisions, image swaps and slide-count changes then need only one re-run.

### 1. Intake: one round of questions
Collect what you need in a single round. Use a multiple-choice question tool if one is
available, otherwise one short message. Anything the user already said counts as answered, so
skip it.

1. **Topic and content.** Title, the points to cover, audience, language. Notes, a document or an
   old deck are welcome as input.
2. **Theme.** "I have one" (they describe it or give brand colours/logo/template) **or** "suggest
   options". Default: suggest.
3. **Images.**
   - none (typography and shapes only)
   - you find them online
   - you generate them
   - I'll provide them (send me prompts)

   Default: find online, and generate whatever can't be found.
4. **Exact slide count.** E.g. 20, 30, 35. Default: 15–20, chosen to fit the content.
5. **Group members / presenters.** Names in order (+ roll numbers, roles, supervisor if any), or
   "none".
   - If the topic is an object (a product, device, vehicle, building, animal, organ, artefact), also
     ask: **3D model?** "I have a .glb" / "find one" / "no". See `references/models3d.md`.
6. Optional extras: institution/course, presenter line, date, logo, must-have slides (Q&A,
   references, Bismillah opening).

If nobody can answer (an unattended run), use the defaults and write the assumptions at the top
of your reply. Save the answers to `work/brief.json` so later steps and revisions can read them.

### 2. Theme: design four, don't pick four
Read `references/themes.md` now.
- **User has a theme:** map it with `make_theme("custom", bg=…, accent=<brand>, head=…, body=…)`.
  If they have brand fonts that are Google Fonts, use them. Keep the canvas/type rules from
  `references/style_guide.md`.
- **User wants suggestions (default):** *design* 4 themes for this topic. `python3 $SK/scripts/topic_themes.py suggest --topic "…" --title "…"
  --history work/ideas_used.json` gives four subject-specific drafts with ready `--theme` lines and matching kits; sharpen them for
  this exact topic with these steps:
  1. list 6–8 **worlds** of the topic (place · light · material);
  2. choose 4 far-apart worlds. Each gives a canvas (`bg`), an accent taken from one **object** in
     that world, a **designed type system** (how that world *writes*: head, body, mono, plus an
     Arabic face if needed; read `references/typography.md`, ideas from `typeset.py suggest`) and
     an image treatment;
  3. run `theme_board.py`: it renders the options with the user's real title and **prints WARN if
     options are too similar** (fix them) or reuse a colour from earlier decks (`--history`);
  4. ask yourself "would these four fit any other topic?" If yes, redo them.
  ```bash
  python3 $SK/scripts/theme_board.py work/themes --title "<title>" --sub "<one line>" --kicker "<course>" \
    --history work/ideas_used.json \
    --theme "custom:bg=#070B16:accent=#5BE3FF:head=Michroma:body=IBM Plex Sans:mono=Space Mono:track=4|Fibre at Night|why this world fits" \
    --theme "custom:bg=#EADFCB:accent=#B4532A:head=Fraunces@600:body=Figtree:mono=DM Mono|Copper & Blueprint|…" …
  ```
  Send `Theme_Options.png` with one line per option naming its *world* and why it suits the talk,
  then **wait for the choice** (mixing "1's canvas + 3's type" is fine).
- **Options must genuinely differ:** at least one dark and one light, 4 different headline
  families from at least 2 categories, and one heavy poster voice (unless the topic is solemn).
- **Type is designed, never preset:** any of the 214 Google families in the catalog, fetched on
  demand (`typeset.py`). Don't reuse this user's recent headline fonts. The `pair=`/`voice=`
  presets are offline fallbacks only; `theme_board` warns when they are used.

### 3. Family + outline
1. Write the 5-line **Creative Brief** (`ideation.md` §1: truth, tension, feeling, audience, the
   theme's world).
2. Choose a **style family** from `DESIGN.md` that fits the mood — or derive it from the topic
   with the design engine (§3c) and override only for a reason. Don't reuse the family of the
   user's previous deck (see `ideas_used.json`).
3. Split the content into the family's shape. For example, atlas = 4–7 parallel topics (tabs),
   heritage = 3–6 parts, zoom-map = 2–4 chapters. If ONE image *is* the content (a map, dashboard,
   diagram, photo to search feature by feature), use the **tour** pattern instead: `camera-tour` /
   `spotlight-tour` (read `references/pro_morph.md` first — hi-res and colour rules there).
4. Pick the **1–2 signature moments**: where the topic deserves its own scene. Use the hero object
   and Verb Rule from `ideation.md` for these only.
5. Show the user, in a few lines, the family, the outline and the signature idea. Proceed unless
   they object.

### 3b. Freshness — never open the same way twice

Websites never open alike; decks must not either. Before planning scenes:
- **Rotate the opener**: `from plan_deck import opener_for` — picks from diagonal-welcome,
  split-welcome, curtain-ribbons, slash-reveal, knockout-pan, text-morph, hero-tabs,
  letter-build, door-open, image-word, parallax-pan, gradient-title, text-slice by deck
  identity (title + brand) — or
  topic-matched when a topic is given (§3c). Never reuse the previous deck's opener for the
  same audience.
- **Theme is never a preset.** Always design 4 fresh topic themes in step 2 (`theme_board.py`
  with `--history`). The six presets (`theme_for`) are an offline fallback only. The same dark
  navy on every deck is a tell.
- **No design on repeat**: one kit gives at most ~4 slides (members excepted); a 20-slide deck
  uses 7+ different kits, a 30-slide deck 10+. If the plan leans on one kit, swap scenes for
  others from `references/kits.md` (99 kits — bento-grid, accordion, funnel-flow, chart-grow,
  morph-chevron-zigzag, morph-donut-menu, morph-panel-reveal, quote-focus …).
- **Vary the middle**: a quiet divider (`quote-focus`) or a `ticker-divider` every ~12 slides;
  vary the ambient dressing; don't march through a family chain in the identical order twice.
- **Rotate mechanisms, not just colours**: `from plan_deck import scene_pool_for` returns one
  seeded kit per pool (open / proof / data / people / services / divider / agenda / close). Build the
  outline from two different decks' pools and they should share almost no scene mechanisms —
  if both decks have a wheel, tabs and circles, redo one of them (bento-grid, accordion and
  path-journey exist precisely so services/data/journey don't always mean wheel/tabs/timeline).
- **Rotate the closer too**: `closer_for(title, brand)` picks from credits-roll, big-signoff,
  block-reflow, text-morph, ring-close. A "Thank you" must never end every deck identically —
  if the last deck closed on the credits roll, this one closes differently.

### 3c. Design engine — the topic designs the deck

Kits alone don't make a deck fresh; the DESIGN must be derived from the topic. Before the kit
plan, run `from plan_deck import design_brief; b = design_brief(title, brand, topic)` (or
`plan_deck.py brief --title … --brand … --topic …`). It classifies the topic into an archetype —
**heritage** (food/culture/faith), **journey** (travel/places), **pitch** (startup/product),
**report** (annual/finance/data), **people** (team/school/community), **showcase**
(portfolio/work), **process** (how-it-works/making-of), **celebration** (welcome/thank-you/event)
— and fixes, per archetype: the theme-preset family, the font pairing, the opener and closer
pools, the section mechanisms, the ambient layer, the pace (calm / steady / fast) and the beat
structure (the template-series arc: cover → agenda → proof/data → divider → closer). Inside the
archetype the pick is still seeded by title + brand, so consecutive decks differ — but a food
deck never opens like a pitch deck, and a report never closes like a birthday invite.
- **The brief's theme + fonts are only a mood hint** (`theme_hint` in the plan). Still design the
  4 theme options in step 2 from the topic's worlds; never ship the preset itself.
- **Build the outline from `b["structure"]`** beats with `b["mechanisms"]` kits; the first beat
  uses `b["opener"]`, the last `b["closer"]`. `opener_for(title, brand, topic)`,
  `theme_for(…topic)`, `closer_for(…topic)` and `scene_pool_for(…topic)` all read the same brief.
- `plan_deck.py suggest --slides N --topic "…" --title "…" --brand "…"` bakes the brief into the
  skeleton (topic-matched family, opener/closer swapped in, brief theme + fonts, brief in the
  JSON for the record). If the topic matches nothing (`general`), the legacy seeded rotation
  applies — still fresh, just not topic-flavoured.

### 4. Kit plan (exact slide count)
```bash
python3 $SK/scripts/plan_deck.py families            # moods + kit chains
python3 $SK/scripts/plan_deck.py list                # every kit: data fields, variants, slide maths
python3 $SK/scripts/plan_deck.py suggest --slides <N> --family <f> --members <k> \
        --history work/ideas_used.json --out work/deck_plan.json
```
`suggest` writes a skeleton whose slide total is **exactly N**. It grows or shrinks item counts,
adds pool kits, and inserts a `custom` beat for any remainder. Then edit `work/deck_plan.json`:
- Fill every `data` field with the real content (short titles, ≤ 2 sentences per body), icons,
  image slot ids and `anchor`s for clickable hubs.
- Swap kits or variants if the content fits another kit better. Never put the same kit twice in
  a row. Keep **one** navigation backbone (tabs, wheel, dial or hub).
- Replace `custom` beats with your signature scene file (`references/kits.md` → Custom scenes).
- `python3 $SK/scripts/build_from_plan.py work/deck_plan.json --count` prints slides per scene;
  repeat until it says OK.
- Members: `pocket-cards` (each/batch) or `portrait-circles`, or a custom design per
  `references/members.md`.
- **Scene layer:** keep or change the suggested `"ambient"` set (orbs, slashes, orbit, spotlight,
  blocks, lines, rings). It keeps the background moving through every cut. Use `none` only for
  photo-wall decks.
- **Speaker notes:** add `"notes"` to every content scene, as one string or one per keyframe.
  `check_deck` counts the slides without notes.
- **3D:** for the `object` family, or any object topic, put the hero in a `model-orbit` scene.
  Camera rules are in `references/models3d.md`.

### 4a. Make the topic visible and keep it moving (users judge the deck on these two things)
**Motif: one object of the topic on every slide.** Before choosing kits, name the thing the talk is about in one noun you can draw:
people, water drops, trees, coins, cars, books. Use one or two scenes where the object *does* what the text says: `crowd-cover`, `crowd-grow`,
`people-share`, `tank-level`, `city-rise`, `crowd-close`, or a subject prop from the map below. Test: hide all words. If nobody can
guess the topic from the pictures, the deck is not ready. The palette comes from the same world (a country's flag or landscape,
the lab, the pitch), but as an accent on a calm canvas: **the topic is shown by objects, not by flooding the slide with
its colour** (a deck about Pakistan is not a green deck). Default to a light, warm or neutral canvas for class talks.
**When the user says the theme is good, that theme is locked.** "It should match the topic" then means: add objects, icons and scenes of
the topic inside the same colours and fonts. Change a palette they liked only if they ask for a new one.

**Every slide arrives by Morph.** `build_from_plan.py` links the scenes: shapes of one scene turn into shapes of the next, new cards
fly in with their words, everything else changes calmly in place (`"motion": "calm"`, the default). `"motion": "full"` makes every
word travel and `"motif": "person"` walks small figures along the foot: both are loud, so only for short playful decks. Choose kits with several keyframes; use one-slide scenes
(`notebook-notes` with 1 page, `editorial-spread` with 1 item) at most twice per deck, because they have nothing of their own to move.
`check_deck` warns when under 85 % of the slides use Morph.

**Look at the motion, not only at the slides:** `python3 $SK/scripts/motion.py work/deck.pptx work/motion.png --sheet` draws the
in-between frames of every transition. Words on top of words, empty middles and shapes that swell are defects.

**No rubber shapes.** PowerPoint stretches a freeform whose outline changes (a flat line swells before it becomes the curve). Charts,
rings and lines are built from bars, arcs and arches that keep their outline; `check_deck` fails on the rest.

### 4b. Content → kit map (kit-first, always)
**Two looks, one library.** Dark cinematic kits and the **Pinterest-style paper kits** (bold below: scrapbook, folders,
polaroids, magazine, tickets…). Many people mean the second when they ask for "aesthetic", "Pinterest", "unique" or
"special" slides: use family `paper` for those, with a light warm canvas by default. In any other deck of 12+ slides,
include at least 3 paper kits that fit the content, so the deck has real objects and more than one colour in it.

Every slide of content goes to a **kit**. Custom code is only for the 1–2 signature moments.
Decide per slide (or per old slide when converting a deck) by the *shape* of the content:

| content shape | kits (rotate; never the same kit for two neighbours) |
|---|---|
| title / cover | knockout-curve-title, split-welcome, letter-build, gradient-title, text-slice, door-open, image-word, curtain-ribbons, diagonal-welcome, **scrapbook-cover**, **magazine-cover**, **poster-word**, **mesh-cover**, **crowd-cover** |
| agenda / roadmap / presenters | morph-panel-reveal, chapter-menu, hex-hub, morph-donut-menu, ring-dial |
| section divider (one per part, **each part a different kit**) | ticker-divider, slash-reveal, morph-diagonal-slices, split-welcome, section-zoom, parallax-pan, quote-focus, **torn-divider** |
| 3–6 short points (title + ≤ 12 words) | morph-bubble-cluster, icon-circles, diamond-trio, bento-grid, accordion, morph-swipe-cards, glass-pills, **sticky-wall**, **pin-board** |
| **subject props**: maths/physics working · program code · labelled object or anatomy · event or case · app or campaign · Islamic studies, poetry · playful skills | **chalkboard-lesson** · **code-window** · **label-diagram** · **news-front**, **evidence-board** · **phone-screens** · **geo-frame** · **game-quest** |
| concept shape: hierarchy · types · layers · loop · growth · overlap · 2x2/SWOT · mind map · keywords per row · terms | **pyramid-levels** · **tree-chart** · **layer-stack** · **cycle-loop** · **iso-steps** · **venn-overlap** · **quad-matrix** · **chip-map** · **tag-rows** · **glossary-tiles** |
| a number of people or things that grows · a percentage of people · a level that sinks or rises · city, housing, infrastructure | **crowd-grow** · **people-share** · **tank-level** · **city-rise** |
| 3–5 points with a paragraph each | **folder-tabs** (+ bullet points), **polaroid-wall**, **arch-gallery**, **retro-windows** (tech/web), **editorial-spread** (1–4, calm), filmstrip-rail, accordion |
| definition + key points | **notebook-notes**, morph-cards `cols` |
| A versus B | **versus-paper**, morph-cards `cols` |
| process / steps / how-to | numbered-steps, morph-chevron-zigzag, path-journey, funnel-flow, morph-timeline, **ticket-stubs** (dates, schedule) |
| 2–4 numbers | **color-blocks**, bento-grid |
| real percentages · a trend over time | **gauge-rings** · **line-draw** |
| costs, totals, recap of figures | **receipt-roll** |
| table explained row by row | **highlight-table** |
| one big number | morph-cards `stat` layout, chart-grow, big-number in block-reflow |
| comparison / table / definition + lists / formulas / exam answers (**dense text**) | **morph-cards** (`table`, `cols`, `cards`, `steps`, `stat` layouts) |
| question for the audience / MCQ | quiz-round |
| team / members | pocket-cards, portrait-circles |
| closing / thank you (**rotate**) | big-signoff, ring-close, letter-build, gradient-title, text-slice, text-morph, door-open, credits-roll, block-reflow, **envelope-letter**, **poster-thanks**, **crowd-close** |

Text rules (they decide whether a slide looks designed or stuffed):
- Body text is 16 pt+ on the slide. `check_deck` fails on anything under 11 pt, on sentences under 13 pt, and on a
  shape lying over text. When it fails, **shorten or split the content or take a roomier kit**; never shrink the type.
- Point titles ≤ 4 words, bodies ≤ 25 words (≤ 12 for bento, bubbles, chevrons, steps). The build adds the full
  text of each beat to the speaker notes, so put the longer sentence in `notes` when you shorten.
- **Match the shape of the idea, not the mood of the week.** A loop goes in a loop, layers in layers: the diagram should be wrong for any
  other content. Use at least one subject prop per deck when the topic has one.
- **Never invent content to fill a field.** No made-up figures, percentages, quotes or sources: leave `stat` out when
  the source has no number (kits then show an index number or an icon).
- After building, open 6–8 slides at full size, not only the contact sheet, and look for: words touching, empty boxes,
  a picture or icon that does not match its title. Zero errors does not mean it looks good.

Rules that keep a deck from looking like one slide:
- **Dense material is not a reason to write custom code**: put it in `morph-cards` (7 shared cards
  re-tile between grid, table rows, columns, stat and steps on every slide). Keep each `morph-cards`
  scene to ≤ 6 slides and put a different kit between two `morph-cards` scenes.
- Long bodies don't fit the short-point kits: shorten to ≤ 12 words for bubble/icon/diamond/accordion
  kits and move the detail into the speaker notes, or use `morph-cards`.
- A 20-slide deck uses **7+ different kits**, a 40-slide deck **10+**; no kit carries more than 40 % of
  the slides. `build_from_plan.py --count` prints a WARN when a plan breaks this — fix it before building.
- **The closing is never the same as the user's last two decks.** `plan_deck.py suggest --history`
  picks a closer they did not use; `record` remembers openers and closers. Without history, don't
  default to credits-roll: pick from the closing row above to fit the mood.

### 5. Images (per the intake answer)
Read `references/images.md`. Declare every image as a slot in the plan's `images.slots` (id,
subject, aspect, slide, use, focus). `build_from_plan.py` writes `IMAGE_PLAN.md` and uses
placeholders or theme textures for anything missing.
- **find online:** search for each slot, download the image as `work/images/<slot>.<ext>`, and
  verify it shows what the slide says.
- **generate:** use the image tool with the slot prompts, in one consistent style, hero image first.
- **user provides:** send `IMAGE_PLAN.md`. It holds copy-paste prompts for ChatGPT/Gemini and the
  exact file names. Build with placeholders meanwhile. When the files arrive, copy them in and
  re-run `build_from_plan.py`.
- **none:** typography, shapes, icons (`find_icons`) and `backgrounds.py` textures only.

Mixing approaches is fine. `plan.report()` lists missing and low-resolution images.

### 6. Build
```bash
python3 $SK/scripts/build_from_plan.py work/deck_plan.json     # builds work/deck.pptx and runs check_deck
```
Custom (signature) scenes are small Python functions using morphkit and `ctx` (see
`references/kits.md`). Read `references/morph_craft.md` before writing one. For those scenes only:
- All text goes through `headline`, `display`, `label`, `body` and `big_number`, which auto-fit
  to the real fonts.
- Use the same `!!names` in the same draw order on every keyframe.
- Give the hero material and light with `craft.py`, in one light direction.
- Proven techniques are in `references/recipes.md` (R1–R30).

Revisions (text, image swaps, slide count, theme) are edits to the plan and one re-run.

### 7. QA (fix everything you find, then re-run)
```bash
python3 $SK/scripts/check_deck.py work/deck.pptx --expect <N>   # 0 errors; read every WARN
python3 $SK/scripts/render.py work/deck.pptx work/prev          # then LOOK at contact.png + key slides
```
`check_deck` reports:
- unpaired or default names
- text that overflows or overlaps (measured with the real fonts)
- repeated mechanics
- a wrong slide count
- **weak motion**: a transition whose biggest change is under 60 px. Rebuild that part from a kit
  or give it real travel.
- **sparse slides**: under 4 visible objects. That is fine for a poster beat but flat for content.
- **3D**: more than one model, renamed models, flat camera moves (< 1.5× size and < 30° orbit) and
  jumps over 90°
- **duration**: a Morph over 2.5 s (cutscene territory; pro range 0.75–2 s, `pro_morph.md` §5)
- **text size morphs**: the same `!!` text changing point size >30% (keep pt constant, morph the box)
- **charts under Morph**: native charts only crossfade — shapes or a frozen picture instead
- **parked bloat**: more than 60 off-canvas objects on a slide
- **speaker notes**: how many slides have none

Then run the **Art-director review** (`ideation.md` §10: squint test, 3-second test, remove-one, scale contrast, material & light, verb check, rhythm, match cuts, consistency, restraint) on the contact sheet and 3 key slides, and fix what fails. LibreOffice previews can't show glass,
picture-filled text or real Morph motion. PowerPoint will look better, never worse.

### 8. Deliver
```bash
python3 $SK/scripts/fonts.py pack work/deck.pptx work/Fonts.zip   # only the fonts this deck uses (bundled + downloaded)
```
Send:
- the `.pptx`
- `Fonts.zip`
- `IMAGE_PLAN.md`, if any placeholders remain
- optionally `contact.png`

In the message:
- install the fonts first, then open the deck
- present with F5; click the navigation elements
- Morph needs PowerPoint 365/2019+
- which images were found, generated or are still needed
- the deck's concept, in one line

Finally, record what was used so the next deck differs (family, kits, variants, theme colours):
```bash
python3 $SK/scripts/plan_deck.py record work/deck_plan.json --history work/ideas_used.json
```
Also add the signature idea to it by hand (`"signatures": [...]`). `theme_board.py --history`
and `plan_deck.py suggest --history` read this file.

## Design DNA (details: `references/style_guide.md`)
- Every slide is a keyframe. Things move, grow, rotate, recolour and reveal; they don't just
  appear. New content enters from off-canvas.
- One focal point per keyframe. Short headlines (≤ 6 words); never bullet walls.
- Canvas = a near-black or near-white *tinted toward the topic's world* (chroma ≤ ~8 %), **one**
  accent taken from an object in that world, used on < 5 % of the slide. Hairlines instead of glows.
- Type does the heavy lifting: a refined or a bold voice, used consistently. Mono labels.
  Big numbers.
- 1920×1080 canvas, 112 px margins, 12-column grid. Brand label top-left, navigation bottom-right.
- Timing: 0.75–1.2 s for content, 1.0–1.6 s for pan/zoom, at most ~2 s for a hero camera move.
  Only Morph and Fade. No bounces or spins. (Morph's 2 s default is too slow live — `pro_morph.md` §5.)

## Morph rules that never break
- **Same object = same name** on both slides, prefixed `!!`. Names are unique per slide; no
  default names.
- **Same kind** of object on both sides (picture↔picture, shape↔shape, text↔text). Otherwise it
  crossfades.
- **Hidden ≠ deleted.** To fly something in, park it off-canvas (`OFF_L/R/T/B`) or at `alpha=0`
  on the previous slide.
- Draw **every** element of a scene on every keyframe, **in the same order**.
- Rotation pivots on the shape centre. For dials, needles and orbits, rotate a `group()` whose box
  is centred on the pivot.
- Text that changes in a same-named box crossfades. Use `option="byWord"/"byChar"` for word motion.
- Pass-through keyframes get `advance_after=0` (or `auto=[k]` in `scene`).
- Dim text with `mix()` colours, not transparency. Use `alpha=0` only for fully hidden states.
- **Text keeps its point size** between keyframes (fit once to the longest string); morph position/box,
  not pt. Never type *inside* a morphing shape — shape `!!box` + separate text `!!box-text`.
- **Don't morph scene breaks or charts.** New topic with nothing in common → short Fade/cut. Native
  charts, video and SmartArt don't morph (shapes R12, or a frozen picture for chart zooms).
- **Zooming into a picture needs the pixels**: a Z× camera stop needs ≥1920×Z px on the long side
  (declare `zoom=` on the image slot). Spotlight lenses move the *crop*, never the picture.
- Keep slides light: ~60 shapes, ~90 counting parked ones. Drop parked elements that neither
  neighbouring keyframe needs. Images ≤ 2560 px (`prepare()` handles this).

## morphkit cheat sheet (`scripts/`, coordinates in px on 1920×1080, sizes in pt)
| call | purpose |
|---|---|
| `T = make_theme("custom", bg="#…", accent="#…", head="Fraunces@600", body="Figtree", mono="DM Mono")` · `new_deck(T)` | topic-designed theme: colours derived, any Google font fetched + named (`typeset.py`) |
| `typeset.py suggest --mood "…" / search / info / fetch` | type ideas from the 214-family catalog, downloads |
| `light_pool / lit_sphere / slab / rim_line / floor_shadow / atmosphere` (`craft.py`) | light, depth and material for the hero |
| `scene(prs, n, draw, dur, bg, first, durations, auto=[k], tag="…")` | n keyframes; `draw(slide, k)` |
| `blank_slide(prs, bg)` · `set_morph(s, dur, option, advance_after)` · `set_fade` | slides & transitions |
| `headline / display / label / body / big_number (s, name, text, x,y,w,h, T, …)` | **all text** — voice-aware, auto-fit; `*word*` = accent |
| `card / hairline / pill (s, name, …, T)` | surfaces, rules, buttons |
| `add_shape(s, name, kind, x,y,w,h, fill, line, radius, glow, shadow, rot)` | rect, round, pill, circle, hex, arc, donut… |
| `add_path / add_line / annular_sector / panel_pts / add_panel / add_rings / orbit_point` | freeforms, rings, morphable panels, orbits |
| `add_image(s, name, path, x,y,w,h, mask, focus, radius, alpha)` | photos, cover-cropped |
| `add_image_shape / picture_fill / add_image_path` | photo inside any shape or freeform |
| `add_knockout(s, name, "WORD", size, fill, zoom, zoom_letter, alpha)` | word cut out of a layer over a photo |
| `add_glass(...)` + `set_bg_image(slide, blurred)` | frosted glass (`useBgFill`) |
| `group(s, name, shapes)` + `.rotation` · `link_to_slide` · `add_button` · `add_waterfall` · `notes` | systems, navigation, reveals |
| `add_icon(s, name, icon, x, y, size, color)` · `find_icons("query")` | 2,000+ Lucide line icons as SVG |
| `ImagePlan`, `prepare`, `grade`, `placeholder`, `avatar_png` (`images.py`) | image workflow |
| `glow_bg`, `paper_bg`, `blurred`, `parallax_layers`, `logo_png` (`backgrounds.py`) | textures, glass sources, placeholders |
| `fonts.py install / pack / list` · `theme_board.py` · `check_deck.py` · `render.py` | fonts, theme options, QA, previews |
| `plan_deck.py list/families/suggest/record` · `build_from_plan.py plan.json [--count]` | Scene Library: plan → deck |
| `ambient.apply(prs, "orbs", modes, T)` (plan key `"ambient"`) | deck-wide scene layer behind every slide |
| `add_model3d(s, "!!model", glb, x, y, w, h, rotx, roty, rotz)` · `model3d.py samples/fetch/info/preview` | native 3D model that morphs (orbit/tilt/zoom) |
| `kits.Ctx` / `run_kit(ctx, name, data, variant)` | use kits inside a hand-written build script |
| `camera-tour` · `spotlight-tour` · `morph-timeline` · `text-morph` kits | pro playbook patterns (`references/pro_morph.md`): canvas camera, lens, timeline build, byWord/byChar text |

Fills: `"#hex"`, `("#hex", alpha)`, `{"linear": deg, "stops": [(pos, "#hex", alpha?)…]}`,
`{"radial": True, …}`, `None`. Lines: `None | "#hex" | ("#hex", width_px, alpha)`.

## Reference map: read what the current step needs
| file | read when |
|---|---|
| `DESIGN.md` | every deck: design language, style families, what looks cheap |
| `references/kits.md` | step 4: kit catalog, data fields, plan example, custom scenes, adding new kits |
| `references/morph_craft.md` | before any custom scene, or when a transition looks wrong: object roles, visible-motion thresholds, staggering, rhythm, opacity layers, contrast, narrative structures |
| `references/pro_morph.md` | when the deck is a camera tour / spotlight / timeline / word-morph, or a transition feels slow or blinky: duration bands, hi-res zoom rule, crop-not-drag lens, same-size text rule, when NOT to morph, failure checklist |
| `references/style_worlds.md` | step 2 and step 4: 51 visual worlds (mood, palette seed, signature gesture, matching ambient set) |
| `references/models3d.md` | when the topic is an object or the user has a .glb: sourcing, licences, camera language |
| `references/ideation.md` | step 3 (creative brief) and for the 1–2 signature scenes: hero object, verb rule, cinematic grammar, art-director review |
| `references/craft.md` | while building: depth planes, light kit, material, composition, motion polish |
| `references/themes.md` | step 2: how to design 4 topic-specific themes (worlds → canvas/accent/type) |
| `references/color.md` | step 2: which colour for which feeling, the 60 / 30 / 10 split, checks |
| `references/typography.md` | step 2: how a world writes → choosing and pairing fonts, weights, Arabic/Urdu faces |
| `references/style_guide.md` | before the first build: type, colour, grid, "what looks dated" |
| `references/images.md` | step 5: sourcing order, prompts, placement layouts |
| `references/members.md` | when there is a members/presenters slide |
| `references/recipes.md` | when you need proven code for a technique (R1–R30) |
| `examples/plans/*.json` · `examples/python/*.py` | ready plans to build or adapt, and low-level demo scripts. **Study the mechanics; never copy their concepts or text into a user's deck** |

## Turning an existing deck into this style
Extract the text **and tables** (python-pptx or the pptx skill) and treat it as the content for the
intake. Keep the user's facts, charts (native `add_chart`, named `!!chart`) and member list. Then
map **every old slide** to a kit with the table in §4b (cover → title kit, agenda → roadmap kit,
part slides → a different divider kit each, short-point slides → point kits, tables/definitions →
`morph-cards`, final slide → a rotated closer), write the plan, and run steps 2–8. Build fresh;
don't restyle the old file in place. The user should never have to ask for "more designs".
