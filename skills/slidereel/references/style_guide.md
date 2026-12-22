# Style guide — the modern design system

The motion makes a deck impressive; the **type, colour and restraint** decide whether it looks
2026 or 2012. Every deck must follow this file. When in doubt: fewer colours, lighter weights,
tighter headings, more empty space.

## What makes a deck look dated (never do these)
- Loud, saturated "mood" backgrounds (brown-orange, navy-blue, purple) as the whole canvas. (A
  near-black or near-white with a *hint* of the topic's hue, chroma ≤ ~8 %, is the right way to be tinted.)
- Montserrat / Poppins / Raleway / Calibri / Arial headlines.
- Heavy weight on everything (body, labels, captions too). Heavy display faces are great — for
  headlines and poster words only, in the bold voice, used consistently.
- Wide letter-spacing on big words (`A U R O R A`) and on every label.
- Gradient text, outer glows on shapes and text, bevels, heavy drop shadows.
- Many accent colours; rainbow gradients; two saturated colours fighting.
- Circles-with-a-ring logo badges, clip-art icons, centred everything.
- Bullet lists, paragraphs on slides, Title Case Headlines Everywhere.

## Canvas & grid
- 1920 × 1080 px canvas. Outer margin **112 px**. 12 columns.
- Furniture on content slides:
  - brand (mono label, 13 pt, text colour) top-left at (112, 72); optional meta label top-right;
  - kicker `label("01 — Momentum")` at (112, 160) in the accent colour;
  - headline at (112, 200), 52–64 pt, one or two lines;
  - nav pill bottom-right (outline `pill(..., solid=False)`), page/footer labels in mono.
- Content zone y 340 → 980. Left-align by default; centre only the cover/closing hero.

## Voices
> **Fonts are designed per deck** (`references/typography.md`): any catalog Google Font via
> `head=`, `body=` and so on. The voices and families below are the *bundled offline fallbacks*
> and a vocabulary of what each personality does. They are not the menu.

The same colour preset can speak in different voices (`make_theme(base, voice=…)`):
| voice | headline face | feel | use for |
|---|---|---|---|
| `refined` | Geist SemiBold / Inter Tight / Instrument Serif (+ serif-italic accent word) | calm, premium, modern | business, strategy, design, tech |
| `bold` | **Anton**, UPPERCASE, accent words in colour | punchy poster, high energy | student decks, events, motivation, sports, history titles |
| `condensed` | Oswald Bold, uppercase | strong but readable for long titles | reports, academic, news |
| `wide` | Unbounded Bold | techy, futuristic | AI, gaming, startups |
| `classic` | Playfair Display Bold | elegant, editorial | heritage, literature, ceremonies |
Body, labels and numbers stay in the preset's text faces; `display()` and `big_number()` use the
voice's display face. Offer at least one bold-voice option in theme suggestions.

## Type (use the primitives in morphkit — they apply these rules)
| role | primitive | size (pt) | notes |
|---|---|---|---|
| hero statement | `headline` | 110–170 | refined: SemiBold, tracking −3 %; bold: Anton caps |
| poster word | `display` | 160–300 | INTRODUCTION, PART 01, THANK YOU — display face, auto-fit |
| slide headline | `headline` | 52–72 | wrap 1–2 words in `*…*` → serif italic accent |
| sub-headline / card title | `headline` | 28–44 | |
| big figure | `big_number` | 100–180 active, 48–64 inactive | refined: Light weight; bold: display face; auto-fit |
| body | `body` | 15–19 | muted colour, leading 1.25, ≤ 25 words |
| label / kicker / meta | `label` | 11–13 | mono, uppercase, +1 pt tracking |
| CTA / nav | `pill` | 12–13 | mono uppercase inside a pill |

- One serif-italic accent per headline, max. It is the "designer" touch — don't overuse it.
- Refined voice: numbers Light, headlines SemiBold, sentence case ("The year in *three* figures").
- Bold voice: headlines and numbers in the display face, UPPERCASE, accent words coloured.
- Every primitive auto-fits text to its box with the real font metrics; still leave room —
  if a headline needs to shrink below ~70 % of its intended size, shorten the text instead.

## Fonts
Shipped in `<skill>/assets/fonts/` (static TTFs, SIL OFL — free to share):
- Text: **Geist**, **Inter Tight** (Light → Bold), **Geist Mono** (labels).
- Accent / editorial: **Instrument Serif** (+ Italic), **Playfair Display**.
- Display / poster (bold voices): **Anton**, **Bebas Neue**, **Archivo Black**, **Oswald**, **Unbounded**,
  **Bricolage Grotesque**.
- Urdu / Arabic: **Noto Nastaliq Urdu**, **Amiri** (use for Bismillah, ayat, Urdu names; right-aligned).
`python3 scripts/fonts.py list` prints the exact family names to use.
- Before rendering previews: `python3 scripts/fonts.py install`.
- When delivering: `python3 scripts/fonts.py pack deck.pptx Fonts.zip` (only the fonts the deck uses) and send it, telling the user
  to install them (Windows: select all → right-click → *Install for all users*; Mac: double-click →
  Install) **before opening PowerPoint**. Without them PowerPoint substitutes Calibri/Arial and
  the look breaks.
- Only if the user cannot install fonts: build with `SAFE_FONTS` values (Segoe UI family).
- Reference weights by family name: `"Geist SemiBold"`, `"Inter Tight Light"`, etc.

## Colour
- Canvas: a near-black or near-white **tinted toward the topic's world** (`#070B16` ink-blue, `#14110E` warm graphite, `#EADFCB` drafting paper, `#F6F7F5` cold white). Never a saturated colour field.
- **One vivid accent** on < 5 % of the slide: active state, kicker, one card, CTA, the moving dot.
- Surfaces one step off the canvas (`surface`) with a 1 px hairline at 10–14 % opacity.
- Dimmed text: `mix(bg, text, 0.45)`; disabled: `mix(bg, text, 0.28)`.
- Backgrounds: `glow_bg(T)` (a single soft accent bloom + grain) or flat. No rainbow meshes.

## Presets (`PRESETS`, default `noir`) — a starting structure, not the menu
Most decks should use `make_theme("custom", bg=…, accent=…, pair=…)` with colours designed for the topic
(see `themes.md`); `pair` is one of `swiss geist editorial classic grotesk techno poster condensed`.
| preset | canvas | accent | fonts | use for |
|---|---|---|---|---|
| `noir` | near-black | acid lime `#D7FF3A` | Geist + Geist Mono + Instrument Serif | tech, product, startups — **default** |
| `ivory` | warm off-white | vermilion `#FF4F1F` | Instrument Serif headlines + Inter Tight | brands, culture, strategy, education |
| `ultraviolet` | ink | violet `#8C6CFF` (+ cyan) | Inter Tight | AI, data, futuristic launches |
| `klein` | paper white | Klein blue `#1F3BFF` | Inter Tight | reports, finance, consulting |
| `forest` | deep green-black | sand `#E3CFA4` | Bricolage Grotesque + Inter Tight | sustainability, hospitality, luxury |
| `emerald` | deep emerald | gold `#D9B26A` | Instrument Serif headlines + Inter Tight | heritage, religion, history, culture, ceremonies |

User brand colours replace `accent` only — keep the neutral canvas and the type system.
Theme choice is ALWAYS the user's: design and render 4 topic-specific options with `scripts/theme_board.py`
(see `themes.md`). `examples/python/style_board.py` shows every base preset side by side.

## Shapes & effects
- Radius 20–32 px for cards/panels, consistent through the deck; pills fully round.
- Hairlines (`hairline`) to separate rows instead of boxes.
- Glow: only on the single active element, accent colour, ≤ 30 px, alpha ≤ 0.3.
- Shadows: only to lift a panel off an image (large blur, low alpha). Never on text.
- Imagery: real photos/AI images with consistent grading; desaturate if they fight the accent.

## Motion
| move | duration |
|---|---|
| micro-move (indicator, dot, pill) | 0.4–0.75 s |
| content keyframe | 0.75–1.2 s |
| dive / section opener | 1.0–1.4 s (+ auto-advance if empty) |
| camera: pan / zoom / spotlight travel | 1.0–1.6 s |
| hero camera: parallax / 3D orbit / closing | 1.6–2.0 s (never over 2.5 s — `check_deck` warns) |
| waterfall stagger | 0.10 s step, 0.45 s fade |

Morph's own default is 2 s, which feels like waiting in a live room; the bands above are the
pro-tutorial consensus (`pro_morph.md` §5). Calm families sit at the top of a band, energetic
ones at the bottom. Auto-advance after a keyframe must exceed its Morph duration.
Only Morph + Fade. Movement = camera or physics: scale + translate together, front layers move more.

## Copy
- Headline = the takeaway ("MRR up *5×* in 18 months"), not the topic ("Revenue").
- ≤ 25 words of body per keyframe; split dense content across keyframes.
- Write in the user's language; for Urdu/Arabic use `Amiri` (Arabic, Quranic text, Bismillah) or
  `Noto Nastaliq Urdu` (Urdu), `align="right"`, keep the mono labels in Latin.
  Arabic/Nastaliq glyphs are much taller than Latin at the same size (marks above and below):
  give those boxes ≥ 1.8× the size as height, `line_spacing=1.6`, and keep ≥ 0.5× size of empty
  space to any neighbouring text. Never stack an Arabic line tight above a display headline.
- Display-voice headlines (Anton etc.): leave a gap of ≥ 0.3× the headline size between a label
  and the headline below it.
