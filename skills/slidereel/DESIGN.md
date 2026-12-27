# DESIGN.md: the design language of this skill

A deck from this skill should feel **directed**, like a short film where each slide is a keyframe.
That feeling doesn't come from inventing motion slide by slide. It comes from **proven multi-layer
scenes (kits)**, chained in a consistent **style family**, then dressed in a topic-designed theme.
Invented motion that nobody tested tends to come out as a circle drifting a few pixels. Kits were
taken from decks that already worked, so start from them.

Use this order for every deck:

1. **Family**: the overall film language (below).
2. **Kits**: which scenes, in what order, sized to the exact slide count (`plan_deck.py suggest`).
3. **Skin**: theme, **designed type** (any Google Font, chosen from the topic's world:
   `references/typography.md`) and images. The same kit looks completely different in
   ink+Cinzel vs paper+Fraunces vs graphite+Big Shoulders.
4. **Signature**: 1–2 custom moments designed for this topic only, using `custom` scenes.

## 1. Principles every kit obeys
(Morph mechanics behind them: `references/morph_craft.md`.)
- **Layered:** each scene has a background plane (photo or texture), a structure plane
  (glass, panels, rings, pockets) and a type plane. One plane moves while the others hold, so
  the eye always has an anchor.
- **Real travel:** a transition moves something at least ~200 px, grows it 2×, rotates it, or
  reveals it. `check_deck` flags anything under 60 px as *weak motion*.
- **Navigation is visible:** tabs, wheels, dials, hubs and pockets tell the audience where they
  are. The indicator moves and the content follows.
- **Enter from off-canvas, exit off-canvas:** carousels travel vertically (next below, previous
  above) or horizontally, and never just fade.
- **Glass over photos:** frosted shapes (`useBgFill` over a blurred copy of the photo) are the
  house material. Use them for pills, hubs, dials and stages.
- **Poster type:** display words like WELCOME, INTRODUCTION and THANK YOU are huge, cut out of a
  layer (knockout) or filled with a picture.
- **Timing:** pass-through keyframes auto-advance (0 s), content morphs run 0.75–1.2 s, pan/zoom
  camera moves 1.0–1.6 s and hero camera moves at most ~2 s (over 2.5 s feels like a cutscene —
  `check_deck.py` warns). Morph's own 2 s default is too slow for live presenting (`pro_morph.md` §5).

## 2. Style families
Pick one family per deck. Rotate between decks: `plan_deck.py suggest` avoids the last three used.
Families are starting chains; `suggest` grows or shrinks them to the exact slide count.

| family | mood / when | chain (kits) | images |
|---|---|---|---|
| **heritage** | sacred, historic, cultural, Islamic studies, literature of a place. Calm, reverent, gold on deep colour | curtain-ribbons → knockout-pan → glass-pills → part-wheel → hex-collage → team → knockout-pan (closing) | many photos (one per part) |
| **showcase** | class project, tech, computing, energetic group work | diagonal-welcome → knockout-pan → slash-reveal → team (pocket-cards) → ring-dial → part-wheel → credits-roll | medium, plus icons |
| **atlas** | a country, city, travel, a product tour, anything with 4–7 parallel topics | hero-tabs (one tab per topic) → hex-collage → team → knockout-pan | photo per tab |
| **zoom-map** | structured talk with chapters, business plan, report, lecture | hex-hub → [section-zoom → content kit] × sections → team → credits-roll | one photo per chapter, or textures |
| **editorial** | pitch, science, economics, data. Confident type, few photos | slash-reveal → ring-dial → numbered-steps → icon-circles → diamond-trio → team → knockout-pan | few; icons, numbers |
| **chapters** | story, history, biography, process over time | knockout-pan → part-wheel → glass-pills → hex-collage → team → credits-roll | cinematic photos |
| **object** | a product, device, vehicle, building, organ, animal or artefact: something you could turn in your hands | model-orbit (3D) → block-reflow → numbered-steps → team → credits-roll | a `.glb` model (+ few photos) |
| **tour** | Prezi-style camera journey: one big canvas (map, dashboard, poster, diagram, photo) the camera pans/zooms across; documents, places, anatomy, product detail | camera-tour → morph-timeline → spotlight-tour → team → text-morph → credits-roll | ONE hi-res canvas (≥1920×zoom px) and/or one spotlight photo, natural colour |
| **paper** | "Pinterest", aesthetic, study notes, food, fashion, lifestyle, psychology, any friendly class talk | scrapbook-cover → sticky-wall → torn-divider → folder-tabs → team → polaroid-wall → envelope-letter | works with none; icons on tints, photos when available |

**Scene layer (`"ambient"` in the plan):** a deck-wide set of abstract actors behind every slide, which
recompose on each one, so even a cut between two kits keeps moving. Sets: `orbs`, `slashes`, `orbit`,
`spotlight`, `blocks`, `lines`, `rings` (or `none`). Content slides keep it quiet in the corners, while
openers and section slides make it bold at an edge. `plan_deck suggest` picks one per family and rotates
it between decks. For ideas per mood, see `references/style_worlds.md`.

**Paper look, house rules:** cream paper + the accent + 2–3 tints per slide; real objects (tape, tabs, tickets) instead
of outlined boxes; tilt ≤ 6°; handwriting for short headings only; `"ambient": "none"`; one paper world per deck part,
so a folder scene is followed by a calm editorial-spread or color-blocks, not by four busy boards in a row.

The **pro patterns** (`references/pro_morph.md`) cut across families: camera canvas tours when one
image *is* the content, spotlight lenses when one photo must be searched feature by feature, and
word/character morphs for openers and closers. Borrow the pattern, keep the family's skin.

Mixing families is allowed when the topic asks for it (e.g. atlas tabs inside a zoom-map chapter).

**Topic → family, derived:** `plan_deck.design_brief(title, brand, topic)` maps the topic to an
archetype (heritage, journey, pitch, report, people, showcase, process, celebration), and each
archetype names its family, theme-preset family, font pairing, opener/closer pools, mechanisms,
pace and beat structure. Families stay the skeletons; the brief is how the topic picks one —
seeded, so two decks on the same topic still differ, but a recipe deck and a pitch deck never
share a skin. The brief's preset and fonts are a mood hint only: the actual theme is always
designed from the topic (step 2, `theme_board.py`).
Keep **one** navigation system per deck as the backbone: tabs, wheel, dial, or hub. A second
system may appear once.

## 3. Skins: one kit, many looks
- **Theme** (`references/themes.md`): canvas, accent and type pair, designed from the topic's world.
- **Variant**: every kit has 2–3 variants (side, shape, entry direction). Rotate them.
- **Images vs textures**: kits fall back to theme textures when a photo is missing, so every
  kit works with "no images".
- **Language**: Arabic or Urdu opener lines are set in Amiri automatically (`curtain-ribbons pre_text`).

## 4. Signature moments (custom scenes)
Every deck gets **1–2** moments that exist only for this topic, written as a `custom` scene in
the plan with a small function using morphkit and the `Ctx` helpers (`references/kits.md` §
"Custom scenes"). Use `references/ideation.md` (hero object, verb rule) and `references/craft.md`
for these, and **only** for these. Everything else comes from kits.

## 5. What makes it look cheap (avoid)
- A slide where nothing travels, or where only a small decoration moves.
- Several navigation systems fighting each other.
- The same kit twice in a row, or the same kit/variant/family as the user's previous deck.
- Photos that don't match the claim (e.g. a landmark from the wrong country). Check every image.
- Text walls. Kits take ≤ 2 short sentences per item; longer content needs more items or slides.
