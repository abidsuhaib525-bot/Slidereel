"""
scene_kits.py — scenes where the TOPIC itself moves: a crowd that multiplies, people who leave a group, a tank that
drains, a city that rises. All of them use one cast of figures with deck-wide names (!!fg0h, !!fg0b, ...), and the
plan's "motif" keeps the same cast at the foot of every other slide, so the actors walk through the whole deck.

Only preset outlines are used (circle, arch, rect), because PowerPoint morphs those cleanly.
"""
from __future__ import annotations

import math

from icons import add_icon
from kits import kit
from kits.pinterest_kits import HAND, _fit, _head, _hfit, _same, _tall, _txt
from morphkit import _contrast, add_line, add_shape, headline, label, mix, scene

W, H = 1920, 1080
SRC = "SlideReel original: topic actors"
CAST = 30                                       # figures that exist on every crowd slide


def tones(T):
    """Skin-neutral cast colours from the theme: support, quieter support, text, never the signal colour."""
    a, bg, t = T["accent2"], T["bg"], T["text"]
    return [a, mix(a, t, 0.35), mix(a, bg, 0.30), mix(t, bg, 0.35), mix(a, t, 0.65)]


def figure(s, ctx, i, cx, foot, h, color, icon=None, alpha=None, edge=None):
    """Figure i, standing with its feet at `foot`: a person (head + body) or an icon of the topic."""
    if icon:
        add_icon(s, f"!!fg{i}p", icon, cx - h / 2, foot - h, h, color=color, stroke=2.0)
        return
    f = (color, alpha) if alpha is not None else color
    d = h * 0.40
    add_shape(s, f"!!fg{i}b", "arch", cx - h * 0.31, foot - h * 0.54, h * 0.62, h * 0.54, fill=f, adj=[0.5, 0.0],
              line=(edge, 5, 1) if edge else None)
    add_shape(s, f"!!fg{i}h", "circle", cx - d / 2, foot - h, d, d, fill=f, line=(edge, 5, 1) if edge else None)


def _icon(ctx, d):
    n = d.get("figure") or getattr(ctx, "motif_icon", None)
    return None if n in (None, "person", "people") else ctx.icon(n)


def _words(s, T, key, k, it, x, w, y, h, tz, bz, tone=None):
    """Kicker/label, title, body: centred in a column. Names are shared by all scenes of this module."""
    th = _tall(it["title"], T["head"], tz, w, 1.04)
    bh = _tall(it.get("body"), T["body"], bz, w, 1.36) if it.get("body") else 0
    yy = y + max(0, (h - th - bh - 24) / 2)
    _txt(s, f"!!{key}t{k}", it["title"], x, yy, w + 6, th + 8, tz, T["head"], T["text"], 1.04)
    if bh:
        _txt(s, f"!!{key}b{k}", it["body"], x, yy + th + 24, w + 6, bh + 8, bz, T["body"], T["muted"], 1.36)


@kit("crowd-cover", "opener", "2", data="title, kicker?, sub?, lead (one sentence about ONE person / thing), figure? (person | icon name)", source=SRC,
     summary="One large figure stands alone with a sentence about one person; then a whole crowd steps out from behind it, "
             "fills the foot of the slide and the title appears above. Population, society, customers, patients, students.")
def crowd_cover(ctx, d, variant="A"):
    T = ctx.T
    ic = _icon(ctx, d)
    tn = tones(T)
    sz, th = _hfit(T, d["title"], 96, 1690, 210, 1.0, 40)
    lz, lh = _fit(d["lead"], T["head"], 46, 860, 420, 1.12, 24)
    bz, bh = _fit(d.get("sub"), T["body"], 27, 1200, 90, 1.35, 18)
    rows = [(9, 0.0, 800, 220), (10, 0.5, 950, 250), (11, 0.0, 1110, 280)]
    spots = []
    for r, (m, sh, foot, hh) in enumerate(rows):
        st = 1920 / (m - 0.4)
        spots += [((j + 0.3 + sh * 0.5) * st, foot, hh) for j in range(m)]
    hero = 9 + 4                                         # stands in the middle row, keeps the signal colour

    def draw(s, k):
        order = [i for i in range(CAST) if i != hero] + ([hero] if k == 0 else [])
        order = sorted(range(CAST), key=lambda i: (spots[i][1], i)) if k else order
        for i in order:
            c = T["accent"] if i == hero else tn[(i * 7) % 5]
            if k == 0:
                x, foot, hh = (480, 1000, 720) if i == hero else (480, 990, 250)
            else:
                x, foot, hh = spots[i]
            figure(s, ctx, i, x, foot, hh, c, ic, edge=T["bg"])
        if k == 0:
            _txt(s, "!!cclead", d["lead"], 850, 540 - lh / 2, 880, lh + 8, lz, T["head"], T["text"], 1.12)
        else:
            y = 130
            if d.get("kicker"):
                label(s, "!!cck", d["kicker"], 112, y - 34, T, w=1500, color=T["accent"], size=16)
            headline(s, "!!cct", d["title"], 112, y + 16, 1720, th + 10, T, size=sz, line_spacing=1.0, fit=False)
            if d.get("sub"):
                _txt(s, "!!ccs", d["sub"], 112, y + 16 + th + 18, 1230, bh + 8, bz, T["body"], T["muted"], 1.35)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.9], bg=T["bg"], first="fade", tag="crowd-cover")


@kit("crowd-grow", "data", "steps (2-5)", data="steps: [{label (year), count (figures, 1-30), value (text as in the source), title, body?}] (2-5), unit (what one figure stands for), figure?, plot? (caption of the area)",
     source=SRC, summary="A picture chart: every figure stands for the same number. On each slide new figures split off from the "
                         "ones already there until the same plot of ground is packed. Growth of people, cars, cases, trees.")
def crowd_grow(ctx, d, variant="A"):
    T = ctx.T
    ic = _icon(ctx, d)
    tn = tones(T)
    st = d["steps"][:5]
    n = len(st)
    top = max(c["count"] for c in st)
    X0, Y0, WW, HH = 850, 130, 958, 850
    cols = 6 if top > 20 else 5 if top > 12 else 4
    rows = math.ceil(top / cols)
    cw, ch = (WW - 60) / cols, (HH - 100) / rows
    fh = min(ch * 0.90, cw * 1.35)
    # people settle from the middle outwards, so the crowd visibly spreads
    cells = sorted([(r, c) for r in range(rows) for c in range(cols)], key=lambda q: (abs(q[0] - (rows - 1) / 2) + abs(q[1] - (cols - 1) / 2) * 0.9, q))[:top]
    pos = [(X0 + 30 + cw * (c + 0.5), Y0 + 20 + ch * (r + 1) - ch * 0.05) for r, c in cells]
    pos += [pos[0]] * (CAST - len(pos))
    tz = _same([i["title"] for i in st], T["head"], 44, 640, 220, 1.04, 24)
    bz = _same([i.get("body") for i in st], T["body"], 24, 640, 230, 1.36, 16)
    vz = _same([i["value"] for i in st], T["head"], 92, 650, 200, 1.0, 40)

    def draw(s, k):
        q = st[k]
        add_shape(s, "!!plot", "round", X0, Y0, WW, HH, radius=40, fill=T["surface"], line=(T["accent2"], 3, 0.8))
        c = max(1, int(q["count"]))
        prev = max(1, int(st[k - 1]["count"])) if k else 0
        shown = [(pos[i][1], i) for i in range(CAST)]
        for _, i in sorted(shown, key=lambda z: (z[1] < c, z[0])):
            x, foot = pos[i] if i < c else pos[i % c]
            new = i < c and k and i >= prev
            figure(s, ctx, i, x, foot, fh if i < c else fh * 0.96, T["accent"] if new or i == 0 else tn[(i * 7) % 5], ic)
        label(s, "!!cgu", d.get("unit", ""), X0 + 30, Y0 + HH + 16, T, w=WW - 60, color=T["muted"], size=14)
        label(s, f"!!cgl{k}", q["label"], 112, 170, T, w=640, color=T["accent"], size=20)
        _txt(s, f"!!cgv{k}", q["value"], 108, 226, 700, vz * 2.1, vz, T["head"], T["accent"], 1.0)
        _words(s, T, "cg", k, q, 112, 640, 214 + vz * 2.1 + 30, 960 - (214 + vz * 2.1 + 30), tz, bz)
        ctx.furniture(s, page=False)

    return scene(ctx.prs, n, draw, durations=[1.2] + [1.7] * (n - 1), bg=T["bg"], first="fade", tag="crowd-grow")


@kit("people-share", "data", "steps (1-4)", data="kicker?, steps: [{percent (real), title, body?, group (name of the people who step out)}] (1-4), total? (10|20|25, default 25), base? (name of all)", source=SRC,
     summary="A percentage told with people: out of 25 figures the exact share walks out of the group in the signal colour. "
             "Next slide, another share leaves. Out-of-school children, voters, patients, survey answers.")
def people_share(ctx, d, variant="A"):
    T = ctx.T
    ic = _icon(ctx, d)
    tn = tones(T)
    st = d["steps"][:4]
    tot = int(d.get("total", 25))
    cols = 5
    rows = math.ceil(tot / cols)
    X0, X1, Y0 = 800, 1390, 190
    cw, ch = (X1 - X0) / cols, 760 / rows
    fh = min(ch * 0.92, cw * 1.35)
    home = [(X0 + cw * (i % cols + 0.5), Y0 + ch * (i // cols + 1)) for i in range(tot)]
    tz = _same([i["title"] for i in st], T["head"], 46, 600, 220, 1.04, 24)
    bz = _same([i.get("body") for i in st], T["body"], 24, 600, 260, 1.36, 16)

    def draw(s, k):
        q = st[k]
        m = max(1, min(tot, round(float(q["percent"]) * tot / 100)))
        ocol = 2 if m <= 12 else 3
        ow = 380 / ocol
        orow = math.ceil(m / ocol)
        oh = min(ch, 760 / orow)
        add_shape(s, "!!plot", "round", 1436, 160, 372, 830, radius=40, fill=mix(T["accent"], T["bg"], 0.80), line=(T["accent"], 3, 0.9))
        leave = [i for i in range(tot) if (i * 7 + k * 3) % tot < m] if math.gcd(7, tot) == 1 else list(range(m))
        for i in range(tot):
            if i in leave:
                j = leave.index(i)
                x, foot = 1436 - 4 + ow * (j % ocol + 0.5), 160 + (830 - orow * oh) / 2 + oh * (j // ocol + 1) - oh * 0.04
                figure(s, ctx, i, x, foot, min(fh, oh * 0.90), T["accent"], ic)
            else:
                figure(s, ctx, i, *home[i], fh, tn[(i * 7) % 5], ic)
        for i in range(tot, CAST):
            figure(s, ctx, i, home[i % tot][0], 1500, fh, tn[0], ic)
        pv = f"{float(q['percent']):g}%"
        label(s, "!!psk", d.get("kicker", ""), 112, 150, T, w=640, color=T["accent"], size=16)
        _txt(s, f"!!psv{k}", pv, 106, 200, 640, 250, _fit(pv, T["head"], 116, 620, 240, 1.0, 50)[0], T["head"], T["accent"], 1.0)
        _words(s, T, "ps", k, q, 112, 600, 460, 500, tz, bz)
        label(s, "!!psb", d.get("base", ""), X0, 1006, T, w=590, color=T["muted"], size=14, align="center")
        label(s, f"!!psg{k}", q.get("group", ""), 1436, 1006, T, w=372, color=T["accent"], size=14, align="center")
        ctx.furniture(s, page=False)

    return scene(ctx.prs, len(st), draw, durations=[1.3] + [1.7] * (len(st) - 1), bg=T["bg"], first="fade", tag="people-share")


@kit("tank-level", "data", "steps (2-5)", data="kicker?, steps: [{label, value (number), title, body?}] (2-5), unit, line? {value, label}, color? (#hex of the content, default water blue)", source=SRC,
     summary="A glass tank filled to the true level of each value: the surface sinks (or rises) from slide to slide past a marked "
             "limit line. Water, energy, savings, forest cover, blood sugar, battery.")
def tank_level(ctx, d, variant="A"):
    T = ctx.T
    st = d["steps"][:5]
    n = len(st)
    top = max(float(q["value"]) for q in st) * 1.04
    X, Y, WW, HH = 1130, 150, 500, 820
    col = d.get("color") or "#3FA9DC"
    unit = d.get("unit", "")
    tz = _same([i["title"] for i in st], T["head"], 50, 780, 230, 1.04, 26)
    bz = _same([i.get("body") for i in st], T["body"], 25, 780, 260, 1.36, 16)
    vt = [f"{float(q['value']):,.0f}" if float(q["value"]) >= 100 else f"{float(q['value']):g}" for q in st]
    vz = _same(vt, T["head"], 104, 640, 220, 1.0, 50)

    def draw(s, k):
        q = st[k]
        lv = (HH - 36) * float(q["value"]) / top
        y = Y + HH - 18 - lv
        add_shape(s, "!!tkg", "round", X, Y, WW, HH, radius=46, fill=T["surface"], line=(T["text"], 5, 0.55))
        for i in range(6):                                       # drops leave the tap; fewer the lower the level
            yy = Y + 70 + i * 60
            on = yy < y - 30 and i < 5 - k * 2
            add_shape(s, f"!!tkd{i}", "circle", X + WW / 2 - 9, yy if on else y - 6, 18, 24, fill=mix(col, "#FFFFFF", 0.25))
        add_shape(s, "!!tkw", "rect", X + 18, y, WW - 36, lv, fill={"linear": 90, "stops": [(0, mix(col, "#FFFFFF", 0.18)), (1, mix(col, "#000000", 0.28))]})
        add_shape(s, "!!tks", "circle", X + 18, y - 15, WW - 36, 30, fill=mix(col, "#FFFFFF", 0.45))
        for i in range(1, 5):
            add_shape(s, f"!!tkm{i}", "rect", X + WW - 62, Y + HH * i / 5, 40, 4, fill=mix(T["text"], T["surface"], 0.45))
        ln = d.get("line")
        if ln:
            ly = Y + HH - 18 - (HH - 36) * float(ln["value"]) / top
            add_shape(s, "!!tkl", "rect", X - 40, ly - 2, WW + 80, 5, fill=T["accent"])
            z, h = _fit(ln["label"], T["body"], 18, 150, 110, 1.15, 13)
            _txt(s, "!!tkt", ln["label"], X + WW + 52, ly - h / 2, 156, h + 4, z, T["body"], T["accent"], 1.15)
        label(s, "!!tkk", d.get("kicker", ""), 112, 150, T, w=880, color=T["accent"], size=16)
        label(s, f"!!tka{k}", q["label"], 112, 214, T, w=700, color=T["muted"], size=20)
        _txt(s, f"!!tkv{k}", vt[k], 106, 252, 800, vz * 2.1, vz, T["head"], T["accent"] if k == n - 1 else T["text"], 1.0)
        label(s, "!!tku", unit, 112, 256 + vz * 2.1, T, w=800, color=T["muted"], size=15)
        y1 = 256 + vz * 2.1 + 50
        _words(s, T, "tk", k, q, 112, 780, y1, 960 - y1, tz, bz)
        ctx.furniture(s, page=False)

    return scene(ctx.prs, n, draw, durations=[1.3] + [2.0] * (n - 1), bg=T["bg"], first="fade", tag="tank-level")


@kit("city-rise", "content", "steps (2-5)", data="kicker?, steps: [{title, body?, stat?, stat_label?}] (2-5)", source=SRC,
     summary="A skyline grows out of the ground on every slide while the space between the houses disappears: small homes first, "
             "towers at the end, one lit in the signal colour. Cities, housing, infrastructure, construction, companies.")
def city_rise(ctx, d, variant="A"):
    T = ctx.T
    st = d["steps"][:5]
    n = len(st)
    B = 11
    base = 1080
    fin = [430, 610, 380, 720, 520, 840, 470, 660, 560, 760, 400]
    wd = [150, 128, 170, 136, 158, 142, 176, 130, 160, 138, 170]
    tz = _same([i["title"] for i in st], T["head"], 50, 700, 230, 1.04, 26)
    bz = _same([i.get("body") for i in st], T["body"], 25, 700, 250, 1.36, 16)
    vs = [str(i["stat"]) for i in st if i.get("stat")]
    vz = _same(vs, T["head"], 88, 700, 190, 1.0, 40) if vs else 80
    skin = [mix(T["accent2"], T["bg"], 0.15 + 0.10 * (i * 3 % 5)) for i in range(B)]

    def draw(s, k):
        g = (k + 1) / n
        lit = [5, 9, 3, 7, 1][k % 5]
        add_shape(s, "!!sun", "circle", 1500 - 60 * k, 110 + 70 * k, 230, 230, fill=mix(T["accent"], T["bg"], 0.35))
        x = 905
        for i in range(B):
            h = fin[i] * (0.24 + 0.76 * g) if i % 2 == 0 or g > 0.5 else 120 + 30 * (i % 3)
            w = wd[i] * (0.52 + 0.14 * g)
            X = 880 + (1920 - 880) * (i + 0.5) / B - w / 2
            c = T["accent"] if i == lit else skin[i]
            add_shape(s, f"!!cb{i}", "rect", X, base - h, w, h + 10, fill=c)
            ink = mix(c, _lite(c), 0.72)
            for j in range(4):
                yy = base - h + 26 + j * 58
                add_shape(s, f"!!cw{i}{j}", "rect", X + w * 0.18, yy if yy < base - 50 else base + 20, w * 0.64, 20, fill=ink)
            x += w
        q = st[k]
        label(s, "!!cik", d.get("kicker", ""), 112, 150, T, w=700, color=T["accent"], size=16)
        y1 = 200
        if q.get("stat"):
            _txt(s, f"!!civ{k}", str(q["stat"]), 106, 196, 730, vz * 2.1, vz, T["head"], T["accent"], 1.0)
            y1 = 200 + vz * 2.1
            if q.get("stat_label"):
                label(s, f"!!cil{k}", q["stat_label"], 112, y1, T, w=700, color=T["muted"], size=15)
                y1 += 46
        _words(s, T, "ci", k, q, 112, 700, y1 + 16, 940 - y1, tz, bz)
        ctx.furniture(s, page=False)

    return scene(ctx.prs, n, draw, durations=[1.3] + [1.8] * (n - 1), bg=T["bg"], first="fade", tag="city-rise")


def _lite(c):
    return "#FFFFFF" if _contrast(c, "#FFFFFF") < 9 else "#FFE9B8"


@kit("crowd-close", "closing", "1 (2 with variant walk)", data="word, sub?, contacts? [str] (0-3), figure?", variants=("ring", "walk"), source=SRC,
     summary="Closing: the whole cast gathers in a ring around the sign-off, the first figure still in the signal colour. "
             "With 'walk' they first cross the slide in a line.")
def crowd_close(ctx, d, variant="ring"):
    T = ctx.T
    ic = _icon(ctx, d)
    tn = tones(T)
    sz, th = _hfit(T, d["word"], 96, 960, 230, 1.0, 44)
    bz, bh = _fit(d.get("sub"), T["body"], 27, 900, 130, 1.35, 17)
    con = (d.get("contacts") or [])[:3]
    frames = 2 if variant == "walk" else 1
    # equal steps along the ellipse (equal angles would pile people up at both ends)
    fine = [(820 * math.sin(t * math.pi / 720), -405 * math.cos(t * math.pi / 720)) for t in range(1441)]
    run = [0.0]
    for (x0, y0), (x1, y1) in zip(fine, fine[1:]):
        run.append(run[-1] + math.hypot(x1 - x0, y1 - y0))
    ring_xy = []
    for i in range(CAST):
        j = next(q for q, v in enumerate(run) if v >= run[-1] * i / CAST)
        ring_xy.append((960 + fine[j][0], 612 + fine[j][1]))

    def draw(s, k):
        ring = k == frames - 1
        for i in sorted(range(CAST), key=lambda i: ring_xy[i][1] if ring else i):
            if ring:
                a = 2 * math.pi * i / CAST
                x, foot = ring_xy[i]
                h = 138 - 22 * math.cos(a)
            else:
                x, foot, h = 60 + 1800 * i / (CAST - 1), 1010, 150
            figure(s, ctx, i, x, foot, h, T["accent"] if i == 15 else tn[(i * 7) % 5], ic)
        tot = th + (bh + 26 if d.get("sub") else 0) + (56 if con else 0)
        y = 550 - tot / 2
        headline(s, "!!clw", d["word"], 480, y, 960, th + 10, T, size=sz, align="center", line_spacing=1.0, fit=False)
        if d.get("sub"):
            _txt(s, "!!cls", d["sub"], 510, y + th + 26, 900, bh + 8, bz, T["body"], T["muted"], 1.35, align="center")
        if con:
            label(s, "!!clc", "  ·  ".join(con), 480, y + tot - 28, T, w=960, color=T["accent"], size=15, align="center")

    return scene(ctx.prs, frames, draw, durations=[1.6] * frames, bg=T["bg"], first="fade", tag="crowd-close")


def motif_row(ctx, slides, spec):
    """The cast waits at the foot of every slide without a crowd scene: one more figure joins per slide (a progress
    line made of the topic). Slides whose content reaches the foot send the cast below the edge."""
    from motion import _hidden, objects
    T = ctx.T
    tn = tones(T)
    icon = None if spec.get("figure", "person") in ("person", "people") else ctx.icon(spec["figure"])
    n = len(slides)
    for k, s in enumerate(slides):
        obs = objects(s)
        if any(o.name.startswith("!!fg") for o in obs):
            continue
        low = any(o.on and not _hidden(o) and o.y + min(o.h, 5000) > 1002 and o.y < 1080 and o.w * o.h < 1.6e6 and not o.name.endswith(("pageno",)) for o in obs)
        h, m = 46, min(CAST, n)
        for i in range(CAST):
            x = 134 + (min(i, k) if i < m else 0) * min(54, 1500 / m)
            foot = 1066 if not low else 1180
            figure(s, ctx, i, x, foot if i < m else 1200, h, T["accent"] if i == min(k, m - 1) else tn[(i * 7) % 5], icon)
