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

## morph-panel-reveal  ·  content
Full-height colour panels in a dark-to-light shade sequence (from the theme accent), each with a giant letter/number, heading, body and icon, linked by triangle tabs that bite into the next panel. They start compressed in a stack beside the title, then Morph open across the whole slide.

- **slides:** 2
- **data:** title, kicker?, sub?, marker: 'letters'|'numbers', steps: [{title, body?, icon?, marker?}] (3-5)
- **variants:** left, right (which edge the stack hugs on the title keyframe)
- **learned from:** PowerPoint technique video (four-steps panel reveal)


## morph-bubble-cluster  ·  content
A big dark title circle in the centre, ringed by an overlapping cluster of accent-shade and white bubbles (icon + short text, plus empty decorative ones), all with a soft paper-cut shadow (60% transparency, 4pt blur, 135°, 3pt). The bubbles start hidden behind the title circle, then Morph out into the cluster on a light tinted background.

- **slides:** 2
- **data:** title, kicker?, sub?, items: [{title, body?, icon?}] (4-8), decorative? (int, default 10)
- **variants:** cluster (jittered sizes/angles, dense decorative bubbles), ring (even ring, fewer decorative)
- **learned from:** PowerPoint technique video (bubble cluster title)


## morph-wheel-showcase  ·  content
A big wheel of pie wedges half off the slide edge, each wedge picture-filled (or an accent shade when no image) with thin background gaps and a dark hub. Every slide Morph-rotates the wheel one step so the next wedge faces the text; the item name takes that item's accent shade. All colours come from the theme, never hardcoded.
- **slides:** number of items (3-6)
- **data:** items: [{name, kicker?, body?, image? (slot)}] (3-6), gap? (degrees, default 2.5), radius? (px, default 620)
- **variants:** left, right (which edge the wheel hugs; text sits opposite)
- **learned from:** PowerPoint technique video (rotating wheel showcase)


## morph-chevron-zigzag  ·  content
Small right-pointing chevrons stair-step across a light slide, alternating up and down, joined by a thin dashed line, each with a heading above and body below. Every slide Morph-highlights the next chevron in the theme accent (bigger, filled) while the rest stay muted white. All colours come from the theme.
- **slides:** number of steps (3-6)
- **data:** title, kicker?, steps: [{title, body?, icon?}] (3-6)
- **variants:** zigzag (alternating up/down), rise (steady staircase up)
- **learned from:** PowerPoint technique video (chevron staircase)


## morph-diagonal-slices  ·  opener
A full-slide photo cut into diagonal parallelogram strips with thin gaps and a staggered offset; a solid diagonal panel carries the first title line while the second line runs over the photo. Strips start spread and staggered, then Morph into alignment. Photo windows are pre-cropped per strip so the photo stays continuous in every renderer. No photo = theme gradient strips.
- **slides:** 2
- **data:** title, title2?, kicker?, body?, image? (slot), strips? (5-7, default 6)
- **variants:** left, right (which side the solid panel sits)
- **learned from:** PowerPoint technique video (photo diagonal slices)


## knockout-curve-title  ·  opener
One giant word across a smooth curve boundary: solid theme colour on one side, photo on the other. Letters over the photo are white (glyph outlines clipped to the photo side of the curve); letters over the solid side are filled with the photo itself, aligned to the full-slide photo (knockout). No photo = theme accent gradient.
- **slides:** 1 (2 with variant shift)
- **data:** title (one big word), kicker?, body?, image? (slot)
- **variants:** still, shift (curve Morphs across on slide 2)
- **learned from:** PowerPoint technique video (curve knockout title)


## morph-donut-menu  ·  content
A big gradient donut ring half off the slide edge carries the item icons along its arc; the active icon sits in a dark circle with a white outline and a connector line to a large gradient card holding its kicker, title and body. Every slide Morph-moves the active circle to the next icon and swaps the card text. All colours come from the theme accent.
- **slides:** number of items (3-6)
- **data:** title, kicker?, items: [{title, body?, kicker?, icon?}] (3-6)
- **variants:** left, right (which edge the ring hugs; card sits opposite)
- **learned from:** PowerPoint technique video (donut arc menu)


## morph-swipe-cards  ·  content
A portrait photo card stands centre stage in a white frame, neighbouring cards tilted behind it on both sides, thin accent bars at the slide edges, item title + subtitle + page dots below (active dot is a long accent pill). Every slide Morph-swipes the next card into the centre. No photo = theme gradient card with a big letter and inner border. All colours come from the theme.
- **slides:** number of items (3-6)
- **data:** kicker?, items: [{title, subtitle?, image? (slot)}] (3-6)
- **variants:** light, dark (background)
- **learned from:** PowerPoint technique video (swipe card stack)

## camera-tour  ·  navigation
Prezi-style camera over ONE canvas: the whole map/photo/poster fits the slide, then the same
picture (`!!cam`) Morph-pans and zooms from stop to stop (optional tilt ±20°), and zooms back
out to the overview at the end. Text rides in a bottom band over a theme shade.

- **slides:** 1 + number of stops + 1 (stops 2-6)
- **data:** image (slot — **hi-res: long side ≥1920×max-zoom px**; declare `zoom=` on the slot), title?, kicker?, sub?, stops: [{kicker?, title, body?, focus:[fx,fy] 0..1 in the image, zoom? 1.5-4, angle?}]
- **variants:** centre, left (where the focus lands / text side)  ·  works best with photos
- **learned from:** BrightCarbon Morph camera, XelPlus picture-zoom, Nuts & Bolts Prezi-like tours (technique only; rules in `pro_morph.md` §1)

## spotlight-tour  ·  content
Everyone grey, one thing in colour: a full-colour overview, then a colour lens (same aligned
picture, travelling **crop**) opens on each stop over the theme-grey photo, and the full
picture returns at the end. For team photos, anatomy, maps, product details.

- **slides:** 1 + number of stops + 1 (stops 2-6)
- **data:** image (slot — keep natural colour, never duotone), title?, kicker?, sub?, stops: [{kicker?, title, body?, focus:[fx,fy], radius? px}]
- **variants:** circle, rect  ·  works best with photos
- **learned from:** XelPlus spotlight + BrightCarbon Morph magnifier (technique only; `pro_morph.md` §2)

## morph-timeline  ·  data
A line draws itself, a walker dot travels it, and milestones light up one per keyframe — each
card grows out of its node. Horizontal alternates above/below the line; vertical uses a left
rail with the date outside.

- **slides:** 1 + number of points (points 3-7)
- **data:** kicker?, title, points: [{date?, title, body?}]
- **variants:** horizontal, vertical  ·  no images needed
- **learned from:** XelPlus animated timeline + One Skill interactive timeline (technique only)

## text-morph  ·  opener
One textbox, several phrases: with `byWord` shared words travel to their new places; with
`byChar` individual letters rearrange (PLAN → PLAY). The font size is fitted once to the
longest phrase and held **constant** on every keyframe — same-size rule, `pro_morph.md` §4.

- **slides:** number of phrases (2-5)
- **data:** kicker?, phrases: [{text, sub?}], size? (pt; default auto-fitted, same for all phrases)
- **variants:** byWord, byChar, byObject  ·  no images needed
- **learned from:** Microsoft Morph effect options + One Skill inverted morph text (technique only)

## split-welcome  ·  opener
An accent panel sweeps in from one side carrying the deck's word (bottom-anchored over its
sub-line); the open side holds a photo, or a ghost initial + ring when there is none. Use it
when the default diagonal opener would repeat a previous deck — `plan_deck.opener_for()` rotates it.

- **slides:** 2
- **data:** word, sub?, kicker?, image? (photo on the open side)
- **variants:** left, right (panel side)  ·  photo optional

## quote-focus  ·  content
Editorial quote divider: one serif statement at a constant size (fitted once to the longest
quote at substitution width), attribution crossfading below, dot pills advancing. The quiet
mid-deck beat between loud scenes.

- **slides:** number of quotes (1-3)
- **data:** quotes: [{text, by}]
- **variants:** none  ·  no images needed

## ticker-divider  ·  navigation
Section divider with a drifting topic ticker: number + title above, an accent band whose topic
words slide sideways between the two keyframes — a marquee beat built from plain Morph movement.

- **slides:** 2
- **data:** number?, title, words: [str] (4-6), caption?
- **variants:** none  ·  no images needed

## bento-grid  ·  data
Bento dashboard: one tile expands while its row-mates contract, slide by slide — the featured
service/stat gets the stage, the rest stay visible as context. Tiles are shares of their row,
so the whole grid morphs; titles are fitted once against the narrowest tile any item gets.

- **slides:** number of items (3-6)
- **data:** kicker?, title, items: [{stat?, title, body?}] (3-6; bodies show only when featured)
- **variants:** none  ·  no images needed

## accordion  ·  content
Horizontal accordion of service panels: the open panel stands wide and carries the body text
while neighbours narrow to their titles. Use it when a wheel would repeat the last deck —
same job (services), completely different silhouette.

- **slides:** number of panels (2-5)
- **data:** kicker?, title, panels: [{title, body}] (2-5)
- **variants:** none  ·  no images needed

## path-journey  ·  data
A winding road instead of a straight timeline: segments light up behind a travelling dot and
milestone cards alternate above/below the path. For growth stories that should not look like
every other timeline (contrast `morph-timeline`).

- **slides:** number of points (2-6)
- **data:** kicker?, title, points: [{label?, title, body?}] (2-6; keep body ≤ ~55 chars)
- **variants:** none  ·  no images needed

## big-signoff  ·  opener
Sign-off closer that is not a credits roll: a giant word rises from below the slide and
settles centre-stage, then steps aside to the top-left as contact labels rise into a row
underneath. One of the five closers in `plan_deck.CLOSERS` — rotate closers like openers,
so the thank-you slide never ends every deck identically.

- **slides:** 3
- **data:** word, sub?, contacts: [str] (2-4 short labels)
- **variants:** none  ·  no images needed

## letter-build  ·  opener
Kinetic-type opener: the word's letters drop and rise in from the top and bottom edges and
lock into place one by one, then the assembled word steps up as kicker/sub arrive. Letters are
separate textboxes at one constant size (widths measured from the real font), so Morph animates
each letter's flight path. Keep the word ≤10 characters.

- **slides:** 3
- **data:** word (<=10 chars), sub?, kicker?
- **variants:** none  ·  no images needed
- **learned from:** 2026 kinetic-typography trend (letter-by-letter headline builds) + Morph byChar reveals (technique only)

## door-open  ·  opener
Two accent doors with handles fill the opening frame; Morph slides them apart to reveal the
photo and word behind. The door-swing Morph opener, house-ruled (theme fills only, word
pre-fitted at substitution width, doors park fully off-canvas).

- **slides:** 2
- **data:** word, sub?, kicker?, image? (revealed behind the doors)
- **variants:** none  ·  photo optional
- **learned from:** door-opening Morph tutorials (technique only)

## filmstrip-rail  ·  content
Carousel rail: cards lie on a horizontal strip, the featured card moves to centre and grows
while neighbours slide toward the edges — the website hero-carousel beat for services/work.
Titles and bodies are pre-fitted once against the unfeatured card, constant pt on every slide.

- **slides:** number of items (3-6)
- **data:** kicker?, title, items: [{stat?, title, body?, image?}] (3-6)
- **variants:** none  ·  photos optional
- **learned from:** 2026 web carousel / active-bento patterns (technique only)

## ring-close  ·  opener
Radial-pulse closer: three rings expand from the centre in waves while the sign-off word
settles in the middle and the sub-line lands last. The circular bookend — one of five closers
in `plan_deck.CLOSERS`, rotated like the opener.

- **slides:** 3
- **data:** word, sub?
- **variants:** none  ·  no images needed

## image-word  ·  opener
Inverted morph text: a giant word filled with a photo (the accent colour when no photo is given)
rises from below the edge, settles centre-stage, then steps up as the kicker and sub-line arrive.
Constant point size throughout — the words/characters morph beat, inverted. One of thirteen
openers in `plan_deck.OPENERS`, rotated per deck.

- **slides:** 3
- **data:** word, sub?, kicker?, image? (photo fill inside the letters)
- **variants:** none  ·  photo optional (accent word without one)
- **learned from:** One Skill's inverted morph text effect (technique only)

## chapter-menu  ·  content
Agenda menu slide: numbered chapter tiles rise from below the edge, staggered by column, and
settle into a grid — big index number, title, one-line sub per tile. The template-series agenda
beat (Cover → Agenda → …) and the clickable-menu look, without depending on slide zooms.

- **slides:** 2
- **data:** kicker?, title, tiles: [{title, sub?}] (4-6)
- **variants:** none  ·  no images needed
- **learned from:** One Skill's template series / interactive menus (technique only)

## funnel-flow  ·  data
Animated funnel infographic: stacked trapezoid stages narrow downward; each slide lights one
stage (fill morphs to accent) while its annotation switches on at the right behind a connector
line and a marker dot travels down the funnel edge. Geometry is budgeted from the funnel taper,
so titles and annotations can never collide.

- **slides:** number of stages (2-5)
- **data:** kicker?, title, stages: [{title, body?}] (2-5)
- **variants:** none  ·  no images needed
- **learned from:** One Skill's animated funnel infographics (technique only)

## parallax-pan  ·  opener
Layered-parallax opener: three silhouette ridges and a sun pan sideways at three different
speeds (far layers drift least) while the word settles over the foreground with kicker and
sub-line — depth from pure Morph movement, no video needed. One of thirteen openers, and the
journey archetype's favourite first beat.

- **slides:** 2
- **data:** word, sub?, kicker?
- **variants:** none  ·  no images needed
- **learned from:** One Skill's parallax techniques (technique only)

## gradient-title  ·  opener
Gradient + glow title: a giant word filled with a theme gradient (accent → text → accent, linear
or radial) rises from below the edge, settles centre-stage as its glow swells, then steps up as
kicker and sub-line arrive. Constant point size throughout. One of thirteen openers.

- **slides:** 3
- **data:** word, sub?, kicker?
- **variants:** linear (default) | radial  ·  no images needed
- **learned from:** One Skill's gradient text & glowing title effects (technique only)

## text-slice  ·  opener
Text-slice reveal: the word is rendered once, cut into four horizontal bands (picture crops of a
single image), and the bands fly in from alternating sides and lock into the word; a final
glitch-settle steps the whole word up as kicker/sub arrive. The word itself is an image (needs the
head font file; falls back to a plain accent word when unavailable).

- **slides:** 3
- **data:** word, sub?, kicker?
- **variants:** none  ·  no images needed
- **learned from:** One Skill's text-slice effect (technique only)

## chart-grow  ·  data
Animated bar chart built from shapes: bars grow one by one to value-proportional heights, value
labels ride the growing tops, category labels stay put. Because the bars are shapes, Morph
animates the growth — a native chart under Morph would only crossfade.

- **slides:** number of bars (2-7)
- **data:** kicker?, title, bars: [{label, value, display?}] (2-7)
- **variants:** none  ·  no images needed
- **learned from:** One Skill's chart-animation series (technique only)

## quiz-round  ·  content
Live-quiz beat: options rise in on cards; the correct answer fills with the accent and grows
while the wrong ones sink and dim; an explanation strip rises last to land the point.

- **slides:** 3 with `explain`, otherwise 2
- **data:** kicker?, question, options: [{text}] (2-4), answer: index, explain?
- **variants:** none  ·  no images needed
- **learned from:** One Skill's interactive quiz tutorials (technique only)

## wipe-reveal  ·  content
Before/after slider: a greyscale copy of the photo wipes away left-to-right behind a travelling
accent handle (the classic AI-image before/after beat), then a caption band lands the verdict.
Without a photo it degrades to tinted panels on the same geometry. Best with landscape photos
(cover-crop alignment).

- **slides:** 3
- **data:** image (slot), title, sub?, before?, after?
- **variants:** none  ·  photo strongly recommended
- **learned from:** One Skill's AI-image / brush-reveal techniques (technique only)

## thumb-zoom  ·  content
Scrolling slide-zoom rhythm, Morph-style: a rail of thumbnails; the featured thumb zooms to a
full-bleed slide with its caption band; the view returns to the rail and the next thumb zooms —
the menu → zoom → return beat of the scrolling slide zooms, without depending on the Slide Zoom
feature (real schema documented in `pro_morph.md`). Photo-less items zoom as big titled panels.

- **slides:** 2n+1 for n items (2-4)
- **data:** kicker?, title, items: [{title, body?, image?: slot_id}] (2-4)
- **variants:** none  ·  photos optional
- **learned from:** One Skill's scrolling slide zooms (technique only)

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

## morph-cards  ·  content
Dense-content system for lecture, report and exam material. Seven shared index cards re-tile on
every slide: a stacked pile on the optional divider, then a card grid, table rows, two columns, a
big stat block or a step row, so tables, definitions, formulas and exam answers still Morph.

- **slides:** number of `slides` (+1 with `divider`)
- **data:** slides: [{kicker?, title, sub?, layout, banner?, banner_mono?, …}], divider?: {num, by, title, sub}
  - `cards`: items [{title, body, tag?, icon?, stat?, mono?}] (2–6)
  - `table`: head [str] + rows [[str]] (≤ 6 rows, ≤ 4 columns), widths?, mono_cols?
  - `cols`: cols [{title, lines: [str], icon?, size?, mono?}] × 2
  - `stat`: stat, stat_text, source?, side {title, body, icon?}
  - `steps`: items [{title, body, num?}] (3–6)
- **variants:** A
- **use:** keep a scene ≤ 6 slides; put another kit between two morph-cards scenes.
- **learned from:** SEO course deck (Group 4)

# Pinterest-style kits (v1.8, `kits/pinterest_kits.py`)

Paper, tape, tints and handwriting instead of dark cards. They work **without photos** (a missing photo becomes a
tinted tile with a line icon; give `icon` names) and on dark or light canvases. Colours: the theme accent stays the
strong colour, four paper tints come from the palette nearest to it, or set `"palette"` in the data: `cherry`, `terracotta`, `retro`, `matcha`, `mint`, `blueberry`, `lilac`, `bubblegum`.
Handwriting (Caveat, bundled) is only for short headings and remarks, never for body text.

## scrapbook-cover  ·  opener
Scrapbook cover: a ripped paper sheet with the title lands alone, then slides right while two taped polaroids, a colour swatch and hand-drawn sparkles drop in around it.

- **slides:** 2
- **data:** title, kicker?, sub?, by?, images? [slot] (0-2), icons? [name] (2), palette?

## magazine-cover  ·  opener
Your topic as a magazine: first the masthead fills the whole slide, then the camera pulls back to the printed cover on a desk with the title and cover lines set beside it.

- **slides:** 2
- **data:** masthead (<= 10 letters), title, sub?, issue?, lines? [str] (2-3), image?, icon?, palette?

## torn-divider  ·  section
Section divider: two ripped sheets cover the slide with the part number, then tear apart to the top and bottom edges and the part title is standing in the gap.

- **slides:** 2
- **data:** num, title, by?, sub?, palette?

## polaroid-wall  ·  content
A row of taped polaroids; each slide one is picked up, straightens and grows on the left while its story is written beside it. Icons on tinted tiles replace missing photos.

- **slides:** items (3-5)
- **data:** kicker?, title, items: [{title, body, image?, icon?}] (3-5), palette?

## folder-tabs  ·  content
Coloured file folders: the next folder slides up over the last one and its page is read full width, while every tab stays visible as the navigation.

- **slides:** items (3-5)
- **data:** kicker?, title, items: [{title, body, tab? (short), points? [str] (<=4), icon?}] (3-5), palette?

## sticky-wall  ·  content
A pad of sticky notes beside the title peels off and lands as a full wall of notes, handwritten headings on top and readable body text below.

- **slides:** 2
- **data:** kicker?, title, items: [{title, body?}] (3-6), palette?

## notebook-notes  ·  content
An open ring-bound notebook: the topic and its definition on the left page, a ticked list on the ruled right page; each slide turns the page. Best for definitions + key points.

- **slides:** pages (1-4)
- **data:** pages: [{title, body?, lines: [str] (2-6), kicker?, icon?}] (1-4), palette?

## editorial-spread  ·  content
Magazine spread: one tall rounded photo (or colour panel with a big figure) fills a third of the slide and swaps sides on every slide while a large headline and one calm paragraph fill the rest.

- **slides:** items (1-4)
- **data:** items: [{title, body, kicker?, image?, stat?, icon?}] (1-4), palette?

## arch-gallery  ·  content
A colonnade of coloured arches: the current doorway opens wide with its text inside while the others stay narrow with an icon and their name underneath.

- **slides:** items (3-5)
- **data:** kicker?, title, items: [{title, body, icon?}] (3-5), palette?

## retro-windows  ·  content
Old-school desktop windows with title bars: the active window opens large on the left and trades places with the small ones stacked on the right. Suits tech, web, media topics.

- **slides:** items (3-5)
- **data:** kicker?, title, items: [{title, body, url?, image?, icon?}] (3-5), palette?

## ticket-stubs  ·  data
Steps or a schedule as perforated tickets that slide in from alternating sides and lock into a column: big stub label on the left, title and detail on the right.

- **slides:** 2
- **data:** kicker?, title, items: [{label (step/date/time), title, body?}] (3-5), palette?

## receipt-roll  ·  data
Numbers, costs or a recap printed as a long shop receipt: it feeds out of the slot, line by line, down to a bold total, with the takeaway headline beside it.

- **slides:** 2
- **data:** title, kicker?, body?, shop? (heading on the receipt), rows: [{label, value}] (3-7), total: {label, value}, palette?

## color-blocks  ·  data
Full-bleed colour blocks, one per number: the current block swells to most of the slide with a giant figure and its meaning, the others wait as slim columns.

- **slides:** items (2-4)
- **data:** items: [{stat, title, body?}] (2-4), kicker?, palette?

## versus-paper  ·  content
Comparison: two ripped sheets meet behind a round VS sticker, then pull apart into two readable columns with a verdict strip taped across the bottom.

- **slides:** 2
- **data:** title, kicker?, left: {title, points [str] (2-5)}, right: {title, points [str] (2-5)}, verdict?, palette?

## pin-board  ·  content
A masonry board of rounded pins in different heights: the feed scrolls up and settles, the title card being the first pin. Good for examples, tools, features, a moodboard.

- **slides:** 2
- **data:** title, kicker?, items: [{title, body?, image?, icon?, stat?}] (4-6), palette?

## highlight-table  ·  data
A clean table on ruled paper: a marker-pen stripe sweeps from row to row, so the audience knows which line is being explained; an optional handwritten remark changes with it.

- **slides:** focus rows (1-4)
- **data:** title, kicker?, head: [str] (2-4), rows: [[str]] (2-6), widths? [n], focus: [row index] (1-4), notes_line? [str] per focus, palette?

## envelope-letter  ·  closing
Closing: a sealed envelope addressed to the audience opens and the letter rises out of it with the sign-off, so the last slide is an object, not a credits list.

- **slides:** 2
- **data:** word (e.g. Thank you), sub?, to? (line on the closed envelope), contacts? [str] (0-3), palette?

# Studio and subject kits (v1.9, `kits/studio_kits.py`)

Diagrams, posters, mockups and props that belong to a subject. No photo needed. Percentages, chart values, code output, quotes and references come from the source only.
`python3 scripts/topic_themes.py suggest --topic "..."` names the ones that suit a subject.

## poster-word  ·  opener
Swiss poster: one giant word is cropped by the slide edge, then pulls back beside a travelling disc while the real title lands on a strict grid.

- **slides:** 2
- **data:** word (1 short word), title, kicker?, sub?

## mesh-cover  ·  opener
Modern gradient cover: big soft colour clouds drift behind a framed panel; the title sits large and calm with small pills naming what is inside.

- **slides:** 2
- **data:** title, kicker?, sub?, chips? [str] (0-4)

## poster-thanks  ·  closing
Closing poster: the sign-off is set so large that it fills the slide on two lines, then drops to the bottom edge and leaves a quiet corner for the last sentence and contacts.

- **slides:** 2
- **data:** word (e.g. Thank you), sub?, contacts? [str] (0-4)

## chip-map  ·  content
Mind map: a centre idea grows curved lines to its branches, and the current branch opens its pills. One slide per branch, the finished map stays visible.

- **slides:** branches (2-4)
- **data:** title, kicker?, center, branches: [{title, chips: [str] (2-5), body?}] (2-4)

## tag-rows  ·  content
Reference sheet between dashed studio guides: each row has a dot, a name and its keywords as pills. For types, meanings, features, tools per category.

- **slides:** 2
- **data:** title, kicker?, rows: [{title, tags: [str] (2-6), icon?}] (2-4)

## quad-matrix  ·  content
SWOT / 2x2 matrix: four tiles burst from the centre with a round hub; 'focus' then walks through them one by one, the active one enlarged.

- **slides:** 2 (5 with variant focus)
- **data:** title, kicker?, quads: [{title, points: [str] (1-4)}] x4 (SWOT, Eisenhower, 2x2), axis_x?, axis_y?
- **variants:** all, focus

## pyramid-levels  ·  content
A pyramid is laid level by level from the base up; the current level slides out in the accent and its explanation is read beside it. Hierarchies, needs, priorities.

- **slides:** levels (3-5)
- **data:** title, kicker?, levels: [{title, body}] top to bottom (3-5)

## venn-overlap  ·  content
Two circles start apart, then slide together: what is only left, only right and shared is written in the right place. Similarities and differences.

- **slides:** 2
- **data:** title, kicker?, left {title, points [str] (1-4)}, right {title, points [str] (1-4)}, both {title, points [str] (1-3)}

## cycle-loop  ·  content
A thick ring split into stages: the current segment swells in the accent, the ring turns one step per slide and the stage is explained beside it. Life cycles, loops, processes that repeat.

- **slides:** stages (3-6)
- **data:** title, kicker?, stages: [{title, body, icon?}] (3-6)

## iso-steps  ·  content
Isometric blocks rise into a staircase: each slide lifts the next block in the accent and tells that step. Growth, stages, construction.

- **slides:** steps (3-5)
- **data:** title, kicker?, steps: [{title, body}] (3-5)

## layer-stack  ·  content
An exploded stack of isometric sheets: the current layer slides out of the pile and is explained. OSI model, soil, skin, atmosphere, software architecture.

- **slides:** layers (3-7)
- **data:** title, kicker?, layers: [{title, body}] top to bottom (3-7)

## tree-chart  ·  content
Hierarchy: the root drops its branches, each child card carries its own short list. Types and subtypes, organisations, classifications.

- **slides:** 2
- **data:** title, kicker?, root {title}, children: [{title, items?: [str] (0-4)}] (2-4)

## glossary-tiles  ·  content
Key terms as element tiles, like a periodic table: a tight block of symbols opens into a grid where every tile shows its term and meaning.

- **slides:** 2
- **data:** title, kicker?, terms: [{term, meaning, symbol? (1-3 letters)}] (4-8)

## gauge-rings  ·  data
Percentages as thick rings that sweep from zero to their true value, with the meaning written under each.

- **slides:** 2
- **data:** title, kicker?, items: [{percent (0-100), title, body?}] (2-4): real percentages only

## line-draw  ·  data
A line chart draws itself: the flat baseline lifts into the real curve with a soft fill, then the one point that matters is marked and explained.

- **slides:** 2 (3 with note)
- **data:** title, kicker?, points: [{label, value}] (3-8) real data, unit?, note? (what the line shows), peak? (index to mark)

## label-diagram  ·  content
Labelled drawing: the subject stands in a drafting frame, leader lines run to its parts and the current part is read in full. Anatomy, machines, buildings, devices.

- **slides:** parts (3-6)
- **data:** title, kicker?, subject {icon | image}, parts: [{title, body, at? [fx, fy] 0-1 point on the picture}] (3-6)

## chalkboard-lesson  ·  content
A framed blackboard: the working appears line by line in chalk, the current line underlined, and the answer gets a hand-drawn box. Numericals, derivations, grammar rules.

- **slides:** steps (2-5)
- **data:** title, steps: [{math (formula or key line), note?}] (2-5), kicker?, result? (boxed at the end)

## code-window  ·  content
An editor window with real, coloured code: a highlight bar moves to the lines being explained while the explanation changes beside it; the output appears with the last step.

- **slides:** steps (1-5)
- **data:** title, kicker?, file?, code: [str] (<=12 lines, <=52 chars), steps: [{lines [first, last] (1-based), title, body}] (1-5), output? [str]

## news-front  ·  content
Front page: a folded newspaper spins open to a full page with masthead, big headline, lead and two or three columns. History events, current affairs, case studies.

- **slides:** 2
- **data:** paper (newspaper name), headline, date?, lead, columns: [{title, body}] (2-3), image?, icon?

## evidence-board  ·  content
Detective board: photos and notes are pinned on cork and a red thread runs from clue to clue; the current one comes forward with its full text. Causes, crimes, historical puzzles, case studies.

- **slides:** clues (3-5)
- **data:** title, kicker?, clues: [{title, body, image?, icon?}] (3-5)

## phone-screens  ·  content
App mockup: a phone in the middle swipes to the next screen on each slide with its explanation beside it. Apps, campaigns, user journeys, services.

- **slides:** screens (2-4)
- **data:** title, kicker?, screens: [{title, body, bars? [str] (0-4 short UI lines), icon?, image?}] (2-4)

## game-quest  ·  content
Level map: a dotted path of stages, the player marker jumps to the next level and an XP bar fills up while the quest card explains it. Steps, skills, goals, for young or playful audiences.

- **slides:** levels (3-5)
- **data:** title, kicker?, levels: [{title, body, icon?}] (3-5), reward? (last line)

## geo-frame  ·  section
An eight-point star pattern turns and opens into a framed arch holding a verse, quotation or part title with its translation and reference. Islamic studies, heritage, Urdu poetry.

- **slides:** 2
- **data:** title, kicker?, arabic? (original text), body? (translation or line), source? (reference as given)

# Topic actors (v2.0, `kits/scene_kits.py`)

The subject itself moves: people multiply, a share of them walks out, a tank drains, a city rises. All scenes use one cast with
deck-wide names, and `"motif"` in the plan keeps that cast at the foot of the other slides, so it walks through the whole deck.
`figure` is `person` or any icon name (`trees`, `car`, `book-open`, `droplet`).

## crowd-cover  ·  opener
One large figure stands alone with a sentence about one person; then a whole crowd steps out from behind it, fills the foot of the slide and the title appears above. Population, society, customers, patients, students.

- **slides:** 2
- **data:** title, kicker?, sub?, lead (one sentence about ONE person / thing), figure? (person | icon name)

## crowd-grow  ·  data
A picture chart: every figure stands for the same number. On each slide new figures split off from the ones already there until the same plot of ground is packed. Growth of people, cars, cases, trees.

- **slides:** steps (2-5)
- **data:** steps: [{label (year), count (figures, 1-30), value (text as in the source), title, body?}] (2-5), unit (what one figure stands for), figure?, plot? (caption of the area)

## people-share  ·  data
A percentage told with people: out of 25 figures the exact share walks out of the group in the signal colour. Next slide, another share leaves. Out-of-school children, voters, patients, survey answers.

- **slides:** steps (1-4)
- **data:** kicker?, steps: [{percent (real), title, body?, group (name of the people who step out)}] (1-4), total? (10|20|25, default 25), base? (name of all)

## tank-level  ·  data
A glass tank filled to the true level of each value: the surface sinks (or rises) from slide to slide past a marked limit line. Water, energy, savings, forest cover, blood sugar, battery.

- **slides:** steps (2-5)
- **data:** kicker?, steps: [{label, value (number), title, body?}] (2-5), unit, line? {value, label}, color? (#hex of the content, default water blue)

## city-rise  ·  content
A skyline grows out of the ground on every slide while the space between the houses disappears: small homes first, towers at the end, one lit in the signal colour. Cities, housing, infrastructure, construction, companies.

- **slides:** steps (2-5)
- **data:** kicker?, steps: [{title, body?, stat?, stat_label?}] (2-5)

## crowd-close  ·  closing
Closing: the whole cast gathers in a ring around the sign-off, the first figure still in the signal colour. With 'walk' they first cross the slide in a line.

- **slides:** 1 (2 with variant walk)
- **data:** word, sub?, contacts? [str] (0-3), figure?
