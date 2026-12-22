# Morph craft: rules that keep motion readable

Hard-won rules about how Morph behaves, collected from this skill's own tests and from the OfficeCLI
morph-ppt skills (Apache-2.0, see `NOTICE.md`). The kits already obey them. Read this when you write a
**custom (signature) scene** or debug a transition that looks wrong.

## 1. Three kinds of objects
| kind | naming in this skill | lifetime | example |
|---|---|---|---|
| **scene layer**: decoration for the whole deck | `!!amb-*` (made by `ambient.py`) | every slide; recomposes each time | orbs, slashes, rings |
| **actors**: content that evolves through a scene | `!!<kit>…` names inside a kit | enter → change → park on exit | the dial, the pockets, the model |
| **per-keyframe content**: text that changes | its own name per item (`!!pwh3`, `!!mo-t2`) | parked above/below when not current | carousel titles and bodies |

- Never reuse one name for two different things in the same deck (e.g. a scene ring and a content ring).
- Hidden is not deleted: park off-canvas (`OFF_L/R/T/B`, or ±1100 px for carousels) or `alpha=0`.
  A shape that just disappears crossfades instead of moving.
- Re-park on **every** slide. Each slide is an independent list; something parked on slide 5 comes
  back on slide 6 if slide 6 forgets it. Kits draw every element on every keyframe for this reason.

## 2. Make the move visible
- Between two keyframes, at least **3 objects** should change clearly: travel ≥ 250 px (about 5 cm),
  rotate ≥ 15°, or resize ≥ 30 %. Less than that reads as a fade. `check_deck` flags "weak motion".
- Brand furniture (logo, page number, header pill) doesn't count. It *should* stay put.
- All paired objects move **at the same time**. There is no per-object delay inside one morph. To
  stagger A before B, add an in-between keyframe (A moves, then B moves) with `advance_after=0` so it
  plays through.
- Font size can morph in PowerPoint 365, but not reliably elsewhere. Pair a size change with a move or
  resize so the motion still reads.
- Text boxes must be **as wide on the parked side as on stage**. A narrower parked box makes the text
  re-wrap mid-move, and the line appears to tilt.
- Rotation takes the shortest way round. For more than 180°, or a dial, rotate a group in steps of
  at most 90°.

## 3. Fades on top of morph
A new object with no partner fades in by itself. If it needs a timed entrance, give it a short
fade (≤ 0.4 s) that starts *with* the transition (`add_waterfall(..., start_delay=0)`). No bounces,
spins or fly-ins on morph slides: the morph is the animation.

## 4. Rhythm across a deck
- Not every transition has to be big. Alternate **L** (camera move, 1.6–2 s), **M** (content swap,
  0.75–1.2 s) and **Q** (quiet hold or text change, 0.6–0.9 s). Never put two L moves back to back.
  (Duration bands and why Morph's 2 s default is too slow: `pro_morph.md` §5.)
- 8–10 slides: motion can cluster.
- 12–18 slides: put the big moves at section changes, so they read as chapter punctuation.
- 18+ slides: think in 3 acts, with one long, deliberate move between acts and calmer motion inside.
  Let the scene layer carry the continuity.
- Mix page types: hero, statement, pillars, evidence, timeline, comparison, grid, quote, CTA and
  showcase. Never use the same type twice in a row.

## 5. Layers and opacity
| layer | opacity | notes |
|---|---|---|
| background canvas / photo | 1 | the weakest *visual* layer: photos get a scrim behind text |
| scene layer (`ambient`) | 0.05–0.25 on content slides, up to 0.6 on openers | rests in safe zones: corners, edges, bleeding off canvas |
| backing blocks for data/cards | 0.3–0.6 | frames numbers without competing |
| content actors | 0.8–1 | at most 2 strong accent objects per slide |

Safe zones for decoration are the corners and the four edges, bleeding off the canvas. Keep it out of
the content core (x 110–1600, y 170–900) unless it *is* the content. It may pass *through* the core
while moving.

## 6. Contrast
Compute, don't eyeball. Brightness = (R·299 + G·587 + B·114)/1000. Below 128 counts as dark
(light text needed), 128 or above counts as light (dark text needed). Bright reds and pinks (≈ 90–120)
are still **dark** and need white text. `derive_colors()` handles theme colours. Watch text you
place on accent blocks or photos: use `T["on_accent"]` on accent fills and a scrim on photos.

## 7. Narrative before motion
Before choosing kits, write one sentence: *what is the conclusion of this talk?* Then structure:
- problem → solution (sell or persuade): hero → statement → pillars → evidence → CTA
- insight-driven (report): hero → statement → evidence → pillars → CTA
- vision-driven (speech): hero → quote → pillars → evidence → CTA
- educational (class project): hero → statement → pillars → pillars → showcase → CTA

Each slide's title is an **argument** ("Cost fell 40 %"), not a topic ("Cost analysis"). Give every
content slide **speaker notes** (`"notes"` in the plan): a minimal morph slide says little, so the
narration carries it. `check_deck` counts the slides that have none.


## 8. Camera moves over one canvas (the Prezi-style pattern)
The most-taught Morph pattern (BrightCarbon, XelPlus, Nuts & Bolts, One Skill): keep ONE
picture on every keyframe and move the "camera" — scale + translate (and tilt ≤ ~20°) — so
different stops of the same map/photo/diagram fill the frame in turn, then zoom back out to
the overview. The `camera-tour` kit implements it. Non-negotiables: the source must be sharp
at the deepest zoom (≥1920 px × zoom on the long side — declare `zoom=` on the image slot);
one movement per transition; always end on the overview. Full rules: `pro_morph.md` §1.

## 9. Spotlight by crop, not by dragging
Two aligned copies of one photo: grey (theme-tinted `mono` grade) underneath, colour on top
cropped to a lens shape. Travel = change the **crop rectangle**, never drag the top picture —
dragging breaks registration and the lens slides like a sticker. The `spotlight-tour` kit
computes crop fractions that keep the lens aligned with the grey field. Never duotone a
spotlight photo: natural colour vs grey IS the effect. (`pro_morph.md` §2.)

## 10. Text: same point size, shape/text split
- Keep the **font size in points identical** across keyframes for a morphing `!!` text. Size
  morphs crossfade and re-wrap mid-flight (and only PowerPoint 365 even attempts them).
  `check_deck.py` warns past a 30% size change. Make text loom by moving the box, not the pt.
- The **box** must also stay the same size; a narrower destination box re-wraps while moving.
- Never type *inside* a shape that morphs: shape `!!box` + separate text box `!!box-text`.
- `byWord`/`byChar` live on the destination slide; `byChar` only for real letter rearrangement.
  The `text-morph` kit fits one size to the longest phrase and holds it constant.

## 11. Where Morph should stop
- **Scene breaks:** Morph only where a scene continues. New topic / new kit with nothing in
  common → short Fade or cut (kits already fade into their first keyframe). "Apply Morph to
  all" is the classic amateur mistake.
- **Charts never morph** (crossfade only): build bars from shapes (R12) or freeze as a picture.
- **Video/GIF/SmartArt** restart or crossfade — don't ask them to morph.
- **Freeforms:** same edit-point count, same winding direction, at most one hole.
- Durations: micro 0.4–0.75 s, content 0.75–1.2 s, pan/zoom 1.0–1.6 s, hero camera ≤2 s;
  `check_deck.py` warns over 2.5 s (`pro_morph.md` §5).
