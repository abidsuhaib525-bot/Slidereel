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

<img src="docs/images/hero.jpg" alt="SlideReel slides: a Coffee title, a ring dial, a 3D fox, a section zoom" width="860">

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
| **Scene Library** | 52 tested, multi-layer scene kits: curtain reveals, knockout fly-throughs, tab navigation, part wheels, ring dials, zoom hubs, member pocket cards, Swiss block reflows, orbiting 3D models, Prezi-style camera tours, spotlight lenses, Morph timelines, word-morph openers, split-panel welcomes, quote dividers, ticker sections, bento grids, accordions, winding-path journeys, big sign-offs, letter-build and door openers, filmstrip rails, ring-pulse closers, photo-filled word openers, chapter menus, animated funnels, parallax pans, glowing gradient titles, text slices, growing bar charts, quiz rounds, before/after wipes, thumb-zoom rails, panel reveals, bubble clusters, spinning showcase
wheels, zigzag chevrons, diagonal slice stacks, wave-curve knockouts, donut menus, swipeable
card stacks… The agent *assembles* proven choreography instead of inventing weak motion. |
| **Exact slide count** | The agent writes a JSON plan. `plan_deck.py` sizes it to exactly *N* slides, and `build_from_plan.py` builds it in one command. |
| **Moving scene layer** | Abstract actors (orbs, slashes, orbit, spotlight, blocks, lines, rings) live behind every slide and recompose on each one, so even cuts between kits keep moving. |
| **Designed typography** | Any Google Fonts family (214 curated with mood tags), chosen from the topic's world (Roman capitals for law, didones for fashion, typewriters for archives…). Fonts are fetched, instanced from variable fonts and named so PowerPoint finds them. Arabic and Urdu faces are supported. |
| **Topic-designed themes** | Colours come from the topic's own world, never a preset list. The skill remembers what it used before so the next deck looks different. |
| **Real 3D** | `.glb` models that orbit, tilt and zoom with Morph in PowerPoint 365, with mesh-rendered fallbacks for other viewers. |
| **Images done right** | Web-found, generated or your own images are cover-cropped (never stretched) and colour-graded to the theme. If you will provide them, you get copy-paste prompts. |
| **Built-in QA** | `check_deck.py` catches text overflow, overlaps, words broken mid-line, weak or static transitions, flat slides, slide-count mismatches, 3D camera mistakes and missing speaker notes. |
| **Editable output** | Real shapes, real text, real fonts: everything stays editable in PowerPoint. |

## Gallery

<table>
<tr><td colspan="2"><b>Kit Showcase</b> (all kits from the author's original decks, rendered without photos)<br><img src="docs/images/kit-gallery.jpg" alt="kit gallery"></td></tr>
<tr>
<td width="50%"><b>Coffee</b> (7 slides, no photos, Young Serif + Outfit)<br><img src="docs/images/coffee.jpg" alt="coffee deck"></td>
<td width="50%"><b>The Red Fox</b> (3D model orbit + Bauhaus blocks)<br><img src="docs/images/red-fox-3d.jpg" alt="red fox deck"></td>
</tr>
<tr><td colspan="2"><b>Theme options</b>: four worlds, four type voices, for one topic<br><img src="docs/images/theme-options.jpg" alt="theme options"></td></tr>
</table>

Previews are LibreOffice stills, one per keyframe. In PowerPoint the frosted glass, glows and Morph motion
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

### Kits

| role | kits |
|---|---|
| openers | `curtain-ribbons` · `knockout-pan` · `diagonal-welcome` · `slash-reveal` |
| hero | `model-orbit` (3D) |
| navigation | `hero-tabs` · `part-wheel` · `ring-dial` · `hex-hub` |
| sections | `section-zoom` |
| content | `glass-pills` · `hex-collage` · `icon-circles` · `diamond-trio` · `numbered-steps` · `block-reflow` |
| team | `pocket-cards` · `portrait-circles` |
| closing | `credits-roll` |

Each kit's data fields, variants and slide maths are in [`references/kits.md`](skills/slidereel/references/kits.md).

### Style families

`heritage` · `showcase` · `atlas` · `zoom-map` · `editorial` · `chapters` · `object`: tested chains of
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
tests/                   pytest suite (runs in CI on Windows, macOS, Linux)
install.sh / install.ps1 one-line installers
```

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
