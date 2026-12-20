"""
Reference build #2 — template family, NOIR design system (18 slides).
  A  Logo bloom opening          tiny logo on near-white -> rings bloom -> logo becomes the anchor
  B  Anchor emblem + numbers     giant cropped emblem at the left edge, two-beat reveal, donut
  C  Orbit navigation            rotating orbit group, active node, titles rising in
  D  Morphing stage panel        one surface panel reshapes every slide (tab notch, pills)
  E  Flower motif closing        petal group blooms, rotates, parks half off-canvas
Run:  python3 demo_template_deck.py OUTDIR  -> OUTDIR/Morph_Template_Demo.pptx
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
from morphkit import *            # noqa
from backgrounds import glow_bg, logo_png  # noqa

OUT = sys.argv[1] if len(sys.argv) > 1 else "out2"
A = os.path.join(OUT, "assets"); os.makedirs(A, exist_ok=True)
T = PRESETS["noir"]
M = 112
DIM = mix(T["bg"], T["text"], 0.45)
RING_LINE = (T["line"], 1, 0.12)

LOGO = logo_png(os.path.join(A, "logo.png"), "N", bg=T["accent"], fg=T["on_accent"])
BG = glow_bg(os.path.join(A, "noir.jpg"), T, seed=4)
PH = [glow_bg(os.path.join(A, f"ph{i}.jpg"), T, seed=i + 3, w=1200, h=800, vignette=0.2,
              blobs=[(c, (0.65, 0.6), 0.9, 0.55), ("#3A3A3E", (0.2, 0.2), 0.7, 0.8)])
      for i, c in enumerate(["#D7FF3A", "#8A8A90", "#C8E83A", "#A0A0A6", "#D7FF3A"])]  # stand-in photos

prs = new_deck(T)

# ===================================================================== A  logo bloom (3 kf)
RINGS = [520, 420, 330, 250]
RFILL = [(T["text"], 0.025), (T["text"], 0.035), (T["text"], 0.045), (T["bg"], 1)]


def bloom(s, k):
    cx, cy = [(960, 540), (960, 540), (560, 540)][k]
    sc = [0.0, 1.0, 1.05][k]
    add_rings(s, "!!ring", cx, cy, [r * sc for r in RINGS], RFILL,
              lines=[(T["line"], 1, 0.14 if k else 0)])
    for j, a in enumerate([-60, 115]):
        px, py = orbit_point(cx, cy, 420 * max(sc, .3), a + 40 * k)
        add_shape(s, f"!!odot{j}", "circle", px - 7, py - 7, 14, 14, fill=(T["accent"], 1 if k else 0))
    d = [110, 260, 280][k]
    add_image(s, "!!logo", LOGO, cx - d / 2, cy - d / 2, d, d, alpha=0.5 if k == 0 else None)
    on = k == 2
    label(s, "!!t0", "Northwind — Pitch 2027", 1120 if on else 2300, 380, T, w=700, color=T["accent"])
    headline(s, "!!t1", "Reporting,\n*finally quiet.*", 1120 if on else 2300, 420, 760, 260, T, size=70)
    body(s, "!!t2", "One system for every number your team argues about.", 1120 if on else 2300, 700,
         640, 70, T, size=18)


a_slides = scene(prs, 3, bloom, durations=[1, 2.2, 1.6], bg=T["bg"], first="none")
set_bg(a_slides[0], "#F4F4F2")
notes(a_slides[0], "Start on near-white with a faded tiny logo; click to bloom.")

# ===================================================================== B  anchor emblem + numbers
CARDS = [("Problem 1", "Manual reporting eats 9 h a week"), ("Problem 2", "Data lives in six tools"),
         ("Problem 3", "Nobody trusts the numbers"), ("Problem 4", "Decisions wait for month-end")]


def anchor(s, k):
    sec = 0 if k < 2 else 1
    add_rings(s, "!!ring", -120, 560, [700, 560, 430, 330], RFILL, lines=[RING_LINE])
    e = add_image(s, "!!logo", LOGO, -240, 300, 520, 520)
    e.rotation = [0, 0, 18][k]
    big_number(s, "!!sec", ["01", "02"][sec], 330, 440, 300, 220, T, size=150)
    label(s, "!!kick", ["Problem", "Market"][sec], 340, 660, T, w=300, color=T["accent"])
    headline(s, "!!title", ["Four reasons *it hurts*", "A market *already moving*"][sec], 760, 150, 1050, 90,
             T, size=54)
    for i, (h, d) in enumerate(CARDS):
        x, y = 760 + (i % 2) * 540, 330 + (i // 2) * 290
        vis = sec == 0
        card(s, f"!!card{i}", x if vis else x + 1500, y, 510, 260, T)
        label(s, f"!!ch{i}", h, x + 36 if vis else 2400, y + 36, T, w=400, alpha=1 if k == 1 else 0)
        headline(s, f"!!cd{i}", d, x + 36 if vis else 2400, y + 130, 440, 100, T, size=28,
                 alpha=1 if k == 1 else 0)
    on = sec == 1
    dc = (1300, 620) if on else (2500, 620)
    add_path(s, "!!donut_bg", annular_sector(*dc, 230, 200, -90, 270), width=0, closed=True, fill="#242427")
    add_path(s, "!!donut", annular_sector(*dc, 230, 200, -90, -90 + 360 * 0.6), width=0, closed=True,
             fill=T["accent"])
    big_number(s, "!!dval", "60%", dc[0] - 170, dc[1] - 70, 340, 140, T, size=96, align="center")
    body(s, "!!dcap", "of mid-size firms still report in spreadsheets.", 1580 if on else 2400, 560, 260, 120,
         T, size=17)


scene(prs, 3, anchor, durations=[1.4, 0.8, 1.6], bg=BG, auto=[0],
      notes_list=["Beat A lands, then content arrives automatically.", "", "Emblem turns, number changes."])

# ===================================================================== C  orbit navigation
TOP = [("The story they\n*don't teach you.*", "Born from fear — not wonder."),
       ("Every failure\n*was a lesson.*", "The engineering rule: failure is data."),
       ("Technology you\n*use every day.*", "Born in a lab, now in your kitchen."),
       ("The next chapter\n*is already written.*", "Mars, 2040.")]
OC, R, STEP = (-380, 540), 820, 28


def orbit(s, k):
    parts = [add_shape(s, "orbit_box", "circle", OC[0] - R - 60, OC[1] - R - 60, 2 * R + 120, 2 * R + 120,
                       fill=None, line=None)]
    for j, rr in enumerate([R, R - 150, R - 300]):
        parts.append(add_shape(s, f"o_ring{j}", "circle", OC[0] - rr, OC[1] - rr, 2 * rr, 2 * rr,
                               fill=(T["text"], 0.02 + 0.015 * j), line=RING_LINE))
    for i in range(len(TOP)):
        px, py = orbit_point(*OC, R, i * STEP)
        parts.append(add_shape(s, f"o_node{i}", "circle", px - 14, py - 14, 28, 28, fill=T["accent"]))
    for j, a in enumerate([200, 250, 300]):
        px, py = orbit_point(*OC, R - 150, a)
        parts.append(add_shape(s, f"o_dot{j}", "circle", px - 5, py - 5, 10, 10, fill=T["text"]))
    g = group(s, "!!orbit", parts)
    g.rotation = -k * STEP
    ax, ay = orbit_point(*OC, R, 0)
    add_shape(s, "!!active", "circle", ax - 44, ay - 44, 88, 88, fill=None, line=(T["accent"], 1.5, .9))
    label(s, "!!anum", f"0{k + 1}", ax - 44, ay - 14, T, w=88, align="center", color=T["text"])
    label(s, "!!chap", f"Chapter 0{k + 1} / 04", 1010, 170, T, w=600, color=T["accent"])
    for i, (t, sub) in enumerate(TOP):
        off = i - k
        y = 230 + off * 1100
        headline(s, f"!!tt{i}", t, 1010, y, 860, 220, T, size=54)
        body(s, f"!!ts{i}", sub, 1010, y + 240, 860, 40, T, size=18)
        add_image(s, f"!!ti{i}", PH[i], 1010 + (0 if off == 0 else 300 * off), y + 320, 620, 380,
                  mask="round", alpha=1 if off == 0 else 0)


scene(prs, len(TOP), orbit, dur=1.6, bg=T["bg"])


# ===================================================================== D  morphing stage panel
def stage(s, k):
    cfg = [dict(x=520, y=220, w=880, h=640, r=40, notch=None, rot=-10),
           dict(x=200, y=150, w=1520, h=780, r=32, notch=None, rot=0),
           dict(x=150, y=120, w=1620, h=860, r=32, notch=(960, 520, 64), rot=0),
           dict(x=150, y=120, w=1620, h=860, r=32, notch=(960, 520, 64), rot=0),
           dict(x=150, y=150, w=1160, h=800, r=40, notch=None, rot=0)][k]
    pnl = add_panel(s, "!!panel", cfg["x"], cfg["y"], cfg["w"], cfg["h"], cfg["r"], cfg["notch"],
                    fill=T["surface"], line=(T["line"], 1, 0.10), shadow=(60, 20, 0.5))
    pnl.rotation = cfg["rot"]
    add_image(s, "!!logo", LOGO, [M, M, 2300, 2300, 2300][k], 56, 64, 64)
    in_tab = k in (2, 3)
    hx, hy, hw = [(2300, 210, 260), (280, 230, 260), (830, 136, 260), (830, 136, 260), (230, 220, 260)][k]
    pill(s, "!!pill", ["Mission", "Mission", "What we do", "What we do", "People"][k], hx, hy, hw, T,
         solid=not in_tab)
    on = k in (1, 4)
    headline(s, "!!h", "Research that changes\n*how people learn.*" if k == 1 else "The people\n*behind the labs.*",
             (280 if k == 1 else 230) if on else 2300, 340, 760 if k == 1 else 560, 240, T, size=48)
    body(s, "!!b", "Fourteen labs, one question: what makes knowledge stick?" if k == 1 else
         "Forty researchers from 19 countries.", (280 if k == 1 else 230) if on else 2300, 620, 540, 70, T)
    add_image(s, "!!photo", PH[1], [2300, 1080, 2300, 2300, 860][k], [220, 190, 220, 220, 210][k],
              [600, 600, 600, 600, 400][k], [640, 700, 640, 640, 680][k], mask="round")
    for i, (t, d) in enumerate([("Teach", "Courses in 40 countries"), ("Build", "Open-source tools"),
                                ("Share", "A free public library")]):
        x = 260 + i * 480
        show = in_tab
        card(s, f"!!c{i}", x, 330 if show else 1300, 440, 480, T, active=(i == 1), fill="#1E1E21" if i != 1 else None)
        ink = T["on_accent"] if i == 1 else T["text"]
        label(s, f"!!cn{i}", f"0{i + 1}", x + 36, (366 if show else 1336), T, w=200,
              color=T["on_accent"] if i == 1 else T["muted"], alpha=1 if k == 3 else 0)
        headline(s, f"!!ct{i}", t, x + 36, (650 if show else 1620), 360, 70, T, size=44, color=ink,
                 alpha=1 if k == 3 else 0)
        body(s, f"!!cd{i}", d, x + 36, (730 if show else 1700), 360, 40, T, size=16,
             color=T["on_accent"] if i == 1 else T["muted"], alpha=1 if k == 3 else 0)
    for i, t in enumerate(["Dr. Amina Raza", "Prof. Leo Hart", "Dr. Mei Chen", "Prof. Omar Saleh"]):
        y = 200 + i * 170
        hairline(s, f"!!sl{i}", 1370 if k == 4 else 2300, y, 440, T)
        headline(s, f"!!sp{i}", t, 1370 if k == 4 else 2300, y + 30, 460, 50, T, size=26)
        label(s, f"!!sr{i}", ["Cognition", "Learning design", "Data", "Policy"][i], 1370 if k == 4 else 2300,
              y + 90, T, w=440)


scene(prs, 5, stage, durations=[1.2, 1.4, 1.3, 0.8, 1.4], bg=BG, auto=[2],
      notes_list=["Panel tilts in.", "Split layout.", "Panel grows a tab (auto-continues).",
                  "Cards fill in.", "Side layout."])


# ===================================================================== E  flower closing
def flower(s, cx, cy, sc, rot):
    pet = []
    for i in range(12):
        L, Wd = 300 * sc, 110 * sc
        px, py = orbit_point(cx, cy, L * 0.55, i * 30 - 90)
        p = add_shape(s, f"pet{i}", "circle", px - Wd / 2, py - L / 2, Wd, L,
                      fill=(T["text"], 0.06), line=(T["line"], 1, 0.22))
        p.rotation = i * 30
        pet.append(p)
    pet.append(add_shape(s, "core", "circle", cx - 70 * sc, cy - 70 * sc, 140 * sc, 140 * sc, fill=T["accent"]))
    g = group(s, "!!flower", pet)
    g.rotation = rot


def closing(s, k):
    flower(s, *[(960, 540, 0.25, 0), (960, 540, 1.25, 60), (60, 540, 1.7, 150)][k])
    on = k == 2
    label(s, "!!k", "Thank you", 760 if on else 2300, 360, T, w=700, color=T["accent"])
    headline(s, "!!thx", "Let's make\n*reporting quiet.*", 760 if on else 2300, 400, 1100, 260, T, size=72)
    label(s, "!!mail", "hello@northwind.studio  —  +92 300 0000000", 760 if on else 2300, 700, T, w=900)


scene(prs, 3, closing, durations=[1.2, 1.8, 1.6], bg=T["bg"], auto=[0])

out = os.path.join(OUT, "Morph_Template_Demo.pptx")
prs.save(out)
print("saved", out)
