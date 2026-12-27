# Colour system: choose, distribute, check

Colour does two jobs on a slide: it sets a mood in the first second, and it tells the eye where to go. Decide both on purpose.

## 1. Choose the signal by feeling, then find its object
| signal | usually feels | helps | careful |
|---|---|---|---|
| red | energy, urgency, appetite | food, sport, alerts, campaigns | reads as loss or danger beside finance and health figures |
| orange | warm, friendly, active | youth, creativity, travel, offers | can feel cheap on luxury or legal topics |
| yellow | optimism, attention | learning, safety, highlights | never as text on a light canvas |
| green | growth, balance, safety | nature, health, money, sustainability | weak contrast with red for colour-blind viewers |
| teal | clarity, care, precision | medicine, science, services | looks clinical when the talk is emotional |
| blue | trust, calm, logic | technology, education, banking | the default everywhere: give it an unusual partner |
| purple | imagination, prestige | psychology, innovation, beauty | tiring when it fills large areas |
| pink | care, play, boldness | lifestyle, culture, fashion, awareness | needs a sober neutral in formal rooms |
| neutral | elegance, silence | luxury, architecture, editorial | needs one strong shape or photo per slide |

These associations are tendencies, not laws, and they change with culture (white is festive in one place and mourning in another; green
carries religious meaning for many audiences). The topic wins over the table. After choosing the hue family, take the exact shade from an
object of the topic (`references/themes.md`).

## 2. Distribute it: about 60 / 30 / 10
| share | role | theme key | on a slide |
|---|---|---|---|
| ~60 % | neutral | `bg`, `text`, `muted` | canvas, body text |
| ~30 % | support | `surface`, `accent2`, paper tints | cards, panels, second series, finished steps |
| ~10 % | signal | `accent` | the active card, the key number, one word in the title |

- One signal per slide. When two things shout, neither is heard: put the second in `accent2`.
- Posters, dividers and `color-blocks` may flip the shares for one beat; the next slide returns to calm.
- Give `accent2` a real value (`accent2=#...`); derived ones are safe but dull. A good partner sits 90 to 180 degrees away in hue, or is the same hue
  much quieter.
- Meaning stays fixed through the deck: if orange is "our proposal" on slide 4, it is not "the problem" on slide 9.

## 3. Check
- Text on its background: 4.5:1 or better (`check_deck` and `topic_themes.py check` measure it). Yellow and lime are never text on light canvases.
- Never by colour alone: pair it with a number, icon, position or word, because some viewers do not separate red from green.
- Look at the contact sheet from two metres away: the eye should land on the same kind of thing on every slide.
