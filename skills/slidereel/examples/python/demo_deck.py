"""
Reference build #1 — cinematic family, NOIR design system (20 slides).
  parallax title (4 image layers + headline behind the ridge)
  agenda HUB with frosted-glass cards (clickable, waterfall reveal, visited state)
  dive-into-card section openers (the clicked card grows into the next slide)
  gauge with rotating needle + word carousel
  path infographic with a walker and fly-in step list
  spotlight cards (one expands, others collapse)
  closing push-in with word-by-word Morph
Run:  python3 demo_deck.py OUTDIR       -> OUTDIR/Aurora_Morph_Demo.pptx
Every text element uses the design primitives (headline / label / body / big_number / card /
hairline / pill) so the type rules stay consistent. Copy patterns, swap copy.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
from morphkit import *            # noqa
from backgrounds import glow_bg, blurred, parallax_layers  # noqa
import cv2
import numpy as np

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
A = os.path.join(OUT, "assets"); os.makedirs(A, exist_ok=True)

T = PRESETS["noir"]
M = 112                                   # outer margin (px)
DIM = mix(T["bg"], T["text"], 0.45)       # dimmed ink

# ------------------------------------------------------------------ assets
# mountains in neutral greys, the accent only as a faint glow in the sky
parallax_layers(A, dict(T, accent="#4A4A4E", accent2=T["accent"]), seed=11)
LAY = [os.path.join(A, f) for f in ("layer4_sky.png", "layer3_far.png", "layer2_mid.png", "layer1_front.png")]
LNAME = ["!!sky", "!!far", "!!mid", "!!front"]
comp = cv2.imread(LAY[0]).astype(np.float32)
for p in LAY[1:]:
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32)
    a = im[..., 3:4] / 255
    comp = comp * (1 - a) + im[..., :3] * a
comp = cv2.resize(comp.astype(np.uint8)[108:108 + 1080, 192:192 + 1920], (1920, 1080))
cv2.imwrite(os.path.join(A, "hub_sharp.jpg"), comp)
blurred(os.path.join(A, "hub_sharp.jpg"), os.path.join(A, "hub_glass.jpg"), radius=70, darken=0.45)
glow_bg(os.path.join(A, "noir.jpg"), T, seed=4)

prs = new_deck(T)


# ------------------------------------------------------------------ shared drawing
def layers(s, scale=(1, 1, 1, 1), dx=(0, 0, 0, 0), dy=(0, 0, 0, 0), alpha=None, title=None):
    for i, (p, n) in enumerate(zip(LAY, LNAME)):
        w, h = 2304 * scale[i], 1296 * scale[i]
        add_image(s, n, p, 960 + dx[i] - w / 2, 540 + dy[i] - h / 2, w, h, alpha=alpha)
        if i == 1 and title:
            title(s)


def zoom_layers(s, bx, by, Z=2.2, alpha=0.0):
    cx, cy = bx + (960 - bx) * Z, by + (540 - by) * Z
    layers(s, (Z,) * 4, (cx - 960,) * 4, (cy - 540,) * 4, alpha=alpha)


SECT = [("Momentum", "Three pillars", "4 min"), ("Roadmap", "Four steps", "6 min"),
        ("Numbers", "The year in figures", "5 min"), ("Next step", "What we need", "2 min")]
CW, CH, CG, CY = 380, 250, 24, 700
CX = [(1920 - 4 * CW - 3 * CG) / 2 + i * (CW + CG) for i in range(4)]


def hub_cards(s, visited=(), dive=None):
    """Agenda cards. dive=i -> camera-dive frame: card i becomes the full slide,
    the others are pushed outward and fade."""
    for i, (t, sub, dur) in enumerate(SECT):
        x, y = CX[i], CY
        if dive is None:
            add_glass(s, f"!!card{i}", "round", x, y, CW, CH, radius=20,
                      line=(T["accent"], 1.5, .9) if i in visited else (T["line"], 1, .16), shadow=None)
            label(s, f"!!cn{i}", f"0{i + 1}" + ("  ✓" if i in visited else ""), x + 32, y + 30, T,
                  w=200, color=T["accent"] if i in visited else T["muted"])
            label(s, f"!!cd{i}", dur, x + CW - 232, y + 30, T, w=200, align="right")
            headline(s, f"!!ct{i}", t, x + 32, y + 118, CW - 64, 60, T, size=30,
                     color=DIM if i in visited else T["text"])
            body(s, f"!!cs{i}", sub, x + 32, y + 180, CW - 64, 40, T, size=15)
        else:
            tx = CX[dive] + CW / 2
            Z = 4.0
            if i == dive:
                add_shape(s, f"!!card{i}", "round", -40, -40, 2000, 1160, radius=0,
                          fill=(T["bg"], 0.0), line=(T["line"], 1, 0.0))
                xx, yy = M, 150
            else:
                cx = tx + (x + CW / 2 - tx) * Z
                add_shape(s, f"!!card{i}", "round", cx - CW * Z / 2, CY - 300, CW * Z, CH * Z, radius=40,
                          fill=None, line=(T["line"], 1, 0.0))
                xx, yy = cx - 200, CY + 200
            label(s, f"!!cn{i}", f"0{i + 1}", xx, yy, T, w=200, alpha=0)
            label(s, f"!!cd{i}", dur, xx + 300, yy, T, w=200, alpha=0)
            headline(s, f"!!ct{i}", t, xx, yy + 90, 900, 100, T, size=70, alpha=0)
            body(s, f"!!cs{i}", sub, xx, yy + 200, 900, 40, T, size=20, alpha=0)


def brand(s):
    label(s, "!!brand", "Aurora", M, 72, T, color=T["text"], size=13)


def header(s, kicker, title):
    label(s, "!!kicker", kicker, M, 160, T, color=T["accent"])
    headline(s, "!!htitle", title, M, 200, 1300, 100, T, size=58)


def home(s):
    return pill(s, "!!home", "← Agenda", 1920 - M - 200, 1080 - 72 - 52, 200, T, solid=False, size=12)


hubs, firsts = [], []

# ================================================================== 1-2  TITLE (parallax)
def title_kf(s, k):
    def big_title(s):
        headline(s, "!!brand", "Aurora", 0, 210 if k else 1250, 1920, 420, T, size=280, align="center",
                 line_spacing=1.0)
    if k == 0:
        layers(s, (1.06, 1.14, 1.26, 1.42), (40, 70, 120, 190), (10, 25, 50, 90), title=big_title)
    else:
        layers(s, title=big_title)
    label(s, "!!label", "Strategy 2027 — Project brief", 0, 170, T, w=1920, align="center",
          color=T["text"], alpha=1 if k else 0)
    label(s, "!!hint", "Press → to begin", 0, 1080 - 96, T, w=1920, align="center", alpha=1 if k else 0)


title_slides = scene(prs, 2, title_kf, dur=3.0, bg=T["bg"], first="none",
                     notes_list=["Opening frame — the camera starts close.",
                                 "Morph 3 s: front layer moves most, sky least = parallax."])
set_fade(title_slides[0], 1.0)


# ================================================================== HUB
def hub_slide(visited):
    s = blank_slide(prs, os.path.join(A, "hub_glass.jpg"))
    layers(s)
    add_shape(s, "!!shade", "rect", 0, 0, 1920, 1080,
              fill={"linear": 90, "stops": [(0, T["bg"], 0.75), (0.6, T["bg"], 0.35), (1, T["bg"], 0.55)]})
    brand(s)
    label(s, "!!kicker", "Agenda", M, 160, T, color=T["accent"])
    headline(s, "!!htitle", "Four chapters,\n*twenty minutes.*", M, 200, 1200, 260, T, size=72)
    hub_cards(s, visited)
    set_morph(s, 1.6)
    add_waterfall(s, [sh for sh in s.shapes if sh.name.startswith("!!card")], step=0.1, dur=0.45, start_delay=0.1)
    notes(s, "Hub: click any card to dive in; every chapter ends with ← Agenda.")
    hubs.append(s)
    return s


# ================================================================== SECTION 01  gauge
GC = (960, 700); RO, RI = 330, 236
SEG = [(-178, -122), (-118, -62), (-58, -2)]
WORDS = ["Trust", "Speed", "Scale"]
STAT = ["99.98%", "3.2×", "41"]
STAT_L = ["Uptime across all regions", "Faster delivery than 2025", "New markets this year"]


def gauge_kf(s, k):
    if k == 0:
        zoom_layers(s, CX[0] + CW / 2, CY); hub_cards(s, dive=0)
        add_shape(s, "!!shade", "rect", 0, 0, 1920, 1080, fill=(T["bg"], 0.0))
    brand(s)
    header(s, "01 — Momentum", "Three pillars, *one engine.*")
    for i, (a0, a1) in enumerate(SEG):
        on = i == k
        add_path(s, f"!!seg{i}", annular_sector(*GC, RO, RI, a0, a1), width=0, closed=True,
                 fill=T["accent"] if on else "#242427", glow=(T["accent"], 30, .25) if on else None)
        am = math.radians((a0 + a1) / 2)
        label(s, f"!!segn{i}", f"0{i + 1}", GC[0] + 283 * math.cos(am) - 40, GC[1] + 283 * math.sin(am) - 14,
              T, w=80, align="center", color=T["on_accent"] if on else T["muted"])
    nd = add_shape(s, "!!needle", "round", GC[0] - 4, GC[1] - 210, 8, 420, radius=4,
                   fill={"linear": 90, "stops": [(0, T["text"]), (0.5, T["text"]),
                                                (0.5, T["text"], 0), (1, T["text"], 0)]})
    nd.rotation = [-60, 0, 60][k]
    add_shape(s, "!!pivot", "circle", GC[0] - 56, GC[1] - 56, 112, 112, fill=T["surface"],
              line=(T["line"], 1, .14))
    for i, w in enumerate(WORDS):
        off = i - k
        headline(s, f"!!word{i}", w, 560, GC[1] + 90 + off * 70, 800, 70, T, size=40, align="center",
                 color=T["text"] if off == 0 else mix(T["bg"], T["text"], .28), alpha=1 if abs(off) < 2 else 0)
    big_number(s, "!!stat", STAT[k], 1920 - M - 560, 360, 560, 200, T, size=120, align="right")
    label(s, "!!statl", STAT_L[k], 1920 - M - 560, 580, T, w=560, align="right")
    home(s)


s1 = scene(prs, 3, gauge_kf, dur=1.4, bg=os.path.join(A, "noir.jpg"))
firsts.append(s1[0])

# ================================================================== SECTION 02  path
P = [(200, 1010), (900, 860), (430, 710), (1130, 560), (660, 410)]
STEPS = [("Discover", "Interviews with 40 grid operators"), ("Prototype", "Pilot in two substations"),
         ("Certify", "Safety & EU grid compliance"), ("Launch", "Rollout across 12 regions")]


def path_kf(s, k):
    if k == 0:
        zoom_layers(s, CX[1] + CW / 2, CY); hub_cards(s, dive=1)
    brand(s)
    header(s, "02 — Roadmap", "Four steps *to launch.*")
    for i in range(3, -1, -1):
        (x0, y0), (x1, y1) = P[i], P[i + 1]
        add_path(s, f"!!wall{i}", [(x0, y0), (x1, y1), (x1, y1 + 230), (x0, y0 + 230)], width=0, closed=True,
                 fill={"linear": 90, "stops": [(0, "#2C2C30"), (1, T["bg"])]})
    add_path(s, "!!path", P, width=14, color=T["bg"])
    done = P[:k + 1]
    add_path(s, "!!trail", done if len(done) > 1 else [P[0], (P[0][0] + 1, P[0][1])], width=4,
             color=T["accent"])
    wx, wy = P[k]
    add_shape(s, "!!ring", "circle", wx - 34, wy - 34, 68, 68, fill=None, line=(T["accent"], 1.5, .5))
    add_shape(s, "!!walker", "circle", wx - 12, wy - 12, 24, 24, fill=T["accent"])
    for i, (t, d) in enumerate(STEPS):
        state = "future" if i + 1 > k else ("now" if i + 1 == k else "done")
        x = 1380 if state != "future" else 2300
        y = 380 + i * 150
        hairline(s, f"!!sl{i}", x, y - 24, 420, T)
        label(s, f"!!sn{i}", f"0{i + 1}", x, y, T, w=80, color=T["accent"] if state == "now" else T["muted"])
        headline(s, f"!!st{i}", t, x + 70, y - 8, 360, 50, T, size=30,
                 color=T["text"] if state == "now" else DIM)
        body(s, f"!!sd{i}", d, x + 70, y + 44, 360, 40, T, size=15,
             color=T["muted"] if state == "now" else mix(T["bg"], T["muted"], .5))
    home(s)


s2 = scene(prs, 5, path_kf, dur=1.3, bg=os.path.join(A, "noir.jpg"),
           notes_list=["Dive into Roadmap.", "Step 1", "Step 2", "Step 3", "Step 4 — summit."])
firsts.append(s2[0])

# ================================================================== SECTION 03  spotlight cards
CARDS = [("€84M", "Revenue", "Up 31% year on year, driven by the two new regions."),
         ("212", "Enterprise clients", "Net retention of 128% — clients grow with us."),
         ("4.8", "Operator rating", "Average across 1,900 field-engineer reviews.")]


def cards_kf(s, k):
    if k == 0:
        zoom_layers(s, CX[2] + CW / 2, CY); hub_cards(s, dive=2)
    brand(s)
    header(s, "03 — Numbers", "The year in *three* figures")
    total, gap, narrow, h, top = 1920 - 2 * M, 24, 300, 500, 380
    wide = total - 2 * narrow - 2 * gap
    x = M
    for i, (num, lab, desc) in enumerate(CARDS):
        act = (i == k - 1)
        w = (total - 2 * gap) / 3 if k == 0 else (wide if act else narrow)
        y = top + (900 if k == 0 else 0)
        card(s, f"!!sc{i}", x, y, w, h, T, active=act)
        ink = T["on_accent"] if act else T["text"]
        sub = T["on_accent"] if act else T["muted"]
        label(s, f"!!sl{i}", lab, x + 40, y + 40, T, w=w - 80, color=sub)
        big_number(s, f"!!sn{i}", num, x + 32, y + (110 if act else 300), w - 64, 220, T,
                   size=150 if act else 64, color=ink)
        body(s, f"!!sd{i}", desc, x + 40, y + h - 90, max(w - 80, 200), 60, T, size=17, color=sub,
             alpha=1 if act else 0)
        x += w + gap
    home(s)


s3 = scene(prs, 4, cards_kf, dur=1.2, bg=os.path.join(A, "noir.jpg"))
set_morph(s3[0], 1.2, advance_after=0)   # pass-through frame: continue automatically
firsts.append(s3[0])


# ================================================================== SECTION 04  closing
def close_kf(s, k):
    Z = [2.2, 2.6][k]
    bx, by = CX[3] + CW / 2, CY
    cx, cy = bx + (960 - bx) * Z, by + (540 - by) * Z
    layers(s, (Z,) * 4, (cx - 960 - 40 * k, cx - 960 - 70 * k, cx - 960 - 110 * k, cx - 960 - 170 * k),
           (cy - 540,) * 4)
    if k == 0:
        hub_cards(s, dive=3)
    add_shape(s, "!!shade", "rect", 0, 0, 1920, 1080, fill=(T["bg"], 0.55))
    brand(s)
    label(s, "!!kicker", "04 — Next step", 0, 290 if k else 400, T, w=1920, align="center", color=T["accent"])
    headline(s, "!!htitle", "Let's *build* it.", 0, 380 if k else 440, 1920, 300, T, size=150 if k else 70,
             align="center")
    pill(s, "!!cta", "Kick-off — March 2027", 960 - 210, 720 if k else 860, 420, T)
    home(s)


s4 = scene(prs, 2, close_kf, durations=[1.6, 3.0], bg=T["bg"])
set_morph(s4[1], 3.0, option="byWord")
firsts.append(s4[0])

# ------------------------------------------------------------------ hubs + ordering + links
hub_slide([]); hub_slide([0]); hub_slide([0, 1]); hub_slide([0, 1, 2])
sldIdLst = prs.slides._sldIdLst
ids = list(sldIdLst)
i = 2
sec = []
for n in (len(s1), len(s2), len(s3), len(s4)):
    sec.append(ids[i:i + n]); i += n
hub_ids = ids[i:i + 4]
order = ids[:2] + [hub_ids[0]] + sec[0] + [hub_ids[1]] + sec[1] + [hub_ids[2]] + sec[2] + [hub_ids[3]] + sec[3]
for el in ids:
    sldIdLst.remove(el)
for el in order:
    sldIdLst.append(el)

for h in hubs:
    for sh in h.shapes:
        if sh.name.startswith("!!card"):
            link_to_slide(sh, firsts[int(sh.name[-1])])
for si, sl in enumerate([s1, s2, s3, s4]):
    for s in sl:
        btn = [sh for sh in s.shapes if sh.name == "!!home"][0]
        link_to_slide(btn, hubs[min(si + 1, 3)])

out = os.path.join(OUT, "Aurora_Morph_Demo.pptx")
prs.save(out)
print("saved", out)
