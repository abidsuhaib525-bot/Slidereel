"""
library_kits.py — kits distilled from the OfficeCLI morph-ppt / morph-ppt-3d skills (Apache-2.0, see NOTICE.md):
camera language for 3D models, and the Swiss/Bauhaus "geometry is the layout" reflow. Rebuilt for morphkit.
"""
from __future__ import annotations

import os

from kits import kit
from morphkit import add_shape, body, display, headline, label, mix, scene, big_number


def _model_path(ctx, m):
    if not m:
        raise ValueError("model-orbit needs data.model: a .glb path, an image-plan slot, or a Khronos sample name")
    p = ctx.img(m)
    if p and os.path.exists(p):
        return p
    if os.path.exists(m):
        return m
    from model3d import fetch_sample
    return fetch_sample(m)


# pattern: (model x, y, w, h, text side) — px on 1920×1080; text side: L/R/top/bottom/over
PATTERNS = {
    "C": (600, 20, 720, 720, "bottom"),        # centred hero, title below
    "E": (10, -230, 1900, 1540, "over"),       # backdrop close-up, text over a scrim
    "A": (1000, 150, 820, 820, "L"),           # model right, content left
    "F": (1060, -130, 1250, 1250, "L"),        # bleed off the right edge
    "D": (1440, 600, 400, 400, "L"),           # small corner, content dominant
    "B": (100, 220, 600, 600, "R"),            # model left, content right
    "C2": (580, -20, 760, 760, "bottom"),      # closing establishing shot (≥1.5× B's area)
}
SEQ = ["C", "E", "A", "F", "D", "B", "C2"]
SEQ_CHARACTER = ["C", "A", "B", "D", "A", "B", "C2"]   # animals/characters: never crop the model
ROTX = {"C": 8, "E": 5, "A": 0, "F": -15, "D": 10, "B": 25, "C2": 5}


@kit("model-orbit", "hero", "1 + number of shots (shots 2-6)",
     data="model (.glb path | slot | Khronos sample e.g. 'DamagedHelmet'), title, kicker?, sub?, "
          "shots: [{kicker?, title, body}], character? (true for animals/people: no cropping)",
     variants=("cinematic", "calm"), source="OfficeCLI morph-ppt-3d camera language",
     summary="A real 3D model is the protagonist: each slide the camera orbits (roty +30…90°), tilts and zooms "
             "— centred hero, close-up backdrop, side profiles, bleed, small corner — while the text follows.")
def model_orbit(ctx, d, variant):
    T, M = ctx.T, ctx.M
    from model3d import add_model3d
    glb = _model_path(ctx, d.get("model"))
    shots = d.get("shots", [])[:6]
    seq = (SEQ_CHARACTER if d.get("character") else SEQ)
    frames = [seq[0]] + [seq[1 + i % (len(seq) - 1)] for i in range(len(shots))]
    if len(frames) > 2 and frames[-1] != "C2":
        frames[-1] = "C2" if frames[-2] != "C2" else frames[-1]
    step = 45 if variant == "calm" else 60
    rot0 = 30

    def text_box(side):
        return {"L": (M, 300, 820), "R": (1000, 300, 800), "bottom": (260, 790, 1400),
                "over": (260, 380, 1400)}[side]

    def draw(s, k):
        f = frames[k]
        mx, my, mw, mh, side = PATTERNS[f]
        if side == "over":
            add_shape(s, "!!mo-scrim", "rect", 0, 300, 1920, 520,
                      fill={"linear": 90, "stops": [(0, T["bg"], 0), (0.5, T["bg"], .78), (1, T["bg"], 0)]})
        else:
            add_shape(s, "!!mo-scrim", "rect", 0, 300, 1920, 520, fill=(T["bg"], 0))
        add_model3d(s, "!!model", glb, mx, my, mw, mh, rotx=ROTX[f], roty=(rot0 + step * k) % 360, rotz=0)
        # cover text
        cov = k == 0
        tx, ty, tw = text_box("bottom")
        label(s, "!!mo-k0", d.get("kicker", ""), tx, ty - 10 if cov else ty + 1100, T, w=tw, align="center",
              color=T["accent"])
        headline(s, "!!mo-t0", d.get("title", ""), tx, ty + 30 if cov else ty + 1100, tw, 150, T, size=84,
                 align="center")
        body(s, "!!mo-s0", d.get("sub", ""), tx, ty + 190 if cov else ty + 1100, tw, 60, T, size=20,
             align="center", color=T["text"])
        for i, sh in enumerate(shots):
            on = k == i + 1
            fx = frames[i + 1]
            bx, by, bw = text_box(PATTERNS[fx][4])
            low = PATTERNS[fx][4] == "bottom"           # under the model: compact stack that fits the canvas
            dt, db, th, bh = (30, 160, 120, 90) if low else (40, 260, 200, 200)
            off = 0 if on else (1100 if i + 1 > k else -1100)
            al = "center" if PATTERNS[fx][4] in ("bottom", "over") else "left"
            label(s, f"!!mo-k{i + 1}", sh.get("kicker") or f"{i + 1:02d}", bx, by + off, T, w=bw, align=al,
                  color=T["accent"])
            headline(s, f"!!mo-t{i + 1}", sh["title"], bx, by + dt + off, bw, th, T, size=60, align=al)
            body(s, f"!!mo-b{i + 1}", sh.get("body", ""), bx, by + db + off, min(bw, 760) if al == "left" else bw,
                 bh, T, size=19, align=al, color=T["text"])
        ctx.furniture(s)

    return scene(ctx.prs, len(frames), draw, durations=[1.2] + [2.0] * len(shots), bg=ctx.tex("model"),
                 first="fade", tag="model-orbit")


# --------------------------------------------------------------------------------------------------
# Swiss / Bauhaus block reflow: the colour blocks ARE the layout; each statement re-tiles the canvas.
TILES = [  # (block1 rect, block2 rect, bar rect, text rect) in px
    ((0, 0, 760, 1080), (760, 820, 1160, 260), (760, 790, 1160, 14), (880, 200, 920, 560)),
    ((0, 0, 1920, 330), (1460, 330, 460, 750), (0, 330, 1460, 14), (112, 420, 1240, 560)),
    ((1240, 0, 680, 1080), (820, 0, 420, 300), (0, 300, 1240, 10), (112, 380, 1060, 600)),
    ((0, 760, 1920, 320), (0, 0, 300, 760), (300, 0, 10, 760), (400, 120, 1400, 600)),
    ((1500, 0, 420, 1080), (0, 860, 1500, 220), (0, 846, 1500, 14), (112, 140, 1300, 660)),
]


@kit("block-reflow", "content", "number of statements (2-5)",
     data="statements: [{kicker?, title, body?, number?}]", variants=("swiss", "bauhaus"),
     source="OfficeCLI style library: bw--swiss-bauhaus / mixed--bauhaus-blocks",
     summary="Big flat colour blocks re-tile the canvas for every statement — the column becomes a band, the "
             "band a square — and the statement always lands in the free field. Poster-grade, no photos needed.")
def block_reflow(ctx, d, variant):
    T, M = ctx.T, ctx.M
    st = d["statements"][:5]
    n = len(st)
    _TW_MIN = min(t[3][2] for t in TILES)
    c1, c2 = T["accent"], mix(T["accent"], T["text"], 0.55)

    def draw(s, k):
        b1, b2, bar, tr = TILES[k % len(TILES)]
        add_shape(s, "!!br-b1", "rect", *b1, fill=c1)
        add_shape(s, "!!br-b2", "rect", *b2, fill=(c2, .9))
        add_shape(s, "!!br-bar", "rect", *bar, fill=T["text"])
        if variant == "bauhaus":
            cx = b1[0] + b1[2] / 2
            cy = b1[1] + b1[3] / 2
            r = min(b1[2], b1[3]) * 0.5
            add_shape(s, "!!br-circ", "circle", cx - r / 2, cy - r / 2, r, r, fill=(T["bg"], .9))
            q = min(b2[2], b2[3]) * 0.6
            add_shape(s, "!!br-ring", "circle", b2[0] + b2[2] / 2 - q / 2, b2[1] + b2[3] / 2 - q / 2, q, q,
                      fill=None, line=(T["text"], 3, .9))
        tx, ty, tw, th = tr
        for i, it in enumerate(st):
            on = i == k
            off = 0 if on else (1100 if i > k else -1100)
            num = it.get("number") or f"{i + 1:02d}"
            big_number(s, f"!!br-n{i}", num, tx, ty + off, tw, 170, T, size=140, color=T["accent"])
            label(s, f"!!br-k{i}", it.get("kicker", ""), tx, ty + 176 + off, T, w=tw, color=T["muted"])
            # Title BOTTOM-anchored, and its size is fitted against a SUBSTITUTE-width budget
            # (0.78 x the NARROWEST tile width): constant on every slide (tiles re-tile per
            # slide, but a !! shape must keep one point size), and under a wider fallback font
            # it still wraps inside the box instead of spilling onto the body (check_deck
            # simulates exactly this).
            try:
                import fonts as _fonts
                _ts = _fonts.fit_size(it["title"], T["head"], 64, _TW_MIN * 0.74, 250, leading=0.95, min_pt=28)
            except Exception:
                _ts = 64
            headline(s, f"!!br-t{i}", it["title"], tx, ty + 212 + off, tw, 260, T, size=_ts, anchor="bottom")
            body(s, f"!!br-x{i}", it.get("body", ""), tx, ty + 478 + off, min(tw, 900), 120, T, size=19,
                 color=T["text"])
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, dur=1.6, bg=T["bg"], first="fade", tag="block-reflow")
