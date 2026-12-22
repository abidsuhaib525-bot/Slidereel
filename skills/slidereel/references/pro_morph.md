# Pro Morph playbook — what the best tutorials actually teach

Distilled from public teaching material: Microsoft's official *Morph transition: tips and
tricks*, BrightCarbon's Morph camera/spotlight tricks, XelPlus (Leila Gharani) zoom–spotlight–
timeline examples, Nuts & Bolts' Prezi-like Morph tours, Power Up Training's sliding-title
method, and One Skill's interactive Morph tours. **Techniques only** — no tutorial's text,
images, templates or branding. Where a technique exists here as a kit, the kit is named.

Read with `morph_craft.md` (the house rules). This file is the *field manual* behind the four
pro kits (`camera-tour`, `spotlight-tour`, `morph-timeline`, `text-morph`) and the QA warnings
in `check_deck.py`.

## 1. The camera canvas (Prezi-style tour) → `camera-tour` kit

One big, high-resolution canvas — a map, floor plan, dashboard screenshot, poster or diagram —
is the whole scene. Morph moves the *camera* over it: pan, zoom, slight tilt. This is the
single most-taught Morph pattern on YouTube, and the most commonly botched.

How it works (the kit does exactly this):
1. Draw the **same picture** (`!!cam`) on every keyframe. No new picture per stop — a replaced
   image crossfades instead of moving.
2. Overview keyframe: the whole canvas fits the slide (contain, never stretch — the box keeps
   the image's own aspect).
3. Stop keyframes: the same picture is scaled up 1.5–4× and translated so the stop's `focus`
   point (0..1 fractions of the image) lands at the camera target. `angle` (−20°…20°) rotates
   the picture about its own centre; the kit's maths keeps the focus point on target through
   the rotation. Bigger tilts disorient — Morph takes the shortest way round, so a 180° spin
   reads as a whip-pan.
4. Last keyframe: the overview again, so the camera zooms back out and the audience re-orients.

Rules that make it work:
- **Resolution is the whole game.** A stop zoomed Z× shows Z×1920 px of width on screen, so the
  source needs ≥ 1920×Z px on the long side (2× → 3840, 3× → 5760, 4× → 7680). Below that the
  "camera move" lands on blur. Declare the slot with `zoom=<max zoom>` in the image plan —
  `images.py` then keeps the file big enough, warns when it is not, and writes "ultra high
  resolution" into the generation prompt. Vectors/SVG originals are exempt (they scale freely).
- **One movement per transition.** If the map zooms *and* the title spins *and* cards fly in,
  the eye follows none of them. The kit moves only the canvas; text changes are parked
  above/below and ride along quietly.
- **End where you started.** Always finish a tour on the overview keyframe (the kit's final
  slide). Zooming without the zoom-out leaves the audience lost in a corner of a picture.
- Text sits in a bottom band over a theme-coloured shade (`!!camshade`), so it stays readable
  over any part of the canvas. Keep the focus target clear of the bottom ~35 % of the frame.
- File size: Morph reuses the one picture, so a tour is *smaller* than a deck of separate
  crops. Do not "optimise" by deleting cropped areas — for zoom morphs the crop IS the effect.

## 2. The spotlight lens → `spotlight-tour` kit

"Everyone grey, one thing in colour." The classic uses: a team photo (introduce each person),
an anatomy/diagram detail, one region of a map, one feature of a product.

The trick everyone gets wrong the first time: **move the crop, not the picture.** Two aligned
copies of the same photo sit exactly on top of each other. The bottom copy is desaturated
(theme-tinted grey, made by the kit with the `mono` grade). The top copy stays in colour but
is *cropped to a lens shape* around the stop. For the next stop you change the crop rectangle
(and re-crop-to-shape), so the colour region travels while both pictures stay registered.
Dragging the top picture to the next person breaks the alignment and the lens slides over the
grey like a sticker — the tell-tale amateur version.

In code the kit does the equivalent end-states: the colour picture's box is exactly the lens
region and its crop fractions are the matching sub-rectangle of the full photo, so features
align pixel-perfectly with the grey field underneath. The accent ring (`!!spotring`) rides the
lens and morphs from invisible (full-frame overview) to the active lens.

Rules:
- The photo for a spotlight must keep **natural colour**. Never duotone or heavily grade a
  spotlight image — the grey-vs-colour contrast is the effect. Grade the *grey copy* toward
  the theme instead (the kit tints it with the theme's bg colour).
- Lens radius is a design choice, not a detail: 260–380 px reads well at 1920×1080; below
  ~200 the caption does all the work and the lens feels like a peephole.
- The caption goes in the fixed bottom band, never next to the lens (it would have to jump
  around the frame between stops).
- Overview → stops → overview, same bookend rule as the camera tour.

## 3. Timeline builds → `morph-timeline` kit

Splitting a crowded timeline over several slides feels choppy; one Morph build gives both
density and calm: line first, then one milestone per keyframe. The kit's walker dot travels
the line and each card *grows out of its node* (collapsed 44 px box at the node → full card),
so the build reads as cause-and-effect rather than objects fading in.

- Icons inserted per-slide as separate objects will NOT morph (they fade). If a custom
  timeline needs an icon to travel, give both instances the identical `!!` name.
- Horizontal = alternating above/below cards (best for 3–5 points); vertical = left rail with
  the date outside the line (best for 5–7 short points, years/labels read down the edge).
- The progress line is a second shape (`!!tlprog`) whose width ends exactly at the walker —
  never let the fill run ahead of the dot.

## 4. Words and characters morph → `text-morph` kit

Transitions → Effect Options → **Words** makes shared words travel to their new positions;
**Characters** rearranges individual letters (the anagram trick: PLAN → PLAY). The option
lives on the *destination* slide.

The same-size rule (the most violated rule in Morph decks):
- **Keep the font point size identical** on both keyframes. Morphing a size change crossfades
  the glyphs and re-wraps text mid-flight; outside PowerPoint 365 it just jumps. To make text
  feel bigger, move it closer to the camera (bigger *box*, same pt, more canvas taken) — or
  accept one size and design around it. The kit fits the size **once, to the longest phrase**,
  and uses it everywhere. `check_deck.py` warns when a `!!` text changes size by >30%.
- Keep the **box** the same size and position on both slides; only the text changes. A narrower
  destination box makes lines re-wrap while they move and the text appears to tilt.
- **Separate the shape from its text.** Never type inside a shape you intend to morph: the
  shape gets `!!box`, the text gets its own textbox `!!box-text` on top. Typed-in text morphs
  as part of the shape's fill geometry and breaks.
- Use `byChar` only when letters genuinely rearrange into each other (anagrams, one word
  becoming another). For ordinary title changes `byWord` or plain `byObject` with parked
  carousels is calmer and more reliable.

## 5. Duration discipline

Pro decks do not use Morph's 2-second default. It reads as a loading screen the presenter
waits through.

| move | duration | notes |
|---|---|---|
| micro-move (dot, pill, indicator) | 0.4–0.75 s | UI-style; barely-there is the point |
| content keyframe | 0.75–1.2 s | the workhorse Morph of this skill |
| pan / zoom / lens travel | 1.0–1.6 s | camera moves the audience must follow |
| hero camera (parallax, 3D orbit, closing) | 1.6–2.0 s | the one place slower is better |
| over 2.5 s | — | `check_deck.py` warns; it feels like a cutscene |

Calm families (heritage, chapters) may sit at the top of each band; energetic ones
(showcase, tour) at the bottom. Auto-advance (`advance_after`) must be **longer** than the
Morph duration or the next transition cuts the current one off.

## 6. When NOT to morph

- **Section breaks and new topics.** Morph between unrelated slides produces a blur of
  crossfading objects. At a real scene change use a short Fade (or none) — the kits already
  fade into their first keyframe (`first="fade"`). Morph is for slides that share a scene.
- **"Apply to All".** Morph on every slide makes matching title boxes slide meaninglessly
  between unrelated layouts. Apply per scene, deliberately.
- **Charts do not morph.** A native chart only crossfades, whatever its `!!` name. Build the
  bars from shapes (recipe R12) when growth must be seen, or freeze a chart as a picture
  (Paste Special → Picture) on the zoom slides and keep the editable chart only where the
  audience needs the data table. `check_deck.py` warns on charts under Morph.
- **Video, GIFs and SmartArt** do not morph reliably either; they restart or crossfade.
- **Freeform shapes** morph geometrically only with roughly the same number of edit points,
  drawn in the same direction (both clockwise or both counter-clockwise), and never with
  more than one hole. Our `panel_pts`/`add_panel` keep point counts constant for this reason.
- **Motion sensitivity is real.** Big rotations and full-screen zooms should be rare,
  deliberate punctuation (see the tempo map in `ideation.md`), never the default texture.

## 7. Interactive hubs: Morph where Zoom can't be generated

One Skill-style decks are non-linear: a summary hub you click, sections that dive open, and a
return to the hub. PowerPoint's native Summary/Section Zoom objects cannot be written reliably
by python-pptx, so this skill *simulates* them with Morph + links, which stays fully editable:
`hex-hub` (clickable frosted tiles) → `section-zoom` (the clicked shape grows into the section
stage) → content → a `!!home` pill back to the hub, with the hub redrawn between sections in a
"visited" state (dimmed + accent check). Recipe R13 has the full pattern; `hero-tabs`,
`ring-dial` and `part-wheel` are the linear cousins (click-less navigation that still shows
progress). If the user wants the *native* Zoom objects, say so in the delivery message: they
can Insert → Zoom → Section Zoom on the hub slides in PowerPoint and delete the link shapes —
the Morph dive and the native zoom can even coexist in one deck.

Invisible hotspots (BrightCarbon's version of the same idea): a no-fill/no-line shape over a
diagram region, linked to a slide. Our `link_to_slide` does this; keep hotspots on the
summary/diagram keyframe only, and always give the linear audience a visible path too —
click-only decks die when the clicker batteries do.

## 8. Matching the playbook to the theme

- **Camera tour:** grade the canvas with the theme's `match` treatment (never duotone — stops
  must stay legible photographs/diagrams). The bottom shade and caption take the theme's bg
  and accent, so the tour sits inside any family skin. Dark themes: shade from `bg`; light
  themes: the same ramp works because it is derived, not fixed black.
- **Spotlight:** the grey field is tinted toward the theme bg (`mono` grade), the lens ring
  and caption use the one accent. On a light theme the grey is a warm/cool light grey — still
  clearly "off" next to the colour lens.
- **Timeline / text-morph:** no photos needed; they take the theme exactly like
  `numbered-steps` (surface cards, hairline, one accent for the walker/progress, mono dates).
- Every pro kit has a texture fallback, so the whole playbook also works image-free on a
  `glow_bg`/`paper_bg` theme texture — build the deck, then drop the real canvas in.

## 9. Failure checklist (when a transition looks wrong)

| symptom | cause | fix |
|---|---|---|
| object fades/blinks instead of moving | no match on the previous slide | duplicate-state thinking: same `!!` name, same kind, parked off-canvas on the neighbour |
| zoom lands on blur | source too small for the zoom | §1 resolution rule; declare `zoom=` on the slot |
| text tilts or re-wraps mid-move | box size changed, or font size changed | same box, same pt (§4) |
| letters fade in/out under byChar | mismatched letters, or option set on the wrong slide | option belongs to the destination slide; keep stray letters shared |
| transition feels like a loading screen | duration ≥2 s on a content move | §5 bands; `check_deck` flags >2.5 s |
| chart pops instead of growing | native charts don't morph | shapes (R12) or picture-freeze (§6) |
| lens slides like a sticker | picture dragged instead of crop changed | §2: aligned copies, move the crop |
| everything moves, nothing reads | several movements in one transition | one movement per transition (§1), park the rest off-canvas |

## QA gates (hard-won; do not regress)

These were found by stress-testing every kit with maximum-length copy and item counts:

- **Shapes/lines never cross glyphs.** Ambient decoration lives in edge strips (top/bottom
  26 px) and bottom corners only — a tall vertical or a mid-slide bar will eventually cross a
  centred title. `check_deck.py` warns permanently on thin shapes crossing used-text rects and
  on later-z shapes covering text (intentional masks named `*mask*` are exempt).
- **Card geometry is budgeted from spacing, not fixed.** In alternating layouts (timeline cards)
  same-side neighbours sit 2×spacing apart; card width must fit that budget with the outer
  nodes kept inside the margins, or edge cards clamp inward and land on their neighbour's text.
- **Long copy degrades type, never spills.** Labels wrap to two lines; pills size to their text
  (`pill_w()`); dense cards pre-fit body size once per build from the longest body
  (`_fit_body_size`, floor 8.5 pt) so Morph keeps one constant point size per shape.
- **Contrast is measured, not eyeballed.** Presets clear text ≥4.5:1, accent ≥3.5:1 on canvas,
  on-accent ≥4.5:1. Custom themes derive the text pole and muted ink by `_contrast()` in
  `derive_colors` — mid-tone canvases included.
- **Substitution-safe at spec copy.** `check_deck.py` re-measures every text box at 75% width
  to simulate a wider fallback font; labelled headings are pre-fitted against that budget
  (`fit_size(..., width*0.75, ...)`, one constant pt per `!!` object) so a missing font wraps a
  title *inside* its box instead of onto the label above. The guarantee boundary is spec copy
  (≤6-word headlines, ≈35 chars; bodies ≈110 chars): beyond that, real-font fitting still
  prevents overflow, but a substituted font may crowd neighbours — shorten the copy or install
  the fonts. `fit_size` evaluates at XML-truncated size/spacing so builder and checker agree
  exactly; do not reintroduce tolerance slack there.
- **Scene boundaries cut, scenes morph.** The first slide of every scene is Fade; Morph only
  inside a scene. Applying Morph across a section break reads as a mistake.

## Sources (technique references)

- Microsoft Support — *Morph transition: tips and tricks* (official `!!` naming, effect options, freeform rules)
- BrightCarbon — *Awesome PowerPoint tricks* (Morph camera pans, magnifier, interactive Morph)
- XelPlus — *PowerPoint Morph Transition: 3 Examples* (picture zoom, spotlight, timeline builds)
- Nuts & Bolts Speed Training — *PowerPoint Morph: Create a Prezi-Like Effect* (single-canvas tours)
- Power Up Training — *Easy Creation of Morphing Animated Title Slides* (offstage-object slides + auto-advance)
- One Skill (YouTube) — interactive Morph tours and Summary Zoom patterns (simulated here, §7)

## Slide Zoom (the real feature) — schema researched, lookalike shipped

PowerPoint's Slide Zoom / Section Zoom (the clickable thumbnails behind One Skill's zoom
videos) are stored as picture-like objects in a dedicated extension. Per MS-PPTX:

- namespaces: `http://schemas.microsoft.com/office/powerpoint/2016/slidezoom` (prefix
  `pslz`) for the zoom object, `http://schemas.microsoft.com/office/powerpoint/2016/6/main`
  (`p166`) for zoom properties;
- slide zoom: `<pslz:sldZm><pslz:sldZmObj sldId="<target slide id>"><p166:zmPr/></pslz:sldZmObj></pslz:sldZm>`
  (`sldId` is the target slide's `id`);
- section zoom: the same shape with a `sectionId` GUID attribute instead of `sldId`.

**Deferred, deliberately:** the parent element / extLst context for `sldZm` has not yet been
verified against a known-good PowerPoint file, and a wrong guess corrupts the deck on open.
Until a real sample is dissected, use `thumb-zoom` (Morph rail → zoom → return, the same
visible rhythm) and `section-zoom` for menu zooms. Revisit when a zoom-made .pptx sample is
available to copy the exact placement from.
