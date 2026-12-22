# Recipes

All snippets assume `from morphkit import *`, `T = PRESETS["noir"]`, margin `M = 112`, and are
written as `draw(s, k)` functions for `scene()`. They show the MOTION mechanics; for every
piece of text and every card use the design primitives (`headline`, `label`, `body`,
`big_number`, `card`, `hairline`, `pill`) and the rules in `style_guide.md`. The working, tested versions of R3–R9 and R13
are in `examples/python/demo_deck.py`.

---

## R1 Off-canvas fly-in (steps arriving one by one)

```python
ITEMS = ["Discover", "Prototype", "Certify", "Launch"]
def draw(s, k):                       # k = 0..len(ITEMS)
    for i, t in enumerate(ITEMS):
        shown = i < k
        x = 1100 if shown else OFF_R   # parked right of the canvas until its turn
        col = T["text"] if i == k - 1 else mix(T["bg"], T["text"], 0.4)   # latest = bright
        add_text(s, f"!!item{i}", t, x, 300 + i * 120, 700, 60, size=32, bold=True,
                 font=T["head"], color=col)
scene(prs, len(ITEMS) + 1, draw, dur=1.2, bg=T["bg"])
```
Variations: park on `OFF_B` for a rise-up, use `OFF_L` for content leaving to the left while
the next arrives from the right (carousel).

## R2 Push-in / Ken Burns on an image

```python
def draw(s, k):
    z = [1.0, 1.12][k]                         # scale
    w, h = 1920 * z, 1080 * z
    add_image(s, "!!photo", "hero.jpg", 960 - w / 2 - 60 * k, 540 - h / 2, w, h)
    add_shape(s, "!!vig", "rect", 0, 0, 1920, 1080,
              fill={"radial": True, "stops": [(0, T["bg"], 0), (0.6, T["bg"], 0.15), (1, T["bg"], 0.85)]})
    headline(s, "!!t", "Busywork, *automated.*", M, 800, 1600, 140, T, size=72)
scene(prs, 2, draw, durations=[1.5, 3.0], bg=T["bg"])
```
For "zoom deeper on the next slide" inside a section, simply make the background image larger
on the following keyframe — that alone is very cinematic.

## R3 Parallax title (layers + huge title behind the mountain)

Layers: back → front (`sky`, `far`, `mid`, `front`), same size & position, transparent PNGs.
Get them from `backgrounds.parallax_layers(dir, T)` or from an AI image split (see `images.md` § Special images).

```python
L = ["sky.png", "far.png", "mid.png", "front.png"]; N = ["!!sky", "!!far", "!!mid", "!!front"]
def layers(s, sc, dx, dy, title=None):
    for i in range(4):
        w, h = 2304 * sc[i], 1296 * sc[i]
        add_image(s, N[i], L[i], 960 + dx[i] - w / 2, 540 + dy[i] - h / 2, w, h)
        if i == 1 and title: title(s)          # title sits BEHIND mid + front layers
def draw(s, k):
    t = lambda s: headline(s, "!!brand", "Aurora", 0, 210 if k else 1250, 1920, 420, T, size=280,
                           align="center", line_spacing=1.0)          # tight, no gradient, no tracking
    if k == 0: layers(s, (1.06, 1.14, 1.26, 1.42), (40, 70, 120, 190), (10, 25, 50, 90), t)  # start close
    else:      layers(s, (1, 1, 1, 1), (0,) * 4, (0,) * 4, t)                              # pull back
slides = scene(prs, 2, draw, dur=3.0, bg=T["bg"], first="none"); set_fade(slides[0], 1.0)
```
Rule: the FRONT layer changes most, the SKY least. Reverse the order of the two keyframes for
a push-in instead of a pull-back. Use the same `!!brand` name later as the small top-left logo
so the giant title shrinks into the logo on the next slide.

## R4 Agenda hub (frosted glass cards, waterfall, links, visited state)

```python
blurred("hub_sharp.jpg", "hub_glass.jpg", radius=70, darken=0.35)  # blurred copy of what's behind
s = blank_slide(prs, "hub_glass.jpg")          # blurred picture = SLIDE BACKGROUND
add_image(s, "!!photo", "hub_sharp.jpg", 0, 0, 1920, 1080)    # sharp picture on top
for i, (title, sub) in enumerate(SECTIONS):          # 4 cards, 380 x 250, in a row
    x, y = CX[i], 700
    add_glass(s, f"!!card{i}", "round", x, y, 380, 250, radius=20, shadow=None,
              line=(T["accent"], 1.5, .9) if i in visited else (T["line"], 1, .16))
    label(s, f"!!cn{i}", f"0{i+1}" + ("  ✓" if i in visited else ""), x + 32, y + 30, T,
          color=T["accent"] if i in visited else T["muted"])
    headline(s, f"!!ct{i}", title, x + 32, y + 118, 316, 60, T, size=30)
    body(s, f"!!cs{i}", sub, x + 32, y + 180, 316, 40, T, size=15)
set_morph(s, 1.6)
add_waterfall(s, [sh for sh in s.shapes if sh.name.startswith("!!card")], step=.1, dur=.45)
# after all slides exist:
link_to_slide(bubble_shape, first_slide_of_section)
```
Glass works because a shape with `useBgFill` shows the slide background (the blurred copy)
exactly where it sits — over the sharp photo it reads as frosted glass. Circles work too
(`kind="circle"`) for a softer, more playful hub.

## R5 Dive into a bubble (section opener)

On the first keyframe of a section, redraw the hub objects in a "camera inside bubble i" state:
- the clicked bubble → giant circle (≈3000 px) centred, `fill=None` or the section's bg colour,
  outline alpha 0;
- other bubbles → pushed outward: `new_c = target + (c - target) * 4.5`, size × 4.5, alpha 0;
- hub photo/layers → scaled ×2.2 around the bubble centre with `alpha=0`;
- the section content is already drawn on this keyframe (it fades in during the dive).
If that frame has no content of its own, `set_morph(slide, 1.2, advance_after=0)`.
See `hub_bubbles(zoom_to=i)` and `zoom_layers()` in the demo.

(Real PowerPoint *Section Zoom* objects can't be generated reliably by python-pptx; this
Morph-based dive gives the same feeling and stays fully editable. If the user wants native
Zooms, tell them: Insert → Zoom → Section Zoom on the hub, then delete the link bubbles.)

## R6 Gauge with rotating needle

```python
GC, RO, RI = (960, 650), 330, 220
SEG = [(-178, -122), (-118, -62), (-58, -2)]          # degrees; -180..0 = upper half
def draw(s, k):
    for i, (a0, a1) in enumerate(SEG):
        on = i == k
        add_path(s, f"!!seg{i}", annular_sector(*GC, RO, RI, a0, a1), width=0, closed=True,
                 fill={"linear": 90, "stops": [(0, T["accent2"] if on else "#2A211B"),
                                              (1, T["accent"] if on else "#15100C")]},
                 glow=(T["accent"], 26, .45) if on else None)
    n = add_shape(s, "!!needle", "round", GC[0] - 7, GC[1] - 200, 14, 400, radius=7,
                  fill={"linear": 90, "stops": [(0, "#FFFFFF"), (.5, T["accent2"]),
                                               (.5, T["accent2"], 0), (1, T["accent2"], 0)]})
    n.rotation = [-60, 0, 60][k]                # bar centred on pivot, lower half invisible
    add_shape(s, "!!pivot", "circle", GC[0] - 70, GC[1] - 70, 140, 140,
              fill={"radial": True, "stops": [(0, "#3A2A1E"), (1, "#120C08")]})
```
Icons: place small icon images (`add_image(..., mask=None)`) or text glyphs at the segment
mid-angle radius `(RO + RI) / 2`.

## R7 Scrolling word carousel

```python
WORDS = ["TRUST", "SPEED", "SCALE"]
for i, w in enumerate(WORDS):
    off = i - k                                   # active word sits at offset 0
    add_text(s, f"!!word{i}", w, 560, 760 + off * 64, 800, 60, size=30, bold=True,
             font=T["head"], align="center", spacing=16,
             color=T["text"] if off == 0 else mix(T["bg"], T["text"], .25),
             alpha=1 if abs(off) < 2 else 0)
```

## R8 Swiss-minimal path infographic (light canvas)

```python
P = [(200, 1000), (900, 850), (430, 700), (1130, 550), (660, 400)]   # zig-zag up the slide
for i in range(len(P) - 2, -1, -1):          # top segment first = furthest back
    (x0, y0), (x1, y1) = P[i], P[i + 1]
    add_path(s, f"!!wall{i}", [(x0, y0), (x1, y1), (x1, y1 + 230), (x0, y0 + 230)], width=0,
             closed=True, fill={"linear": 90, "stops": [(0, "#2C2C30"), (1, T["bg"])]})
add_path(s, "!!path", P, width=14, color=T["bg"])      # bg-coloured line = carved path illusion
add_path(s, "!!trail", P[:k + 1], width=4, color=T["accent"])   # walked part glows in the accent
wx, wy = P[k]
add_shape(s, "!!walker", "circle", wx - 12, wy - 12, 24, 24, fill=T["accent"])
```
Step labels: right column, future steps parked at `x = OFF_R`, done steps dimmed with `mix`.
Keyframes = number of points. A small human silhouette (SVG/PNG from the user or an icon set)
can replace the dot — keep it tiny (≈ 60 px tall); that scale contrast is the Swiss look.

## R9 Spotlight cards

```python
total, gap, narrow = 1920 - 2 * M, 24, 300
wide = total - 2 * narrow - 2 * gap
x = M
for i, (num, label_text, desc) in enumerate(CARDS):
    act = i == k
    w = wide if act else narrow
    card(s, f"!!sc{i}", x, 380, w, 500, T, active=act)              # accent fill only on the active one
    ink = T["on_accent"] if act else T["text"]
    sub = T["on_accent"] if act else T["muted"]
    label(s, f"!!sl{i}", label_text, x + 40, 420, T, w=w - 80, color=sub)
    big_number(s, f"!!sn{i}", num, x + 32, 380 + (110 if act else 300), w - 64, 220, T,
               size=150 if act else 64, color=ink)                   # Light weight, auto-fit
    body(s, f"!!sd{i}", desc, x + 40, 790, max(w - 80, 200), 60, T, color=sub, alpha=1 if act else 0)
    x += w + gap
```
Intro keyframe: all cards equal width and parked at `y + 900`, then they rise.

## R10 Word / character morph

Destination slide: `set_morph(slide, 2.5, option="byWord")` (or `"byChar"`), same text in a
same-named box with a different size/position/colour. Great for a closing line that grows,
or for rearranging the words of a title. For letters flying apart use `byChar`.

## R11 Polish: vignette & legibility (no gradient text, no glowing text)

```python
add_shape(s, "!!vig", "rect", 0, 0, 1920, 1080,
          fill={"radial": True, "stops": [(0, "#000000", 0), (.55, "#000000", .1), (1, "#000000", .8)]})
add_shape(s, "!!shade", "rect", 0, 0, 1920, 1080,           # top-to-bottom legibility veil
          fill={"linear": 90, "stops": [(0, T["bg"], .6), (1, T["bg"], .1)]})
add_shape(..., glow=(T["accent"], 30, .25))      # ONLY the single active element, if at all
add_panel(..., shadow=(60, 20, .5))              # big soft shadow only to lift a panel off imagery
```
Gradient text and glowing text look dated — the functions support them (`gradient=`, `glow=`)
but the style guide forbids them in headlines and body. Contrast comes from size, weight and
the single accent colour instead.

## R12 Growing bars / counters

```python
VALS = [18, 27, 39, 52, 71, 94]; base, maxh = 900, 420
def draw(s, k):
    for i, v in enumerate(VALS):
        h = 4 if k == 0 else maxh * v / max(VALS)         # flat on kf0, grown on kf1
        add_shape(s, f"!!bar{i}", "rect", M + i * 90, base - h, 56, h,
                  fill=T["accent"] if i == len(VALS) - 1 else mix(T["bg"], T["text"], .35))
        add_text(s, f"!!bv{i}", str(v), M + i * 90 - 20, base - h - 44, 96, 36, size=16,
                 bold=True, color=T["text"], align="center", alpha=1 if k else 0)
```
Counters: put the number in a same-named box; Morph crossfades the digits while it moves/grows.
For native, editable charts use python-pptx `slide.shapes.add_chart(...)` and name it `!!chart`
(charts morph as a whole object).

## R13 Hub between sections (linear AND clickable)

Build all section scenes first, then one hub per return (`visited` grows), then reorder:
`title, hub0, S1…, hub1, S2…, hub2, S3…, hub3, S4…` by rearranging `prs.slides._sldIdLst`
(see the end of `demo_deck.py`). Link every hub bubble to its section's first slide and every
section's `!!home` pill to the hub that follows it. Presenting with arrow keys then flows
linearly through the hub; clicking jumps.

---

# Template family (R14–R20) — tested code in `examples/python/demo_template_deck.py`

## R14 Logo bloom opening
Three keyframes: (0) near-white slide (`set_bg(slide, "#F4F6FA")`), tiny faded logo
(`alpha=.35`, ~120 px), rings at radius 0 → (1) dark slide, rings bloom to full radius with
very faint neutral fills (text colour at 2–5 % alpha) and hairline outlines, logo ~300 px → (2) logo + rings slide left (cx≈520) and the title
flies in from `OFF_R`. Orbiting dots on the outer ring change angle each keyframe.
```python
RINGS = [520, 420, 330, 250]
def bloom(s, k):
    cx = [960, 960, 520][k]; sc = [0, 1, 1.05][k]
    add_rings(s, "!!ring", cx, 540, [r * sc for r in RINGS], RFILL, lines=[("#FFFFFF", 1.2, .25 if k else 0)])
    d = [120, 300, 330][k]
    add_image(s, "!!logo", LOGO, cx - d / 2, 540 - d / 2, d, d, alpha=.35 if k == 0 else None)
    headline(s, "!!t1", "Reporting,\n*finally quiet.*", 1120 if k == 2 else OFF_R, 420, 760, 260, T, size=70)
slides = scene(prs, 3, bloom, durations=[1, 2.2, 1.6], bg=T["bg"], first="none")
set_bg(slides[0], "#F4F6FA")
```
Variations: petals instead of rings (R18), layered rounded "leaf" squares rotated 45°
(university crest look), a thin horizontal line the logo sits on that extends to full width.

## R15 Anchor emblem + big section numbers
The logo (or a shape built from it) sits huge and half off-canvas at the left
(`x≈-260, d≈560`) on every content slide, with its rings; next to it a 96 pt light-weight
section number. Per section: rotate the emblem 10–20°, change the number, swap the title.
Content area = the right 60 %. Inactive content parks at `x + 1500`.

## R16 Orbit navigation (rotating group)
```python
OC, R, STEP = (-380, 540), 820, 28            # centre off-canvas left
parts = [add_shape(s, "orbit_box", "circle", OC[0]-R-60, OC[1]-R-60, 2*R+120, 2*R+120, fill=None, line=None)]
for j, rr in enumerate([R, R-150, R-300]):
    parts.append(add_shape(s, f"o_ring{j}", "circle", OC[0]-rr, OC[1]-rr, 2*rr, 2*rr,
                           fill=(T["accent"], .10 + .08*j), line=("#FFFFFF", 1.2, .35)))
for i in range(N):
    px, py = orbit_point(*OC, R, i * STEP)
    parts.append(add_shape(s, f"o_node{i}", "circle", px-34, py-34, 68, 68, fill=T["accent"]))
g = group(s, "!!orbit", parts); g.rotation = -k * STEP    # active topic arrives at 0° (3 o'clock)
ax, ay = orbit_point(*OC, R, 0)                            # fixed "active" ring + number there
```
Titles: active one at y≈230, others parked at `y + (i-k)*1100` so they rise in from below
and leave upwards; the image card of the active topic fades/slides in beside the title.
Names *inside* a group don't need `!!` — only the group's name is matched.

## R17 Morphing stage panel
One white panel (`add_panel`) is the stage for every slide and changes per keyframe:
tilted & small (`.rotation = -12`) → split layout with photo → full width with a folder-tab
notch holding the header (`notch=(960, 560, 70)`) → narrower with side pills. A coloured band
behind it changes height; the header pill moves between "pill top-left" and "inside the tab".
`panel_pts` keeps the same number of points with or without notch, so the outline morphs
smoothly. In dark presets the panel is `surface` with a hairline; in light presets it is white on a
slightly darker canvas.

## R18 Flower / mandala motif
```python
def flower(s, cx, cy, sc, rot):
    pet = []
    for i in range(12):
        L, Wd = 300 * sc, 120 * sc
        px, py = orbit_point(cx, cy, L * .55, i * 30 - 90)
        p = add_shape(s, f"pet{i}", "circle", px - Wd/2, py - L/2, Wd, L,
                      fill={"linear": 90, "stops": [(0, "#FFFFFF"), (1, T["muted"])]})
        p.rotation = i * 30; pet.append(p)
    pet.append(add_shape(s, "core", "circle", cx-90*sc, cy-90*sc, 180*sc, 180*sc, fill=T["bg2"]))
    g = group(s, "!!flower", pet); g.rotation = rot
```
Keyframes: tiny at centre → bloom (sc 1.25, rot 60) → parked half off the left edge (sc 1.6,
rot 150) next to the title. Add a second ring of 12 smaller petals offset 15° for a mandala.

## R19 Two-beat reveal
```python
def draw(s, k):            # k0 = beat A (shapes only), k1 = beat B (content)
    for i, (h, d) in enumerate(CARDS):
        add_shape(s, f"!!card{i}", "round", x, y, 480, 260, radius=24, fill=("#FFFFFF", .06))
        add_text(s, f"!!ch{i}", h, x + 36, y + 50, 400, 40, size=22, alpha=1 if k == 1 else 0, ...)
scene(prs, 2, draw, durations=[1.4, 0.8], auto=[0])   # beat A auto-continues into beat B
```

## R20 Colour alternation & side swap
For a run of similar content slides (Background, Problem, Purpose…), keep the anchor and
header fixed, and alternate per slide: content band colour (`accent` ↔ `bg2`), photo left ↔
right, card left ↔ right. Same names → Morph slides them past each other; colour cross-fades.

---

# Image-led family (R21–R30) — learned from the author's original decks; tested code in
# `examples/python/demo_image_deck.py`. Images always via ImagePlan (`references/images.md`).

## R21 Curtain reveal
Two wave-edged freeform panels (left = `surface`, right = `bg`, thin accent line on the wave)
cover the hero photo on keyframe 0 ("Click to open"); on keyframe 1 they slide ±1300 px apart
and the title fades up over the photo. `wave(side, open_)` in the demo builds the points.
Variation from heritage deck: three or four nested waves in tints of the accent that
slide off one after another (stagger by giving each a slightly different offset).

## R22 Hero → banner + tab navigation (country-tour deck)
Keyframe "hero": `!!hero` photo full-bleed, big title bottom-left. Tab keyframes: the same
`!!hero` becomes a 300 px strip at the top (cover-crop with `focus`), the title shrinks to
56 pt on it, a tab row (mono labels, numbered) sits under a hairline, and a 4 px accent bar
`!!ind` slides under the active tab. Content: kicker + headline + body left, photo card right.
Icons in circles above each label (like the original) also work — keep them line-icons, one
weight, and mark the active one with the accent.

## R23 Photo carousel
Each item owns a photo with its own name (`!!ti{i}`), same box. Future items parked at
`x=2300`, past items stay in place with `alpha=0`, the active one at full opacity → photos slide
in from the right and dissolve away. Text blocks do the same.

## R24 Knockout word (+ fly-through) (class-project / heritage decks "INTRODUCTION", "ANY QUESTIONS")
Photo full-bleed underneath, then `add_knockout(s, "!!word", "HERITAGE", size=190, fill=T["bg"])`.
Next keyframe: same call with `zoom=3.5, zoom_letter=<index of I/T/H>, alpha=0` → the letters
grow and the layer dissolves into the full photo. Keep words ≤ 9 letters at 170–200 pt
(Inter Tight Bold) so they fit 1920 px. Works in every renderer (it's a real shape).

## R25 PART wheel over photos (heritage deck / class-project deck "PART 01–04")
Per part: slide background = blurred copy of that part's photo (`blurred()`), a full-bleed
sharp `!!pbg` photo with a right-side scrim, and a `group("!!dial")` of a big `useBgFill`
circle (frosted) + `PART 0n` mono labels at 0/90/180/270° + hairline separators, centred
off-canvas left; `g.rotation = -90 * k`. A frosted hub circle with an accent ring in the
middle. Content stack on the right: active at y=300, others at `y ± 1100` (rise in, leave up).

## R26 Glass pill windows (heritage deck "Human rights" slides)
Slide background = the photo. A full-screen `!!cover` rect in `bg` on top, then 4–6 pills with
`useBgFill` (they show the background photo = windows) of varying heights; keyframe 0 has them
collapsed to 20 px, keyframe 1 grown (auto-advance the first). Text on the solid left side.

## R27 Hexagon / shape photo collage
`add_image_shape(s, f"!!hx{i}", path, "hex", …)` in a honeycomb (flat-top hex: columns 0.75·w
apart, rows h apart, odd columns offset h/2). Second keyframe: one tile 2× in the centre with an
accent outline, the others pushed outward 1.5×. Circles (`"circle"`) or pills work the same.

## R28 Pocket cards (class-project deck "GROUP MEMBERS")
Per person: a back "pocket" (round-top rect, surface), a card (white/surface) and the number.
Keyframe n: card n rises out of its pocket (y −60) showing the name, the number drops below.
Use `auto` / `advance_after=0.5` to reveal several cards in sequence without clicking.

## R29 Ring dial around a round photo (class-project deck "Transmission Media")
A donut ring (`annular_sector` or `donut` shape) with 5–8 numbered node circles evenly placed on
it, a round photo inside (`add_image(mask="circle")`). The active node gets the accent fill and a
highlight arc (`annular_sector` covering its segment) rotates to it; the right-side text
block changes per keyframe. Background photo can change per topic.

## R30 Slash reveal
A thin accent line at ~60° crosses the slide; keyframe 0 has the line short and the words
"Presented by" parked behind a `bg`-coloured mask on one side of it; keyframe 1 the line grows
and the mask slides away so the words appear "cut" by the slash. Then names follow (R28).

---

# Pro playbook family (R31–R36) — camera, spotlight, timeline, word morphs

These come from the widely-taught Morph tutorials (Microsoft, BrightCarbon, XelPlus,
Nuts & Bolts, One Skill — see `references/pro_morph.md` for the full playbook). R31–R34 are
built as kits (`camera-tour`, `spotlight-tour`, `morph-timeline`, `text-morph`); the snippets
below show the mechanics for custom scenes. Duration bands: `pro_morph.md` §5.

## R31 Camera canvas tour (one picture, travelling camera)
Same `!!cam` picture on every keyframe; only scale/translation/rotation change. Compute the
box so the focus fraction `(fx, fy)` of the image lands on the camera target `(tx, ty)`:
```python
def cam_geom(iw, ih, fx, fy, zoom, angle, tx, ty):
    s = min(1920 / iw, 1080 / ih) * zoom           # overview scale * zoom (overview = zoom 1)
    vx, vy = (fx * iw - iw / 2) * s, (fy * ih - ih / 2) * s
    th = math.radians(angle)                        # clockwise, like a shape rotation
    rx, ry = vx * math.cos(th) - vy * math.sin(th), vx * math.sin(th) + vy * math.cos(th)
    w, h = iw * s, ih * s
    return (tx - rx - w / 2, ty - ry - h / 2, w, h, angle)   # centre = target - rotated offset
pic = add_image(s, "!!cam", img, x, y, w, h, fit="stretch")  # box == image ratio: no distortion
pic.rotation = angle
```
Source must be ≥ 1920×zoom px wide or the stop lands on blur (declare `zoom=` on the slot).
End on the overview keyframe or the audience is lost in a corner of the picture.

## R32 Spotlight lens (move the crop, not the picture)
Bottom: theme-grey copy (`images.grade(..., "mono", 0.72)`), full frame. Top: the colour copy,
same geometry, cropped so only the lens region shows. For the next stop change the **crop** —
both pictures never move, so they stay registered:
```python
# display box of the photo on the slide: ox, oy, dw, dh (cover scale, centred)
def lens_crop(cx, cy, r):                      # lens centre (slide px), radius r
    return ((cx - r - ox) / dw, (cy - r - oy) / dh, 1 - (cx + r - ox) / dw, 1 - (cy + r - oy) / dh)
add_image(s, "!!spotfg", img, cx - r, cy - r, 2 * r, 2 * r, fit="stretch",
          crop=lens_crop(cx, cy, r), mask="circle", line=(T["accent"], 2.5, 0.9))
```
Never duotone a spotlight photo — colour vs grey is the effect. The `spotlight-tour` kit
clamps the lens on-canvas and rides an accent ring with it.

## R33 Word/character morph at a constant size
`set_morph(slide, dur, option="byWord"|"byChar")` on the DESTINATION slide. One textbox, same
box, **same pt size on every keyframe**: fit the size once to the longest phrase
(`fonts.fit_size(..., wrap_text=False)`) and reuse it — `headline()` auto-fits per phrase and
would break this. Type never goes inside a morphing shape (`!!box` + `!!box-text` separately).
`byChar` only when letters truly rearrange (anagrams); the `text-morph` kit does this.

## R34 Timeline build (one point per keyframe)
Empty line keyframe, then each keyframe adds one point: progress rect ends exactly at the
walker dot, the new card grows from a 44 px box at its node to full size, past cards stay.
Separate per-slide icons fade instead of morphing unless both instances share the `!!` name.
The `morph-timeline` kit (horizontal alternating / vertical left-rail) implements it.

## R35 Invisible hotspots + summary hub that returns
A no-fill/no-line shape over a diagram region, `link_to_slide(shape, target)` (BrightCarbon's
interactive-Morph pattern). Pair with R13's hub-between-sections so the linear path always
exists: hub → section → hub(visited) → section… Native Summary/Section Zoom objects can't be
generated reliably by python-pptx; if the user wants them, tell them to Insert → Zoom in
PowerPoint on the hub slides after delivery and delete the link shapes.

## R36 Chart that must zoom (freeze it as a picture)
Native charts only crossfade under Morph. If a chart has to grow/zoom, copy it and
**Paste Special → Picture** for the morph slides (shapes morph as pictures), keeping the
editable chart only where the audience needs the underlying data. For data that must *grow*,
prefer shapes (R12). `check_deck.py` warns when a native chart sits on a Morph slide.
