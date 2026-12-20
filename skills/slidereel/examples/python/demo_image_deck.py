"""
Reference build #3 — IMAGE-LED deck (Emerald theme), built from the techniques in the user's
own decks + the image pipeline (ImagePlan -> search / generate / ask -> prepare -> place).

  A  Curtain reveal            two wave panels part to reveal the hero photo
  B  Hero -> banner + tabs     hero photo shrinks into a top banner; tab bar with sliding
                               indicator; each tab = text left, photo right (photo carousel)
  C  Knockout word             the word is CUT OUT of a solid layer over a photo; next keyframe
                               zooms through the letter I into the photo (user's class-project deck technique)
  D  PART wheel + photo bgs    frosted dial (useBgFill) rotates 90° per part, every part has
                               its own full-bleed photo, content rises from below
  E  Glass pill windows        pills cut through a solid layer to the photo behind
  F  Hexagon photo collage     honeycomb of photo tiles, then one tile takes the spotlight
  G  Closing                   knockout "Shukriya" over a landscape

Run:  python3 demo_image_deck.py OUTDIR [IMAGES_DIR]
IMAGES_DIR holds files named after the slots (hero.jpg, map.png …). Missing ones become
labelled placeholders, and OUTDIR/images/IMAGE_PLAN.md lists prompts for all slots.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
from morphkit import *               # noqa
from images import ImagePlan  # noqa
from backgrounds import blurred      # noqa

OUT = sys.argv[1] if len(sys.argv) > 1 else "out3"
SRC = sys.argv[2] if len(sys.argv) > 2 else None
os.makedirs(OUT, exist_ok=True)
T = PRESETS["emerald"]
M = 112
DIM = mix(T["bg"], T["text"], 0.45)

# ------------------------------------------------------------------ 1. image plan
plan = ImagePlan(os.path.join(OUT, "images"), theme=T, style="photo",
                 topic="Incredible Pakistan — culture, history and landscapes")
S = plan.slot
S("hero", "Badshahi Mosque in Lahore at sunset, wide symmetrical view across the courtyard, warm sky",
  "16:9", 1, "full-bleed cover + top banner", focus=(0.5, 0.55))
S("map", "antique paper map of Pakistan and its neighbours, close-up, warm light", "3:2", 4, "Geography tab")
S("truck", "colourful hand-painted Pakistani truck art on a mountain road", "3:2", 5, "Culture tab")
S("food", "Pakistani food spread: chicken karahi, biryani, naan and kebabs on a table, top-down", "3:2", 6,
  "Cuisine tab")
S("markhor", "markhor wild goat with spiral horns standing on a rocky Himalayan slope", "3:2", 7,
  "Wildlife tab", focus=(0.55, 0.5))
S("flag", "the national flag of Pakistan waving against a clear sky", "3:2", 8, "Nation tab")
S("hunza", "Karakoram Highway winding through Hunza valley, snow peaks, summer", "16:9", 10,
  "full-bleed PART 01 background", focus=(0.6, 0.5))
S("port", "Karachi container port with cranes and cargo ships, city skyline behind", "16:9", 11,
  "full-bleed PART 02 background")
S("badshahi_day", "Badshahi Mosque, Lahore, red sandstone facade and minarets at golden hour", "16:9", 12,
  "full-bleed PART 03 background")
S("faisal", "Faisal Mosque in Islamabad at dusk with lights, Margalla hills behind", "16:9", 13,
  "full-bleed PART 04 background")
S("night", "Badshahi Mosque illuminated at night, domes glowing", "16:9", 14, "seen through glass pills")
plan.write()
if SRC:                                           # demo: the 'found' images live in SRC
    for sid in plan.slots:
        for ext in (".jpg", ".jpeg", ".png", ".gif", ".webp"):
            if os.path.exists(os.path.join(SRC, sid + ext)) and not plan.found(sid):
                shutil.copy(os.path.join(SRC, sid + ext), os.path.join(plan.folder, sid + ext))
IMG = {sid: plan.get(sid) for sid in plan.slots}          # prepared real images or placeholders
F = {sid: plan.focus(sid) for sid in plan.slots}
GL = {}                                                   # blurred copies for frosted glass
for sid in ("hero", "hunza", "port", "badshahi_day", "faisal"):
    GL[sid] = blurred(IMG[sid], os.path.join(plan.folder, "_prep", f"{sid}_glass.jpg"), radius=60, darken=0.35)

prs = new_deck(T)


def brand(s, color=None):
    label(s, "!!brand", "Pakistan Studies", M, 64, T, color=color or T["text"], size=13)


# ================================================================== A  curtain reveal (2)
def wave(side, open_):
    """Wave panel points. side=-1 left panel, +1 right panel."""
    import math
    pts = []
    for i in range(25):
        y = -40 + i * (1160 / 24)
        x = 960 + 70 * math.sin(i / 24 * math.pi * 2.2) * side
        pts.append((x, y))
    edge = -60 if side < 0 else 1980
    shift = (-1300 if side < 0 else 1300) if open_ else 0
    pts = [(x + shift, y) for x, y in pts]
    return pts + [(edge + shift, 1120), (edge + shift, -40)]


def curtain(s, k):
    add_image(s, "!!hero", IMG["hero"], 0, 0, 1920, 1080, focus=F["hero"])
    add_shape(s, "!!scrim", "rect", 0, 0, 1920, 1080,
              fill={"linear": 90, "stops": [(0, T["bg"], .15), (.55, T["bg"], .25), (1, T["bg"], .92)]})
    label(s, "!!k", "Pakistan Studies — 2027", M, 700 if k else 760, T, color=T["accent"], alpha=1 if k else 0)
    headline(s, "!!title", "Incredible *Pakistan*", M, 740 if k else 800, 1750, 200, T, size=104,
             alpha=1 if k else 0)
    body(s, "!!sub", "Culture, history and landscapes of a country of 240 million.", M, 930, 900, 60, T,
         size=20, alpha=1 if k else 0)
    for side, nm, col in ((-1, "!!curtL", T["surface"]), (1, "!!curtR", T["bg"])):
        c = add_path(s, nm, wave(side, k == 1), width=0, closed=True, fill=col)
        add_path(s, nm + "line", wave(side, k == 1)[:25], width=2, color=T["accent"], alpha=.8)
    if k == 0:
        label(s, "!!press", "Click to open", 0, 520, T, w=1920, align="center", color=T["text"])


a = scene(prs, 2, curtain, durations=[1, 2.2], bg=T["bg"], first="fade")

# ================================================================== B  banner + tabs (1 + 5)
TABS = [("Geography", "map", "From the *sea* to K2.",
         "The Arabian Sea in the south, K2 — at 8,611 m the second-highest mountain on Earth — in the north."),
        ("Culture", "truck", "A gallery *on wheels.*",
         "Truck art turns lorries into hand-painted folk art: flowers, poetry and portraits on every panel."),
        ("Cuisine", "food", "Food that *tells stories.*",
         "Karahi, biryani and nihari carry Mughal, Persian and Central Asian influences."),
        ("Wildlife", "markhor", "The spiral-horned *markhor.*",
         "The national animal, a wild goat of the high mountains of the north."),
        ("Nation", "flag", "Founded *14 August 1947.*",
         "Green for the Muslim majority, white for religious minorities; crescent and star for progress and light.")]
TW = (1920 - 2 * M) / len(TABS)


def tabs(s, k):
    # k = -1 : hero state (banner = full screen, tabs off), 0.. = active tab
    hero = k < 0
    add_image(s, "!!hero", IMG["hero"], 0, 0, 1920, 1080 if hero else 300, focus=F["hero"])
    add_shape(s, "!!scrim", "rect", 0, 0, 1920, 1080 if hero else 300,
              fill={"linear": 90, "stops": [(0, T["bg"], .15), (.55, T["bg"], .25), (1, T["bg"], .92)]})
    label(s, "!!k", "Pakistan Studies — 2027", M, 700 if hero else 120, T, color=T["accent"])
    headline(s, "!!title", "Incredible *Pakistan*", M, 740 if hero else 150, 1750, 200, T,
             size=104 if hero else 56)
    body(s, "!!sub", "Culture, history and landscapes of a country of 240 million.", M, 930 if hero else 2300,
         900, 60, T, size=20)
    ty = 300 if not hero else 1200
    hairline(s, "!!tline", M, ty + 82, 1920 - 2 * M, T)
    for i, (name, sid, h, b) in enumerate(TABS):
        x = M + i * TW
        label(s, f"!!tab{i}", f"0{i + 1}  {name}", x, ty + 34, T, w=TW - 10,
              color=T["text"] if i == k else T["muted"], size=13)
    add_shape(s, "!!ind", "rect", M + max(k, 0) * TW, ty + 78, TW - 24, 4, fill=T["accent"])
    for i, (name, sid, h, b) in enumerate(TABS):
        on = i == k
        x = 112 if on else (2300 if i > k else 112)
        label(s, f"!!ck{i}", f"0{i + 1} — {name}", x, 470, T, color=T["accent"], alpha=1 if on else 0)
        headline(s, f"!!ch{i}", h, x, 510, 760, 220, T, size=60, alpha=1 if on else 0)
        body(s, f"!!cb{i}", b, x, 740, 680, 120, T, size=19, alpha=1 if on else 0)
        px = 960 if on else (2300 if i > k else 960)
        add_image(s, f"!!ti{i}", IMG[sid], px, 440, 848, 560, mask="round", radius=24, focus=F[sid],
                  alpha=1 if on else 0)
    if not hero:
        label(s, "!!pg", f"{k + 1:02d} / {len(TABS):02d}", 1920 - M - 200, 1020, T, w=200, align="right")


b = scene(prs, len(TABS), tabs, durations=[1.8] + [1.3] * (len(TABS) - 1), bg=T["bg"])
notes(b[0], "The hero photo shrinks into the banner and the tab bar slides in (same names as the curtain slide).")


# ================================================================== C  knockout word -> fly through (2)
def word(s, k):
    add_image(s, "!!wphoto", IMG["badshahi_day"], 0, 0, 1920, 1080, focus=F["badshahi_day"])
    add_knockout(s, "!!word", "HERITAGE", size=190, fill=T["bg"], center=(960, 520),
                 zoom=3.5 if k else 1, zoom_letter=4, alpha=0 if k else None)   # grows through 'I' + fades
    brand(s, color=T["text"])
    label(s, "!!k", "Chapter two", 0, 330, T, w=1920, align="center", color=T["accent"], alpha=0 if k else 1)
    body(s, "!!sub", "Four places that explain a country.", 0, 700, 1920, 50, T, size=20, align="center",
         alpha=0 if k else 1)


scene(prs, 2, word, durations=[1.2, 1.6], bg=T["bg"])

# ================================================================== D  PART wheel (4)
PARTS = [("hunza", "Tourism", "Roads to the *roof of the world.*",
          "The Karakoram Highway climbs to Khunjerab Pass at 4,693 m, one of the highest paved border crossings."),
         ("port", "Economy", "A coast built *for trade.*",
          "Karachi is the country's largest city and its main seaport, the gateway for most of its trade."),
         ("badshahi_day", "Architecture", "Mughal grandeur *in Lahore.*",
          "Badshahi Mosque was completed in 1673 under Emperor Aurangzeb, in red sandstone and white marble."),
         ("faisal", "Faith", "A modern *landmark.*",
          "Faisal Mosque in Islamabad, completed in 1986, takes its form from a Bedouin tent.")]
DC, DR = (-180, 540), 760


def part(s, k):
    sid = PARTS[k][0]
    add_image(s, "!!pbg", IMG[sid], -40, -22, 2000, 1124, focus=F[sid])
    add_shape(s, "!!pscrim", "rect", 0, 0, 1920, 1080,
              fill={"linear": 0, "stops": [(0, T["bg"], .05), (.45, T["bg"], .35), (1, T["bg"], .9)]})
    parts = [add_shape(s, "dial", "circle", DC[0] - DR, DC[1] - DR, 2 * DR, 2 * DR, fill=None,
                       line=(T["line"], 1.5, .45))]
    parts[0]._element.set("useBgFill", "1")           # frosted: shows the blurred slide background
    for j in range(4):
        a = j * 90
        px, py = orbit_point(*DC, DR - 150, a)
        t = add_text(s, f"pl{j}", f"PART 0{j + 1}", px - 160, py - 30, 320, 60, size=26, font=T["mono"],
                     color=T["text"], align="center", anchor="middle", spacing=4, wrap=False)
        t.rotation = a                                # reads horizontally when it reaches 3 o'clock
        x1, y1 = orbit_point(*DC, DR - 300, a + 45)
        x2, y2 = orbit_point(*DC, DR, a + 45)
        parts.append(add_line(s, f"sep{j}", x1, y1, x2, y2, width=1, color=T["line"], alpha=.35))
        parts.append(t)
    g = group(s, "!!dial", parts)
    g.rotation = -90 * k
    hub = add_shape(s, "!!hub", "circle", DC[0] - 260, DC[1] - 260, 520, 520, fill=None, line=(T["accent"], 1.5, .9))
    hub._element.set("useBgFill", "1")
    brand(s)
    for i, (sid2, name, h, b) in enumerate(PARTS):
        off = i - k
        y = 300 + off * 1100
        label(s, f"!!pk{i}", f"Part 0{i + 1} — {name}", 1000, y, T, color=T["accent"], w=800)
        headline(s, f"!!ph{i}", h, 1000, y + 40, 820, 240, T, size=64)
        body(s, f"!!pb{i}", b, 1000, y + 300, 720, 120, T, size=19, color=T["text"])


for k in range(len(PARTS)):
    s = blank_slide(prs, GL[PARTS[k][0]])
    part(s, k)
    set_morph(s, 1.6)

# ================================================================== E  glass pill windows (2)
PILLS = [(1170, 300, 600), (1290, 200, 800), (1410, 330, 540), (1530, 240, 720), (1650, 380, 460)]


def pills(s, k):
    add_shape(s, "!!cover", "rect", 0, 0, 1920, 1080, fill=T["bg"])
    for i, (x, y, h) in enumerate(PILLS):
        hh = h if k else 20
        yy = y if k else 540
        p = add_shape(s, f"!!pill{i}", "pill", x, yy, 96, hh, fill=None, line=(T["line"], 1, .2))
        p._element.set("useBgFill", "1")              # window to the photo (slide background)
    brand(s)
    label(s, "!!k", "Lahore", M, 330, T, color=T["accent"])
    headline(s, "!!h", "The city *that never sleeps.*", M, 370, 900, 240, T, size=72)
    body(s, "!!b", "Food streets, Mughal monuments and late-night chai — Lahore is the cultural heart of Punjab.",
         M, 640, 760, 100, T, size=20)


e = scene(prs, 2, pills, durations=[1.2, 1.8], bg=IMG["night"], auto=[0])

# ================================================================== F  hexagon collage (2)
HEX = ["hero", "markhor", "food", "truck", "hunza", "faisal", "port"]
HW, HH = 330, 286


def hexes(s, k):
    brand(s)
    label(s, "!!k", "At a glance", M, 330, T, color=T["accent"])
    headline(s, "!!h", "Seven *postcards.*", M, 370, 600, 200, T, size=72)
    body(s, "!!b", "One country, seven very different pictures.", M, 640, 520, 80, T)
    cx, cy = 1300, 540
    pos = [(0, 0), (0, -1), (0.75, -.5), (0.75, .5), (0, 1), (-.75, .5), (-.75, -.5)]
    for i, (sid, (dx, dy)) in enumerate(zip(HEX, pos)):
        big = (k == 1 and i == 0)
        w = HW * (2.0 if big else 1)
        h = HH * (2.0 if big else 1)
        x = cx + dx * HW * 1.06 * (1.5 if k == 1 and i else 1) - w / 2
        y = cy + dy * HH * 1.06 * (1.5 if k == 1 and i else 1) - h / 2
        add_image_shape(s, f"!!hx{i}", IMG[sid], "hex", x, y, w, h, focus=F[sid],
                        line=(T["accent"], 2, .9) if big else (T["bg"], 4))


scene(prs, 2, hexes, durations=[1.4, 1.6], bg=T["bg"])


# ================================================================== G  closing (1)
def close(s, k):
    add_image(s, "!!cphoto", IMG["hunza"], 0, 0, 1920, 1080, focus=F["hunza"])
    add_knockout(s, "!!cword", "SHUKRIYA", size=168, fill=T["bg"], center=(960, 500))
    label(s, "!!k", "Thank you — questions welcome", 0, 720, T, w=1920, align="center", color=T["accent"])


scene(prs, 1, close, bg=T["bg"])

out = os.path.join(OUT, "Incredible_Pakistan_Image_Demo.pptx")
prs.save(out)
print("saved", out)
for line in plan.report():
    print("  ", line)
