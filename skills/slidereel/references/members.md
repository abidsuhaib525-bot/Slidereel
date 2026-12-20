# Members / team / group slides

University and school decks almost always need a "Group members" or "Presented by" slide,
and the audience looks at it closely: it's their names. Make it a designed moment that grows
out of the deck's concept, not a generic grid.

## Inputs to collect (in the intake)
- Names exactly as the user writes them, in their order. Optional extras: roll numbers, roles,
  photos, a supervisor/teacher, group name, course code.
- Don't invent roles, mark a leader, or add photos of real people unless the user supplies them.
  Keep spellings exactly as given, including Urdu/Arabic names in their script if they write them
  that way. In that case use `Noto Nastaliq Urdu` / `Amiri` for those runs.

## Pick a form by count
| members | forms that work |
|---|---|
| 1–3 | large name cards with one-by-one spotlight; big display names on a full-bleed photo |
| 4–8 | row / arc / ring with a reveal per name (2–4 slides), pockets, badges, orbit seats |
| 9–16 | grid that assembles, two counter-moving marquee rows, constellation, a seating plan |
| 17+ | credits roll (vertical carousel over 2–3 keyframes), wall of names, alphabetical index |

Slides: usually 1 + ceil(n / 4) keyframes, but follow the slide budget.

## Derive it from the concept (examples; invent your own)
| deck spine | members idea |
|---|---|
| journey / river / road | stops along the route, each labelled with a member |
| balance / scale | each name is a weight placed on the beam until it levels |
| network / circuit | nodes light up and connect, a name on each node |
| space / orbit | planets on orbits, name labels follow them in |
| book / manuscript | names written on pages that turn (byChar text morph) |
| machine / gears | each gear tooth carries a name as the gear turns |
| stage / theatre | spotlight sweeps across the stage, names appear in the light |
| city / map | pins drop on a map, one per member |
| geometry / pattern | each member completes one point of a star or tile pattern |
| tech / code | names typed into a terminal line by line (mono, byChar) |

More motion vocabulary for names:
- cards pulled out of pockets
- flip cards: width → 0 on kf A, the name side grows back on kf B
- ID badges dropping on lanyards (a line grows)
- polaroids dropping in and tilting
- ticket stubs
- puzzle pieces assembling
- scoreboard flips
- typewriter credits
- conveyor belt

## Without photos
Use initials avatars: a circle (`surface` or `accent`) with the initials in the display font,
made with `add_shape(..., "circle")` + `add_text(...)`, or `images.avatar_png()`. You can also
use a consistent line icon (`find_icons("user")`), or the member's number in the display face.
Never use stock photos as if they were the members.

## Typography and layout
- Names ≥ 24 pt, ideally in the deck's display or headline face; roll numbers / roles as
  `label()` (mono, 12–14 pt).
- Keep the order the user gave. Align to the grid, and give every name the same weight unless
  the user asks otherwise.
- Supervisor / teacher: separated by a hairline, introduced with a label ("Supervised by").
- Check spelling against the user's message before delivering. A misspelled name is the worst
  bug in a student deck.
