# Examples

**`plans/`**: ready-to-build deck plans (the normal way to use SlideReel):

| plan | shows |
|---|---|
| `plans/coffee.json` | 7 slides, no photos: diagonal welcome → icon circles → Swiss block reflow; Young Serif + Outfit; `rings` scene layer |
| `plans/red-fox-3d.json` | 7 slides: a real 3D fox orbiting (PowerPoint 365) → Bauhaus block reflow; Fraunces + Figtree; `orbs` scene layer |
| `plans/kit-showcase.json` | 48 slides: every kit from the author's original decks, textures instead of photos |

```bash
python3 ../scripts/build_from_plan.py plans/coffee.json      # -> work/Coffee.pptx (+ check report)
```

**`python/`**: lower-level demo scripts. These scripts are complete, working decks that show how morphkit's pieces fit together:
naming objects across keyframes, scenes, hubs and links, image slots, knockout words and
groups that rotate.

They exist so that you can learn the mechanics. Never reuse their concept, layout, geometry,
wording or slide order in a user's deck, because every user deck gets its own concept
(`references/ideation.md`). If a slide you are building looks like one of these, change the idea.

| file | shows |
|---|---|
| `python/demo_deck.py` | parallax title, glass hub + links, dive-into-card, gauge needle, path walker, spotlight cards |
| `python/demo_template_deck.py` | logo bloom, anchor emblem, orbit group rotation, morphing panel with notch, flower group |
| `python/demo_image_deck.py` | ImagePlan workflow, curtain reveal, banner + tabs, knockout fly-through, photo PART wheel, glass pills, hex collage |
| `python/style_board.py` | the base presets side by side (design primitives reference) |

Run any of them with `python3 python/<file>.py OUTDIR` (the image demo also takes an IMAGES_DIR).
