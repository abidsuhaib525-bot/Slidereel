# Contributing

Thanks for helping SlideReel grow. The most valuable contribution is a **new scene kit**.

## Adding a kit
1. **Break the reference down.** List its layers (background / structure / type) and its keyframes:
   what moves, from where to where, how long, and whether it auto-advances. Measure in px on a
   1920×1080 canvas.
2. **Generalise it.**
   - item count N
   - theme colours only (no fixed hex)
   - image slots with texture fallback
   - 2–3 variants
   Learn the technique; never copy someone else's text, images or brand.
3. **Write it** in `skills/slidereel/kits/` with the `@kit(...)` decorator (name, role, slides, data, variants,
   source, summary). Use the same `!!names` on every keyframe, in the same draw order. Park hidden items
   off-canvas, and call `ctx.furniture(s)`. See `references/kits.md` and `references/morph_craft.md`.
4. **Register the slide maths** in `scripts/plan_deck.py` (`kit_slides`, and `RANGE` if the count is
   flexible). Optionally add the kit to a family chain or pool.
5. **Test it:**
   - Add a scene for it to `examples/plans/kit-showcase.json`. The test suite then builds it in a dark
     and a light theme.
   - Run `python -m pytest`. It must show 0 errors, and `check_deck` must report no weak motion.
   - Look at a render: `python skills/slidereel/scripts/render.py deck.pptx preview`.
6. **Open a pull request** with a preview image. If you can, add a short screen recording from
   PowerPoint.

## Other changes
- Keep `SKILL.md` lean. Detail belongs in `references/`.
- Text must go through the design primitives (`headline`, `body`, `label`…) so it auto-fits.
- New third-party material needs a compatible licence and an entry in `NOTICE.md`.

## Development
```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest                 # all tests (some download fonts/models)
python -m pytest -m "not network"
```
