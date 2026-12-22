# Images — sourcing, preparing and placing them like a pro

A cinematic deck lives on real images. Gradients and procedural backgrounds are only for
section dividers or when the user explicitly wants an abstract look.

## 1. Plan the images first (ImagePlan)

After the storyboard is approved, list every image the deck needs as a **slot** in the build
script (see `scripts/images.py` and `examples/python/demo_image_deck.py`):

```python
from images import ImagePlan
plan = ImagePlan("work/images", theme=T, style="photo", topic=TOPIC)
plan.slot("hero", "Badshahi Mosque in Lahore at sunset, wide view across the courtyard",
          aspect="16:9", slide=1, use="full-bleed cover + top banner", focus=(0.5, 0.55))
plan.slot("food", "Pakistani food spread: karahi, biryani, naan, top-down", "3:2", 6, "Cuisine tab")
plan.write()                    # work/images/IMAGE_PLAN.md + image_plan.json
IMG = {sid: plan.get(sid) for sid in plan.slots}   # real file or labelled placeholder
```

Rules for slots:
- **Subject = something you can photograph.** "Karachi container port with cranes" — not
  "economic growth". Abstract ideas get a *metaphor object* (macro style): a compass for
  strategy, a spool of thread for "solution", stacked coins for revenue.
- **Aspect = the box it fills**: 16:9 full-bleed, 3:2 half-slide photo, 1:1 / 4:5 portraits and
  tiles, 3:1 banners, `cutout=True` for transparent PNG subjects (parallax, layering).
- **One style for the whole deck** (`style="photo" | "cinematic" | "macro" | "product" | "3d" |
  "aerial" | "illustration"`, or your own words). Mixed styles look amateur.
- **Facts first.** The picture must show the real place/thing named on the slide. A Taj Mahal
  photo in a Pakistan deck is wrong (it is in India); a generic mosque labelled "Faisal
  Mosque" is wrong. Check every image against the slide text before placing it.
- About 1 image per content keyframe-group; a 15-slide deck typically needs 8–14 images.
- **Zoomed into? Declare it.** If a `camera-tour` stop zooms Z× into this image, pass
  `zoom=Z` to the slot: the prompt asks for ultra-high resolution, `plan.get()` keeps
  ≥1920×Z px instead of the usual 2560 cap, and `plan.report()` warns if the file is too
  small. A 3× zoom on a 2560 px file lands on blur — that is the #1 camera-tour failure.

## 2. Get the images — in this order

**A. Search (preferred for real places, people, events, products).**
Use whatever the agent has: an image-search tool, web search, or a browser.
- Query = the slot's `search` text. Prefer free-licence sources: Wikimedia Commons, Unsplash,
  Pexels, Pixabay, official press kits; on Google Images use *Tools → Usage rights → Creative
  Commons licences*.
- Pick ≥ 1920 px wide (≥ 1400 px absolute minimum for full-bleed), no watermark, no text
  overlays, good light, subject matches the slot.
- Download and save as `<slot>.<ext>` in the images folder. If the shell can't download
  (blocked network), try the browser; if that also fails, go to B or C — don't stall.
- Never use photos of private individuals; for public figures only use them as image-search
  results the user can see, don't put them into the file.

**B. Generate (if the agent has an image-generation tool).**
Use the slot's `prompt` exactly (it already contains style, aspect, negative-space and the
"no text / no watermark" negatives). Generate at the slot's aspect, 2K if possible. Generate
the hero first, check it, then generate the rest with the same style words so they match.
Save as `<slot>.<ext>`.

**C. Ask the user (no search download and no generation possible).**
Send `IMAGE_PLAN.md` (it has one copy-paste prompt per slot, the aspect ratio, a Google search
query, and the exact file name). Tell the user, in their language:
"Generate these in ChatGPT/Gemini (or find them on Google), save each with the file name shown,
and send them back." Meanwhile you may build the deck with placeholders so they can already see
the layout. When files arrive: copy them into the images folder (rename to the slot ids if the
user didn't), re-run the build script — `plan.get()` picks them up automatically.

Mixed is fine: search the real places, generate the metaphors, ask for the rest.

## 3. Prepare (automatic in `plan.get`)
- `prepare()` resizes to ≤ 2560 px (≤ 1920×`zoom` px for zoom slots — never shrink a camera-tour
  canvas below what its deepest stop needs), converts to JPG (PNG only if real transparency), fixes
  orientation, takes the first frame of GIFs. Keeps decks small — the author's original decks were
  15–52 MB because photos went in uncompressed. Target: whole deck < 20 MB.
- `plan.report()` lists missing slots and low-resolution images — fix or mention them.
- Optional `grade_mode="match"` on a slot (or `grade()`), to pull photos from different
  sources toward the theme (slight desaturation, shadows toward the bg colour). Use `"duotone"`
  for section covers, `"darken"` for photos under text.

## 4. Place them — the layouts that look professional

| layout | how | when |
|---|---|---|
| **Full-bleed + scrim** | `add_image(0,0,1920,1080)` + gradient rect from bg (0.9) to transparent on the text side | covers, section openers, quotes |
| **Split** | text in columns 1–6, photo in 7–12 as `mask="round", radius=24` card, same top line as the headline | content slides |
| **Banner strip** | the hero photo shrinks to a 300 px strip on top (same name → Morph) | tabbed/navigation decks |
| **Photo carousel** | one photo per item, same box; inactive ones parked at `x=2300` (future) or faded in place (past) | tabs, steps, chapters |
| **Window shapes** | `add_image_shape(kind="hex"/"pill"/"circle")` or slide-background + `useBgFill` pills over a solid cover | collages, glass columns |
| **Knockout word** | photo underneath + `add_knockout("HERITAGE")` on top; next keyframe `zoom=3.5, alpha=0` | chapter dividers, thank-you |
| **Image-filled text** | `add_text(..., image_fill=path)` (editable text; renders in PowerPoint only) | when the word must stay editable |
| **Frosted dial / glass** | blurred copy of the slide's photo as slide background + `useBgFill` shapes | wheels, hubs over photos |
| **Ken Burns** | same photo slightly larger/shifted on the next keyframe (1.6–2 s) | any photo slide with time to breathe |
| **Camera canvas** | one picture, box moves/scales/rotates per stop (`camera-tour` kit, R31) | maps, dashboards, diagrams, posters — the picture IS the deck |
| **Spotlight lens** | aligned colour copy cropped to a lens over the grey photo (`spotlight-tour` kit, R32) | team photos, anatomy, one region of a map — move the crop, never the picture |
| **Portrait circles** | `mask="circle"`, 160–220 px, name in `headline` 22 pt + role `label` | team slides |

Placement rules:
- **Never stretch.** `add_image` crops to fill (`fit="cover"`); set `focus=(x,y)` so faces /
  domes / subjects stay in frame. Same for picture-filled shapes.
- Text never sits on a busy area without a scrim (gradient rect, 60–90 % bg colour).
- One hero image per slide; supporting images smaller and aligned to the grid.
- Photos get the deck radius (20–32 px) or none at all — be consistent.
- Same image may reappear (hero → banner → collage): that continuity is part of the style.
- Keep text off the outer 112 px margin; keep photos either full-bleed or inside the margin.

## 5. Tell the user
In the delivery message list: which images were searched (with source), generated, or are still
placeholders (with the file names to send), and any low-resolution warnings.

## 6. Special images
- **Parallax layers** (R3): ask the image tool with the original photo + a screenshot where the
  4 layers are scribbled/numbered: "Image 1 is the original. Image 2 marks 4 layers. Return each
  layer as a separate image with a transparent background, identical canvas size and position
  so they align perfectly." Save as `layer1_front.png … layer4_sky.png` (`cutout=True` slots).
- **Clean background from a design**: "same scene, remove all text, icons and UI, keep the
  composition exactly".
- **Looping video background** (if a video tool exists): start frame = end frame = the clean
  background, "subtle environmental motion, camera completely locked". Insert with
  `slide.shapes.add_movie(...)`, loop + autoplay, and put a transparent full-screen rectangle on
  top so clicks don't hit the player.
- **Frosted glass**: always `backgrounds.blurred()` of the exact photo behind the glass, set as
  the slide background.
- **Icons**: one consistent line-icon set (e.g. Lucide/Tabler SVG → PNG at 256 px, recoloured to
  `text`/`accent`). Never mix icon styles; never clip-art.
