"""
Style board: the same 3 slides (cover, stats, agenda) in every preset.
Use it to let the user pick a look before building, and as a reference for the
design primitives (headline / label / body / big_number / card / hairline / pill).
Run:  python3 style_board.py OUTDIR [preset ...]   -> OUTDIR/Style_Board.pptx
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
from morphkit import *              # noqa
from backgrounds import glow_bg, paper_bg  # noqa

OUT = sys.argv[1] if len(sys.argv) > 1 else "board"
names = sys.argv[2:] or list(PRESETS)
os.makedirs(OUT, exist_ok=True)
M = 112
prs = new_deck(PRESETS[names[0]])

for n in names:
    T = PRESETS[n]
    bgp = os.path.join(OUT, f"bg_{n}.jpg")
    (glow_bg if T["dark"] else paper_bg)(bgp, T, seed=5)

    # ---- cover
    s = blank_slide(prs, bgp)
    label(s, "!!brand", "Northwind", M, 72, T, color=T["text"], size=13)
    label(s, "!!meta", "Strategy 2027 — Board review", 1920 - M - 700, 72, T, align="right")
    headline(s, "!!h", "Busywork,\n*automated.*", M, 250, 1500, 480, T, size=124, line_spacing=0.92)
    body(s, "!!b", "How a 40-person team replaced 9 hours of weekly reporting with one quiet system.",
         M, 800, 1000, 90, T, size=19)
    pill(s, "!!cta", "Start →", 1920 - M - 200, 800, 200, T)
    hairline(s, "!!hl", M, 980, 1920 - 2 * M, T)
    label(s, "!!f1", "01 / 12", M, 1000, T)
    label(s, "!!f2", n, 1920 - M - 400, 1000, T, w=400, align="right")
    notes(s, f"Preset: {n}")

    # ---- stats
    s = blank_slide(prs, bgp)
    label(s, "!!brand", "Northwind", M, 72, T, color=T["text"], size=13)
    label(s, "!!k", "03 — Numbers", M, 180, T, color=T["accent"] if T["dark"] else T["accent"])
    headline(s, "!!h", "The year in *three* figures", M, 250, 1400, 120, T, size=60)
    gap = 24
    w = (1920 - 2 * M - 2 * gap) / 3
    data = [("€84M", "Revenue", "Up 31% year on year."), ("212", "Enterprise clients", "Net retention 128%."),
            ("4.8", "Operator rating", "Across 1,900 reviews.")]
    for i, (num, lab, d) in enumerate(data):
        x = M + i * (w + gap)
        act = i == 0
        card(s, f"!!c{i}", x, 440, w, 480, T, active=act)
        ink = T["on_accent"] if act else T["text"]
        sub = T["on_accent"] if act else T["muted"]
        label(s, f"!!cl{i}", lab, x + 44, 480, T, w=w - 88, color=sub)
        big_number(s, f"!!cn{i}", num, x + 36, 580, w - 60, 200, T, size=104, color=ink)
        body(s, f"!!cd{i}", d, x + 44, 830, w - 88, 60, T, size=16, color=sub)

    # ---- agenda
    s = blank_slide(prs, bgp)
    label(s, "!!brand", "Northwind", M, 72, T, color=T["text"], size=13)
    headline(s, "!!h", "What's\n*inside*", M, 200, 640, 260, T, size=80)
    body(s, "!!b", "Four chapters, about twenty minutes.\nClick any row to jump.", M, 470, 560, 80, T)
    items = ["Momentum", "Roadmap", "Numbers", "Next step"]
    for i, it in enumerate(items):
        y = 300 + i * 150
        hairline(s, f"!!r{i}", 860, y, 1920 - M - 860, T)
        label(s, f"!!rn{i}", f"0{i + 1}", 860, y + 52, T, color=T["accent"] if i == 1 else T["muted"])
        headline(s, f"!!rt{i}", it, 960, y + 30, 700, 90, T, size=48,
                 color=T["text"] if i == 1 else mix(T["bg"], T["text"], 0.55))
        label(s, f"!!rm{i}", f"{4 + i * 2} min", 1920 - M - 200, y + 52, T, w=200, align="right")
    hairline(s, "!!r4", 860, 900, 1920 - M - 860, T)

out = os.path.join(OUT, "Style_Board.pptx")
prs.save(out)
print("saved", out)
