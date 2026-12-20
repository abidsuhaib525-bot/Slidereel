# Kit catalog (Scene Library)

Kits are tested, multi-keyframe scenes rebuilt from real decks that worked. **Build decks from kits**:
the agent writes a plan (`deck_plan.json`) and `build_from_plan.py` draws every slide. Each kit
handles variable item counts, any theme, and missing images (theme texture fallback).

Commands: `plan_deck.py list` (this catalog, live) · `plan_deck.py families` ·
`plan_deck.py suggest --slides N --family F --members K --history work/ideas_used.json` ·
`build_from_plan.py work/deck_plan.json [--count]`.

Data notes:
- `slot` means an ImagePlan slot id (declared in the plan's `images.slots`) or a file path.
  A missing slot means texture fallback, so the deck still builds.
- Headlines accept `*word*` for accent emphasis. Keep titles ≤ 6 words and bodies ≤ 2 short sentences.
- Icons are Lucide names or a plain-English query (`"icon": "scale"`, `"icon": "water drop"`).
- Arabic/Urdu text in `curtain-ribbons.pre_text` is set in the theme's `arabic` face (default Amiri).
- Knockouts and poster words use the theme's `display` face, so they follow the designed type.

## curtain-ribbons  ·  opener
Wave curtains cover the screen (with an optional opening line), then pull back into thin wavy ribbons at both edges that frame the title.

- **slides:** 2
- **data:** title, subtitle?, kicker?, pre_text? (e.g. Bismillah — Arabic/Urdu is set in the theme's `arabic` face, default Amiri)
- **variants:** waves, straight
- **learned from:** heritage deck S1-2

## diagonal-welcome  ·  opener
A diagonal colour band slices in from the corner while a huge poster word lands across it.

- **slides:** 2
- **data:** word (e.g. WELCOME), sub?, kicker?
- **variants:** top, bottom
- **learned from:** class-project deck S1

## knockout-pan  ·  opener
A giant word is cut out of a solid layer; the photo breathes inside the letters, can pan to a second photo, and can fly through the letters into the full picture.

- **slides:** 2 (+1 with photo2) (+1 with exit='fly')
- **data:** word, photo (slot), photo2? (slot: scenery changes inside the letters), kicker?, sub?, exit: 'fly'|'none'
- **variants:** bar, clean  ·  works best with photos
- **learned from:** heritage deck S3, class-project deck S2 & S25

## slash-reveal  ·  opener
A slanted accent slash with a dot sweeps across and uncovers the words behind it.

- **slides:** 2
- **data:** line1 (e.g. PRESENTED BY), line2 (e.g. GROUP 3)
- **variants:** right, left
- **learned from:** class-project deck S3

## model-orbit  ·  hero
A real 3D model is the protagonist: each slide the camera orbits (roty +30…90°), tilts and zooms — centred hero, close-up backdrop, side profiles, bleed, small corner — while the text follows.

- **slides:** 1 + number of shots (shots 2-6)
- **data:** model (.glb path | slot | Khronos sample e.g. 'DamagedHelmet'), title, kicker?, sub?, shots: [{kicker?, title, body}], character? (true for animals/people: no cropping)
- **variants:** cinematic, calm
- **learned from:** OfficeCLI morph-ppt-3d camera language

## hero-tabs  ·  navigation
Full-screen hero photo; next it shrinks into a banner, a row of icon tabs drops in, a content panel rises, and an indicator slides under the active tab while each tab's photo slides in.

- **slides:** 1 + number of tabs (tabs 3-8)
- **data:** title, kicker?, sub?, hero (slot), tabs: [{name, icon?, heading, body, image (slot)?}]
- **variants:** circles, pills  ·  works best with photos
- **learned from:** country-tour deck S1-11

## hex-hub  ·  navigation
A photo backdrop with frosted hexagons — one per section, each with an icon and a label — that rise in one after another and link to their sections.

- **slides:** 1 (+ links to section anchors)
- **data:** title?, photo (slot), sections: [{title, icon?, anchor?}] (2-6)
- **variants:** honeycomb, row  ·  works best with photos
- **learned from:** zoom-hub deck S1-2

## part-wheel  ·  navigation
A huge frosted dial, centred off the left edge, rotates one step per part (PART 01, 02…), the background photo changes per part and the text stack rises in from below.

- **slides:** number of parts (3-6)
- **data:** photo? (slot, shared), parts: [{title, body, kicker?, photo? (slot)}]
- **variants:** glass, solid  ·  works best with photos
- **learned from:** heritage deck S7-10, class-project deck S20-23

## ring-dial  ·  navigation
A ring with icon stations around a round photo; a highlight arc rotates to the active station, the centre photo changes and the text stack scrolls vertically.

- **slides:** number of topics (4-8)
- **data:** topics: [{title, body, icon?, image? (slot)}], image? (slot: default centre photo)
- **variants:** left, right
- **learned from:** class-project deck S14-19

## section-zoom  ·  section
A small frosted shape grows into a big frosted stage with a large icon and a poster title, which then shrinks into a header pill that stays on the following content slides.

- **slides:** 3 (2 with variant='quick')
- **data:** title, icon?, sub?, photo? (slot)
- **variants:** hex, circle, quick
- **learned from:** zoom-hub deck S3-S12

## block-reflow  ·  content
Big flat colour blocks re-tile the canvas for every statement — the column becomes a band, the band a square — and the statement always lands in the free field. Poster-grade, no photos needed.

- **slides:** number of statements (2-5)
- **data:** statements: [{kicker?, title, body?, number?}]
- **variants:** swiss, bauhaus
- **learned from:** OfficeCLI style library: bw--swiss-bauhaus / mixed--bauhaus-blocks

## diamond-trio  ·  content
Rounded squares turn into diamonds and spread into a triangle (or row), each holding a point.

- **slides:** 2
- **data:** kicker?, title, items: [{title, body?, icon?}] (3-4)
- **variants:** triangle, row
- **learned from:** zoom-hub deck S8

## glass-pills  ·  content
Frosted pill columns are windows to the photo behind a solid layer; they grow in, then change height for every new text block.

- **slides:** 1 + number of items (items 1-4)
- **data:** photo (slot), items: [{kicker?, title, body}], pills? (4-6)
- **variants:** right, left  ·  works best with photos
- **learned from:** heritage deck S4-6

## hex-collage  ·  content
A honeycomb of photo hexagons assembles beside the text; the centre tile can take the spotlight.

- **slides:** 2
- **data:** images: [slot] (4-7), kicker?, title, body?
- **variants:** spotlight, static  ·  works best with photos
- **learned from:** heritage deck S11

## icon-circles  ·  content
Icon circles start stacked in the centre, then fan out into a row (or arc) with their labels.

- **slides:** 2
- **data:** kicker?, title, items: [{icon?, title, body?}] (2-5)
- **variants:** row, arc
- **learned from:** zoom-hub deck S6

## numbered-steps  ·  content
Number tiles slide in from the left and text pills from the right, locking together into steps.

- **slides:** 2
- **data:** kicker?, title, steps: [{title, body?}] (3-5)
- **variants:** stack, zigzag
- **learned from:** zoom-hub deck S10

## pocket-cards  ·  team
Numbered pockets; name cards rise out of them one by one (or together); for more than four members the cards drop back and the next four numbers appear.

- **slides:** per group of 4: 1 + 4 (mode 'each') or 2 (mode 'batch')
- **data:** members: [{name, sub?}], title?, mode: 'each'|'batch'
- **variants:** each, batch
- **learned from:** class-project deck S4-13

## portrait-circles  ·  team
Round portraits (photos or initials) pop out from the centre into a tidy 3+2 / row layout with names and roles.

- **slides:** 2
- **data:** title?, members: [{name, role?, photo? (slot)}] (2-8)
- **variants:** grid, line
- **learned from:** zoom-hub deck S12

## credits-roll  ·  closing
Film-style credits: a title and lines of names roll up from below the frame and settle.

- **slides:** 2
- **data:** title (e.g. THE END), lines: [str], sub?
- **variants:** up
- **learned from:** class-project deck S26

## Plan example (heritage family, excerpt)
```json
{"title": "Human Rights in Islam", "brand": "Islamic Studies · Group 3", "out": "work/deck.pptx", "expect": 20,
 "family": "heritage", "ambient": "spotlight",
 "theme": {"base": "custom", "bg": "#0A1411", "accent": "#D9B26A", "pair": "poster"},
 "images": {"folder": "work/images", "style": "photo", "topic": "Islamic heritage",
            "slots": [{"id": "masjid", "subject": "Masjid an-Nabawi courtyard at dusk", "aspect": "16:9", "slide": 3}]},
 "scenes": [
   {"kit": "curtain-ribbons", "data": {"pre_text": "بِسْمِ اللهِ الرَّحْمٰنِ الرَّحِيْمِ", "title": "Human rights in *Islam*",
                                       "kicker": "Islamic Studies", "subtitle": "Rights, duties and the balance"}},
   {"kit": "knockout-pan", "variant": "bar", "data": {"word": "Introduction", "photo": "masjid", "exit": "fly"}},
   {"kit": "part-wheel", "data": {"parts": [{"title": "Right to life", "body": "…", "photo": "masjid"}]}},
   {"kit": "custom", "file": "work/signature.py", "func": "build", "slides": 3, "data": {"verse": "…"}}
 ]}
```
`anchor` on a scene + `"anchor"` in `hex-hub.sections` = clickable navigation (zoom-style).

## Custom scenes (signature moments, 1–2 per deck)
```python
# work/signature.py
from morphkit import scene, headline, add_shape, OFF_R
def build(ctx, d):
    T = ctx.T
    def draw(s, k):
        ...                       # same !!names, same order on every keyframe
        ctx.furniture(s)          # brand label + page number (+ section pill), kept consistent
    return scene(ctx.prs, 3, draw, bg=ctx.tex("sig"), tag="sig-<name>")
```
`ctx` gives: `T` (theme) · `M` margin · `img(slot)` / `photo(slot, key)` (photo or texture) ·
`focus(slot)` · `tex(key)` · `blurred(path, key)` (glass source) · `icon(query)` · `uid(prefix)` ·
`furniture(s, page=True, brand=True)` · `link(shape, anchor)`.

## Adding a new kit (when the user sends a new video/design)
1. Break the reference down into **layers** (background, structure, type) and **keyframes** (what moves,
   from where to where, timing, auto-advance). Measure positions in px on 1920×1080.
2. Generalise: item count N, theme colours (never fixed colours), image slots with texture fallback,
   2–3 variants (side, shape, direction). Learn the technique only; never copy someone's text, images or brand.
3. Write it in `kits/user_kits.py` (or a new `kits/<family>_kits.py`, imported in `kits/__init__.py`) with `@kit(...)`
   metadata, add its slide maths to `plan_deck.kit_slides`, and optionally to a family chain or pool.
4. Test with 3 and 6 items, dark and light theme, with and without images. `check_deck` must report 0
   errors, no overflow and no weak motion. Look at the render.

