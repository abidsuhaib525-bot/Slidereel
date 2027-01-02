<div align="center">

# SlideReel

**Cinematic, Morph-animated PowerPoint decks from a single prompt.**

An agent skill for Claude Code, Claude.ai and other skill-compatible agents. It turns a topic into a real,
editable `.pptx` where every slide is a keyframe and PowerPoint's Morph transition does the animation.

[![CI](https://github.com/abidsuhaib525-bot/Slidereel/actions/workflows/ci.yml/badge.svg)](https://github.com/abidsuhaib525-bot/Slidereel/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![PowerPoint 365 / 2019+](https://img.shields.io/badge/PowerPoint-365%20%7C%202019%2B-c43e1c)
[![Contact](https://img.shields.io/badge/Contact-abidsuhaib525%40gmail.com-ea4335?logo=gmail&logoColor=white)](mailto:abidsuhaib525@gmail.com)

<img src="docs/images/morph-preview.gif" alt="A 15-slide SlideReel deck about population growth: a chart draws itself, folders turn, a water tank drains, a crowd gathers around Thank you" width="860">

<sub>A 15-slide class presentation built by the skill. This is SlideReel's own motion preview; PowerPoint plays the real Morph.
<b><a href="examples/population-15-slides.pptx">Download this deck</a></b> and press F5.</sub>

**99 animated scene designs · any topic · exact slide count · every shape stays editable**

</div>

---

## Install

**Claude Code: one command** (via the open [skills CLI](https://github.com/vercel-labs/skills))

```bash
npx skills add abidsuhaib525-bot/Slidereel --skill slidereel --agent claude-code -g
```

Leave out `-g` to install into the current project (`.claude/skills/`) instead of your user folder.

**macOS / Linux**

```bash
curl -fsSL https://raw.githubusercontent.com/abidsuhaib525-bot/Slidereel/main/install.sh | bash
```

**Windows (PowerShell)**

```powershell
irm https://raw.githubusercontent.com/abidsuhaib525-bot/Slidereel/main/install.ps1 | iex
```

The installers copy `skills/slidereel` into `~/.claude/skills/` and `pip install` its Python
packages. Read them before running them; they are 40 lines each.

**Claude.ai (web / desktop)**: download `slidereel.skill` from the
[latest release](https://github.com/abidsuhaib525-bot/Slidereel/releases/latest), then upload it in Claude's Skills settings (where your plan and organisation allow custom skills).

**Manual**: copy the `skills/slidereel` folder into your agent's skills folder and run
`pip install -r skills/slidereel/requirements.txt`.

## Use it

Just ask, in any language:

> Make a 20-slide morph presentation on *Human Rights in Islam* for my Islamic Studies class.
> Group members: Ayesha, Bilal, Hira, Omar.

> Turn my pitch for a solar-powered water pump into a cinematic deck, 12 slides, no photos.

> 3D product showcase of this helmet (`helmet.glb`), 8 slides.

The skill first asks a few short questions:
- topic and audience
- theme: suggested or your own colours
- images: none, found for you, or yours
- the exact slide count
- group members

Then it:
1. proposes 4 topic-designed themes,
2. writes a deck plan,
3. builds the deck,
4. checks it,
5. hands you the `.pptx` and a `Fonts.zip`.

## What makes it different

| | |
|---|---|
| **Scene Library** | 99 tested, multi-layer scene kits: crowds that multiply, tanks that drain, labelled diagrams, code windows, SWOT, cycles, layer stacks, chalkboards, newspapers, Pinterest-style scrapbooks, polaroids, folders, magazine covers and sticky notes, curtain reveals, knockout fly-throughs, tab navigation, part wheels, ring dials, zoom hubs, member pocket cards, Swiss block reflows, orbiting 3D models… The agent *assembles* proven choreography instead of inventing weak motion. |
| **Exact slide count** | The agent writes a JSON plan. `plan_deck.py` sizes it to exactly *N* slides, and `build_from_plan.py` builds it in one command. |
| **Moving scene layer** | Abstract actors (orbs, slashes, orbit, spotlight, blocks, lines, rings) live behind every slide and recompose on each one, so even cuts between kits keep moving. |
| **Designed typography** | Any Google Fonts family (214 curated with mood tags), chosen from the topic's world (Roman capitals for law, didones for fashion, typewriters for archives…). Fonts are fetched, instanced from variable fonts and named so PowerPoint finds them. Arabic and Urdu faces are supported. |
| **Topic-designed themes** | Colours come from the topic's own world, never a preset list. The skill remembers what it used before so the next deck looks different. |
| **Real 3D** | `.glb` models that orbit, tilt and zoom with Morph in PowerPoint 365, with mesh-rendered fallbacks for other viewers. |
| **Images done right** | Web-found, generated or your own images are cover-cropped (never stretched) and colour-graded to the theme. If you will provide them, you get copy-paste prompts. |
| **Built-in QA** | `check_deck.py` catches text overflow, overlaps, words broken mid-line, weak or static transitions, flat slides, slide-count mismatches, 3D camera mistakes and missing speaker notes. |
| **Editable output** | Real shapes, real text, real fonts: everything stays editable in PowerPoint. |

## Gallery

**24 of the 99 scene designs** (one still from each, all in the same theme)

<img src="docs/images/kit-gallery.jpg" alt="24 scene designs: crowd cover, scrapbook, magazine, folders, polaroids, sticky notes, charts, chalkboard, code window, evidence board and more">

<table>
<tr><td colspan="2"><b>Population growth</b> (15 slides, no photos, sources in the speaker notes) · <a href="examples/population-15-slides.pptx">download</a><br><img src="docs/images/population.jpg" alt="population deck"></td></tr>
<tr>
<td width="50%"><b>The Red Fox</b> (3D model orbit) · <a href="examples/red-fox-3d-7-slides.pptx">download</a><br><img src="docs/images/red-fox-3d.jpg" alt="red fox deck"></td>
<td width="50%"><b>Coffee</b> (7 slides, no photos)<br><img src="docs/images/coffee.jpg" alt="coffee deck"></td>
</tr>
<tr><td colspan="2"><b>Theme options</b>: four worlds, four type voices, for one topic<br><img src="docs/images/theme-options.jpg" alt="theme options"></td></tr>
</table>

Install the fonts from [`examples/Fonts.zip`](examples/Fonts.zip) before opening the sample decks. Previews are LibreOffice stills. In PowerPoint the frosted glass, glows and Morph motion
render properly; LibreOffice cannot play Morph.

## How it works

```
intake → 4 themes → style family → outline → deck_plan.json → build_from_plan.py → check_deck.py → .pptx + Fonts.zip
```

```jsonc
{
  "title": "Coffee", "expect": 7, "ambient": "rings",
  "theme": {"base": "custom", "bg": "#160F0A", "accent": "#D9A066",
            "head": "Young Serif", "body": "Outfit", "mono": "DM Mono"},
  "scenes": [
    {"kit": "diagonal-welcome", "data": {"word": "COFFEE", "sub": "From a forest shrub to the world's favourite cup"}},
    {"kit": "icon-circles", "data": {"title": "Three *species* in your cup", "items": [/* … */]}},
    {"kit": "block-reflow", "data": {"statements": [/* … */]}, "notes": ["…"]}
  ]
}
```

Build it yourself:

```bash
cd skills/slidereel
python3 scripts/build_from_plan.py examples/plans/coffee.json      # -> work/Coffee.pptx + QA report
python3 scripts/render.py work/Coffee.pptx work/preview             # optional stills (needs LibreOffice)
```

### All 99 kits

| role | count | kits |
|---|---|---|
| openers and covers | 21 | `big-signoff` · `crowd-cover` · `curtain-ribbons` · `diagonal-welcome` · `door-open` · `gradient-title` · `image-word` · `knockout-curve-title` · `knockout-pan` · `letter-build` · `magazine-cover` · `mesh-cover` · `morph-diagonal-slices` · `parallax-pan` · `poster-word` · `ring-close` · `scrapbook-cover` · `slash-reveal` · `split-welcome` · `text-morph` · `text-slice` |
| hero (3D) | 1 | `model-orbit` |
| navigation | 6 | `camera-tour` · `hero-tabs` · `hex-hub` · `part-wheel` · `ring-dial` · `ticker-divider` |
| sections | 3 | `geo-frame` · `section-zoom` · `torn-divider` |
| content | 48 | `accordion` · `arch-gallery` · `block-reflow` · `chalkboard-lesson` · `chapter-menu` · `chip-map` · `city-rise` · `code-window` · `cycle-loop` · `diamond-trio` · `editorial-spread` · `evidence-board` · `filmstrip-rail` · `folder-tabs` · `game-quest` · `glass-pills` · `glossary-tiles` · `hex-collage` · `icon-circles` · `iso-steps` · `label-diagram` · `layer-stack` · `morph-bubble-cluster` · `morph-cards` · `morph-chevron-zigzag` · `morph-donut-menu` · `morph-panel-reveal` · `morph-swipe-cards` · `morph-wheel-showcase` · `news-front` · `notebook-notes` · `numbered-steps` · `phone-screens` · `pin-board` · `polaroid-wall` · `pyramid-levels` · `quad-matrix` · `quiz-round` · `quote-focus` · `retro-windows` · `spotlight-tour` · `sticky-wall` · `tag-rows` · `thumb-zoom` · `tree-chart` · `venn-overlap` · `versus-paper` · `wipe-reveal` |
| data and numbers | 14 | `bento-grid` · `chart-grow` · `color-blocks` · `crowd-grow` · `funnel-flow` · `gauge-rings` · `highlight-table` · `line-draw` · `morph-timeline` · `path-journey` · `people-share` · `receipt-roll` · `tank-level` · `ticket-stubs` |
| team | 2 | `pocket-cards` · `portrait-circles` |
| closings | 4 | `credits-roll` · `crowd-close` · `envelope-letter` · `poster-thanks` |

Each kit's data fields, variants and slide maths are in [`references/kits.md`](skills/slidereel/references/kits.md).

### Themes by topic

`scripts/topic_themes.py suggest --topic "..."` drafts four themes for 37 subject fields (148 worlds) with colours, fonts and
matching kits. The colour rules are in [`references/color.md`](skills/slidereel/references/color.md).

### Style families

`heritage` · `showcase` · `atlas` · `zoom-map` · `editorial` · `chapters` · `object` · `tour` · `paper`
(Pinterest look): tested chains of
kits for different moods. See [`DESIGN.md`](skills/slidereel/DESIGN.md).

## Requirements

- **Python 3.10+** with `python-pptx`, `lxml`, `numpy`, `opencv-python-headless`, `Pillow`, `fonttools`
  (plus `skia-pathops` and `cairosvg`, recommended). The installers handle this.
- **Internet, optional:** fonts from `raw.githubusercontent.com/google/fonts` (npm fallback) and 3D sample
  models from the Khronos glTF sample repository. Offline, SlideReel uses its bundled fonts.
- **To present:** PowerPoint 365 or 2019+ (Windows/Mac/web) for Morph and 3D. Keynote and Google Slides
  open the decks but play Morph as a fade.
- **For previews, optional:** LibreOffice, plus `pdftoppm` or `pip install pymupdf`.

## FAQ

**Does it work in Google Slides?** The deck opens, but Google Slides has no Morph, so transitions become
fades.

**My fonts look different.** Install the fonts from `Fonts.zip` (shipped next to every deck) before opening
the deck.

**Can I edit the deck?** Yes. Every object is a normal PowerPoint shape. Keep the `!!names` if you want the
Morph pairing to survive.

**Why is my 3D deck large?** PowerPoint embeds one copy of the model per slide. Keep models under ~10 MB.

**Can I add my own scene?** Yes, see [CONTRIBUTING.md](CONTRIBUTING.md). Every kit is about 60 lines of Python.

## Project layout

```
skills/slidereel/        the skill (this is what gets installed)
  SKILL.md               agent instructions
  DESIGN.md              design language + style families
  kits/                  the Scene Library
  scripts/               morphkit, build_from_plan, plan_deck, check_deck, typeset, ambient, model3d, …
  references/            kits, themes, typography, images, morph craft, 3D, style worlds …
  assets/                bundled fonts, icons, font catalog
  examples/              ready-to-build plans + low-level demo scripts
examples/                finished sample decks to open in PowerPoint
tests/                   pytest suite (runs in CI on Windows, macOS, Linux)
install.sh / install.ps1 one-line installers
```

## Like it?

A ⭐ helps other students and teachers find SlideReel. Made a deck with it? Share it in an
[issue](https://github.com/abidsuhaib525-bot/Slidereel/issues).

## Work with me

I build custom agent skills and AI-powered presentation workflows. Get in touch if you want to:

- **use SlideReel in your product, team or classroom**, with your brand, templates or kits;
- **get a custom skill built** for Claude Code, Claude.ai or another agent, whether for presentations, documents or your own workflow;
- **collaborate** on new scene kits or other open-source skills.

📧 **[abidsuhaib525@gmail.com](mailto:abidsuhaib525@gmail.com)** · GitHub: [@abidsuhaib525-bot](https://github.com/abidsuhaib525-bot)

For bugs and feature ideas, please open an [issue](https://github.com/abidsuhaib525-bot/Slidereel/issues) so that everyone can follow them.

## Credits

- Scene kits were rebuilt and generalised from the author's original Morph decks.
- The 3D model XML, the morph craft rules and the style-world index were adapted from
  [OfficeCLI](https://github.com/iOfficeAI/OfficeCLI) (Apache-2.0). See [NOTICE.md](NOTICE.md).
- Fonts: [Google Fonts](https://fonts.google.com) (SIL OFL 1.1 / Apache 2.0).
- Icons: [Lucide](https://lucide.dev) (ISC).
- The fox in the gallery is from the [Khronos glTF Sample Assets](https://github.com/KhronosGroup/glTF-Sample-Assets)
  (model by PixelMannen, CC0; rigging & animation by tomkranis and glTF conversion by AsoboStudio & scurest, CC BY 4.0).

## Contributing

Contributions are welcome — the most valuable one is a **new scene kit**. Seen a Morph
technique in a video that SlideReel doesn't have yet? Turn it into a kit: every kit is
about 60 lines of Python. Start with a
[good first issue](https://github.com/abidsuhaib525-bot/Slidereel/labels/good%20first%20issue)
or read [CONTRIBUTING.md](CONTRIBUTING.md) for how kits are built and tested.

## License

[Apache License 2.0](LICENSE) © 2026 The SlideReel Authors
