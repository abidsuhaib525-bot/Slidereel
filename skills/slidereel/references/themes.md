# Themes — design 4 options *from the topic's own world*

Step 2 of every job. **Never pick themes from a list.** A list gives the same four answers for
every topic, which is the exact failure this file exists to prevent. You *design* four themes
for this topic, the way an art director would, and you prove that they are different.

The six presets in `style_guide.md` (`noir`, `ivory`, `ultraviolet`, `klein`, `forest`,
`emerald`) are only a starting structure. In most decks at least 3 of the 4 options should be
`custom` themes with colours that did not exist before this topic came along.

## Start from drafts, then make them yours
`python3 $SK/scripts/topic_themes.py suggest --topic "<topic>" --title "<title>" --history work/ideas_used.json` prints four drafts for
the subject (37 fields, 148 worlds): canvas, signal, support colour, fonts, and the kits that suit it. Each line can be passed straight to
`theme_board.py`. Treat them as a first sketch: when the topic is narrower than the field ("dengue in Lahore", not "medicine"), rename the
world and move a colour toward an object from that topic. No match means the subject is unusual: use the method below. Colour roles and
the 60 / 30 / 10 split are in `references/color.md`.

## The method (5 minutes of thinking, then 4 `--theme` lines)

### 1. Collect the topic's *worlds*
A topic lives in several physical worlds at once. Write 6–8 of them, each as a **place + light +
material** triple. These are the raw material for palettes.

| topic | worlds (place · light · material) |
|---|---|
| Transmission media | data-centre aisle at night · cold LED · brushed steel / fibre at night · single light pulse · black glass / old telephone exchange · amber bulbs · copper & bakelite / blueprint · drafting lamp · cream paper / radio mast at dusk · orange sky · lattice steel |
| Human rights in Islam | manuscript page · candle · parchment & ink / courtyard at noon · white sun · limestone & tile / night sky over a mosque · moon · deep indigo / scales · brass glow · metal / library · green banker's lamp · leather |
| Climate change | ice core lab · blue-white fluorescent · glass & frost / dry riverbed · harsh noon · cracked clay / newsroom graph · screen glow · graphite / satellite view · night-side Earth · black & city-orange |
| Marketing 101 | supermarket shelf · retail LED · primary colours / billboard at dusk · sodium orange · asphalt / sticky-note wall · office daylight · yellow & white |
| Cell biology | microscope slide · stain colours · magenta & violet on white / petri dish · warm incubator · agar amber / textbook plate · aged paper · sepia & cyan |

Rules for worlds: **specific beats generic** (an orange sodium-lamp street, not "warm"); take them
from *objects and places the audience would recognise in this topic*; never from your habits.

### 2. Turn four *different* worlds into four themes
Choose four worlds that are far apart (night vs day, cold vs warm, matte vs glossy, technical vs
human). Each becomes one theme:

| decision | how to make it |
|---|---|
| **Canvas** (`bg`) | the world's dominant surface, pulled toward neutral: near-black with a *hint* of the world's hue (`#070B16` ink-blue, `#14110E` warm graphite, `#0C1512` deep green), or a tinted paper (`#EADFCB` drafting paper, `#F6F7F5` cold white). Chroma ≤ ~8 %: it must read as "a very dark/light neutral" not as a coloured background. |
| **Accent** | **one object's colour from that world** — the light pulse, the stamp, the status LED, the stain, the sealing wax. Pick it from the object, not from the palette picker. It is used on < 5 % of the slide, so it can be vivid. |
| **Type** (`head=`, `body=`, `mono=`…) | the world's *handwriting*, designed from the catalog: stone → Roman capitals, manuscripts → old-style serif, labs → technical grotesk, posters → condensed caps… (`references/typography.md`, `typeset.py suggest`) |
| **Image treatment** | how photos should be graded in this world: duotone in the accent, cold documentary, warm film still, macro objects, 3D render, aerial. Mention it in the one-liner. |
| **Motion character** | one phrase: "crisp & mechanical", "slow & liquid", "heavy & cinematic". This feeds the concept step. |

### 3. The difference test (mandatory, and `theme_board.py` checks it for you)
For every pair of options, at least **two** of these must differ clearly:
1. canvas light ↔ dark
2. accent hue family (≥ 60° apart on the colour wheel, or vivid vs muted)
3. headline typeface personality
4. canvas colour (visibly different base, not just 3 % lighter)

Plus: at least one dark and one light option, at least 3 different headline faces, and at least
one heavy `poster`/`bold` option unless the topic is solemn (then use `classic`/`editorial`
for that slot). If `theme_board.py` prints `WARN`, redesign the flagged option from a
*different world*, not by nudging a hex value.

### 4. The "not again" test
Before sending the board ask: *would these four fit just as well on a different topic?*
If yes, the themes are generic. Go back to step 1 and find the world details only this topic has.
Also read `ideas_used.json` (`"themes": [{"bg","accent","name"}]`) and pass `--history` so the
board warns when you reuse a colour this user has already seen.

## Command

```bash
python3 $SK/scripts/theme_board.py work/themes --title "<title>" --sub "<one line>" --kicker "<course>" \
  --history work/ideas_used.json [--image <hero photo>] \
  --theme "custom:bg=#070B16:accent=#5BE3FF:head=Michroma:body=IBM Plex Sans:mono=Space Mono:track=4|Fibre at Night|ink-blue black, light-pulse cyan, wide technical caps" \
  --theme "custom:bg=#EADFCB:accent=#B4532A:head=Fraunces@600:body=Figtree:mono=DM Mono|Copper & Blueprint|drafting paper, oxidised copper, warm soft serif" \
  --theme "custom:bg=#14110E:accent=#FFB020:head=Big Shoulders Display@800:body=Barlow:mono=IBM Plex Mono:case=upper:track=1|Control Room Amber|graphite, status-LED amber, condensed control-panel caps" \
  --theme "custom:bg=#F6F7F5:accent=#1F5BFF:head=Schibsted Grotesk@600:body=Hanken Grotesk:mono=JetBrains Mono|Signal Swiss|cold white, cobalt, news grotesk"
```
`custom` keys: `bg`, `accent` (+ optional `accent2`, `text`, `on_accent`) and the designed type:
`head`, `body`, `mono`, `display`, `serif`, `arabic` (`Family@weight`, any catalog family), `case`, `track`,
`leading` (see `typography.md`). `pair=`/`voice=` presets are offline fallbacks only.
You can also write `make_theme("custom", bg=…, accent=…, head=…, body=…)` in Python.

Send `Theme_Options.png` with **one line per option explaining which world it comes from and why
it suits this talk**, then wait for the choice. Offer a "mix" ("1's canvas with 3's type") — the
user can combine; just re-render.

## Calibration only — how a designer would answer (never reuse these palettes)

| topic | four worlds → four themes |
|---|---|
| Seerah / Islamic history | *Manuscript at candle* `bg #F0E6D2` ink-brown text, lapis `#1D4E89` accent, `classic` · *Night sky over Madinah* `bg #0B1226`, moon-white + date-palm green `#7DBE8F`, `editorial` · *Desert noon* `bg #EDE0C8`, kiln-red `#B5412A`, `condensed` · *Green banner* `bg #0B1A14`, gold-thread `#E0B84F`, `poster` |
| Cell biology | *Stained slide* `bg #FBF7FA`, magenta `#C2185B`, `grotesk` · *Incubator glow* `bg #130E08`, agar-amber `#F2A33A`, `geist` · *Fluorescence* `bg #05070A`, GFP-green `#37FF8B`, `techno` · *Textbook plate* `bg #E9E1CE`, cyan ink `#0E7C86`, `editorial` |
| Startup pitch (fintech) | *Term-sheet paper* `bg #F4F1EA`, bank-note green `#0F6B4A`, `editorial` · *Trading floor* `bg #090A0D`, ticker-red `#FF3B4E`, `swiss` · *Neon vault* `bg #0A0618`, vault-violet `#9B6BFF`, `wide` · *Receipt* `bg #FFFFFF`, thermal-print blue `#2437FF`, `geist` |

Notice what stays constant: each accent is an **object** (stain, ticker, ink), each canvas is a
**surface** (paper, glass, night). That is the habit to copy, not the hex values.

**Camera/spotlight decks:** the canvas image takes the theme's `match` treatment (never
duotone — stops must stay legible). A `spotlight-tour` photo keeps **natural colour**; only
its grey twin is tinted toward your `bg` (the kit's `mono` grade), and the lens ring + caption
use your one accent. State the image treatment in the option one-liner as usual.

If the user gives brand colours or a logo: every option keeps their accent; options then differ in
canvas (dark/light), type (`pair`) and image treatment instead.
