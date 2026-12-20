# Ideation — think like the art director, not the constraint-solver

**Version 5 scope:** the body of every deck is built from the Scene Library (`DESIGN.md`,
`references/kits.md`). Use this file for the **Creative Brief** (§1, every deck) and for the
**1–2 signature scenes** (hero object, verb rule, cinematic grammar, art-director review). Don't
use it to invent the motion of ordinary content slides. Kits do that better.

## Why decks went flat (read once, then never do it again)
An earlier version of this skill forced "≥ 3 NEW mechanics, never repeat a mechanic, never use a
recipe as-is". It produced decks where every slide had a different, half-tested gimmick, the hero
object was thin, and nothing *meant* anything. Variety was satisfied; design was lost.
Great motion decks work the other way round:

> **One strong idea, executed with craft, repeated with variation, paced like a film.**

So the new rules are about **meaning, depth, rhythm and polish**. Proven recipes are *welcome*
craft tools when they serve the idea; a motif that returns (changed) is a signature, not a failure.

## Contents
1. The Creative Brief (meaning before metaphor)
2. Finding the idea: the Cliché Ladder
3. The hero object (art-directed, not sketched)
4. The Verb Rule: motion must mean something
5. Cinematic grammar: camera, scale, depth, match cuts
6. Pacing: the tempo map
7. Three concepts to show the user
8. Slide budget (exact count)
9. Hero-first prototype
10. Art-director review (before delivery)
11. Calibration examples

---

## 1. The Creative Brief — write these 5 lines first
1. **Truth:** the one sentence this talk must leave in the audience's head. Not the topic, the
   *claim* ("Light carries data faster than electricity, but only if it stays inside the glass").
2. **Tension:** what pulls against that truth? (speed vs. loss, rights vs. duties, growth vs.
   limit). Tension is where motion comes from: things move because forces oppose.
3. **Feeling:** how should the room feel at the end? (awe, calm, urgency, pride). This decides
   speed, contrast and colour behaviour.
4. **Audience & stakes:** class presentation, investor pitch, assembly? Examiners reward clarity;
   investors reward confidence; a school assembly rewards delight.
5. **The theme's world:** reuse the chosen theme's world, motion character and image treatment
   (`themes.md`). The concept must look like it was born in that world.

## 2. Finding the idea: the Cliché Ladder
Your first idea is everyone's first idea (balance for rights, river for Pakistan, tree for
growth). Climb the ladder and **only pick from rungs 3–4**:

1. **Literal**: the thing itself (a photo of the topic).
2. **Associated**: the obvious symbol (scales, globe, bulb, tree, lock).
3. **Structural**: a metaphor that mirrors how the *argument works* (a signal that weakens with
   distance → fade/attenuation as the spine of a whole networking deck; a ledger that must
   balance; layers of sediment where each stratum is a chapter).
4. **Surprising but inevitable**: an unexpected world that fits the content so well it feels
   obvious once seen (cell biology told as a city at night with lit windows = cells; transmission
   media told as one lit filament continuing through different tubes).

Process: write 8 ideas fast → cross out every rung 1–2 idea → score the rest on
*fit to the Truth*, *can it be drawn with shapes/photos/text in PowerPoint*, *has the room seen it
before*. Keep three that are genuinely different in spine family.

Also write a **visual inventory** (15–25 drawable things from the topic) because the best
ideas are usually hiding in a prop you wrote down by accident.

## 3. The hero object — art-directed, not sketched
The hero object is the deck. It appears on (almost) every slide and evolves. Spend the build
effort here, not on novelty elsewhere.

A hero object has to pass the **four-layer test**:
1. **Silhouette**: recognisable as a flat black shape at thumbnail size.
2. **Material**: has a surface (glass, brass, paper, ink, light), made with gradients, rim
   light, hairline detail, not one flat fill. Use `scripts/craft.py` (`lit_sphere`, `slab`,
   `light_pool`, `rim_line`, `floor_shadow`, `atmosphere`).
3. **Light**: one light direction for the whole deck; shadows and highlights agree.
4. **Behaviour**: it has a *personality of motion* (heavy, snappy, floating, flickering) that
   never changes. A brass balance never bounces; a light pulse never lumbers.

Give it **states** (calm / loaded / split / merged / dimmed / enlarged). Most of your slides should
be the same hero in a different state, rather than a new gimmick.

## 4. The Verb Rule: motion must mean something
For every slide write the **verb of its content** and let that verb be the motion.

| content says… | motion that *is* that verb |
|---|---|
| compare / weigh | beam tilts, two forms grow unevenly, one dims |
| compound / grow | shapes scale along a curve, counters tick, density increases |
| filter / narrow | many things pass a gap and few remain; the frame closes in |
| connect | a line draws itself between two things, then a third joins |
| break down / decompose | the object splits into its parts that slide apart |
| layer / depend on | stack builds from the bottom, lower layers dim as upper ones arrive |
| cycle / repeat | ring rotates by one segment per keyframe |
| contrast before/after | split screen wipes; one half desaturates |
| zoom into detail | camera pushes in; surroundings scale up and fade |
| conclude / unify | scattered parts converge into the opening shape |

**Delete any move you cannot justify with a verb.** "It looks cool" is never a reason; a cool move
that says the content's verb is the whole point.

## 5. Cinematic grammar: how a designer composes a frame
- **Extreme scale contrast:** one thing huge (cropped by the edge), everything else tiny. Never
  five medium things.
- **Negative space:** at least 40 % of most frames is empty. Emptiness is what makes the one
  thing feel important.
- **Depth in three planes:** foreground (large, blurred/dark, moves most), middle (the hero),
  background (small, dim, moves least). Parallax = different travel per plane.
- **Composition:** hero on a third, a diagonal for energy, a horizon line for calm; avoid dead centre
  except on the opening and closing frames.
- **The camera is a character:** choose its logic once (push-in, orbit, tracking along a path,
  pull-back reveal, descent) and keep it for the whole deck. Section changes are camera moves,
  not cuts.
- **Match cut (the Morph superpower):** make one shape on slide N become a *different thing* on
  slide N+1 by similarity of form (a ring → a lens → a sun → a coin; a bar → a pipe → a horizon).
  Plan at least **two** match cuts: they are the moments people screenshot.
- **Anticipation → action → settle:** a move reads better when the previous keyframe prepares it
  (the object leans, dims, or the surroundings pull back first).
- **Light is a narrative device:** what is lit is what matters. Spotlight, rim light, glow on the
  single active element (accent colour only).
- **Texture makes it real:** subtle grain (backgrounds do this), hairlines, soft shadows, a hint of
  vignette. Flat vector with no texture reads as a template.

## 6. Pacing: the tempo map
Draw the deck as a line of energy before you storyboard. Mark each slide **Q** (quiet), **M**
(medium) or **L** (loud / signature moment).
- Open **Q → L** (establish the world, then the first wow by slide 2–3).
- Never two **L** in a row; after each **L** place a **Q** (the breath).
- One **L** every 5–8 slides; the biggest **L** at ~70–80 % of the deck; **Q** ending (resolution,
  not a bang).
- Alternate density: full-bleed image → dense content → single number → empty hero.
- Content slides (the explanation) are **M/Q**: the hero in a new state + one clean idea. They
  should be calmer than the moments around them; the contrast is what lets the loud ones land.

## 7. Three concepts to show the user
Each concept in a compact table: **name · logline (one sentence) · spine · hero object (with its
states) · camera · 3 signature moments (incl. one match cut) · tempo (Q/M/L sketch) · mood**.
Make them differ in *spine family* (e.g. physical instrument / spatial journey / typographic or
editorial). Add a **one-line "why this tells your Truth"** for each. If the user says "you
decide", pick the strongest and state it in one line.

## 8. Slide budget: hitting the requested count exactly
Every keyframe is a slide. Plan a "slides" column and make the total equal the request.

| part | typical slides |
|---|---|
| opening (title + reveal) | 2–3 |
| agenda / hub / navigation | 1–2 (+1 per return if hub-between-sections) |
| section opener | 1 each |
| content idea | 2–4 keyframes each |
| members / team | 2–5 (see `members.md`) |
| closing / thank you / Q&A | 1–2 |

- **30–40 slides:** add sections and content ideas; one mechanic should not stretch over more
  than ~5 keyframes before something changes (camera, scale, state).
- **8–12 slides:** fewer sections; merge the agenda into the opening; members on one rich slide.
- Verify with `check_deck.py deck.pptx --expect N`.

## 9. Hero-first prototype (new, mandatory)
Do **not** storyboard 20 slides and build them all blind. After the user picks a concept:
1. Build **only** the title keyframe + the first state change of the hero (3 slides) in
   `build.py`, with the real theme, real fonts and real image slots.
2. Render (`render.py`) and *look*. Ask the Art-director questions in §10 on those 3 slides.
3. Fix the hero (material, light, scale, composition) until those 3 slides look like a film
   poster. **Only then** build the rest, reusing the same hero code.
Reason: a mediocre hero poisons every slide that carries it; a great one makes simple slides
look expensive.

## 10. Art-director review (run on the contact sheet + 3 key slides)
Answer honestly; any "no" means fix it before delivering.
1. **Squint test:** blur your eyes (or view the 200 px thumbnail): is there one clear focal point
   per slide, and can you still tell the deck's hero?
2. **3-second test:** can someone say what the slide is about in 3 seconds without reading?
3. **Remove-one:** delete the least necessary element; if nothing is lost, delete it for real.
4. **Scale contrast:** is at least one thing on each slide very big or very small?
5. **Material & light:** do hero and cards have a light direction, depth and texture, or do
   they look like flat clip-art?
6. **Verb check:** does every motion say what its content says?
7. **Rhythm:** does the tempo map show breath after each loud moment?
8. **Match cuts:** at least two. Is the title slide unique to *this* topic?
9. **Consistency:** one camera logic, one light direction, one icon stroke, one grade for photos.
10. **Restraint:** accent < 5 %, ≤ 6-word headlines, ≤ 25 words of body, no decoration without a job.
If in doubt, ask: *Would a human art director put their name on this?*

## 11. Calibration examples (never reuse; they show the depth expected)

**"Transmission Media"** — Truth: *every medium is a trade between speed, cost and fragility.*
Cliché ladder: rung 2 = globe/cables. Chosen (rung 4): **one filament of light that keeps going**
— copper makes the filament flicker and fade (attenuation as visible dimming), fibre keeps it
razor-sharp inside a glass tube (total internal reflection = the pulse zig-zags and never leaks),
wireless releases it into expanding rings that thin out. Hero object: a lit filament with states
*steady / flickering / guided / radiating*. Camera: tracking shot along the filament.
Match cut: the filament's end cap becomes the sun-disc of the wireless rings. Tempo: Q (dark
screen, one point of light) → L (the filament ignites and runs through the title) → M, M, Q …
Members: ports along the cable, each lit when its name is called.

**"Human Rights and Obligations in Islam"** — rung 2 is a balance (everyone does it).
Rung 3: **a ledger / a contract — two columns that must meet**; rung 4: **a courtyard with two
arches whose shadows slide across the floor through the day** — rights are the light, duties the
shadow, and at noon they meet in a single line. Hero: the shadow, which changes length/angle per
section. Camera: slow tilt following the sun.

**"Climate change"** — rung 2: globe on fire. Rung 4: **a single page of graph paper that the
data slowly burns through** — the line draws, then the paper browns at the edges, curls, holes
open at 2 °C. Hero: the page itself with states pristine → marked → scorched.
