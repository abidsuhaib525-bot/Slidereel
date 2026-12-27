"""
user_kits.py — kits rebuilt (and generalised) from the author's original decks:
heritage deck, class-project deck, country-tour deck, zoom-hub deck.

Every kit: same names on every keyframe, same draw order, parked = off-canvas or alpha 0,
text through the design primitives (auto-fit), images through ctx.img()/ctx.photo().
"""
from __future__ import annotations

import math
import re

from kits import kit
from morphkit import (OFF_R, PX, add_glass, add_image, add_image_shape, add_knockout, add_path, add_shape,
                      add_text, big_number, blank_slide, body, card, display, group, hairline, headline,
                      label, mix, orbit_point, pill, qn, scene, set_bg_image, set_morph, set_fade, add_waterfall,
                      _sub)

ARABIC = re.compile(r"[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]")


from morphkit import _is_dark  # noqa: E402


def _scrim(s, name, T, side="left", strength=0.85, x=0, y=0, w=1920, h=1080):
    ang = {"left": 0, "right": 180, "bottom": 270, "top": 90}[side]
    add_shape(s, name, "rect", x, y, w, h,
              fill={"linear": ang, "stops": [(0, T["bg"], strength), (0.55, T["bg"], strength * 0.45),
                                             (1, T["bg"], 0.05)]})


def _block_arc(s, name, cx, cy, r, thick, a0, a1, fill, rot=0):
    """Preset block arc covering the FULL circle box (so rotation pivots on the centre)."""
    shp = add_shape(s, name, "arc", cx - r, cy - r, 2 * r, 2 * r, fill=fill)
    geom = shp._element.spPr.find(qn("a:prstGeom"))
    av = geom.find(qn("a:avLst"))
    if av is None:
        av = _sub(geom, "a:avLst")
    for g in list(av):
        av.remove(g)
    _sub(av, "a:gd", name="adj1", fmla=f"val {int((a0 % 360) * 60000)}")
    _sub(av, "a:gd", name="adj2", fmla=f"val {int((a1 % 360) * 60000)}")
    _sub(av, "a:gd", name="adj3", fmla=f"val {int(min(0.5, thick) * 100000)}")
    shp.rotation = rot
    return shp


def _knock_font(T):
    """Knockout words use the deck's own poster face (display), whatever the theme designed."""
    return T.get("display") or T.get("head_b") or T.get("head") or "Inter Tight"


def _fit_word(word, fam, max_w=1640, max_size=240):
    try:
        import fonts
        w = fonts.measure(word, fam, 100, bold=True)
        return max(60, min(max_size, 100 * max_w / max(w, 1)))
    except Exception:
        return max_size


def _icon(s, ctx, name, query, x, y, size, color):
    from icons import add_icon
    return add_icon(s, name, ctx.icon(query), x, y, size, color=color, stroke=1.6)


# =====================================================================================
@kit("curtain-ribbons", "opener", "2",
     data="title, subtitle?, kicker?, pre_text? (e.g. Bismillah — Arabic/Urdu is set in the theme's `arabic` face, default Amiri)",
     variants=("waves", "straight"), source="heritage deck S1-2",
     summary="Wave curtains cover the screen (with an optional opening line), then pull back into thin "
             "wavy ribbons at both edges that frame the title.")
def curtain_ribbons(ctx, d, variant):
    T, M = ctx.T, ctx.M
    amp = 0 if variant == "straight" else 55
    cols = [mix(T["bg"], T["accent"], 0.55), mix(T["bg"], T["accent"], 0.25),
            mix(T["bg"], T["accent"], 0.40), mix(T["bg"], T["accent"], 0.18)]

    def panel(side, outer, inner, phase):
        pts = []
        for i in range(25):
            y = -60 + i * (1200 / 24)
            pts.append((inner + side * amp * math.sin(i / 24 * math.pi * 2.4 + phase), y))
        far = inner - side * 1500                     # constant outline: the panel slides instead of being squeezed
        return [(far, -60)] + pts + [(far, 1140)]

    pre = d.get("pre_text")
    ar = bool(pre and ARABIC.search(pre))

    def draw(s, k):
        open_ = k == 1
        # (name, side, outer, inner closed, inner open, phase)
        spec = [("L1", 1, -140, 1080, 330, 0.0), ("L2", 1, -200, 900, 200, 1.3),
                ("R1", -1, 2060, 840, 1590, 0.7), ("R2", -1, 2120, 1020, 1720, 2.1)]
        for j, (nm, side, outer, ic, io, ph) in enumerate(spec):
            add_path(s, f"!!cur{nm}", panel(side, outer, io if open_ else ic, ph), width=0, closed=True,
                     fill=cols[j])
            add_path(s, f"!!cur{nm}e", panel(side, outer, io if open_ else ic, ph)[1:-1], width=2,
                     color=T["accent"], alpha=0.55)
        if pre:
            add_text(s, "!!curpre", pre, 160, 360 if not open_ else 140, 1600, 260 if ar else 160,
                     size=72 if ar else 44, font=T.get("arabic", "Amiri") if ar else T["head"], color=T["text"],
                     align="center", anchor="middle", alpha=0 if open_ else 1, fit=True)
        # Bottom-anchored title stack (kicker parked clear above): a substituted wider font wraps
        # the title to 3 lines and grows UP, never onto the subtitle below.
        label(s, "!!curk", d.get("kicker", ""), 0, 216, T, w=1920, align="center", color=T["accent"],
              alpha=1 if open_ else 0)
        headline(s, "!!curt", d["title"], 400, 410, 1120, 360, T, size=90, align="center",
                 anchor="bottom", alpha=1 if open_ else 0)
        body(s, "!!curs", d.get("subtitle", ""), 460, 800, 1000, 80, T, size=20, align="center",
             alpha=1 if open_ else 0)

    return scene(ctx.prs, 2, draw, durations=[1.0, 2.0], bg=T["bg"], first="fade", tag="curtain-ribbons")


# =====================================================================================
@kit("knockout-pan", "opener", "2 (+1 with photo2) (+1 with exit='fly')",
     data="word, photo (slot), photo2? (slot: scenery changes inside the letters), kicker?, sub?, "
          "exit: 'fly'|'none'", variants=("bar", "clean"), needs_images=True,
     source="heritage deck S3, class-project deck S2 & S25",
     summary="A giant word is cut out of a solid layer; the photo breathes inside the letters, can pan to a "
             "second photo, and can fly through the letters into the full picture.")
def knockout_pan(ctx, d, variant):
    T = ctx.T
    p1 = ctx.img(d.get("photo")) or ctx.accent_tex("ko1")      # letters must contrast with the canvas
    p2 = ctx.img(d.get("photo2"))
    fam = _knock_font(T)
    word = d["word"].upper() if T.get("case") == "upper" or T.get("display") == fam else d["word"]
    size = _fit_word(word, fam)
    frames = ["in", "rest"] + (["pan"] if p2 else []) + (["fly"] if d.get("exit") == "fly" else [])

    def draw(s, k):
        f = frames[k]
        z = 1.12 if f == "in" else 1.0
        x1 = -1920 if f in ("pan",) or (f == "fly" and p2) else 0
        add_image(s, "!!kop1", p1, 960 - 960 * z + x1, 540 - 540 * z, 1920 * z, 1080 * z, focus=ctx.focus(d.get("photo")))
        if p2:
            add_image(s, "!!kop2", p2, 0 if f in ("pan", "fly") else 1920, 0, 1920, 1080, focus=ctx.focus(d.get("photo2")))
        add_knockout(s, "!!kow", word, size=size, fill=T["bg"], font_family=fam, center=(960, 520),
                     zoom={"in": 0.92, "fly": 3.4}.get(f, 1.0), zoom_letter=min(1, len(word) - 1),
                     alpha=0 if f == "fly" else None)
        if variant == "bar":
            add_shape(s, "!!kobar", "rect", 1930 if f == "in" else 1880, 330, 16, 400, fill=T["accent"])
        a = 0 if f in ("in", "fly") else 1
        label(s, "!!kok", d.get("kicker", ""), 0, 300, T, w=1920, align="center", color=T["accent"], alpha=a)
        body(s, "!!kos", d.get("sub", ""), 360, 760, 1200, 60, T, size=20, align="center", alpha=a,
             color=T["text"])
        ctx.furniture(s, page=False)

    durs = [1.0, 1.8] + ([2.2] if p2 else []) + ([1.8] if d.get("exit") == "fly" else [])
    return scene(ctx.prs, len(frames), draw, durations=durs, bg=T["bg"], first="fade", auto=[0], tag="knockout-pan")


# =====================================================================================
@kit("diagonal-welcome", "opener", "2", data="word (e.g. WELCOME), sub?, kicker?",
     variants=("top", "bottom"), source="class-project deck S1",
     summary="A diagonal colour band slices in from the corner while a huge poster word lands across it.")
def diagonal_welcome(ctx, d, variant):
    T = ctx.T
    top = variant == "top"

    def tri(k):
        if top:
            pts = [(0, 0), (1920, 0), (0, 620)]
            return [(x, y - (540 if k == 0 else 0)) for x, y in pts]   # k=0: a corner still peeks in
        pts = [(1920, 1080), (0, 1080), (1920, 460)]
        return [(x, y + (540 if k == 0 else 0)) for x, y in pts]

    def draw(s, k):
        add_path(s, "!!dwtri", tri(k), width=0, closed=True,
                 fill={"linear": 30, "stops": [(0, T["accent"]), (1, mix(T["accent"], T["bg"], 0.5))]})
        add_path(s, "!!dwline", [tri(k)[1], tri(k)[2]], width=3, color=T["text"], alpha=0.6)
        display(s, "!!dww", d["word"], 60, 340 if k else 420, 1800, 380, T, size=300, align="center",
                alpha=1 if k else 0)
        label(s, "!!dwk", d.get("kicker", ""), 0, 250, T, w=1920, align="center", alpha=1 if k else 0,
              color=T["text"])
        body(s, "!!dws", d.get("sub", ""), 360, 760, 1200, 60, T, size=22, align="center", alpha=1 if k else 0,
             color=T["text"])

    return scene(ctx.prs, 2, draw, durations=[0.8, 1.6], bg=T["bg"], first="fade", tag="diagonal-welcome")


# =====================================================================================
@kit("slash-reveal", "opener", "2", data="line1 (e.g. PRESENTED BY), line2 (e.g. GROUP 3)",
     variants=("right", "left"), source="class-project deck S3",
     summary="A slanted accent slash with a dot sweeps across and uncovers the words behind it.")
def slash_reveal(ctx, d, variant):
    T = ctx.T
    dirn = 1 if variant == "right" else -1

    def draw(s, k):
        headline(s, "!!srl1", d.get("line1", "Presented by"), 260, 380, 1400, 130, T, size=60)
        display(s, "!!srl2", d.get("line2", ""), 260, 530, 1400, 200, T, size=150, color=T["accent"])
        # mask (bg colour) hides the text on kf0 and slides away on kf1
        mx = 200 if k == 0 else 200 + dirn * 1900
        add_shape(s, "!!srmask", "para", mx, 360, 1600, 380, fill=T["bg"], adj=[0.25])
        sx = 220 if k == 0 else 220 + dirn * 1520
        add_shape(s, "!!srbar", "para", sx, 350, 70, 400, fill=T["accent"], adj=[0.5])
        add_shape(s, "!!srdot", "circle", sx + 70, 330, 34, 34, fill=T["text"])
        ctx.furniture(s, page=False)

    return scene(ctx.prs, 2, draw, durations=[0.8, 1.6], bg=T["bg"], first="fade", tag="slash-reveal")


# =====================================================================================
@kit("hero-tabs", "navigation", "1 + number of tabs (tabs 3-8)",
     data="title, kicker?, sub?, hero (slot), tabs: [{name, icon?, heading, body, image (slot)?}]",
     variants=("circles", "pills"), needs_images=True, source="country-tour deck S1-11",
     summary="Full-screen hero photo; next it shrinks into a banner, a row of icon tabs drops in, a content "
             "panel rises, and an indicator slides under the active tab while each tab's photo slides in.")
def hero_tabs(ctx, d, variant):
    T, M = ctx.T, ctx.M
    tabs = d["tabs"][:8]
    n = len(tabs)
    hero = ctx.photo(d.get("hero"), "hero")
    BH, CY, CD = 460, 260, 104
    TW = (1920 - 2 * M) / n

    def draw(s, k):
        h = k == 0
        a = k - 1
        add_image(s, "!!htb", hero, 0, 0, 1920, 1080 if h else BH, focus=ctx.focus(d.get("hero")))
        _scrim(s, "!!htsc", T, "bottom", 0.9 if h else 0.75, 0, 0, 1920, 1080 if h else BH)
        # Hero title BOTTOM-anchored above the sub: under a substituted (wider) font it wraps to
        # two lines and grows UP the photo instead of spilling onto the sub-line.
        label(s, "!!htk", d.get("kicker", ""), M, 340 if h else 56, T, color=T["accent"])
        headline(s, "!!htt", d["title"], M, 670 if h else 92, 1400 if h else 1000, 260 if h else 110, T,
                 size=120 if h else 48, anchor="bottom" if h else "top")
        body(s, "!!hts", d.get("sub", ""), M, 950, 1000, 60, T, size=20, alpha=1 if h else 0, color=T["text"])
        # panel rises from the bottom
        add_shape(s, "!!htp", "rect", 0, 1080 if h else BH, 1920, 1080 - BH, fill=T["surface"])
        for i, tb in enumerate(tabs):
            cx = M + TW * i + TW / 2
            on = i == a
            yy = CY if not h else -300
            if variant == "pills":
                add_shape(s, f"!!htc{i}", "pill", cx - TW / 2 + 10, yy + 30, TW - 20, 64,
                          fill=T["accent"] if on else (T["text"], 0.10), line=None if on else (T["text"], 1, 0.25))
                _icon(s, ctx, f"!!hti{i}", tb.get("icon") or tb["name"], cx - TW / 2 + 30, yy + 46, 32,
                      T["on_accent"] if on else T["text"])
                label(s, f"!!htl{i}", tb["name"], cx - TW / 2 + 72, yy + 50, T, w=TW - 90,
                      color=T["on_accent"] if on else T["text"], size=12)
            else:
                add_shape(s, f"!!htc{i}", "circle", cx - CD / 2, yy, CD, CD,
                          fill=T["accent"] if on else (T["text"], 0.10),
                          line=None if on else (T["text"], 1.2, 0.35), shadow=(30, 10, 0.4) if on else None)
                _icon(s, ctx, f"!!hti{i}", tb.get("icon") or tb["name"], cx - 26, yy + 26, 52,
                      T["on_accent"] if on else T["text"])
                label(s, f"!!htl{i}", tb["name"], cx - TW / 2, yy + CD + 14, T, w=TW, align="center",
                      color=T["text"], size=12)
        ix = M + TW * max(a, 0) + TW / 2
        add_shape(s, "!!htind", "tri", ix - 26, (BH - 26) if not h else 1200, 52, 28, fill=T["surface"])
        for i, tb in enumerate(tabs):
            on, fut = i == a, i > a
            x = M if on else (2300 if fut else M)
            label(s, f"!!htck{i}", f"{i + 1:02d} — {tb['name']}", x, 478, T, color=T["accent"], alpha=1 if on else 0)
            try:
                import fonts as _f
                _hs = _f.fit_size(tb.get("heading", tb["name"]), T["head"], 52, 760 * 0.75, 200,
                                  leading=0.95, min_pt=20)
            except Exception:
                _hs = 52
            headline(s, f"!!htch{i}", tb.get("heading", tb["name"]), x, 520, 760, 220, T, size=_hs,
                     anchor="bottom", alpha=1 if on else 0)
            body(s, f"!!htcb{i}", tb.get("body", ""), x, 790, 720, 200, T, size=18, alpha=1 if on else 0)
            ph = ctx.img(tb.get("image"))
            if ph:
                add_image(s, f"!!htph{i}", ph, 1000 if not fut else 2300, 520, 808, 500, mask="round", radius=20,
                          focus=ctx.focus(tb.get("image")), alpha=1 if on else 0)
        ctx.furniture(s, page=not h, color=T["text"], brand=False)

    return scene(ctx.prs, n + 1, draw, durations=[1.4, 1.8] + [1.3] * (n - 1), bg=T["bg"], first="fade", tag="hero-tabs")


# =====================================================================================
@kit("glass-pills", "content", "1 + number of items (items 1-4)",
     data="photo (slot), items: [{kicker?, title, body}], pills? (4-6)", variants=("right", "left"),
     needs_images=True, source="heritage deck S4-6",
     summary="Frosted pill columns are windows to the photo behind a solid layer; they grow in, then change "
             "height for every new text block.")
def glass_pills(ctx, d, variant):
    T, M = ctx.T, ctx.M
    items = d["items"]
    npl = int(d.get("pills", 5))
    ph = ctx.photo(d.get("photo"), "pills")
    right = variant == "right"
    base_x = 1180 if right else 140
    import random
    rng = random.Random(len(items) * 7 + npl)
    heights = [[rng.randint(420, 860) for _ in range(npl)] for _ in items]

    def draw(s, k):
        add_shape(s, "!!gpcov", "rect", 0, 0, 1920, 1080,
                  fill={"linear": 0 if right else 180, "stops": [(0, T["bg"], 1), (0.55, T["bg"], 0.96),
                                                                  (1, T["bg"], 0.88)]})
        for i in range(npl):
            hh = 24 if k == 0 else heights[k - 1][i]
            w = 96 + (i % 2) * 14
            x = base_x + i * 128
            p = add_shape(s, f"!!gpp{i}", "pill", x, 540 - hh / 2, w, hh, fill=None, line=(T["line"], 1, 0.25))
            p._element.set("useBgFill", "1")
        tx = M if right else 960
        for j, it in enumerate(items):
            on = j == k - 1
            fut = j > k - 1
            y = 300 if on else (300 + 900 if fut else 300 - 900)
            label(s, f"!!gpk{j}", it.get("kicker", ""), tx, y - 72, T, color=T["accent"], alpha=1 if on else 0)
            headline(s, f"!!gpt{j}", it["title"], tx, y + 40, 880, 260, T, size=60, anchor="bottom", alpha=1 if on else 0)
            body(s, f"!!gpb{j}", it.get("body", ""), tx, y + 320, 820, 300, T, size=19, alpha=1 if on else 0,
                 color=T["text"])
        ctx.furniture(s)

    out = []
    for k in range(len(items) + 1):
        s = blank_slide(ctx.prs, ph)
        s._element.find(qn("p:cSld")).set("name", f"mk:glass-pills:{k}")
        draw(s, k)
        if k == 0:
            set_fade(s, 0.8, advance_after=0)
        else:
            set_morph(s, 1.6)
        out.append(s)
    return out


# =====================================================================================
@kit("part-wheel", "navigation", "number of parts (3-6)",
     data="photo? (slot, shared), parts: [{title, body, kicker?, photo? (slot)}]",
     variants=("glass", "solid"), needs_images=True, source="heritage deck S7-10, class-project deck S20-23",
     summary="A huge frosted dial, centred off the left edge, rotates one step per part (PART 01, 02…), the "
             "background photo changes per part and the text stack rises in from below.")
def part_wheel(ctx, d, variant):
    T = ctx.T
    parts = d["parts"]
    n = len(parts)
    step = 360 / n
    DC, DR = (-180, 540), 760
    photos = [ctx.photo(p.get("photo") or d.get("photo"), f"part{i}") for i, p in enumerate(parts)]

    def draw(s, k):
        add_image(s, "!!pwbg", photos[k], -40, -22, 2000, 1124,
                  focus=ctx.focus(parts[k].get("photo") or d.get("photo")))
        _scrim(s, "!!pwsc", T, "right", 0.92)
        shapes = [add_shape(s, "dial", "circle", DC[0] - DR, DC[1] - DR, 2 * DR, 2 * DR,
                            fill=None if variant == "glass" else (T["surface"], 0.85),
                            line=(T["line"], 1.5, 0.45))]
        if variant == "glass":
            shapes[0]._element.set("useBgFill", "1")
        for j in range(n):
            a = j * step
            px, py = orbit_point(*DC, DR - 150, a)
            t = add_text(s, f"pl{j}", f"PART {j + 1:02d}", px - 170, py - 30, 340, 60, size=26, font=T["mono"],
                         color=T["text"], align="center", anchor="middle", spacing=4, wrap=False)
            t.rotation = a
            x1, y1 = orbit_point(*DC, DR - 300, a + step / 2)
            x2, y2 = orbit_point(*DC, DR, a + step / 2)
            from morphkit import add_line
            shapes.append(add_line(s, f"sep{j}", x1, y1, x2, y2, width=1, color=T["line"], alpha=0.35))
            shapes.append(t)
        g = group(s, "!!pwdial", shapes)
        g.rotation = -step * k
        hub = add_shape(s, "!!pwhub", "circle", DC[0] - 260, DC[1] - 260, 520, 520, fill=None,
                        line=(T["accent"], 1.5, 0.9))
        hub._element.set("useBgFill", "1")
        for i, p in enumerate(parts):
            off = i - k
            y = 300 + off * 1100
            # Bottom-anchored title: under a substituted wider font it wraps to 3 lines and grows
            # UP toward the kicker (parked clear above) instead of spilling onto the body copy.
            label(s, f"!!pwk{i}", p.get("kicker") or f"Part {i + 1:02d}", 1000, y - 150, T, color=T["accent"], w=800)
            headline(s, f"!!pwh{i}", p["title"], 1000, y - 58, 800, 338, T, size=62, anchor="bottom")
            body(s, f"!!pwb{i}", p.get("body", ""), 1000, y + 300, 720, 200, T, size=19, color=T["text"])
        ctx.furniture(s)

    out = []
    for k in range(n):
        s = blank_slide(ctx.prs, ctx.blurred(photos[k], f"pw{k}_{abs(hash(photos[k])) % 9999}"))
        s._element.find(qn("p:cSld")).set("name", f"mk:part-wheel:{k}")
        draw(s, k)
        if k == 0:
            set_fade(s, 0.8)
        else:
            set_morph(s, 1.8)
        out.append(s)
    return out


# =====================================================================================
@kit("ring-dial", "navigation", "number of topics (4-8)",
     data="topics: [{title, body, icon?, image? (slot)}], image? (slot: default centre photo)",
     variants=("left", "right"), source="class-project deck S14-19",
     summary="A ring with icon stations around a round photo; a highlight arc rotates to the active station, "
             "the centre photo changes and the text stack scrolls vertically.")
def ring_dial(ctx, d, variant):
    T = ctx.T
    tops = d["topics"]
    n = len(tops)
    left = variant == "left"
    C = (480, 560) if left else (1440, 560)
    R, RT = 330, 70
    tx = 940 if left else 112
    angs = [-90 + i * 360 / n for i in range(n)]
    span = min(70, 300 / n)
    imgs = [ctx.img(t.get("image")) or ctx.img(d.get("image")) for t in tops]

    def draw(s, k):
        add_shape(s, "!!rdring", "donut", C[0] - R, C[1] - R, 2 * R, 2 * R, fill=T["surface"], adj=[0.21],
                  line=(T["line"], 1, 0.12))
        _block_arc(s, "!!rdarc", C[0], C[1], R + 6, 0.24, 360 - span / 2, span / 2,
                   {"linear": 0, "stops": [(0, T["accent"]), (1, mix(T["accent"], T["text"], 0.3))]}, rot=angs[k])
        for i, t in enumerate(tops):
            px, py = orbit_point(*C, R - RT, angs[i])
            on = i == k
            add_shape(s, f"!!rdn{i}", "circle", px - 44, py - 44, 88, 88,
                      fill=T["accent"] if on else T["bg"], line=None if on else (T["line"], 1, 0.2))
            _icon(s, ctx, f"!!rdi{i}", t.get("icon") or t["title"], px - 22, py - 22, 44,
                  T["on_accent"] if on else T["text"])
        for i in range(n):
            if imgs[i]:
                add_image(s, f"!!rdph{i}", imgs[i], C[0] - 190, C[1] - 190, 380, 380, mask="circle",
                          focus=ctx.focus(tops[i].get("image") or d.get("image")), alpha=1 if i == k else 0)
        if not any(imgs):
            big_number(s, "!!rdnum", f"{k + 1:02d}", C[0] - 160, C[1] - 110, 320, 220, T, size=150, align="center")
        for i, t in enumerate(tops):
            off = i - k
            y = 300 + off * 1100
            label(s, f"!!rdk{i}", f"{i + 1:02d} / {n:02d}", tx, y - 120, T, color=T["accent"])
            headline(s, f"!!rdh{i}", t["title"], tx, y + 40, 860, 200, T, size=60, anchor="bottom")
            body(s, f"!!rdb{i}", t.get("body", ""), tx, y + 260, 800, 300, T, size=19, color=T["text"])
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, dur=1.6, bg=ctx.tex("ring"), first="fade", tag="ring-dial")


# =====================================================================================
@kit("section-zoom", "section", "3 (2 with variant='quick')",
     data="title, icon?, sub?, photo? (slot)", variants=("hex", "circle", "quick"),
     source="zoom-hub deck S3-S12",
     summary="A small frosted shape grows into a big frosted stage with a large icon and a poster title, which "
             "then shrinks into a header pill that stays on the following content slides.")
def section_zoom(ctx, d, variant):
    T = ctx.T
    from morphkit import pill_w as _pill_w
    pw = _pill_w(d["title"], T, 13)
    ph = ctx.photo(d.get("photo"), "sec_" + d["title"][:8])
    glass_bg = ctx.blurred(ph, "sec_" + re.sub(r"\W", "", d["title"])[:12])
    kind = "circle" if variant == "circle" else "hex"
    frames = (["small", "big", "header"] if variant != "quick" else ["big", "header"])

    def draw(s, k):
        f = frames[k]
        add_image(s, "!!szph", ph, 0, 0, 1920, 1080, focus=ctx.focus(d.get("photo")), alpha=0.0 if f == "big" else 1)
        box = {"small": (1560, 240, 230, 230), "big": (480, 60, 960, 960), "header": (860, 120, 200, 200)}[f]
        sh = add_shape(s, "!!szg", kind, *box, fill=None, line=(T["line"], 1.5, 0.4 if f != "header" else 0))
        sh._element.set("useBgFill", "1")
        isz = {"small": 90, "big": 220, "header": 56}[f]
        iy = {"small": 310, "big": 180, "header": 40}[f]
        _icon(s, ctx, "!!szi", d.get("icon") or d["title"], 960 - isz / 2 if f != "small" else 1675 - isz / 2, iy, isz,
              T["text"])
        if f == "header":
            pill(s, "!!szpill", d["title"], 960 - pw / 2, 108, pw, T, solid=True, size=13)
        else:
            add_shape(s, "!!szpill", "pill", 960 - pw / 2, 108, pw, 52, fill=(T["accent"], 0))
        display(s, "!!szt", d["title"], 260, 470 if f == "big" else 620, 1400, 300, T, size=200, align="center",
                alpha=1 if f == "big" else 0)
        body(s, "!!szs", d.get("sub", ""), 460, 780, 1000, 60, T, size=20, align="center", color=T["text"],
             alpha=1 if f == "big" else 0)
        sec, ctx.section = ctx.section, None          # draw our own header elements on these frames
        ctx.furniture(s, page=f == "header")
        ctx.section = sec

    out = []
    for k, f in enumerate(frames):
        s = blank_slide(ctx.prs, glass_bg)
        s._element.find(qn("p:cSld")).set("name", f"mk:section-zoom:{k}")
        draw(s, k)
        if k == 0:
            set_fade(s, 0.8, advance_after=0 if f == "big" else None)
        else:
            set_morph(s, {"big": 1.8, "header": 1.5}[f], advance_after=0 if f == "big" else None)
        out.append(s)
    ctx.section = (d["title"], d.get("icon"))
    return out


# =====================================================================================
@kit("hex-hub", "navigation", "1 (+ links to section anchors)",
     data="title?, photo (slot), sections: [{title, icon?, anchor?}] (2-6)", variants=("honeycomb", "row"),
     needs_images=True, source="zoom-hub deck S1-2",
     summary="A photo backdrop with frosted hexagons — one per section, each with an icon and a label — that "
             "rise in one after another and link to their sections.")
def hex_hub(ctx, d, variant):
    T, M = ctx.T, ctx.M
    secs = d["sections"][:6]
    n = len(secs)
    ph = ctx.photo(d.get("photo"), "hub")
    s = blank_slide(ctx.prs, ctx.blurred(ph, "hub"))
    s._element.find(qn("p:cSld")).set("name", "mk:hex-hub:0")
    add_image(s, "!!hhph", ph, 0, 0, 1920, 1080, focus=ctx.focus(d.get("photo")))
    _scrim(s, "!!hhsc", T, "bottom", 0.7)
    _scrim(s, "!!hhst", T, "top", 0.75, 0, 0, 1920, 420)
    headline(s, "!!hht", d.get("title", ""), ctx.M, 100, 1200, 150, T, size=60)
    W_, H_ = 300, 260
    if variant == "row" or n <= 3:
        pos = [(960 + (i - (n - 1) / 2) * (W_ + 30), 600) for i in range(n)]
    else:
        top = (n + 1) // 2
        pos = [(960 + (i - (top - 1) / 2) * (W_ * 0.78 * 1.32), 470) for i in range(top)]
        pos += [(960 + (i - (n - top - 1) / 2) * (W_ * 0.78 * 1.32), 470 + H_ * 1.05) for i in range(n - top)]
    hexes = []
    for i, (sec, (cx, cy)) in enumerate(zip(secs, pos)):
        hx = add_shape(s, f"!!hhx{i}", "hex", cx - W_ / 2, cy - H_ / 2, W_, H_, fill=None, line=(T["line"], 1.5, 0.45))
        hx._element.set("useBgFill", "1")
        _icon(s, ctx, f"!!hhi{i}", sec.get("icon") or sec["title"], cx - 32, cy - 70, 64, T["text"])
        label(s, f"!!hhl{i}", sec["title"], cx - W_ / 2 + 20, cy + 20, T, w=W_ - 40, align="center", color=T["text"],
              size=13)
        hexes.append(hx)
        if sec.get("anchor"):
            ctx.link(hx, sec["anchor"])
    ctx.furniture(s, page=False)
    set_fade(s, 0.8)
    add_waterfall(s, hexes, step=0.12, dur=0.5, start_delay=0.2)
    return [s]


# =====================================================================================
@kit("pocket-cards", "team", "per group of 4: 1 + 4 (mode 'each') or 2 (mode 'batch')",
     data="members: [{name, sub?}], title?, mode: 'each'|'batch'", variants=("each", "batch"),
     source="class-project deck S4-13",
     summary="Numbered pockets; name cards rise out of them one by one (or together); for more than four members "
             "the cards drop back and the next four numbers appear.")
def pocket_cards(ctx, d, variant):
    T = ctx.T
    mem = d["members"]
    per = 4 if len(mem) > 5 else len(mem)
    groups = [mem[i:i + per] for i in range(0, len(mem), per)]
    W_, gap = 360, 36
    x0 = (1920 - per * W_ - (per - 1) * gap) / 2
    frames = []
    for g, grp in enumerate(groups):
        frames.append((g, -1))
        if variant == "batch":
            frames.append((g, 99))
        else:
            frames += [(g, j) for j in range(len(grp))]

    def draw(s, k):
        g, upto = frames[k]
        grp = groups[g]
        headline(s, "!!pct", d.get("title", "Group members"), 0, 100, 1920, 140, T, size=64, align="center")
        for i in range(per):
            x = x0 + i * (W_ + gap)
            have = i < len(grp)
            up = have and (upto == 99 or i <= upto)
            # card (behind), name on card, then pocket front on top
            cy = 300 if up else 560
            add_shape(s, f"!!pcc{i}", "round", x + 18, cy, W_ - 36, 330, radius=18,
                      fill={"linear": 90, "stops": [(0, mix(T["surface"], T["text"], 0.10)), (1, T["surface"])]},
                      line=(T["accent"], 1.5, 0.8 if up else 0.2))
            nm = grp[i]["name"] if have else ""
            try:
                import fonts as _f
                _ns = _f.fit_size(nm, T["head"], 40, (W_ - 80) * 0.75, 116, leading=0.95, min_pt=18)
            except Exception:
                _ns = 40
            headline(s, f"!!pcn{i}", nm, x + 40, cy + 40, W_ - 80, 120, T, size=_ns, align="center",
                     anchor="bottom", alpha=1 if up else 0)
            label(s, f"!!pcs{i}", grp[i].get("sub", "") if have else "", x + 40, cy + 170, T, w=W_ - 80,
                  align="center", color=T["accent"], alpha=1 if up else 0)
            add_shape(s, f"!!pcp{i}", "round", x, 600, W_, 300, radius=26,
                      fill={"linear": 90, "stops": [(0, mix(T["accent"], T["bg"], 0.35)), (1, mix(T["accent"], T["bg"], 0.65))]},
                      shadow=(40, -6, 0.45))
            add_shape(s, f"!!pcl{i}", "round", x, 600, W_, 70, radius=26, fill=(T["text"], 0.10))
            big_number(s, f"!!pcnum{i}", f"{g * per + i + 1:02d}" if have else "", x, 690, W_, 160, T, size=110,
                       align="center", color=T["text"])
        ctx.furniture(s)

    durs = [1.2 if f[1] == -1 else 1.4 for f in frames]
    auto = [k for k, f in enumerate(frames) if f[1] not in (-1, 99) and variant == "each" and d.get("auto")]
    return scene(ctx.prs, len(frames), draw, durations=durs, bg=ctx.tex("team"), first="fade", tag="pocket-cards", auto=auto)


# =====================================================================================
@kit("credits-roll", "closing", "2", data="title (e.g. THE END), lines: [str], sub?", variants=("up",),
     source="class-project deck S26",
     summary="Film-style credits: a title and lines of names roll up from below the frame and settle.")
def credits_roll(ctx, d, variant):
    T = ctx.T
    lines = d.get("lines", [])

    def draw(s, k):
        y = 1072 if k == 0 else 220   # k=0: title sliver entering at the bottom edge (never a blank frame,
        # and clear of the y=1054 ambient strip)
        display(s, "!!crt", d.get("title", "The end"), 0, y, 1920, 220, T, size=170, align="center")
        label(s, "!!crs", d.get("sub", ""), 0, y + 250, T, w=1920, align="center", color=T["accent"])
        for i, ln in enumerate(lines):
            headline(s, f"!!crl{i}", ln, 0, y + 320 + i * 64 + (300 * (1 - k)) * (i + 1) / max(len(lines), 1),
                     1920, 60, T, size=30, align="center")

    return scene(ctx.prs, 2, draw, durations=[0.8, 2.4], bg=ctx.tex("credits"), first="fade", tag="credits-roll")


# =====================================================================================
@kit("hex-collage", "content", "2", data="images: [slot] (4-7), kicker?, title, body?",
     variants=("spotlight", "static"), needs_images=True, source="heritage deck S11",
     summary="A honeycomb of photo hexagons assembles beside the text; the centre tile can take the spotlight.")
def hex_collage(ctx, d, variant):
    T, M = ctx.T, ctx.M
    imgs = [ctx.photo(x, f"hx{i}") for i, x in enumerate(d["images"][:7])]
    HW, HH = 300, 260
    cx, cy = 600, 560
    pos = [(0, 0), (0, -1), (0.75, -0.5), (0.75, 0.5), (0, 1), (-0.75, 0.5), (-0.75, -0.5)][:len(imgs)]
    n = 3 if variant == "spotlight" else 2

    def draw(s, k):
        for i, (p, (dx, dy)) in enumerate(zip(imgs, pos)):
            big = k == 2 and i == 0
            spread = 0.15 if k == 0 else (1.45 if k == 2 and i else 1.0)
            w = HW * (1.9 if big else 1)
            h = HH * (1.9 if big else 1)
            add_image_shape(s, f"!!hcx{i}", p, "hex", cx + dx * HW * 1.06 * spread - w / 2,
                            cy + dy * HH * 1.06 * spread - h / 2, w, h, focus=ctx.focus(d["images"][i]),
                            line=(T["accent"], 2, 0.9) if big else (T["bg"], 4))
        a = 0 if k == 0 else 1
        label(s, "!!hck", d.get("kicker", ""), 1120, 246, T, color=T["accent"], alpha=a)
        try:
            import fonts as _f
            _hs = _f.fit_size(d["title"], T["head"], 60, 700 * 0.75, 242, leading=0.95, min_pt=24)
        except Exception:
            _hs = 60
        headline(s, "!!hct", d["title"], 1120, 370, 700, 250, T, size=_hs, anchor="bottom", alpha=a)
        body(s, "!!hcb", d.get("body", ""), 1120, 650, 680, 300, T, size=19, alpha=a, color=T["text"])
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[1.0, 1.6, 1.6], bg=T["bg"], first="fade", auto=[0], tag="hex-collage")


# =====================================================================================
@kit("icon-circles", "content", "2", data="kicker?, title, items: [{icon?, title, body?}] (2-5)",
     variants=("row", "arc"), source="zoom-hub deck S6",
     summary="Icon circles start stacked in the centre, then fan out into a row (or arc) with their labels.")
def icon_circles(ctx, d, variant):
    T, M = ctx.T, ctx.M
    items = d["items"][:5]
    n = len(items)
    import fonts as _f
    D = 290 if n <= 3 else 230
    col = min(520, 1696 / n)                       # every item owns a full column, so its words can be read
    x0 = 960 - n * col / 2
    tw = col - 44
    ts = _f.fit_size(d["title"], T["head"], 54, 1690, 112, leading=1.0, min_pt=28)
    hz = min(_f.fit_size(it["title"], T["head"], 30, tw, 76, leading=1.05, min_pt=17) for it in items)
    hh = max(_f.text_block(it["title"], T["head"], hz, tw, leading=1.05)[1] for it in items)
    arc = 34 if variant == "arc" else 0
    bz = min([_f.fit_size(it["body"], T["body"], 21, tw, 985 - (326 + arc * (n - 1) / 2 + D + 28 + hh + 12), leading=1.3, min_pt=13)
              for it in items if it.get("body")] or [18])

    def draw(s, k):
        label(s, "!!ick", d.get("kicker", ""), M, 128, T, w=1500, color=T["accent"])
        headline(s, "!!ict", d["title"], M, 174, 1696, 120, T, size=ts, line_spacing=1.0)
        for i, it in enumerate(items):
            x = x0 + i * col + (col - D) / 2
            y = 326 + abs(i - (n - 1) / 2) * arc
            if k == 0:
                x, y = 960 - D / 2 + (i - (n - 1) / 2) * 12, 420
            on = i == (n - 1) // 2
            add_shape(s, f"!!icc{i}", "circle", x, y, D, D, fill=T["accent"] if on else T["surface"],
                      line=None if on else (T["line"], 1, 0.14), shadow=(40, 14, 0.35))
            _icon(s, ctx, f"!!ici{i}", it.get("icon") or it["title"], x + D / 2 - D * 0.18, y + D / 2 - D * 0.18,
                  D * 0.36, T["on_accent"] if on else T["text"])
            tx = x + D / 2 - tw / 2
            headline(s, f"!!ich{i}", it["title"], tx, y + D + 28, tw, hh + 8, T, size=hz, align="center",
                     line_spacing=1.05, alpha=0 if k == 0 else 1)
            add_text(s, f"!!icb{i}", it.get("body") or " ", tx, y + D + 40 + hh, tw, 990 - (y + D + 40 + hh), size=bz,
                     font=T["body"], color=T["muted"], line_spacing=1.08, align="center", alpha=0 if k == 0 else 1)
        ctx.furniture(s)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.6], bg=ctx.tex("icons"), first="fade", auto=[0], tag="icon-circles")


# =====================================================================================
@kit("diamond-trio", "content", "2", data="kicker?, title, items: [{title, body?, icon?}] (3-4)",
     variants=("triangle", "row"), source="zoom-hub deck S8",
     summary="Rounded squares turn into diamonds and spread across the slide with an icon inside and the words in a column below.")
def diamond_trio(ctx, d, variant):
    T, M = ctx.T, ctx.M
    items = d["items"][:4]
    n = len(items)
    import fonts as _f
    # the diamond carries the icon; the words stand below it in a full column (text inside a diamond always
    # ran over its slanted edges)
    S_ = 210 if n <= 3 else 180
    R = S_ * 0.7071
    col = 1696 / n
    tw = min(500, col - 40)
    dy = 70 if variant == "triangle" else 0
    pos = [(112 + col * (i + 0.5), 340 + R + (dy if i % 2 else 0)) for i in range(n)]
    ts = _f.fit_size(d["title"], T["head"], 54, 1690, 100, leading=1.0, min_pt=28)
    hz = min(_f.fit_size(it["title"], T["head"], 30, tw, 76, leading=1.05, min_pt=17) for it in items)
    hh = max(_f.text_block(it["title"], T["head"], hz, tw, leading=1.05)[1] for it in items)
    top = 340 + 2 * R + dy + 26 + hh + 12
    bz = min([_f.fit_size(it["body"], T["body"], 21, tw, 985 - top, leading=1.3, min_pt=13) for it in items if it.get("body")] or [18])

    def draw(s, k):
        label(s, "!!dtk", d.get("kicker", ""), M, 128, T, w=1500, color=T["accent"])
        headline(s, "!!dtt", d["title"], M, 174, 1696, 110, T, size=ts, line_spacing=1.0)
        for i, (it, (cx, cy)) in enumerate(zip(items, pos)):
            if k == 0:
                cx, cy = 960 + (i - (n - 1) / 2) * 14, 600
            on = i == (1 if n == 3 else n - 1)
            add_shape(s, f"!!dts{i}", "round", cx - S_ / 2, cy - S_ / 2, S_, S_, radius=34, rot=45 if k else 0,
                      fill=T["accent"] if on else T["surface"], line=None if on else (T["line"], 1, 0.14),
                      shadow=(40, 14, 0.35))
            _icon(s, ctx, f"!!dti{i}", it.get("icon") or it["title"], cx - 46, cy - 46, 92, T["on_accent"] if on else T["text"])
            y = cy + R + 26
            headline(s, f"!!dth{i}", it["title"], cx - tw / 2, y, tw, hh + 8, T, size=hz, align="center", line_spacing=1.05,
                     alpha=0 if k == 0 else 1)
            add_text(s, f"!!dtb{i}", it.get("body") or " ", cx - tw / 2, y + hh + 12, tw, 990 - (y + hh + 12), size=bz, font=T["body"],
                     color=T["muted"], line_spacing=1.08, align="center", alpha=0 if k == 0 else 1)
        ctx.furniture(s)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.7], bg=ctx.tex("diamonds"), first="fade", auto=[0], tag="diamond-trio")


# =====================================================================================
@kit("numbered-steps", "content", "2", data="kicker?, title, steps: [{title, body?}] (3-5)",
     variants=("stack", "zigzag"), source="zoom-hub deck S10",
     summary="Number tiles slide in from the left and text pills from the right, locking together into steps.")
def numbered_steps(ctx, d, variant):
    T, M = ctx.T, ctx.M
    steps = d["steps"][:5]
    n = len(steps)
    import fonts as _f
    GAP, Y0 = 18, 322
    RH = min(176, (985 - Y0 - GAP * (n - 1)) / n)
    shift = 90 if variant == "zigzag" else 0
    PX, PW = M + RH + 16, 1696 - RH - 16 - shift
    has = any(st.get("body") for st in steps)
    ts = _f.fit_size(d["title"], T["head"], 54, 1690, 112, leading=1.0, min_pt=28)
    # one heading size and one body size for the whole list, measured, never below a readable size
    hz = min(_f.fit_size(st["title"], T["head"], min(30, RH * (0.19 if has else 0.3)), PW - 80, 72, leading=1.0, min_pt=16) for st in steps)
    bz = min([_f.fit_size(st["body"], T["body"], 21, PW - 80, RH - hz * 2 - 24, leading=1.25, min_pt=13)
              for st in steps if st.get("body")] or [20])

    def draw(s, k):
        label(s, "!!nsk", d.get("kicker", ""), M, 128, T, w=1500, color=T["accent"])
        headline(s, "!!nst", d["title"], M, 174, 1696, 120, T, size=ts, line_spacing=1.0)
        for i, st in enumerate(steps):
            y = Y0 + i * (RH + GAP)
            xo = (i % 2) * shift
            on = k == 1
            add_shape(s, f"!!nsn{i}", "round", (M + xo) if on else -300, y, RH, RH, radius=22, fill=T["accent"])
            big_number(s, f"!!nsnn{i}", f"{i + 1}", (M + xo) if on else -300, y + RH * 0.12, RH, RH * 0.76, T,
                       size=RH * 0.36, align="center", color=T["on_accent"])
            add_shape(s, f"!!nsp{i}", "round", (PX + xo) if on else 2000, y, PW, RH, radius=22,
                      fill=T["surface"], line=(T["line"], 1, 0.12))
            bh = _f.text_block(st["body"], T["body"], bz, PW - 80, leading=1.25)[1] if st.get("body") else 0
            ty = y + (RH - hz * 2 - (bh + 8 if bh else 0)) / 2
            headline(s, f"!!nsh{i}", st["title"], (PX + 40 + xo) if on else 2040, ty, PW - 80, hz * 2 + 6, T, size=hz,
                     line_spacing=1.0)
            if has:
                add_text(s, f"!!nsb{i}", st.get("body") or " ", (PX + 40 + xo) if on else 2040, ty + hz * 2 + 8, PW - 76, bh + 6,
                         size=bz, font=T["body"], color=T["muted"], line_spacing=1.04)
        ctx.furniture(s)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.6], bg=ctx.tex("steps"), first="fade", tag="numbered-steps")


# =====================================================================================
@kit("portrait-circles", "team", "2", data="title?, members: [{name, role?, photo? (slot)}] (2-8)",
     variants=("grid", "line"), source="zoom-hub deck S12",
     summary="Round portraits (photos or initials) pop out from the centre into a tidy 3+2 / row layout with "
             "names and roles.")
def portrait_circles(ctx, d, variant):
    T, M = ctx.T, ctx.M
    mem = d["members"][:8]
    n = len(mem)
    from images import avatar_png
    import os
    pics = []
    for i, m in enumerate(mem):
        p = ctx.img(m.get("photo"))
        if not p:
            key = re.sub(r"\W", "", m["name"])[:10]
            p = avatar_png(os.path.join(ctx.workdir, "_tex", f"av_{i}_{key}.png"),
                           m["name"], ctx.T, filled=(i == 0))
        pics.append(p)
    D = 220 if n <= 5 else 180
    if variant == "line" or n <= 4:
        rows = [list(range(n))]
    else:
        top = (n + 1) // 2
        rows = [list(range(top)), list(range(top, n))]
    pos = {}
    for r, idx in enumerate(rows):
        for j, i in enumerate(idx):
            pos[i] = (960 + (j - (len(idx) - 1) / 2) * (D + 140), 300 + r * (D + 150) + (90 if len(rows) == 1 else 0))

    def draw(s, k):
        headline(s, "!!prt", d.get("title", "Our team"), 0, 100, 1920, 140, T, size=64, align="center")
        for i, m in enumerate(mem):
            cx, cy = pos[i]
            if k == 0:
                cx, cy = 960, 520
            add_image(s, f"!!prp{i}", pics[i], cx - D / 2, cy, D, D, mask="circle", fit="cover",
                      line=(T["accent"], 3, 0.9), alpha=1 if k else 0.0)
            # Name BOTTOM-anchored to a fixed baseline; role sits below with air — a long name in a
            # substituted wider font wraps UP toward the photo, never onto the role line.
            headline(s, f"!!prn{i}", m["name"], cx - 160, cy + D + 2, 320, 84, T, size=28, align="center",
                     anchor="bottom", alpha=1 if k else 0)
            label(s, f"!!prr{i}", m.get("role", ""), cx - 160, cy + D + 98, T, w=320, align="center", color=T["accent"],
                  alpha=1 if k else 0)
        ctx.furniture(s)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.6], bg=ctx.tex("team"), first="fade", auto=[0], tag="portrait-circles")
