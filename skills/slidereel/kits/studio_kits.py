"""
studio_kits.py — designs in the spirit of studio portfolios (Behance / Dribbble case studies): posters, diagrams,
mockups and subject props (chalkboard, code window, newspaper, evidence board, labelled drawing).

House rules: theme colours only (accent = the one signal, accent2 = support, the rest neutral), measured text,
siblings share one size, freeforms are drawn before words, no photo is ever required, no figure is ever invented.
"""
from __future__ import annotations

import math
import re

from icons import add_icon
from kits import kit
from kits.pinterest_kits import (HAND, INK, Sheet, _desk, _fit, _head, _hfit, _pal, _same, _short, _spark, _tall, _torn, _txt)
from morphkit import _contrast, _set_sp_effects, add_line, add_path, add_shape, headline, label, mix, scene

W, H = 1920, 1080
SRC = "Behance / studio-portfolio look (own drawing)"


def _on(c):
    """Readable ink on any fill."""
    return "#FFFFFF" if _contrast(c, "#FFFFFF") >= _contrast(c, "#14110F") else "#14110F"


def _tones(T):
    """accent, accent2 and quieter relatives that sit on this canvas."""
    a, b, bg = T["accent"], T["accent2"], T["bg"]
    return [a, b, mix(a, bg, 0.55), mix(b, bg, 0.55), mix(a, b, 0.5), mix(T["text"], bg, 0.72)]


def _ring(s, name, cx, cy, r0, r1, a0, a1, fill, n=48):
    """Ring segment (degrees, 0 = up, clockwise). A preset block arc: its sweep and its rotation both morph."""
    return add_shape(s, name, "arc", cx - r1, cy - r1, 2 * r1, 2 * r1, fill=fill, rot=(a0 - 90) % 360,
                     adj=[0.0, 0.6 * min(359.9, a1 - a0), (r1 - r0) / (2 * r1)])


def _curve(s, name, x0, y0, x1, y1, color, width=3, bend=0.5):
    """Soft S connector with a fixed point count."""
    mx = x0 + (x1 - x0) * bend
    pts = []
    for i in range(33):
        t = i / 32
        u = 1 - t
        pts.append((u ** 3 * x0 + 3 * u * u * t * mx + 3 * u * t * t * mx + t ** 3 * x1,
                    u ** 3 * y0 + 3 * u * u * t * y0 + 3 * u * t * t * y1 + t ** 3 * y1))
    return add_path(s, name, pts, width=width, color=color)


def _guides(s, T, xs=(112, 1808), ys=(112, 1000)):
    """Dashed studio guides with a small corner square."""
    c = mix(T["text"], T["bg"], 0.80)
    for i, x in enumerate(xs):
        _dash(add_path(s, f"!!gdx{i}", [(x, 0), (x, H)], width=1.5, color=c))
    for i, y in enumerate(ys):
        _dash(add_path(s, f"!!gdy{i}", [(0, y), (W, y)], width=1.5, color=c))
    add_shape(s, "!!gdsq", "rect", xs[0] - 7, ys[0] - 7, 14, 14, fill=mix(T["text"], T["bg"], 0.5))


def _dash(shp):
    from lxml import etree
    ns = "http://schemas.openxmlformats.org/drawingml/2006/main"
    ln = shp._element.spPr.find(f"{{{ns}}}ln")
    if ln is not None and ln.find(f"{{{ns}}}prstDash") is None:
        d = etree.Element(f"{{{ns}}}prstDash", val="dash")
        fill = ln.find(f"{{{ns}}}solidFill")
        fill.addnext(d) if fill is not None else ln.append(d)
    return shp


def _detail(s, T, key, k, it, x, y, w, h, tz, bz, n=None, tone=None):
    """Title + body block, vertically centred in a column (used by the diagram kits)."""
    th = _tall(it["title"], T["head"], tz, w, 1.05)
    bh = _tall(it.get("body"), T["body"], bz, w, 1.35) if it.get("body") else 0
    tot = 50 + th + (22 + bh if bh else 0)
    yy = y + max(0, (h - tot) / 2)
    label(s, f"!!{key}n{k}", it.get("label") or (f"{k + 1:02d} / {n:02d}" if n else f"{k + 1:02d}"), x, yy, T, w=w, color=tone or T["accent"], size=14)
    _txt(s, f"!!{key}t{k}", it["title"], x, yy + 50, w + 6, th + 8, tz, T["head"], T["text"], 1.05)
    if bh:
        _txt(s, f"!!{key}b{k}", it["body"], x, yy + 72 + th, w + 6, bh + 8, bz, T["body"], T["muted"], 1.35)


def _sizes(T, items, w, h, t=44, b=25):
    tz = _same([i["title"] for i in items], T["head"], t, w, h * 0.42, 1.05, 24)
    bz = _same([i.get("body") for i in items], T["body"], b, w, [h - 80 - _tall(i["title"], T["head"], tz, w, 1.05) for i in items], 1.35, 15)
    return tz, bz


# ------------------------------------------------------------------------------------ covers / closing
@kit("poster-word", "opener", "2", data="word (1 short word), title, kicker?, sub?", source=SRC,
     summary="Swiss poster: one giant word is cropped by the slide edge, then pulls back beside a travelling disc while "
             "the real title lands on a strict grid.")
def poster_word(ctx, d, variant="A"):
    T = ctx.T
    f = T.get("display") or T["head"]
    word = d["word"].upper()
    big = _fit(word, f, 430, 2300, 940, 1.0, 120)[0]
    mid = _fit(word, f, 230, 1690, 470, 1.0, 60)[0]
    sz, th = _hfit(T, d["title"], 60, 1040, 260, 1.0, 32)
    bz, bh = _fit(d.get("sub"), T["body"], 24, 560, 200, 1.35, 16)
    ink = mix(T["text"], T["bg"], 0.06)

    def draw(s, k):
        for i in range(1, 6):
            add_shape(s, f"!!pog{i}", "rect", 112 + i * 282.7 - 1, 0, 2, H, fill=mix(T["text"], T["bg"], 0.90))
        r = 460 if k == 0 else 250
        add_shape(s, "!!podisc", "circle", 1050 if k == 0 else 1420, 330 if k == 0 else 96, r * 2 if k == 0 else 388, r * 2 if k == 0 else 388, fill=T["accent"])
        if k == 0:
            _txt(s, "!!pow", word, 70, 540 - big * 1.05, 2700, big * 2.1, big, f, ink, 1.0, wrap=False)
        else:
            _txt(s, "!!pow", word, 104, 84, 1760, mid * 2.1, mid, f, ink, 1.0, wrap=False)
            add_shape(s, "!!porule", "rect", 112, 590, 1696, 5, fill=T["text"])
            label(s, "!!pok", d.get("kicker", ""), 112, 624, T, w=1000, color=T["accent"], size=15)
            headline(s, "!!pot", d["title"], 112, 680, 1060, th + 8, T, size=sz, line_spacing=1.0, fit=False)
            if d.get("sub"):
                _txt(s, "!!pos", d["sub"], 1243, 684, 565, bh + 8, bz, T["body"], T["muted"], 1.35)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.5], bg=T["bg"], first="fade", tag="poster-word")


@kit("mesh-cover", "opener", "2", data="title, kicker?, sub?, chips? [str] (0-4)", source=SRC,
     summary="Modern gradient cover: big soft colour clouds drift behind a framed panel; the title sits large and "
             "calm with small pills naming what is inside.")
def mesh_cover(ctx, d, variant="A"):
    T = ctx.T
    sz, th = _hfit(T, d["title"], 92, 1290, 380, 1.0, 42)
    bz, bh = _fit(d.get("sub"), T["body"], 27, 1060, 120, 1.35, 18)
    chips = (d.get("chips") or [])[:4]
    A, B = T["accent"], T["accent2"]

    def cloud(s, name, cx, cy, r, c, a):
        add_shape(s, name, "circle", cx - r, cy - r, 2 * r, 2 * r, fill={"radial": True, "stops": [(0, c, a), (0.45, c, a * .55), (1, c, 0)]})

    def draw(s, k):
        cloud(s, "!!mc0", *((300, 200, 900) if k == 0 else (1500, 140, 900)), A, .75)
        cloud(s, "!!mc1", *((1500, 900, 1000) if k == 0 else (1800, 960, 880)), B, .70)
        cloud(s, "!!mc2", *((1000, 420, 500) if k == 0 else (1080, 1080, 640)), mix(A, B, .5), .50)
        add_shape(s, "!!mcf", "round", 72, 72, 1776, 936, radius=44, fill=(T["bg"], 0.0 if k == 0 else 0.62), line=(T["text"], 1.5, 0.30))
        tot = th + (bh + 34 if d.get("sub") else 0) + (100 if chips else 0) + (54 if d.get("kicker") else 0)
        y = 560 - tot / 2
        if d.get("kicker"):
            label(s, "!!mck", d["kicker"], 152, y, T, w=1200, color=T["text"], size=15)
            y += 54
        headline(s, "!!mct", d["title"], 152, y, 1320, th + 10, T, size=sz, line_spacing=1.0, fit=False, accent="serif")
        y += th + 34
        if k and d.get("sub"):
            _txt(s, "!!mcs", d["sub"], 152, y, 1080, bh + 8, bz, T["body"], T["text"], 1.35)
        y += bh + 34 if d.get("sub") else 0
        if k:
            x = 152
            import fonts
            for i, c in enumerate(chips):
                w = fonts.measure(c, T["body"], 18) + 64
                add_shape(s, f"!!mcc{i}", "pill", x, y, w, 60, fill=(T["bg"], 0.75), line=(T["text"], 1.5, 0.5))
                _txt(s, f"!!mcx{i}", c, x, y, w, 60, 18, T["body"], T["text"], 1.2, anchor="middle", align="center")
                x += w + 18

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.8], bg=T["bg"], first="fade", tag="mesh-cover")


@kit("poster-thanks", "closing", "2", data="word (e.g. Thank you), sub?, contacts? [str] (0-4)", source=SRC,
     summary="Closing poster: the sign-off is set so large that it fills the slide on two lines, then drops to the "
             "bottom edge and leaves a quiet corner for the last sentence and contacts.")
def poster_thanks(ctx, d, variant="A"):
    T = ctx.T
    words = d["word"].replace("*", "").split()
    half = math.ceil(len(words) / 2)
    l1, l2 = " ".join(words[:half]), " ".join(words[half:])
    lines = [q for q in (l1, l2) if q]
    f = T["head"]
    sz = _same(lines, f, 170 if len(lines) == 2 else 230, 1690, 440, 0.95, 60)
    con = (d.get("contacts") or [])[:4]
    lh = sz * 2 * 0.95
    bz, bh = _fit(d.get("sub"), T["body"], 27, 650, max(90, 1000 - lh * len(lines) - 190), 1.35, 16)

    def draw(s, k):
        _guides(s, T)
        up = 540 - lh * len(lines) / 2 if k == 0 else 1000 - lh * len(lines)
        x = 104 if k else 104
        for i, q in enumerate(lines):
            _txt(s, f"!!ptw{i}", q, x, up + i * lh, 1760, lh * 1.05, sz, f, T["text"], 0.95, wrap=False)
        r = 96
        add_shape(s, "!!ptd", "circle", 1808 - 2 * r if k else 1500, 140 if k else 1120, 2 * r, 2 * r, fill=T["accent"])
        if k:
            top = 1000 - lh * len(lines)
            if d.get("sub"):
                _txt(s, "!!pts", d["sub"], 150, 150, 660, bh + 8, bz, T["body"], T["text"], 1.35)
            q = _same(con, T["mono"], 16, 560, 34, 1.2, 12) if con else 14
            for i, c in enumerate(con):
                if 150 + (i + 1) * 46 < top:
                    _txt(s, f"!!ptc{i}", c, 950, 150 + i * 46, 580, 42, q, T["mono"], T["muted"], 1.2)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.5], bg=T["bg"], first="fade", tag="poster-thanks")


# ------------------------------------------------------------------------------------ concept diagrams
@kit("chip-map", "content", "branches (2-4)", data="title, kicker?, center, branches: [{title, chips: [str] (2-5), body?}] (2-4)",
     source=SRC, summary="Mind map: a centre idea grows curved lines to its branches, and the current branch opens its "
                         "pills. One slide per branch, the finished map stays visible.")
def chip_map(ctx, d, variant="A"):
    T = ctx.T
    br = d["branches"][:4]
    n = len(br)
    tones = _tones(T)
    import fonts
    nz = _same([b["title"] for b in br], T["head"], 25, 330, 72, 1.05, 16)
    allc = [c for b in br for c in b["chips"][:5]]
    cz = 20.0
    while cz > 14 and any(sum(fonts.measure(c, T["body"], cz) + 58 for c in b["chips"][:5]) > 2 * 860 for b in br):
        cz -= 0.5
    czc, _ = _fit(d["center"], T["head"], 30, 250, 170, 1.05, 16)

    def draw(s, k):
        top = max(296, _head(s, T, "cm", d, size=46, h=96))
        room = 985 - top
        cy = top + room / 2
        rh = room / n
        for i, b in enumerate(br):
            y = top + rh * (i + 0.5)
            on = i <= k
            _curve(s, f"!!cml{i}", 412, cy, 520, y, T["accent"] if i == k else mix(T["text"], T["bg"], 0.65 if on else 0.85), 5 if i == k else 3)
        add_shape(s, "!!cmc", "circle", 112, cy - 150, 300, 300, fill=T["accent"])
        _txt(s, "!!cmct", d["center"], 137, cy - 150, 250, 300, czc, T["head"], T["on_accent"], 1.05, anchor="middle", align="center")
        for i, b in enumerate(br):
            y = top + rh * (i + 0.5)
            on = i <= k
            fill = T["accent"] if i == k else T["surface"]
            add_shape(s, f"!!cmn{i}", "pill", 520, y - 46, 380, 92, fill=fill, line=None if i == k else (T["text"], 1.5, 0.25))
            _txt(s, f"!!cmt{i}", b["title"], 545, y - 44, 330, 88, nz, T["head"], T["on_accent"] if i == k else T["text"] if on else T["muted"], 1.05,
                 anchor="middle", align="center")
            # pills wrap onto two rows when needed
            rows, x = [[]], 0
            for c in b["chips"][:5]:
                w = fonts.measure(c, T["body"], cz) + 48
                if rows[-1] and x + w > 850:
                    rows.append([])
                    x = 0
                rows[-1].append((c, x, w))
                x += w + 14
            hh = min(58, (rh - 14) / len(rows) - 8)
            for r, row in enumerate(rows):
                yy = y - (len(rows) * (hh + 10) - 10) / 2 + r * (hh + 10)
                for j, (c, x, w) in enumerate(row):
                    px = 950 + x if on else 900 - w / 2
                    add_shape(s, f"!!cmp{i}_{r}_{j}", "pill", px, yy if on else y - hh / 2, w, hh,
                              fill=(mix(tones[0], T["bg"], 0.80) if i == k else T["surface"], 1 if on else 0),
                              line=(T["accent"] if i == k else T["text"], 1.5, (0.8 if i == k else 0.2) if on else 0))
                    if on:
                        _txt(s, f"!!cmx{i}_{r}_{j}", c, px, yy, w, hh, cz, T["body"], T["text"], 1.2, anchor="middle", align="center")
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.3] * (n - 1), bg=T["bg"], first="fade", tag="chip-map")


@kit("tag-rows", "content", "2", data="title, kicker?, rows: [{title, tags: [str] (2-6), icon?}] (2-4)", source=SRC,
     summary="Reference sheet between dashed studio guides: each row has a dot, a name and its keywords as pills. For "
             "types, meanings, features, tools per category.")
def tag_rows(ctx, d, variant="A"):
    T = ctx.T
    rows = d["rows"][:4]
    n = len(rows)
    tones = _tones(T)
    import fonts
    nz = _same([r["title"] for r in rows], T["head"], 32, 400, 84, 1.05, 19)
    cz = 21.0
    while cz > 14 and any(sum(fonts.measure(c, T["body"], cz) + 68 for c in r["tags"][:6]) > 2 * 1080 for r in rows):
        cz -= 0.5

    def draw(s, k):
        _guides(s, T, ys=(98, 1010))
        top = max(300, _head(s, T, "tr", d, x=150, w=1620, size=50, h=100))
        rh = (1000 - top) / n
        for i, r in enumerate(rows):
            y = top + i * rh
            _dash(add_path(s, f"!!trl{i}", [(112, y), (1808, y)], width=1.5, color=mix(T["text"], T["bg"], 0.72)))
            c = tones[i % 2] if i < 2 else tones[4 if i == 2 else 5]
            add_shape(s, f"!!trd{i}", "circle", 150, y + rh / 2 - 17, 34, 34, fill=c)
            _txt(s, f"!!trt{i}", r["title"], 208, y + 6, 410, rh - 12, nz, T["head"], T["text"], 1.05, anchor="middle")
            lines, x = [[]], 0
            for t in r["tags"][:6]:
                w = fonts.measure(t, T["body"], cz) + 54
                if lines[-1] and x + w > 1120:
                    lines.append([])
                    x = 0
                lines[-1].append((t, x, w))
                x += w + 14
            hh = min(62, (rh - 16) / len(lines) - 10)
            for a, line in enumerate(lines):
                yy = y + rh / 2 - (len(lines) * (hh + 12) - 12) / 2 + a * (hh + 12)
                for j, (t, x, w) in enumerate(line):
                    px = 650 + x if k else 1980 + x * 0.4
                    add_shape(s, f"!!trp{i}_{a}_{j}", "pill", px, yy, w, hh, fill=T["surface"], line=(c, 2, 0.7))
                    _txt(s, f"!!trx{i}_{a}_{j}", t, px, yy, w, hh, cz, T["body"], T["text"], 1.2, anchor="middle", align="center")
        ctx.furniture(s, page=False)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.4], bg=T["bg"], first="fade", auto=[0], tag="tag-rows")


@kit("quad-matrix", "content", "2 (5 with variant focus)", data="title, kicker?, quads: [{title, points: [str] (1-4)}] x4 (SWOT, Eisenhower, 2x2), axis_x?, axis_y?",
     variants=("all", "focus"), source=SRC,
     summary="SWOT / 2x2 matrix: four tiles burst from the centre with a round hub; 'focus' then walks through them one "
             "by one, the active one enlarged.")
def quad_matrix(ctx, d, variant="all"):
    T = ctx.T
    q = d["quads"][:4]
    tones = _tones(T)
    cols = [tones[0], tones[1], mix(tones[1], T["bg"], 0.78), mix(tones[0], T["bg"], 0.78)]
    frames = 2 if variant != "focus" else 6
    X0, X1, Y0, Y1, G = 112, 1808, 292, 992, 18
    sm = (X1 - X0 - G) / 2 - 130 - (150 if variant == "focus" else 0)                              # narrowest tile text width in any frame

    def draw(s, k):
        _head(s, T, "qm", d, size=46, h=92)
        act = k - 2 if k >= 2 else None
        mx, my = (X0 + X1) / 2, (Y0 + Y1) / 2
        if act is not None:
            mx += 150 * (1 if act in (0, 2) else -1)
        pw = [mx - X0 - G / 2, X1 - mx - G / 2]
        ph = [my - Y0 - G / 2, Y1 - my - G / 2]
        tz = _same([a["title"] for a in q], T["head"], 32, sm - 10, 50, 1.05, 13)
        lw = sm - 30
        pz = 23.0
        avail = ph[0] - 40 - tz * 2.3
        while pz > 14 and any(sum(_tall(p, T["body"], pz, lw, 1.22) + 9 for p in a["points"][:4]) > avail - 14 for a in q):
            pz -= 0.5
        for i, a in enumerate(q):
            c, r = i % 2, i // 2
            w, h = pw[c], ph[r]
            x, y = (X0 if c == 0 else mx + G / 2), (Y0 if r == 0 else my + G / 2)
            if k == 0:
                w, h, x, y = 150, 150, mx - 160 + c * 170, my - 160 + r * 170
            dim = act is not None and act != i
            fill = mix(cols[i], T["bg"], 0.55) if dim else cols[i]
            add_shape(s, f"!!qmt{i}", "round", x, y, w, h, radius=30, fill=fill)
            if k == 0:
                continue
            ink = _on(fill)
            tx = x + 40 + (46 if c else 0)                     # keep clear of the hub
            tw = min(w - 126, 900)
            _txt(s, f"!!qmh{i}", a["title"], tx, y + 26, tw, tz * 2.2, tz, T["head"], ink, 1.05)
            yy = y + 32 + tz * 2.3
            for j, p in enumerate(a["points"][:4]):
                hh = _tall(p, T["body"], pz, min(lw, tw - 30), 1.22)
                add_shape(s, f"!!qmd{i}{j}", "circle", tx, yy + pz * 1.22 - 5, 10, 10, fill=ink)
                _txt(s, f"!!qmp{i}{j}", p, tx + 28, yy, tw - 28, hh + 5, pz, T["body"], ink, 1.22)
                yy += hh + 9
        r = 62
        add_shape(s, "!!qmhub", "circle", mx - r, my - r, 2 * r, 2 * r, fill=T["bg"], line=(T["text"], 3, 0.9))
        add_icon(s, "!!qmi", ctx.icon(d.get("icon") or "crosshair"), mx - 30, my - 30, 60, color=T["text"], stroke=1.6)
        ctx.furniture(s, page=False)

    return scene(ctx.prs, frames, draw, durations=[1.0] + [1.3] * (frames - 1), bg=T["bg"], first="fade", auto=[0], tag="quad-matrix")


@kit("pyramid-levels", "content", "levels (3-5)", data="title, kicker?, levels: [{title, body}] top to bottom (3-5)", source=SRC,
     summary="A pyramid is laid level by level from the base up; the current level slides out in the accent and its "
             "explanation is read beside it. Hierarchies, needs, priorities.")
def pyramid_levels(ctx, d, variant="A"):
    T = ctx.T
    lv = d["levels"][:5]
    n = len(lv)
    CX, Y0, HH, HW = 560, 322, 668, 430
    g = 12
    h = (HH - g * (n - 1)) / n
    w0 = [2 * HW * (Y0 + i * (h + g) + h * 0.5 - Y0) / HH for i in range(n)]
    tz, bz = _sizes(T, lv, 640, 560)
    nz = min(30, h * 0.24)

    def draw(s, k):
        act = n - 1 - k                                   # base first
        _head(s, T, "py", d, size=46, h=92)
        for i in range(n):
            t, b = i * (h + g) / HH, (i * (h + g) + h) / HH
            on, up = i == act, i >= act
            dx = 46 if on else 0
            dy = 0 if up else -16
            y = Y0 + i * (h + g) + dy
            pts = [(CX - HW * t + dx, y), (CX + HW * t + dx, y), (CX + HW * b + dx, y + h), (CX - HW * b + dx, y + h)]
            add_path(s, f"!!pyl{i}", pts, width=2, color=T["accent"] if on else T["text"], alpha=1 if on else (0.35 if up else 0.12), closed=True,
                     fill=T["accent"] if on else (mix(T["accent"], T["bg"], 0.70) if up else T["surface"]))
        for i in range(n):
            on, up = i == act, i >= act
            y = Y0 + i * (h + g) + (0 if up else -16) + (h * 0.18 if i == 0 else 0)
            _txt(s, f"!!pyn{i}", str(n - i), CX - 60 + (46 if on else 0), y, 120, h * (0.82 if i == 0 else 1), nz, T["head"],
                 T["on_accent"] if on else (T["text"] if up else T["muted"]), 1.0, anchor="middle", align="center")
        ay = Y0 + act * (h + g) + h / 2
        add_line(s, "!!pyc", CX + 46 + max(60, w0[act] / 2) + 16, ay, 1110, 640, width=3, color=T["accent"])
        _detail(s, T, "pyd", k, lv[act], 1150, 330, 640, 620, tz, bz, n)
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.3] * (n - 1), bg=T["bg"], first="fade", tag="pyramid-levels")


@kit("venn-overlap", "content", "2", data="title, kicker?, left {title, points [str] (1-4)}, right {title, points [str] (1-4)}, both {title, points [str] (1-3)}",
     source=SRC, summary="Two circles start apart, then slide together: what is only left, only right and shared is written in "
                         "the right place. Similarities and differences.")
def venn_overlap(ctx, d, variant="A"):
    T = ctx.T
    A, B = T["accent"], T["accent2"]
    ca, cb = mix(A, T["bg"], 0.72), mix(B, T["bg"], 0.72)
    cm = mix(mix(A, B, 0.5), T["bg"], 0.42)
    R = 362
    parts = [(d["left"], 300), (d["both"], 270), (d["right"], 300)]
    tz = min(_fit(p["title"], T["head"], 30, w, 96, 1.05, 17)[0] for p, w in parts)
    pz = 22.0
    while pz > 14 and any(sum(_tall(q, T["body"], pz, w, 1.22) + 12 for q in p["points"][:4]) > 300 for p, w in parts):
        pz -= 0.5

    def draw(s, k):
        _head(s, T, "vn", d, size=46, h=92)
        cy = 640
        xl, xr = (560, 1360) if k == 0 else (712, 1208)
        add_shape(s, "!!vna", "circle", xl - R, cy - R, 2 * R, 2 * R, fill=ca, line=(A, 3, 1))
        add_shape(s, "!!vnb", "circle", xr - R, cy - R, 2 * R, 2 * R, fill=cb, line=(B, 3, 1))
        # the shared lens keeps its final outline and waits, transparent, until the circles meet
        a = math.acos((1208 - 712) / 2 / R)
        pts = [(712 + R * math.cos(-a + 2 * a * i / 30), cy + R * math.sin(-a + 2 * a * i / 30)) for i in range(31)]
        pts += [(1208 - R * math.cos(-a + 2 * a * i / 30), cy - R * math.sin(-a + 2 * a * i / 30)) for i in range(31)]
        add_path(s, "!!vnl", pts, width=0, closed=True, fill=(cm, 1 if k else 0))
        for j, (p, w) in enumerate(parts):
            if k == 0 and j == 1:
                continue
            fill = (ca, cm, cb)[j]
            ink = _on(fill)
            cx = (xl, 0, xr)[j] if k == 0 else (552, 960, 1368)[j]
            if k == 0:
                _txt(s, f"!!vnt{j}", p["title"], cx - 230, cy - 120, 460, 240, _fit(p["title"], T["head"], 46, 450, 220, 1.05, 24)[0], T["head"], ink, 1.05,
                     anchor="middle", align="center")
                continue
            th = _tall(p["title"], T["head"], tz, w, 1.05)
            hs = [_tall(q, T["body"], pz, w, 1.22) for q in p["points"][:4]]
            y = cy - (th + 20 + sum(hs) + 12 * len(hs)) / 2
            _txt(s, f"!!vnt{j}", p["title"], cx - w / 2, y, w + 4, th + 6, tz, T["head"], ink, 1.05, align="center")
            y += th + 20
            for i, q in enumerate(p["points"][:4]):
                _txt(s, f"!!vnp{j}{i}", q, cx - w / 2, y, w + 4, hs[i] + 5, pz, T["body"], ink, 1.22, align="center")
                y += hs[i] + 12
        ctx.furniture(s)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.7], bg=T["bg"], first="fade", auto=[0], tag="venn-overlap")


@kit("cycle-loop", "content", "stages (3-6)", data="title, kicker?, stages: [{title, body, icon?}] (3-6)", source=SRC,
     summary="A thick ring split into stages: the current segment swells in the accent, the ring turns one step per "
             "slide and the stage is explained beside it. Life cycles, loops, processes that repeat.")
def cycle_loop(ctx, d, variant="A"):
    T = ctx.T
    st = d["stages"][:6]
    n = len(st)
    CX, CY = 520, 640
    seg = 360 / n
    tz, bz = _sizes(T, st, 760, 560)
    rest = mix(T["accent2"], T["bg"], 0.60)

    def draw(s, k):
        _head(s, T, "cy", d, size=46, h=92)
        for i in range(n):
            on = i == k
            a0 = 90 - seg / 2 + (i - k) * seg + 2.2            # the active stage always faces the text (right side)
            _ring(s, f"!!cys{i}", CX, CY, 178 if on else 196, 352 if on else 322, a0, a0 + seg - 4.4, T["accent"] if on else rest)
        for i, it in enumerate(st):
            on = i == k
            t = math.radians(90 + (i - k) * seg - 90)
            r = 265 if on else 259
            z = 84 if on else 60
            add_icon(s, f"!!cyi{i}", ctx.icon(it.get("icon") or it["title"]), CX + r * math.cos(t) - z / 2, CY + r * math.sin(t) - z / 2, z,
                     color=T["on_accent"] if on else _on(rest), stroke=1.7)
        _txt(s, f"!!cyn{k}", str(k + 1), CX - 150, CY - 120, 300, 240, 92, T["head"], T["text"], 1.0, anchor="middle", align="center")
        _detail(s, T, "cyd", k, st[k], 1010, 330, 760, 620, tz, bz, n)
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.4] * (n - 1), bg=T["bg"], first="fade", tag="cycle-loop")


def _iso(x, y, w, h):
    """Cube faces for an isometric block whose top centre is (x, y): (top, left, right) polygons."""
    d = w * 0.29
    top = [(x, y - d), (x + w / 2, y), (x, y + d), (x - w / 2, y)]
    left = [(x - w / 2, y), (x, y + d), (x, y + d + h), (x - w / 2, y + h)]
    right = [(x + w / 2, y), (x, y + d), (x, y + d + h), (x + w / 2, y + h)]
    return top, left, right


@kit("iso-steps", "content", "steps (3-5)", data="title, kicker?, steps: [{title, body}] (3-5)", source=SRC,
     summary="Isometric blocks rise into a staircase: each slide lifts the next block in the accent and tells that step. "
             "Growth, stages, construction.")
def iso_steps(ctx, d, variant="A"):
    T = ctx.T
    st = d["steps"][:5]
    n = len(st)
    tz, bz = _sizes(T, st, 660, 560)
    bw = {3: 280, 4: 236, 5: 204}[max(3, n)]
    base = 940

    def draw(s, k):
        _head(s, T, "is", d, size=46, h=92)
        for i in range(n):
            up, on = i <= k, i == k
            hh = 70 + (i + 1) * (400 / n)             # constant block; a waiting one is sunk below the slide edge
            cx = 112 + bw / 2 + i * (bw * 0.86)
            y = base - hh - bw * 0.29 + (0 if up else hh + 110)
            c = T["accent"] if on else (T["accent2"] if up else mix(T["text"], T["bg"], 0.80))
            if not on:
                c = mix(c, T["bg"], 0.25)
            for nm, pts, f in zip("tlr", _iso(cx, y, bw, hh), (mix(c, "#FFFFFF", 0.22), mix(c, "#000000", 0.10), mix(c, "#000000", 0.28))):
                add_path(s, f"!!is{nm}{i}", pts, width=0, closed=True, fill=f)
        for i in range(n):
            up = i <= k
            hh = 70 + (i + 1) * (400 / n)
            cx = 112 + bw / 2 + i * (bw * 0.86)
            _txt(s, f"!!isn{i}", str(i + 1), cx - 50, base - hh - bw * 0.29 - 44 + (0 if up else hh + 110), 100, 88, 34, T["head"],
                 _on(mix(T["accent"] if i == k else mix(T["accent2"] if up else mix(T["text"], T["bg"], 0.80), T["bg"], 0.25), "#FFFFFF", 0.22)), 1.0,
                 anchor="middle", align="center")
        _detail(s, T, "isd", k, st[k], 1130, 330, 660, 620, tz, bz, n)
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.4] * (n - 1), bg=T["bg"], first="fade", tag="iso-steps")


@kit("layer-stack", "content", "layers (3-7)", data="title, kicker?, layers: [{title, body}] top to bottom (3-7)", source=SRC,
     summary="An exploded stack of isometric sheets: the current layer slides out of the pile and is explained. OSI model, "
             "soil, skin, atmosphere, software architecture.")
def layer_stack(ctx, d, variant="A"):
    T = ctx.T
    ly = d["layers"][:7]
    n = len(ly)
    tz, bz = _sizes(T, ly, 640, 560)
    SW, th = 560, 26
    d_ = SW * 0.20
    gap = min(110, (640 - 2 * d_ - th) / max(1, n - 1))
    top = 330 + d_ + (640 - 2 * d_ - th - gap * (n - 1)) / 2
    nz = _same([_short(l["title"], 20) for l in ly], T["head"], 19, 205, 50, 1.05, 12)

    def draw(s, k):
        _head(s, T, "ls", d, size=46, h=92)
        for i in range(n - 1, -1, -1):
            on = i == k
            cx = 660 + (70 if on else 0)
            y = top + i * gap
            c = T["accent"] if on else mix(mix(T["accent2"], T["bg"], 0.35), T["bg"], 0.42 * i / n)
            tp = [(cx, y - d_), (cx + SW / 2, y), (cx, y + d_), (cx - SW / 2, y)]
            lf = [(cx - SW / 2, y), (cx, y + d_), (cx, y + d_ + th), (cx - SW / 2, y + th)]
            rt = [(cx + SW / 2, y), (cx, y + d_), (cx, y + d_ + th), (cx + SW / 2, y + th)]
            for nm, pts, f in (("l", lf, mix(c, "#000000", 0.14)), ("r", rt, mix(c, "#000000", 0.30)), ("t", tp, mix(c, "#FFFFFF", 0.12))):
                add_path(s, f"!!ls{nm}{i}", pts, width=1.5, color=T["bg"], closed=True, fill=f)
        for i, l in enumerate(ly):
            on = i == k
            y = top + i * gap
            add_line(s, f"!!lsk{i}", 330, y, 660 - SW / 2 + (70 if on else 0), y, width=3 if on else 1.5, color=T["accent"] if on else mix(T["text"], T["bg"], 0.7))
            _txt(s, f"!!lsn{i}", _short(l["title"], 20), 112, y - min(gap, 60) / 2, 210, min(gap, 60), nz, T["head"], T["accent"] if on else T["muted"], 1.05,
                 anchor="middle", align="right")
        _detail(s, T, "lsd", k, ly[k], 1150, 330, 640, 620, tz, bz, n)
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.3] * (n - 1), bg=T["bg"], first="fade", tag="layer-stack")


@kit("tree-chart", "content", "2", data="title, kicker?, root {title}, children: [{title, items?: [str] (0-4)}] (2-4)", source=SRC,
     summary="Hierarchy: the root drops its branches, each child card carries its own short list. Types and subtypes, "
             "organisations, classifications.")
def tree_chart(ctx, d, variant="A"):
    T = ctx.T
    ch = d["children"][:4]
    n = len(ch)
    G = 30
    cw = min(520, (1696 - G * (n - 1)) / n)
    x0 = 960 - (cw * n + G * (n - 1)) / 2
    rz = _fit(d["root"]["title"], T["head"], 34, 620, 84, 1.05, 18)[0]
    tz = _same([c["title"] for c in ch], T["head"], 28, cw - 60, 72, 1.05, 17)
    m = max([len(c.get("items") or []) for c in ch] + [0])

    def draw(s, k):
        top = max(290, _head(s, T, "tc", d, size=46, h=92))
        ry, cy = top, top + 200
        room = 985 - cy - 112
        rh = min(94, room / m) if m else 0
        iz = _same([q for c in ch for q in (c.get("items") or [])[:4]], T["body"], 22, cw - 84, rh - 18, 1.18, 14) if m else 18
        for i in range(n):
            x = x0 + i * (cw + G) + cw / 2 if k else 960
            y1 = cy if k else ry + 100
            c0 = mix(T["text"], T["bg"], 0.6)
            my = ry + 146
            add_shape(s, f"!!tcv{i}", "rect", 958, ry + 96, 4, my - ry - 94, fill=c0)
            add_shape(s, f"!!tch_{i}", "rect", min(960, x) - 2, my - 2, abs(x - 960) + 4, 4, fill=c0)
            add_shape(s, f"!!tcw{i}", "rect", x - 2, my, 4, max(4, y1 - my), fill=c0)
        for i, c in enumerate(ch):
            x, y = (x0 + i * (cw + G), cy) if k else (960 - cw / 2, ry + 4)
            lst = (c.get("items") or [])[:4]
            add_shape(s, f"!!tcb{i}", "round", x, y, cw, (100 + rh * len(lst) + (12 if lst else 0)) if k else 84, radius=24, fill=T["surface"],
                      line=(T["accent2"], 2, 0.8 if k else 0))
            add_shape(s, f"!!tch{i}", "round", x, y, cw, 92 if k else 84, radius=24, fill=mix(T["accent2"], T["bg"], 0.62))
            if k:
                _txt(s, f"!!tct{i}", c["title"], x + 26, y + 4, cw - 52, 84, tz, T["head"], _on(mix(T["accent2"], T["bg"], 0.62)), 1.05, anchor="middle", align="center")
                for j, q in enumerate(lst):
                    yy = y + 100 + j * rh
                    add_shape(s, f"!!tcd{i}{j}", "circle", x + 28, yy + rh / 2 - 6, 12, 12, fill=T["accent"])
                    _txt(s, f"!!tci{i}{j}", q, x + 56, yy, cw - 76, rh, iz, T["body"], T["text"], 1.18, anchor="middle")
        add_shape(s, "!!tcr", "pill", 960 - 350, ry, 700, 100, fill=T["accent"])
        _txt(s, "!!tcrt", d["root"]["title"], 960 - 320, ry + 4, 640, 92, rz, T["head"], T["on_accent"], 1.05, anchor="middle", align="center")
        ctx.furniture(s)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.5], bg=T["bg"], first="fade", auto=[0], tag="tree-chart")


@kit("glossary-tiles", "content", "2", data="title, kicker?, terms: [{term, meaning, symbol? (1-3 letters)}] (4-8)", source=SRC,
     summary="Key terms as element tiles, like a periodic table: a tight block of symbols opens into a grid where every "
             "tile shows its term and meaning.")
def glossary_tiles(ctx, d, variant="A"):
    T = ctx.T
    t = d["terms"][:8]
    n = len(t)
    cols = {4: 2, 5: 3, 6: 3, 7: 4, 8: 4}.get(n, min(n, 4))
    rows = math.ceil(n / cols)
    G = 22
    cols4 = [T["accent"], T["accent2"], mix(T["accent"], T["bg"], 0.70), mix(T["accent2"], T["bg"], 0.70)]
    sym = [(q.get("symbol") or q["term"][:2]).strip()[:3] for q in t]
    sym = [a[:1].upper() + a[1:] for a in sym]

    def draw(s, k):
        top = max(292, _head(s, T, "gt", d, size=46, h=92))
        rh = (990 - top - G * (rows - 1)) / rows
        geo = []
        for i in range(n):
            r = i // cols
            m = min(cols, n - r * cols)
            w = (1696 - G * (m - 1)) / m
            geo.append((112 + (i % cols) * (w + G), top + r * (rh + G), w, rh))
        sq = min(150, rh - 40)
        side = cols == 2 or cols == 3
        ws = [g[2] - (sq + 74 if side else 48) for g in geo]
        z1 = _same([q["term"] for q in t], T["head"], 27, ws, 66, 1.05, 16)
        ths = [_tall(q["term"], T["head"], z1, ws[i], 1.05) for i, q in enumerate(t)]
        sq2 = sq if side else min(110, rh * 0.32)
        z2 = _same([q["meaning"] for q in t], T["body"], 21, ws, [rh - 44 - a - (0 if side else sq2 + 18) for a in ths], 1.25, 14)
        for i, q in enumerate(t):
            x, y, w, h = geo[i]
            c = cols4[i % 4] if (i // cols) % 2 == 0 else cols4[(i + 2) % 4]
            if k == 0:
                bx, by, a = 960 - 2 * 180 + (i % 4) * 180, 460 + (i // 4) * 180, 168
                add_shape(s, f"!!gtc{i}", "round", bx, by, a, a, radius=16, fill=T["surface"])
                add_shape(s, f"!!gts{i}", "round", bx, by, a, a, radius=16, fill=c)
                _txt(s, f"!!gtx{i}", sym[i], bx, by, a, a, 50, T["head"], _on(c), 1.0, anchor="middle", align="center")
                continue
            add_shape(s, f"!!gtc{i}", "round", x, y, w, h, radius=22, fill=T["surface"], line=(c, 2, 0.8))
            add_shape(s, f"!!gts{i}", "round", x + 20, y + 20, sq2, sq2, radius=16, fill=c)
            _txt(s, f"!!gtx{i}", sym[i], x + 20, y + 20, sq2, sq2, sq2 * 0.27, T["head"], _on(c), 1.0, anchor="middle", align="center")
            mh = _tall(q["meaning"], T["body"], z2, ws[i], 1.25)
            tx = x + sq + 48 if side else x + 24
            ty = y + max(18, (h - ths[i] - 10 - mh) / 2) if side else y + sq2 + 36
            _txt(s, f"!!gtt{i}", q["term"], tx, ty, ws[i] + 4, ths[i] + 5, z1, T["head"], T["text"], 1.05)
            _txt(s, f"!!gtm{i}", q["meaning"], tx, ty + ths[i] + 10, ws[i] + 4, mh + 6, z2, T["body"], T["muted"], 1.25)
        ctx.furniture(s)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.6], bg=T["bg"], first="fade", auto=[0], tag="glossary-tiles")


# ------------------------------------------------------------------------------------ data
@kit("gauge-rings", "data", "2", data="title, kicker?, items: [{percent (0-100), title, body?}] (2-4): real percentages only", source=SRC,
     summary="Percentages as thick rings that sweep from zero to their true value, with the meaning written under each.")
def gauge_rings(ctx, d, variant="A"):
    T = ctx.T
    it = d["items"][:4]
    n = len(it)
    col = 1696 / n
    R = min(190, col / 2 - 40)
    tw = col - 60
    tz = _same([i["title"] for i in it], T["head"], 28, tw, 74, 1.05, 17)
    hh = max(_tall(i["title"], T["head"], tz, tw, 1.05) for i in it)

    def draw(s, k):
        top = max(300, _head(s, T, "gr", d, size=46, h=92))
        cy = top + R + 6
        bz = _same([i.get("body") for i in it], T["body"], 21, tw, 985 - (cy + R + 34 + hh + 12), 1.3, 14)
        for i, q in enumerate(it):
            cx = 112 + col * (i + 0.5)
            c = T["accent"] if i % 2 == 0 else T["accent2"]
            p = max(0.0, min(100.0, float(q["percent"])))
            _ring(s, f"!!grt{i}", cx, cy, R - 44, R, 0, 359.9, mix(T["text"], T["bg"], 0.86), 60)
            _ring(s, f"!!grv{i}", cx, cy, R - 44, R, 0, max(2, 359.9 * p / 100) if k else 2, c, 60)
        for i, q in enumerate(it):
            cx = 112 + col * (i + 0.5)
            _txt(s, f"!!grn{i}", f"{float(q['percent']):g}%" if k else "0%", cx - R + 40, cy - 70, 2 * R - 80, 140,
                 _fit(f"{float(q['percent']):g}%", T["head"], 52, 2 * R - 110, 130, 1.0, 26)[0], T["head"], T["text"], 1.0, anchor="middle", align="center")
            _txt(s, f"!!grh{i}", q["title"], cx - tw / 2, cy + R + 34, tw, hh + 6, tz, T["head"], T["text"], 1.05, align="center")
            if q.get("body"):
                _txt(s, f"!!grb{i}", q["body"], cx - tw / 2, cy + R + 46 + hh, tw, 990 - (cy + R + 46 + hh), bz, T["body"], T["muted"], 1.3, align="center")
        ctx.furniture(s)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.7], bg=T["bg"], first="fade", auto=[0], tag="gauge-rings")


@kit("line-draw", "data", "2 (3 with note)", data="title, kicker?, points: [{label, value}] (3-8) real data, unit?, note? (what the line shows), peak? (index to mark)",
     source=SRC, summary="A line chart draws itself: the flat baseline lifts into the real curve with a soft fill, then the "
                         "one point that matters is marked and explained.")
def line_draw(ctx, d, variant="A"):
    T = ctx.T
    pt = d["points"][:8]
    n = len(pt)
    vals = [float(p["value"]) for p in pt]
    lo, hi = min(0.0, min(vals)), max(vals + [0.0])
    span = (hi - lo) or 1
    unit = d.get("unit", "")
    note = d.get("note")
    pk = d.get("peak", vals.index(max(vals)))
    pre = unit if unit in ("$", "£", "€", "Rs ", "Rs", "PKR ") else ""
    suf = "" if pre else unit
    vz = _same([f"{pre}{v:g}{suf}" for v in vals], T["head"], 24, 1500 / n - 8, 40, 1.0, 13)
    lz = _same([str(p["label"]) for p in pt], T["body"], 19, 1560 / max(1, n - 1) - 18, 64, 1.1, 13)

    def draw(s, k):
        top = max(300, _head(s, T, "ld", d, size=46, h=92))
        y0, y1 = 880, top + (190 if note else 70)
        xs = [190 + 1540 * i / (n - 1) for i in range(n)]
        ys = [y0 - (y0 - y1) * (v - lo) / span if k else y0 - 6 for v in vals]
        z0 = y0 - (y0 - y1) * (0 - lo) / span if k else y0
        for g in range(4):
            y = y0 - (y0 - y1) * g / 3
            add_shape(s, f"!!ldg{g}", "rect", 150, y, 1620, 2, fill=mix(T["text"], T["bg"], 0.86 if g else 0.55))
        bw = min(110, 1540 / (n - 1) * 0.52)
        for i in range(n):                           # soft columns grow under the line
            add_shape(s, f"!!ldb{i}", "rect", xs[i] - bw / 2, min(ys[i], z0) if k else y0 - 6, bw, max(4, abs(z0 - ys[i])) if k else 6,
                      fill=(T["accent"], 0.34 if i == pk else 0.15))
        for i in range(n - 1):                       # the line is a chain of bars: each lifts and tilts into place
            add_line(s, f"!!ldl{i}", xs[i], ys[i], xs[i + 1], ys[i + 1], width=8, color=T["accent"])
        for i in range(n):
            on = i == pk and k
            r = 17 if on else 10
            add_shape(s, f"!!ldp{i}", "circle", xs[i] - r, ys[i] - r, 2 * r, 2 * r, fill=T["accent"] if on else T["bg"], line=(T["accent"], 4, 1))
        lw = 1560 / max(1, n - 1) - 12
        for i, p in enumerate(pt):
            lx = min(max(xs[i] - lw / 2, 100), 1820 - lw)
            _txt(s, f"!!ldx{i}", str(p["label"]), lx, y0 + 18, lw, 70, lz, T["body"], T["text"] if i == pk else T["muted"], 1.1,
                 align="left" if lx == 100 else "right" if lx == 1820 - lw else "center")
            if k:
                up = i in (0, n - 1) or vals[i] >= (vals[i - 1] + vals[i + 1]) / 2
                _txt(s, f"!!ldv{i}", f"{pre}{vals[i]:g}{suf}", xs[i] - lw / 2, ys[i] - 66 if up or ys[i] + 70 > y0 else ys[i] + 24, lw, 42, vz, T["head"],
                     T["accent"] if i == pk else T["text"], 1.0, align="center")
        if note and k == 2:
            z, h = _fit(note, T["body"], 24, 1230, 78, 1.25, 16)
            add_shape(s, "!!ldn", "round", 112, top - 4, 1696, 100, radius=22, fill=T["surface"], line=(T["accent"], 2, 0.8))
            add_shape(s, "!!ldnb", "circle", 146, top + 32, 28, 28, fill=T["accent"])
            _txt(s, "!!ldnt", note, 200, top - 2, 1570, 96, z, T["body"], T["text"], 1.25, anchor="middle")
        ctx.furniture(s)

    return scene(ctx.prs, 3 if note else 2, draw, durations=[1.0, 1.7] + ([1.0] if note else []), bg=T["bg"], first="fade", auto=[0], tag="line-draw")


# ------------------------------------------------------------------------------------ subject props
@kit("label-diagram", "content", "parts (3-6)", data="title, kicker?, subject {icon | image}, parts: [{title, body, at? [fx, fy] 0-1 point on the picture}] (3-6)",
     source=SRC, summary="Labelled drawing: the subject stands in a drafting frame, leader lines run to its parts and the "
                         "current part is read in full. Anatomy, machines, buildings, devices.")
def label_diagram(ctx, d, variant="A"):
    T = ctx.T
    P = d["parts"][:6]
    n = len(P)
    sub = d.get("subject") or {}
    img = ctx.img(sub.get("image")) if sub.get("image") else None
    tz, bz = _sizes(T, P, 520, 620, t=38, b=23)
    X, Y, SZ = 420, 300, 690
    ring = [(0.5, .16), (.82, .34), (.80, .70), (.5, .86), (.20, .70), (.18, .34)]
    pos = [p.get("at") or ring[(i * 6 // n) % 6] for i, p in enumerate(P)]
    nz = _same([_short(p["title"], 18) for p in P], T["head"], 20, 250, 56, 1.05, 13)
    order = sorted(range(n), key=lambda i: pos[i][0])      # leftmost points go left, so leader lines never cross the drawing
    left, right = order[:(n + 1) // 2], order[(n + 1) // 2:]
    left.sort(key=lambda i: pos[i][1]); right.sort(key=lambda i: pos[i][1])

    def draw(s, k):
        _head(s, T, "lb", d, size=46, h=92)
        c = mix(T["text"], T["bg"], 0.80)
        add_shape(s, "!!lbf", "round", X, Y, SZ, SZ, radius=30, fill=T["surface"], line=(T["text"], 1.5, 0.2))
        for i in range(1, 6):
            add_shape(s, f"!!lbx{i}", "rect", X + SZ * i / 6, Y + 10, 1.5, SZ - 20, fill=c)
            add_shape(s, f"!!lby{i}", "rect", X + 10, Y + SZ * i / 6, SZ - 20, 1.5, fill=c)
        if img:
            from morphkit import add_image
            add_image(s, "!!lbs", img, X + 26, Y + 26, SZ - 52, SZ - 52, mask="round", radius=22, focus=ctx.focus(sub.get("image")))
        else:
            add_icon(s, "!!lbs", ctx.icon(sub.get("icon") or d["title"]), X + 120, Y + 120, SZ - 240, color=T["text"], stroke=0.8)
        for side, ids in (("l", left), ("r", right)):
            for j, i in enumerate(ids):
                on = i == k
                px, py = X + SZ * pos[i][0], Y + SZ * pos[i][1]
                y = Y + SZ * (j + 0.5) / len(ids)
                ex = X - 24 if side == "l" else X + SZ + 24
                col = T["accent"] if on else mix(T["text"], T["bg"], 0.45)
                add_path(s, f"!!lbl{i}", [(px, py), (px + (ex - px) * 0.55, y), (ex, y)], width=4 if on else 2, color=col)
                r = 18 if on else 10
                add_shape(s, f"!!lbd{i}", "circle", px - r, py - r, 2 * r, 2 * r, fill=T["accent"] if on else T["bg"], line=(col, 3, 1))
        # names left; on the right only a number stands next to the reading column
        for side, ids in (("l", left), ("r", right)):
            for j, i in enumerate(ids):
                on = i == k
                y = Y + SZ * (j + 0.5) / len(ids)
                if side == "l":
                    _txt(s, f"!!lbn{i}", _short(P[i]["title"], 18), 122, y - 32, 262, 64, nz, T["head"], T["accent"] if on else T["text"], 1.05, anchor="middle", align="right")
                else:
                    add_shape(s, f"!!lbq{i}", "circle", X + SZ + 24, y - 30, 60, 60, fill=T["accent"] if on else T["surface"], line=(T["accent"], 2, 0.8))
                    _txt(s, f"!!lbn{i}", str(i + 1), X + SZ + 24, y - 30, 60, 60, 20, T["head"], T["on_accent"] if on else T["text"], 1.0, anchor="middle", align="center")
        _detail(s, T, "lbt", k, P[k], 1272, 310, 520, 660, tz, bz, n)
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.2] * (n - 1), bg=T["bg"], first="fade", tag="label-diagram")


@kit("chalkboard-lesson", "content", "steps (2-5)", data="title, steps: [{math (formula or key line), note?}] (2-5), kicker?, result? (boxed at the end)",
     source=SRC, summary="A framed blackboard: the working appears line by line in chalk, the current line underlined, and the answer "
                         "gets a hand-drawn box. Numericals, derivations, grammar rules.")
def chalkboard_lesson(ctx, d, variant="A"):
    T = ctx.T
    st = d["steps"][:5]
    n = len(st)
    board, chalk = "#23352E", "#F4F1E6"
    a = T["accent"]
    while _contrast(a, board) < 4.6:
        a = mix(a, "#FFFFFF", 0.12)
    warm = "#F3D98B"
    has = any(q.get("note") for q in st)
    mw = 930 if has else 1500
    tz, th = _fit(d["title"], HAND, 58, 1480, 84, 1.0, 34)
    top = 262
    rh = (900 - (100 if d.get("result") else 0) - top) / n
    mz = _same([q["math"] for q in st], T["body"], 32, mw, rh - 18, 1.12, 16)
    nz = _same([q.get("note") for q in st], HAND, 32, 540, rh - 12, 1.0, 20)

    def draw(s, k):
        add_shape(s, "!!cbf", "round", 70, 60, 1780, 940, radius=18, fill="#8A5A34", shadow=(30, 12, 0.35))
        add_shape(s, "!!cbb", "rect", 98, 88, 1724, 884, fill=board)
        add_shape(s, "!!cbt", "rect", 98, 972, 1724, 18, fill="#6E4526")
        for i, c in enumerate((chalk, warm, a)):
            add_shape(s, f"!!cbc{i}", "pill", 1500 + i * 92, 962, 74, 14, fill=c)
        _txt(s, "!!cbh", d["title"], 160, 128, 1500, th + 8, tz, HAND, warm, 1.0, bold=True)
        add_path(s, "!!cbu", [(162, 236), (460, 231), (820, 238), (1130, 232)], width=4, color=mix(chalk, board, 0.35))
        for i, q in enumerate(st):
            if i > k:
                continue
            y = top + i * rh
            on = i == k
            _txt(s, f"!!cbm{i}", q["math"], 190, y, mw, rh, mz, T["body"], chalk if on else mix(chalk, board, 0.28), 1.12, anchor="middle")
            if q.get("note"):
                _txt(s, f"!!cbn{i}", q["note"], 1190, y, 570, rh, nz, HAND, a if on else mix(a, board, 0.35), 1.0, anchor="middle", bold=True)
        add_shape(s, "!!cbp", "rect", 160, top + k * rh + 10, 8, rh - 20, fill=a)
        if d.get("result") and k == n - 1:
            z, h = _fit(d["result"], T["head"], 34, 1180, 70, 1.05, 18)
            y = 862
            pts = [(300, y + 4), (900, y - 5), (1612, y + 2), (1622, y + 48), (1614, y + 92), (960, y + 97), (304, y + 90), (294, y + 46)]
            add_path(s, "!!cbx", pts, width=5, color=warm, closed=True)
            _txt(s, "!!cbr", d["result"], 330, y, 1260, 92, z, T["head"], warm, 1.05, anchor="middle", align="center")

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.0] * (n - 1), bg=mix(T["bg"], "#000000", 0.25) if T["dark"] else T["bg"], first="fade", tag="chalkboard-lesson")


@kit("code-window", "content", "steps (1-5)", data="title, kicker?, file?, code: [str] (<=12 lines, <=52 chars), steps: [{lines [first, last] (1-based), title, body}] (1-5), output? [str]",
     source=SRC, summary="An editor window with real, coloured code: a highlight bar moves to the lines being explained while the "
                         "explanation changes beside it; the output appears with the last step.")
def code_window(ctx, d, variant="A"):
    import fonts
    T = ctx.T
    code = [c.rstrip("\n").replace("\t", "    ") for c in d["code"][:12]]
    st = d["steps"][:5]
    n = len(st)
    out = (d.get("output") or [])[:3]
    X, Y, WW = 112, 292, 1080
    m = len(code)
    mono = T["mono"]
    HH = 693
    oh = 66 + 38 * len(out) if out else 0
    lh = min(56, (HH - 92 - oh) / m)
    z = min(21, lh / 2.35)
    while z > 12 and max(fonts.measure(c, mono, z) for c in code) > WW - 130:
        z -= 0.25
    bg, bar = "#14161C", "#20232C"
    kw = set("def class return import from for while if elif else in not and or try except finally with as lambda pass break continue True False None self "
             "const let var function new int float double char void public private static include using namespace std cout cin select where insert into values "
             "create table print printf await async".split())
    hot = T["accent"]
    while _contrast(hot, bg) < 5:
        hot = mix(hot, "#FFFFFF", 0.12)
    strc, com, num = "#B5D99C", "#7D8594", "#F0B77A"
    tz, bz = _sizes(T, st, 540, 620, t=38, b=23)

    def runs(line):
        res = []
        for mm in re.finditer(r"(\"[^\"]*\"|'[^']*')|(#.*|//.*)|(\b\d+(?:\.\d+)?\b)|([A-Za-z_]\w*)|(\s+|.)", line):
            t = mm.group(0)
            c = strc if mm.group(1) else com if mm.group(2) else num if mm.group(3) else hot if (mm.group(4) in kw) else "#E8EAF0"
            if res and res[-1][1]["color"] == c:
                res[-1] = (res[-1][0] + t, res[-1][1])
            else:
                res.append((t, {"color": c}))
        return res or [(" ", {"color": com})]

    def draw(s, k):
        _head(s, T, "cw", d, size=46, h=92)
        add_shape(s, "!!cww", "round", X, Y, WW, HH, radius=22, fill=bg, shadow=(34, 14, 0.35))
        add_shape(s, "!!cwb", "round", X, Y, WW, 60, radius=22, fill=bar)
        for i, c in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
            add_shape(s, f"!!cwd{i}", "circle", X + 26 + i * 32, Y + 21, 18, 18, fill=c)
        _txt(s, "!!cwf", d.get("file", "example"), X + 200, Y + 6, WW - 400, 48, 15, mono, "#AEB4C2", 1.2, anchor="middle", align="center")
        a, b = st[k]["lines"]
        a, b = max(1, a), min(m, b)
        y0 = Y + 76
        add_shape(s, "!!cwh", "rect", X + 8, y0 + (a - 1) * lh, WW - 16, (b - a + 1) * lh, fill=mix(hot, bg, 0.82))
        add_shape(s, "!!cwm", "rect", X + 8, y0 + (a - 1) * lh, 7, (b - a + 1) * lh, fill=hot)
        for i, c in enumerate(code):
            y = y0 + i * lh
            on = a <= i + 1 <= b
            _txt(s, f"!!cwn{i}", str(i + 1), X + 22, y, 50, lh, max(12, z * 0.8), mono, "#E8EAF0" if on else "#5C6372", 1.2, anchor="middle", align="right")
            _txt(s, f"!!cwl{i}", c or " ", X + 96, y, WW - 110, lh, z, mono, "#E8EAF0", 1.2, anchor="middle", wrap=False, runs=runs(c))
        if out:
            oy = Y + HH - oh
            add_shape(s, "!!cwo", "round", X + 8, oy, WW - 16, oh - 8, radius=16, fill=bar)
            _txt(s, "!!cwol", "OUTPUT", X + 34, oy + 8, 300, 30, 12, mono, "#AEB4C2", 1.2)
            if k == n - 1:
                for i, o in enumerate(out):
                    _txt(s, f"!!cwx{i}", o, X + 34, oy + 38 + i * 38, WW - 70, 38, min(18, z + 1), mono, strc, 1.2, wrap=False)
        _detail(s, T, "cwt", k, dict(st[k], label=f"Line {a}" if a == b else f"Lines {a}-{b}"), 1256, 300, 540, 670, tz, bz)
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.0] * (n - 1), bg=T["bg"], first="fade", tag="code-window")


@kit("news-front", "content", "2", data="paper (newspaper name), headline, date?, lead, columns: [{title, body}] (2-3), image?, icon?", source=SRC,
     summary="Front page: a folded newspaper spins open to a full page with masthead, big headline, lead and two or three "
             "columns. History events, current affairs, case studies.")
def news_front(ctx, d, variant="A"):
    T = ctx.T
    paper, ink = "#F6F1E4", "#1D1A17"
    cols = d["columns"][:3]
    n = len(cols)
    mz = _fit(d["paper"], "Playfair Display SemiBold", 50, 1300, 96, 1.0, 24)[0]
    hz, hh = _fit(d["headline"], "Playfair Display SemiBold", 56, 1560, 190, 1.02, 30)
    pw = 420
    cw = (1580 - pw - 40 - 36 * (n - 1)) / n
    pen = T["accent"]
    while _contrast(pen, paper) < 4.5:
        pen = mix(pen, "#000000", 0.12)

    def draw(s, k):
        if k == 0:
            m = Sheet(s, 560, 180, 800, 720, -8)
            m.shape("!!nfp", fill=paper, shadow=(34, 14, 0.35))
            m.text("!!nfm", d["paper"], 40, 40, 720, 120, _fit(d["paper"], "Playfair Display SemiBold", 40, 700, 110, 1.0, 20)[0], "Playfair Display SemiBold", ink, 1.0,
                   anchor="middle", align="center")
            m.shape("!!nfr1", "rect", 40, 172, 720, 5, fill=ink)
            z = _fit(d["headline"], "Playfair Display SemiBold", 52, 700, 420, 1.02, 24)[0]
            m.text("!!nfh", d["headline"], 40, 210, 720, 440, z, "Playfair Display SemiBold", ink, 1.02, anchor="middle", align="center")
            return
        m = Sheet(s, 112, 44, 1696, 1000, 0)
        m.shape("!!nfp", fill=paper, shadow=(34, 14, 0.35))
        _txt(s, "!!nfm", d["paper"], 170, 66, 1580, 100, mz, "Playfair Display SemiBold", ink, 1.0, anchor="middle", align="center")
        add_shape(s, "!!nfr1", "rect", 170, 172, 1580, 5, fill=ink)
        add_shape(s, "!!nfr2", "rect", 170, 222, 1580, 2, fill=ink)
        _txt(s, "!!nfd", (d.get("date") or "Special edition").upper(), 170, 178, 780, 44, 13, T["mono"], ink, 1.2, anchor="middle")
        if ctx.brand:
            _txt(s, "!!nfb", ctx.brand.upper(), 970, 178, 780, 44, 13, T["mono"], ink, 1.2, anchor="middle", align="right")
        _txt(s, "!!nfh", d["headline"], 170, 244, 1580, hh + 8, hz, "Playfair Display SemiBold", ink, 1.02, align="center")
        y = 244 + hh + 22
        lz, lh = _fit(d["lead"], T["body"], 25, 1400, 110, 1.3, 17)
        _txt(s, "!!nfl", d["lead"], 250, y, 1420, lh + 8, lz, T["body"], "#4A443D", 1.3, align="center")
        y += lh + 26
        add_shape(s, "!!nfr3", "rect", 170, y, 1580, 2, fill=ink)
        y += 26
        room = 1010 - y
        Sheet(s, 170, y, pw, room).pic(ctx, "!!nfi", d.get("image"), 0, 0, pw, room, mix(pen, paper, 0.72), pen, d.get("icon") or d["headline"])
        tz = _same([c["title"] for c in cols], "Playfair Display SemiBold", 27, cw, 76, 1.05, 17)
        th = max(_tall(c["title"], "Playfair Display SemiBold", tz, cw, 1.05) for c in cols)
        bz = _same([c["body"] for c in cols], T["body"], 21, cw, room - th - 22, 1.32, 14)
        for i, c in enumerate(cols):
            x = 170 + pw + 40 + i * (cw + 36)
            if i:
                add_shape(s, f"!!nfv{i}", "rect", x - 19, y, 2, room, fill="#BDB4A2")
            _txt(s, f"!!nft{i}", c["title"], x, y, cw + 4, th + 6, tz, "Playfair Display SemiBold", pen, 1.05)
            _txt(s, f"!!nfc{i}", c["body"], x, y + th + 16, cw + 4, room - th - 16, bz, T["body"], ink, 1.32)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.5], bg=_desk(ctx, "plain"), first="fade", tag="news-front")


@kit("evidence-board", "content", "clues (3-5)", data="title, kicker?, clues: [{title, body, image?, icon?}] (3-5)", source=SRC,
     summary="Detective board: photos and notes are pinned on cork and a red thread runs from clue to clue; the current one "
             "comes forward with its full text. Causes, crimes, historical puzzles, case studies.")
def evidence_board(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    cl = d["clues"][:5]
    n = len(cl)
    cork, thread = "#B98B5E", "#C62828"
    step = 1640 / n
    pins = [(140 + step * (i + 0.5), 306 + (0 if i % 2 == 0 else 56)) for i in range(n)]
    tz = _same([c["title"] for c in cl], T["head"], 38, 1010, 56, 1.05, 22)
    bz = _same([c.get("body") for c in cl], T["body"], 25, 1010, 210, 1.35, 16)
    cz = _same([_short(c["title"], 20) for c in cl], HAND, 28, 200, 58, 0.95, 18)
    hz, hh = _fit(d["title"], T["head"], 40, 1420, 62, 1.0, 22)

    def draw(s, k):
        add_shape(s, "!!evf", "rect", 40, 36, 1840, 1008, fill="#5B3B22", shadow=(24, 8, 0.3))
        add_shape(s, "!!evc", "rect", 66, 62, 1788, 956, fill=cork)
        t = Sheet(s, 960 - 760, 84, 1520, 112, -0.4)
        t.shape("!!evt", fill=P["paper"], shadow=(10, 4, 0.25))
        t.text("!!evh", d["title"], 40, 6, 1440, 100, hz, T["head"], INK, 1.0, anchor="middle", align="center")
        # the thread hangs behind the photos so it never crosses their captions
        add_line(s, "!!evz", pins[k][0], pins[k][1] + 200, 960 + (pins[k][0] - 960) * 0.35, 672, width=5, color=thread)
        for i, c in enumerate(cl):
            px, py = pins[i]
            sh = Sheet(s, px - 118, py - 14, 236, 270, [-4, 3, -2, 5, -3][i])
            sh.shape(f"!!evp{i}", fill="#FFFFFF", shadow=(16, 7, 0.3))
            sh.pic(ctx, f"!!evi{i}", c.get("image"), 16, 26, 204, 164, P["tints"][i % 4] if i != k else P["strong"], P["pen"] if i != k else P["on"], c.get("icon") or c["title"])
            sh.text(f"!!evn{i}", _short(c["title"], 20), 14, 196, 208, 66, cz, HAND, INK, 0.95, bold=True, anchor="middle", align="center")
        for i in range(n - 1):
            lit = i < k
            add_line(s, f"!!evl{i}", pins[i][0], pins[i][1], pins[i + 1][0] if lit else pins[i][0] + 1, pins[i + 1][1] if lit else pins[i][1] + 1, width=5, color=thread)
        for i in range(n):
            add_shape(s, f"!!evd{i}", "circle", pins[i][0] - 13, pins[i][1] - 13, 26, 26, fill=thread if i <= k else "#E9E2D3", shadow=(5, 3, 0.4))
        note = Sheet(s, 340, 668, 1240, 318, 0.5)
        note.shape("!!evs", fill=P["tints"][2], shadow=(18, 8, 0.3))
        q = cl[k]
        _txt(s, f"!!evk{k}", str(k + 1), 376, 690, 130, 270, 84, HAND, thread, 1.0, bold=True, anchor="middle", align="center")
        th = _tall(q["title"], T["head"], tz, 1010, 1.05)
        bh = _tall(q.get("body"), T["body"], bz, 1010, 1.35) if q.get("body") else 0
        y = 827 - (th + 14 + bh) / 2
        _txt(s, f"!!evq{k}", q["title"], 526, y, 1020, th + 6, tz, T["head"], INK, 1.05)
        if bh:
            _txt(s, f"!!evb{k}", q["body"], 526, y + th + 14, 1020, bh + 8, bz, T["body"], "#3B332C", 1.35)

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.3] * (n - 1), bg=mix(T["bg"], "#000000", 0.2) if T["dark"] else T["bg"], first="fade", tag="evidence-board")


@kit("phone-screens", "content", "screens (2-4)", data="title, kicker?, screens: [{title, body, bars? [str] (0-4 short UI lines), icon?, image?}] (2-4)", source=SRC,
     summary="App mockup: a phone in the middle swipes to the next screen on each slide with its explanation beside it. Apps, "
             "campaigns, user journeys, services.")
def phone_screens(ctx, d, variant="A"):
    T = ctx.T
    sc = d["screens"][:4]
    n = len(sc)
    PX, PY, PW, PH = 230, 60, 470, 960
    tones = _tones(T)
    hw = 960
    tz, bz = _sizes(T, sc, 900, 470, t=48, b=26)
    uz = _same([b for q in sc for b in (q.get("bars") or [])[:4]], T["body"], 17, PW - 170, 46, 1.15, 12) if any(q.get("bars") for q in sc) else 15
    sz = _same([_short(q["title"], 24) for q in sc], T["head"], 27, PW - 90, 78, 1.05, 16)

    def draw(s, k):
        add_shape(s, "!!phd", "circle", PX + PW / 2 - 350, 190, 700, 700, fill=mix(T["accent"], T["bg"], 0.80))
        add_shape(s, "!!phb", "round", PX, PY, PW, PH, radius=70, fill="#15161A", shadow=(40, 18, 0.35))
        add_shape(s, "!!phs", "round", PX + 16, PY + 16, PW - 32, PH - 32, radius=56, fill=T["bg"] if not T["dark"] else mix(T["bg"], "#FFFFFF", 0.05))
        q = sc[k]
        col = tones[k % 2]
        add_shape(s, f"!!phh", "round", PX + 34, PY + 80, PW - 68, 330, radius=36, fill=col)
        img = ctx.img(q.get("image")) if q.get("image") else None
        if img:
            from morphkit import add_image
            add_image(s, f"!!phi{k}", img, PX + 34, PY + 80, PW - 68, 330, mask="round", radius=36, focus=ctx.focus(q.get("image")))
        else:
            add_icon(s, f"!!phi{k}", ctx.icon(q.get("icon") or q["title"]), PX + PW / 2 - 90, PY + 155, 180, color=_on(col), stroke=1.2)
        add_shape(s, "!!phn", "pill", PX + PW / 2 - 64, PY + 32, 128, 32, fill="#15161A")
        _txt(s, f"!!pht{k}", _short(q["title"], 24), PX + 44, PY + 430, PW - 88, 84, sz, T["head"], T["text"], 1.05, anchor="middle")
        for j, b in enumerate((q.get("bars") or [])[:4]):
            y = PY + 528 + j * 82
            add_shape(s, f"!!phr{j}", "round", PX + 40, y, PW - 80, 70, radius=22, fill=T["surface"], line=(T["text"], 1.5, 0.15))
            add_shape(s, f"!!phc{j}", "circle", PX + 58, y + 18, 34, 34, fill=tones[(j + k) % 2])
            _txt(s, f"!!phx{k}_{j}", b, PX + 112, y + 4, PW - 166, 62, uz, T["body"], T["text"], 1.15, anchor="middle")
        for j in range(n):
            w = 44 if j == k else 14
            x = PX + PW / 2 - (14 * (n - 1) + 44 + 12 * (n - 1)) / 2 + sum((44 if a == k else 14) + 12 for a in range(j))
            add_shape(s, f"!!phg{j}", "pill", x, PY + PH - 72, w, 14, fill=T["accent"] if j == k else mix(T["text"], T["bg"], 0.7))
        _head(s, T, "ph", d, x=850, y=128, w=hw, size=42, h=132)
        _detail(s, T, "phe", k, q, 850, 400, 900, 540, tz, bz, n)
        label(s, "!!pageno", f"{len(ctx.prs.slides):02d}", 1688, 1010, T, w=120, align="right")

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.3] * (n - 1), bg=T["bg"], first="fade", tag="phone-screens")


@kit("game-quest", "content", "levels (3-5)", data="title, kicker?, levels: [{title, body, icon?}] (3-5), reward? (last line)", source=SRC,
     summary="Level map: a dotted path of stages, the player marker jumps to the next level and an XP bar fills up while the quest card "
             "explains it. Steps, skills, goals, for young or playful audiences.")
def game_quest(ctx, d, variant="A"):
    T = ctx.T
    lv = d["levels"][:5]
    n = len(lv)
    xs = [230 + 1460 * i / (n - 1) for i in range(n)]
    ys = [486 + (52 if i % 2 else -22) for i in range(n)]
    tz = _same([i["title"] for i in lv], T["head"], 38, 1160, 60, 1.05, 22)
    bz = _same([i.get("body") for i in lv], T["body"], 25, 1160, 170, 1.32, 16)

    def draw(s, k):
        _head(s, T, "gq", d, size=46, h=88)
        add_shape(s, "!!gqb", "pill", 1290, 60, 518, 34, fill=T["surface"], line=(T["text"], 2, 0.4))
        add_shape(s, "!!gqx", "pill", 1295, 65, max(24, 508 * (k + 1) / n), 24, fill=T["accent"])
        for i in range(n - 1):
            for j in range(1, 8):
                t = j / 8
                x, y = xs[i] + (xs[i + 1] - xs[i]) * t, ys[i] + (ys[i + 1] - ys[i]) * t
                add_shape(s, f"!!gqo{i}{j}", "circle", x - 7, y - 7, 14, 14, fill=T["accent"] if i < k else mix(T["text"], T["bg"], 0.72))
        for i, q in enumerate(lv):
            on, done = i == k, i < k
            r = 74 if on else 54
            c = T["accent"] if on else (T["accent2"] if done else T["surface"])
            add_shape(s, f"!!gqs{i}", "circle", xs[i] - r, ys[i] - r + 10, 2 * r, 2 * r, fill=mix(c, "#000000", 0.35))
            add_shape(s, f"!!gqc{i}", "circle", xs[i] - r, ys[i] - r, 2 * r, 2 * r, fill=c, line=(T["text"], 3, 0.85 if on or done else 0.25))
            z = r * 0.95
            add_icon(s, f"!!gqi{i}", ctx.icon(q.get("icon") or q["title"]) if on or done else "lock", xs[i] - z / 2, ys[i] - z / 2, z,
                     color=_on(c) if on or done else T["muted"], stroke=1.8)
        px = xs[k]
        add_path(s, "!!gqm", [(px - 22, ys[k] - 128), (px + 22, ys[k] - 128), (px, ys[k] - 92)], width=0, closed=True, fill=T["accent"])
        cy, ch = 660, 326
        add_shape(s, "!!gqd2", "rect", 124, cy + 12, 1696, ch, fill=mix(T["text"], T["bg"], 0.55))
        add_shape(s, "!!gqd", "rect", 112, cy, 1696, ch, fill=T["surface"], line=(T["text"], 4, 1))
        _txt(s, f"!!gqn{k}", "LEVEL", 150, cy + 60, 260, 40, 17, T["mono"], T["muted"], 1.2, align="center")
        _txt(s, f"!!gqk{k}", str(k + 1), 150, cy + 92, 260, 180, 84, T["head"], T["accent"], 1.0, align="center", anchor="middle")
        add_shape(s, "!!gqv", "rect", 440, cy + 44, 3, ch - 88, fill=mix(T["text"], T["bg"], 0.6))
        q = lv[k]
        th = _tall(q["title"], T["head"], tz, 1160, 1.05)
        bh = _tall(q.get("body"), T["body"], bz, 1160, 1.32) if q.get("body") else 0
        rw = d.get("reward") if k == n - 1 else None
        y = cy + ch / 2 - (th + 14 + bh + (54 if rw else 0)) / 2
        _txt(s, f"!!gqt{k}", q["title"], 490, y, 1180, th + 6, tz, T["head"], T["text"], 1.05)
        if bh:
            _txt(s, f"!!gqe{k}", q["body"], 490, y + th + 14, 1180, bh + 6, bz, T["body"], T["muted"], 1.32)
        if rw:
            _spark(s, "!!gqr", 506, y + th + bh + 48, 18, T["accent"])
            _txt(s, "!!gqw", rw, 540, y + th + bh + 24, 1130, 48, _fit(rw, T["head"], 22, 1120, 44, 1.0, 14)[0], T["head"], T["accent"], 1.0, anchor="middle")

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.2] * (n - 1), bg=T["bg"], first="fade", tag="game-quest")


@kit("geo-frame", "section", "2", data="title, kicker?, arabic? (original text), body? (translation or line), source? (reference as given)", source=SRC,
     summary="An eight-point star pattern turns and opens into a framed arch holding a verse, quotation or part title with its "
             "translation and reference. Islamic studies, heritage, Urdu poetry.")
def geo_frame(ctx, d, variant="A"):
    T = ctx.T
    ctx.section = None
    ar = d.get("arabic")
    af = T.get("arabic", "Amiri")
    az, ah = _fit(ar, af, 54, 1080, 270, 1.8, 28) if ar else (0, 0)
    tz, th = _hfit(T, d["title"], 58 if not ar else 38, 1080, 200 if not ar else 100, 1.05, 24)
    bz, bh = _fit(d.get("body"), T["body"], 25, 1000, 190, 1.4, 16)
    ln = mix(T["accent"], T["bg"], 0.35)

    def star(s, name, cx, cy, r, rot, fill, w=3):
        for j in range(2):
            add_shape(s, f"{name}{j}", "rect", cx - r, cy - r, 2 * r, 2 * r, fill=fill, line=(ln, w, 1), rot=rot + 45 * j)

    def draw(s, k):
        for i, (x, y) in enumerate(((0, 0), (1920, 0), (0, 1080), (1920, 1080), (0, 540), (1920, 540))):
            cx = 960 + (x - 960) * (0.42 if k == 0 else 1.0)
            cy = 540 + (y - 540) * (0.45 if k == 0 else 1.0)
            star(s, f"!!gfs{i}", cx, cy, 120 if k == 0 else 168, 0 if k == 0 else 45, None)
            star(s, f"!!gfi{i}", cx, cy, 62 if k == 0 else 92, 22.5 if k == 0 else 0, mix(T["accent"], T["bg"], 0.80), 2)
        r = 200 if k == 0 else 20
        star(s, "!!gfc", 960, 540 if k == 0 else 96, r, 0 if k == 0 else 45, T["accent"] if k == 0 else mix(T["accent"], T["bg"], 0.2))
        if k == 0:
            if d.get("kicker"):
                _txt(s, "!!gfk0", d["kicker"], 830, 440, 260, 200, _fit(d["kicker"], T["head"], 34, 250, 190, 1.05, 16)[0], T["head"], T["on_accent"], 1.05,
                     anchor="middle", align="center")
            return
        add_shape(s, "!!gff", "round", 340, 140, 1240, 800, radius=26, fill=T["surface"], line=(T["accent"], 4, 1))
        add_shape(s, "!!gfg", "round", 360, 160, 1200, 760, radius=18, fill=None, line=(T["accent"], 1.5, 0.6))
        parts = [(54 if d.get("kicker") else 0), (ah + 56 if ar else 0), th, (bh + 30 if d.get("body") else 0), (54 if d.get("source") else 0)]
        y = 540 - sum(parts) / 2
        if d.get("kicker"):
            label(s, "!!gfk", d["kicker"], 420, y, T, w=1080, color=T["accent"], size=15, align="center")
        y += parts[0]
        if ar:
            _txt(s, "!!gfa", ar, 410, y, 1100, ah + 10, az, af, T["text"], 1.8, align="center")
            y += parts[1]
        headline(s, "!!gft", d["title"], 410, y, 1100, th + 8, T, size=tz, align="center", line_spacing=1.05, fit=False,
                 color=T["accent"] if ar else T["text"], accent="serif")
        y += th + 30
        if d.get("body"):
            _txt(s, "!!gfb", d["body"], 450, y, 1020, bh + 8, bz, T["body"], T["muted"], 1.4, align="center")
            y += bh + 24
        if d.get("source"):
            label(s, "!!gfr", d["source"], 420, y, T, w=1080, color=T["accent"], size=14, align="center")

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.8], bg=T["bg"], first="fade", tag="geo-frame")
