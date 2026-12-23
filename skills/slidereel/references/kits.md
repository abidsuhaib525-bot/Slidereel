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
