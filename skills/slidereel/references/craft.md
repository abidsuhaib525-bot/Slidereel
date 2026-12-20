# Craft — making it look *photographed*, not drawn

The ideas in `ideation.md` only land if the frames look expensive. Use this file while building.

## Depth in three planes
Back (small, dim, slow) · middle (hero) · front (large, dark/blurred, fast).
Build parallax with different scale and travel per plane between keyframes (R3), and put an
`atmosphere()` fog band between planes so distance feels real.

## Light kit (`scripts/craft.py`)
```python
import sys; sys.path.insert(0, f"{SK}/scripts")
from craft import light_pool, lit_sphere, slab, floor_shadow, rim_line, atmosphere
light_pool(s, "!!pool", cx, cy, 520, T["accent"], 0.22)     # first in z-order: a pool of light behind the hero
slab(s, "!!card", x, y, w, h, T["surface"], T)               # lit-from-above panel with lifted shadow
lit_sphere(s, "!!orb", cx, cy, 170, T["accent"], T)          # volume: core, specular, contact shadow
rim_line(s, "!!rim", x, y, w, T["accent"])                   # a filament / horizon / scan line
atmosphere(s, "!!fog", 700, 380, T)                          # fade into the canvas colour
```
Same call, same names, same order on every keyframe; change only the arguments.
LibreOffice flattens transparent gradients, so soft pools look like flat discs in previews. In
PowerPoint they're smooth. Judge softness from the structure, not the preview.

## Rules of material
- One light direction per deck (e.g. top-left). Highlights top-left, shadows bottom-right.
- Fills are gradients between two close tones of the same colour, never one flat tone.
- Edges: a 1 px hairline at 10–14 % opacity; a *single* brighter hairline on the lit edge.
- Glow only on the active element, accent colour, ≤ 30 px, alpha ≤ 0.3.
- Shadows are large-blur, low-alpha, offset downwards; never on text.
- Grain/vignette come from `backgrounds.py`; keep them on every slide so the deck feels like one
  piece of film.

## Composition cheat sheet
- Hero on a vertical third; the headline anchors the opposite third.
- Crop big things with the slide edge. A cropped giant circle beats a centred medium one.
- Use one diagonal per slide at most.
- Margins stay at 112 px; things that *leave* the frame are the only exception.
- Keep a clear "reading lane" (≥ 560 px wide) for the headline with nothing animated through it.

## Typography moves that feel designed
- One giant word, cropped, at 6–10 % opacity behind the hero (poster texture).
- A huge number with a tiny mono caption.
- A single italic serif word inside a sans headline (refined voices).
- Alignment to one hard left edge on the whole slide.

## Motion polish
- Hold the first and last frame of a move still for a beat (use auto-advance or a calm keyframe).
- Big things move slowly, small things quickly; durations 1.2–1.6 s (content), 2.5–3 s (camera).
- Never animate two unrelated things at once; stagger with `add_waterfall` or separate keyframes.
- Only Morph and Fade. No bounces, no spins.
