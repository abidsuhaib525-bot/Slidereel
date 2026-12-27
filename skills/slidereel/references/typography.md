# Typography: design the type from the topic

Typefaces are designed per deck, like the colours, never taken from a fixed list. Any family
in the Google Fonts catalog (`assets/font_catalog.json`, 214 verified families) can be used.
Any other Google Fonts family also works by its exact name (it is looked up live). `typeset.py` downloads it on demand, makes static weights from variable fonts, and names them
so PowerPoint, the auto-fit measuring and `Fonts.zip` all agree.

## 1. From the topic's world to a voice
Take the theme's world (`themes.md`: place · light · material) and ask how that world would
**write**:

| world clue | its handwriting | catalog moods to search |
|---|---|---|
| carved stone, empire, law, temples | inscriptional Roman capitals | `roman inscriptional classical temple` → Cinzel, Marcellus, Forum |
| manuscripts, poetry, scripture | old-style / calligraphic serif | `literary calligraphic classical book` → Cormorant Garamond, EB Garamond, Alegreya |
| fashion, perfume, luxury | high-contrast didone | `didone fashion luxury` → Bodoni Moda, Prata, DM Serif Display |
| food, craft, warmth, retro | soft wonky serif | `warm retro food soft-serif` → Fraunces, Young Serif |
| engineering, data, infrastructure | technical grotesk / square | `engineering tech squarish` → IBM Plex Sans, Saira, Space Grotesk |
| space, sci-fi, gaming, cars | wide futuristic | `futuristic wide space` → Michroma, Orbitron, Unbounded, Audiowide |
| protest, sport, news, events | condensed poster caps | `poster condensed sport news` → Big Shoulders Display, League Gothic, Fjalla One |
| art, gallery, design school | experimental grotesk | `art experimental quirky` → Syne, Bricolage Grotesque |
| archive, crime, history files | typewriter | `typewriter archive noir` → Special Elite, Courier Prime |
| children, health for families | rounded | `rounded friendly kids` → Fredoka, Baloo 2, Nunito |
| 1920s, cinema, glamour | art-deco display | `art-deco 1920s cinema` → Poiret One, Limelight, Josefin Sans |
| computing history, pixels | pixel / terminal | `pixel terminal retro` → VT323, Silkscreen, Press Start 2P |

```bash
python3 $SK/scripts/typeset.py suggest --mood "roman classical law temple" --history work/ideas_used.json
python3 $SK/scripts/typeset.py search warm retro --role H      # browse; info <Family> for weights/italic/scripts
```
`suggest` only gives raw ideas: contrasting head/body/mono trios ranked by mood, skipping this
user's recent fonts. **You** choose, and you may pick anything in the catalog.

## 2. Pairing rules (why pairs work)
- **Contrast in structure, harmony in proportion.** Pair a serif or display head with a calm sans
  body. Two serifs only work when one is clearly a display cut.
- **The body is quiet.** Pick a humanist or grotesk sans with a large x-height and a Light weight
  (Manrope, Figtree, Source Sans 3, IBM Plex Sans, Alegreya Sans, Hanken Grotesk, Lexend, DM Sans,
  Outfit, Instrument Sans…). It carries 2-line bodies at 17–20 pt.
- **One personality per deck.** The headline is the voice. Body, mono and labels stay neutral.
- **Mono labels** (kickers, numbers, page numbers) add the "designed" feel. Choose one that
  rhymes with the head: Space Mono for retro-tech, IBM Plex Mono for engineering, DM Mono for
  soft, Courier Prime for archive, JetBrains Mono for modern.
- **Italic accent words** (`*word*` in headlines): a serif head's own italic is best. A sans head
  borrows an italic serif (`serif=Cormorant Garamond@500i`, `serif=Fraunces@400i`).
- **Arabic/Urdu lines** (Bismillah, verses, Urdu titles): `arabic=` Amiri (classical naskh),
  Reem Kufi (geometric kufi), Aref Ruqaa (calligraphic), Gulzar / Noto Nastaliq Urdu (Urdu
  nastaliq), Cairo / Tajawal (modern). Match it to the head's mood.
- **Overused faces** (Montserrat, Poppins, Raleway, Inter, Roboto, Lato, Playfair Display, Anton,
  Bebas Neue, Oswald, Inter Tight) are allowed but never the lazy default. `theme_board` warns
  about them.

## 3. Weights, case and spacing
| role | key | typical weight | notes |
|---|---|---|---|
| headline | `head` | 500–700 (display serifs 400–600) | `Family@600`. The bold slot is fetched automatically |
| poster words (WELCOME, INTRODUCTION, knockouts) | `display` | the family's heaviest (800–900) | default: head family at its top weight. Or a separate poster face |
| body | `body` | 400 (+700 auto) | `light` is derived from the body's 300 if it exists |
| labels/numbers | `mono` | 400–500 | |
| accent italic | `serif` | 400i–500i | default: the head family's italic if it is a serif |
| Arabic/Urdu | `arabic` | 400–700 | |

Style keys:
- `case=upper` for condensed/poster/Roman-capital voices; `case=none` otherwise.
- `track`: letter spacing in % of size. Use −3 to −1 for big grotesk/serif heads, 0 to +2 for
  caps and Roman capitals, and +4 to +8 for wide futuristic caps at small sizes.
- `leading`: 0.95–1.0 for caps and condensed, 1.05–1.15 for serifs with descenders.

## 4. Writing it down
```bash
# theme options (each one a different world AND a different voice)
--theme "custom:bg=#0E0B08:accent=#C9A55C:head=Cinzel@600:body=Alegreya Sans:mono=DM Mono:arabic=Amiri:case=upper:track=1|Stone & Lamp|…"
--theme "custom:bg=#EFE6D2:accent=#1F5C4A:head=Cormorant Garamond@600:body=Figtree:serif=Cormorant Garamond@500i|Manuscript|…"
```
```json
"theme": {"base": "custom", "bg": "#0E0B08", "accent": "#C9A55C",
          "head": "Cinzel@600", "body": "Alegreya Sans", "mono": "DM Mono", "arabic": "Amiri",
          "case": "upper", "track": 1}
```
The first build downloads the fonts (about 3–5 s each, cached in `~/.cache/slidereel/fonts`
and installed for the previews). `fonts.py pack` puts exactly these files plus their licences
in `Fonts.zip`.

## 5. Checks before showing the options
- 4 options → 4 different headline families, at least two type categories (serif / sans / display).
- No headline family from this user's last decks (`--history`; `plan_deck.py record` stores fonts).
- Render the board and read it. Test long words like "INTRODUCTION" and the real title at 96 pt.
  If a face is too wide, change the face; shrinking the type is not the fix.
- If the network blocks the font download, `typeset` prints a WARN and uses the nearest bundled
  face (Instrument Serif / Inter Tight / Anton / Geist Mono). Tell the user, or choose bundled
  faces on purpose. The old presets (`pair=swiss|geist|editorial|classic|grotesk|techno|poster|condensed`)
  are offline fallbacks only.


## Legibility limits
- Hairline didones (Bodoni Moda, Libre Bodoni, Playfair at display size, Italiana, Poiret One) lose their thin strokes on a projector:
  a 4 turns into a 1. Use them only for one large word (60 pt+), never as the `head` of a deck with numbers, tables or card titles.
- Hairline script and blackletter faces: covers only.
