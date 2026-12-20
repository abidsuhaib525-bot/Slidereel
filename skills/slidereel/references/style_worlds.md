# Style worlds (51 morph styles, distilled)

A catalogue of **visual worlds** to borrow from when designing themes (`themes.md`), choosing the deck's
scene layer (`ambient`) and inventing signature scenes. Each row gives a mood, a palette seed
(bg / fg / accent where known), the signature gestures, and the ambient set that fits best.

Distilled from the OfficeCLI morph-ppt style library (Apache-2.0, see `NOTICE.md`). It was learned
from, not copied: **borrow the idea (palette logic, signature gesture, choreography), never coordinates.**
Then still design the canvas, accent and type from the *topic's* world. A style row is a starting
mood, not a theme.

How to use:
1. Pick 2–3 rows whose mood fits the topic, and pick from different families (dark / light / warm /
   vivid / bw / mixed).
2. Keep each row's **signature gesture** as an idea for the scene layer or a signature scene.
3. Re-derive the colours from the topic's world. Palette seeds are only a starting hint.

## Signature gestures worth stealing (and where they live in this skill)
| gesture | what it does | use here |
|---|---|---|
| geometric scene actors re-compose every slide | 6–8 abstract shapes (blocks, bars, dots, rings) persist and rearrange | `"ambient": "blocks" / "lines" / "rings"` |
| fluid light spots | big soft ellipses drift, overlap, change size | `"ambient": "orbs"` |
| planet + orbit + stars | one glowing sphere travels, halo ring follows, stars twinkle | `"ambient": "orbit"` |
| diagonal industrial cut | long thin strips rotate 20–60° and slide | `"ambient": "slashes"` |
| spotlight stage | a light pool moves to wherever the content is | `"ambient": "spotlight"` |
| colour blocks re-tile the page | the layout itself is the geometry | `block-reflow` kit |
| duotone split | two big panels change their split 50/50 → 70/30 → 30/70 | `block-reflow` (variant swiss), or a custom scene |
| ghost numbers | 200 pt numerals at 5–10 % opacity behind content | `big_number(..., color=mix(bg, text, .08))` in a custom scene |
| chromatic aberration | the same title three times in cyan/pink/white, offset; the offset morphs to 0 | custom signature scene (three `headline`s, offsets → 0) |
| text fading into the background | gradient text fill from text colour to background | `add_text(..., gradient=…)` |
| candy stripes | 6 full-width bars slide and stretch | custom scene / `ambient: blocks` |
| ray fan / starburst | rotated thin rects radiate from a point; rotate the group | custom scene with `group().rotation` |
| soft-edge aurora | layered ellipses with soft edges | `ambient: orbs` + `craft.atmosphere` |
| 3D model as protagonist | orbit, tilt and zoom a real .glb | `model-orbit` kit (`references/models3d.md`) |

## The 51 worlds
| style | mood | palette seed | signature gestures | ambient |
|---|---|---|---|---|
| `bw--brutalist-raw` | Rebellious, rough, impactful, raw | #FFFFFF #000000 #FF0000 | Thick borders; Solid color blocks; Red accents; Thick lines | blocks |
| `bw--mono-line` | Calm, restrained, professional | — | Ultra-thin rectangles simulate lines; Small ellipses as decorative dots; Abundant whitespace; Morph animation | lines |
| `bw--swiss-bauhaus` | Rational, rigorous, classic, restrained | — | Classic Swiss/Bauhaus design — strict geometric grid; Large color blocks dramatically reorganize on each page; Thin lines (bar) create grid/ruler lines; Small squares (do | blocks |
| `bw--swiss-system` | Clean, systematic, bold, Swiss design | #FFFFFF #000000 #FF0000 | S1; S2; S3 | blocks |
| `dark--architectural-plan` | Professional, structured, architectural | — | Pages divided into dark areas and light panel areas, simulat; Left-right content panel alternating layout (left content/ri; Top navigation bar + numbering system (01, 02. | lines |
| `dark--aurora-softedge` | Aurora-like, dreamy, artistic, mysterious | — | Layered soft-edge ellipses (outer = larger softedge, inner =; Soft-edge formula; Aurora color palette; Graduated blur creates depth | orbs |
| `dark--blueprint-grid` | Precise, professional, engineering-oriented | — | Use rect to draw evenly spaced horizontal/vertical grid line; Use ellipse as positioning marker points, suggesting key nod; All shapes use low transparency overlay to mai | lines |
| `dark--circle-digital` | Modern, dark-cool, digital | — | Extensive use of circles (ellipse) as image placeholders and; Multi-layer dark gray cards stacked to create dark mode hier; Neon lime as the only bright color, used for C | rings |
| `dark--cosmic-neon` | Sci-fi, mysterious, futuristic, neon | #050510 #8A2BE2 #00FFFF | Dual neon glow orbs (purple + cyan) as main decorative eleme; Star decorations with varying opacity for depth; Donut ring accent element for cosmic feel; Neon-highlighted | orbs |
| `dark--cyber-future` | Futuristic, cyberpunk, immersive, sci-fi | #0B0C10 #66FCF1 #45A29E | Glowing orb as main scene element; Dark card backgrounds for content grouping; Electric cyan accent for highlights and data; Clean geometric scene actors (lines, dots, fr | rings |
| `dark--diagonal-cut` | Rugged, powerful, industrial, bold | #1A1A1A #FF6600 #FFFFFF | Diagonal rectangles; Cut lines; Circle decorations; Morph choreography | slashes |
| `dark--editorial-story` | Professional, narrative, literary, premium, medi | #FFFFFF #2C3E50 #E74C3C | Deep blue-gray with red emphasis color scheme; Magazine grid layout; Image-text side-by-side design; Decorative quotation mark elements | lines |
| `dark--investor-pitch` | Professional, trustworthy, stable, progressive | #1A1A2E #16213E #0F3460 | Deep blue professional tone; Red emphasis on key data; Data visualization charts; Geometric line decoration | lines |
| `dark--liquid-flow` | Flowing, dreamy, premium, avant-garde | #0F0F2D #6C63FF #48E5C2 | Fluid light spots; Liquid flow effect; Morph choreography; Characteristics | orbs |
| `dark--luxury-minimal` | Luxurious, minimalist, sophisticated, premium | #111111 #FFFFFF #D4AF37 | Ultra-minimalist with single gold line decoration; Ghost mechanism with opacity=0 for hidden actors; Black canvas with white typography + gold accents; Numbered pillar la | lines |
| `dark--midnight-blueprint` | Sophisticated, professional, premium, architectu | #080B2A #181B55 #131650 | Ghost numbers; TextFill fade; Asymmetric corner glows; Thin accent lines | lines |
| `dark--neon-productivity` | Energetic, modern, productivity-focused, vibrant | #0B0F1A #2BE4A8 #FFB020 | Blob-shaped scene actors for organic feel; Multi-neon color accents (green, orange, blue, pink); Slab and chip decorative elements; 7-slide comprehensive structure with t | orbs |
| `dark--obsidian-amber` | Premium, sophisticated, mysterious, powerful | — | Huge ghost percentage numbers; TextFill gradient (white → amber); Amber corner glows; White cards floating on black | orbs |
| `dark--premium-navy` | Authoritative, refined, premium, trustworthy | — | Gold fine line separators; Semi-transparent frames; Gold dot accents; High contrast on dark background | lines |
| `dark--sage-grain` | Organic, sophisticated, grounded, artisanal | #1E2720 #FFFFFF #D9B88F | Grain noise texture; Sparkle cross element; Extreme bold titles; White card panels | spotlight |
| `dark--space-odyssey` | Cosmic, inspiring, epic, exploratory | #0A0E27 #1E3A5F #4A5FFF | Planetary sphere as main scene actor; Orbital ring line decoration for cosmic context; Star decorations (star5 preset) with varying sizes and opaci; Extensive ghost mecha | orbit |
| `dark--spotlight-stage` | Dramatic, focused, theatrical | — | Spotlights implemented using large ellipses, shifting 15cm+ ; Use ellipse for light spots and halos, rect for stage elemen; Multiple ellipse layers overlay to simulate ha | spotlight |
| `dark--velvet-rose` | Luxurious, elegant, sophisticated, refined | — | Ghost large letterforms; Thin arc shapes as elegant decoration; GOLD textFill fade (partially vanishes into dark bg); Split warm/cool panels | rings |
| `light--bold-type` | Bold, modern, dynamic, editorial | — | Giant Text as Scene Actor; Red Line System; Black Thin Lines; Red Dots | lines |
| `light--firmwise-saas` | Clean, efficient, modern, trustworthy | #EFF2F7 #7B3FF2 #FFFFFF | Chamfered-corner cards (cut top-right corner); 3-column stat layout; Clean minimal spacing; Electric purple as accent color | lines |
| `light--fluid-gradient` | Fluid, modern, tech-forward, dynamic | — | Gradient backgrounds; Rotated thin rects (ray fan); Dot-grid halftone; Orbital ring decoration | rings |
| `light--glassmorphism-vc` | Modern, premium, sophisticated, trustworthy | — | Glassmorphism cards (semi-transparent roundRect); 3D gradient spheres; Stacked sphere clusters; Bar charts with gradient bars | orbs |
| `light--isometric-clean` | Clean, modern, technological | — | Diamond shapes simulate isometric perspective block top face; Blocks arranged in grid pattern, forming isometric spatial s; Restrained color scheme (only blue-gray), main | lines |
| `light--minimal-corporate` | Professional, concise, clear, sophisticated, sta | #FFFFFF #E8EEF4 #1E3A5F | Pure white background with generous whitespace; Dark blue and gold professional color scheme; Simple line decorations; Geometric block accents | lines |
| `light--minimal-product` | Professional, modern, minimalist, premium, techn | #FAFAFA #2D3436 #00B894 | Light gray background with dark gray primary color and green; Centered focus layout; Minimal whitespace design; Thin line decorations | lines |
| `light--project-proposal` | Professional, trustworthy, efficient, rigorous | #E8EEF4 #1E3A5F #D4A84B | Light gray-blue with dark blue and gold professional color s; Professional document layout; Information card display; Data visualization charts | lines |
| `light--spring-launch` | Fresh, natural, vibrant, energetic, hopeful | #E8F5E9 #4CAF50 #8BC34A | Light green gradient with tender green and yellow-green colo; Natural curve layout; Petal decorative elements; Four-leaf clover arrangement | orbs |
| `light--training-interactive` | Learning, interactive, progressive, energetic, f | #FFF9E6 #FF6B6B #4ECDC4 | Light yellow eye-friendly background; Interactive Q&A elements; Progress bar indicators; Card-style module layout | blocks |
| `light--watercolor-wash` | Soft, poetic, artistic | — | All decorative shapes are ellipses, no rectangles used, main; All color blocks have extremely low opacity (0.06-0.12), sim; Multiple overlapping ellipses produce natural  | orbs |
| `mixed--bauhaus-blocks` | Bold, modernist, geometric, artistic, confident | #F0EBE0 #1D5C38 #F4C040 | Flat color mosaic; 3 stacked circles with progressive opacity (0.90 → 0.70 → 0.; Vertical bar cluster (0.5cm width bars in alternating colors | blocks |
| `mixed--chromatic-aberration` | Futuristic, glitch aesthetic, high-tech, edgy, c | #050814 #0A1030 #00F5E4 | Triple-layer text; Animated aberration; Ghost text as actors; Minimal decoration | lines |
| `mixed--duotone-split` | Bold, architectural feel, high-end, minimalist | #FFFFFF #2D3436 #E17055 | Dual-panel split; White divider line; Split proportion changes; Morph choreography | blocks |
| `mixed--spectral-grid` | Vibrant, energetic, innovative, experimental | — | !!prism actor (diagonal gradient panel) rotates + reshapes e; Gradient ray-fan; Mosaic tile patterns; Bullseye ring elements | slashes |
| `vivid--bauhaus-electric` | Bold, energetic, geometric, electric | — | !!blockA (blue) + !!blockB (lime) twin-shape morph; Parallelogram geometry; Asterisk 8-pointed star accent; Raw geometric forms | blocks |
| `vivid--candy-stripe` | Joyful, lively, festive, rainbow | #FFFFFF #FF5252 #FF7B39 | Full-width rainbow stripes; Vertical sliding; Stretch variation; Opacity adjustment | blocks |
| `vivid--energy-neon` | Energetic, modern, impactful, editorial | #E8E8E8 #00FF41 #111111 | Large neon green rect blocks as morph actors; Condensed bold typography for impact; Multi-column text layouts; Asymmetric block positioning that morphs across slides | orbs |
| `vivid--pink-editorial` | Contemporary, editorial, sophisticated, data-dri | #160B33 #7B2D52 #C85080 | Massive editorial numbers; Gradient overlays; Simulated grain; Morph actors | lines |
| `vivid--playful-marketing` | Youthful, energetic, enthusiastic, creative, bol | #FFFFFF #FF6B6B #FFE66D | Coral orange, bright yellow, mint green color clash; Large color block assembly layout; Diagonal division design; Dynamic lively layout | orbs |
| `warm--bloom-academy` | Playful, educational, organic, friendly | — | Layer 0 (deepest); Layer 1 (mid); Layer 2 (foreground) | orbs |
| `warm--brand-refresh` | Warm, fashionable, colorful, modern | — | Block mosaic layout — blocks form different grid patterns on; Photos embedded within block grid; Classic split layout; Morph transitions smoothly slide and scale blocks | blocks |
| `warm--coral-culture` | Warm, cultural, human-centered, dynamic | — | Horizontal gradient BG (blue → coral); Vertical bar cluster (abstract skyline); Circle ring elements; Hard contrast between adjacent slides | rings |
| `warm--earth-organic` | Warm, sincere, natural, storytelling | — | Organic shapes; Semi-transparent layering; Morph animation; Slide 3 card design | orbs |
| `warm--monument-editorial` | Monumental, editorial, refined, typographic | — | !!block (terracotta rect) shape-shifts; Pure typography, no gradients; Monumental scale text; Minimal color palette | lines |
| `warm--playful-organic` | Warm, playful, organic, friendly | #FFF8E7 #3D3B3C #FF8A65 | Blob-shaped main scene actor; Multi-color dot accents (orange, yellow); Teal line decoration; Triangle and star geometric accents | orbs |
| `warm--sunset-mosaic` | Professional, warm, grounded, data-driven | — | Rect mosaic partition; Gradient ellipse as hero visual (!!sun actor travels across ; Data blocks with percentage displays; Warm sunset gradient (sky blue → orange) | orbit |
| `warm--vital-bloom` | Organic, vibrant, healthy, energetic | — | Starburst (fan of rotated thin rects); Large organic blob ellipses; Halftone corner dots; Stacked ellipses for blob depth | orbs |
