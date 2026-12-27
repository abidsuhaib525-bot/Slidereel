"""Showcase kits (v1.5): panel reveal, bubble cluster, wheel showcase, chevron zigzag,
diagonal slices, knockout curve title, donut menu, swipe cards. Theme-aware colours."""
from __future__ import annotations
import math
import re
from kits import kit
from morphkit import _is_dark  # noqa: F401
from .user_kits import *  # noqa: F401,F403
from . import user_kits as _uk
for _n in dir(_uk):
    if _n.startswith('_') and not _n.startswith('__'):
        globals().setdefault(_n, getattr(_uk, _n))


def _clip_to_fit(text, family, min_pt, w, max_h, leading):
    """Drop trailing words (adding …) until the text fits w × max_h even at min_pt.
    Bubbles hold a phrase, not a paragraph: put the full sentence in the speaker notes."""
    import fonts as _fonts
    words = text.split()
    try:
        while len(words) > 2 and _fonts.text_block(" ".join(words), family, min_pt, w, leading=leading)[1] > max_h:
            words = words[:-1]
            if not words[-1].endswith("…"):
                words[-1] = words[-1].rstrip(",.;:") + "…"
    except Exception:
        pass
    return " ".join(words)


def _fit_h(text, family, size, w, max_h, leading, min_pt=10):
    """(size, height_px) of the largest size <= `size` whose wrapped text fits w × max_h."""
    import fonts as _fonts
    try:
        sz = _fonts.fit_size(text, family, size, w, max_h, leading=leading, min_pt=min_pt)
        return sz, _fonts.text_block(text, family, sz, w, leading=leading)[1]
    except Exception:
        return size, max_h


# =====================================================================================
@kit("morph-panel-reveal", "content", "2",
     data="title, kicker?, sub?, marker: 'letters'|'numbers', steps: [{title, body?, icon?, marker?}] (3-5)",
     variants=("left", "right"), source="PowerPoint technique video (four-steps panel reveal)",
     summary="Full-height colour panels in a dark-to-light shade sequence, each with a giant "
             "letter/number, heading, body and icon, linked by triangle tabs; they start "
             "compressed in a stack beside the title, then Morph open across the whole slide.")
def morph_panel_reveal(ctx, d, variant):
    T = ctx.T
    steps = d["steps"][:5]
    n = len(steps)
    W = 1920 / n
    right = variant == "right"
    # shade sequence from the theme accent: darkest panel first, lightest last
    dark = mix(T["accent"], "#000000", 0.45)
    light = mix(T["accent"], "#FFFFFF", 0.38)
    cols = [mix(dark, light, i / max(1, n - 1)) for i in range(n)]
    bg = mix(dark, "#000000", 0.35)
    letters = "ABCDE"

    def ink(col):
        from morphkit import _lum
        return "#FFFFFF" if _lum(col) < 0.55 else "#101014"

    def draw(s, k):
        # panels first, last panel drawn first so panel A sits on top (its tab bites into B)
        for i in range(n - 1, -1, -1):
            st = steps[i]
            col, fg = cols[i], ink(cols[i])
            if k == 1:
                x = i * W
            elif right:   # compressed stack hugging the right edge, only strips showing
                x = 1920 - 150 - W + (n - 1 - i) * 34
            else:         # compressed stack hugging the left edge
                x = -W + 150 - (n - 1 - i) * 34
            add_shape(s, f"!!mpp{i}", "rect", x, 0, W, 1080, fill=col)
            # triangle tab on the panel's outer edge, biting into the next panel
            tx = x - 28 if right else x + W - 28
            add_shape(s, f"!!mpt{i}", "tri", tx, 540 - 42, 56, 84, fill=col,
                      rot=270 if right else 90)
            a = 1 if k == 1 else 0
            marker = st.get("marker") or (str(i + 1) if d.get("marker") == "numbers" else letters[i])
            display(s, f"!!mpm{i}", marker, x + 40, 120, W - 80, 300, T, size=170,
                    color=fg, align="center", alpha=a)
            headline(s, f"!!mph{i}", st["title"], x + 44, 470, W - 88, 110, T, size=34,
                     color=fg, align="center", alpha=a)
            body(s, f"!!mpb{i}", st.get("body", ""), x + 52, 590, W - 104, 200, T, size=16,
                 color=fg, align="center", alpha=a)
            _icon(s, ctx, f"!!mpi{i}", st.get("icon") or st["title"],
                  x + W / 2 - 30, 900, 60, fg)
        # title block: beside the stack on keyframe 0, faded out once panels open
        tx = 180 if right else 420
        a = 1 if k == 0 else 0
        label(s, "!!mpk", d.get("kicker", ""), tx, 330, T, w=1200, color=mix(light, "#FFFFFF", 0.4),
              size=15, alpha=a)
        headline(s, "!!mptitle", d["title"], tx, 380, 1300, 260, T, size=110,
                 color="#FFFFFF", alpha=a)
        body(s, "!!mpsub", d.get("sub", ""), tx + 4, 660, 1000, 90, T, size=19,
             color=mix(light, "#FFFFFF", 0.55), alpha=a)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.8], bg=bg, tag="morph-panel-reveal")


# =====================================================================================
def _bubble_shadow(shp):
    """Exact paper-cut shadow from the reference: transparency 60%, size 100%,
    blur 4pt, angle 135deg, distance 3pt. (morphkit's shadow fixes dir=90deg,
    so the outerShdw attrs are corrected here: 1pt = 12700 EMU, dir in 60000ths.)"""
    eff = shp._element.spPr.find(qn("a:effectLst"))
    if eff is None:
        return shp
    sh = eff.find(qn("a:outerShdw"))
    if sh is not None:
        sh.set("blurRad", str(4 * 12700))
        sh.set("dist", str(3 * 12700))
        sh.set("dir", str(135 * 60000))
        sh.set("sx", "100000")
        sh.set("sy", "100000")
        sh.set("algn", "ctr")
        sh.set("rotWithShape", "0")
    return shp


@kit("morph-bubble-cluster", "content", "2",
     data="title, kicker?, sub?, items: [{title, body?, icon?}] (4-8), decorative? (int, default 10)",
     variants=("cluster", "ring"), source="PowerPoint technique video (bubble cluster title)",
     summary="A big dark title circle in the centre, ringed by an overlapping cluster of "
             "accent-shade and white bubbles (icon + short text, plus empty decorative ones), "
             "all with a soft paper-cut shadow; the bubbles start hidden behind the title "
             "circle, then Morph out into the cluster.")
def morph_bubble_cluster(ctx, d, variant):
    T = ctx.T
    items = d["items"][:8]
    n = len(items)
    cluster = variant != "ring"
    # palette from the theme accent: dark / medium / bright shades + white + pale tint
    dark = mix(T["accent"], "#000000", 0.55)
    bright = mix(T["accent"], "#FFFFFF", 0.35)
    pale = mix(T["accent"], "#FFFFFF", 0.72)
    bg = T["bg"]                                     # theme canvas (dark or light)
    cols = [dark, "#FFFFFF", bright, T["accent"], "#FFFFFF", dark, bright, "#FFFFFF"]
    deco_cols = [pale, "#FFFFFF", bright, mix(T["accent"], "#FFFFFF", 0.5),
                 "#FFFFFF", dark, pale, T["accent"]]
    CX, CY, CD = 960, 540, 510                       # centre title circle
    scale = 1.0 if n <= 6 else (0.9 if n == 7 else 0.82)
    sizes = [320, 262, 302, 244, 312, 254, 292, 236]
    rf = [1.0, 0.92, 1.05, 0.95, 1.02, 0.90, 1.04, 0.94]     # cluster jitter (radius factor)
    aj = [-4, 5, -3, 4, -5, 3, -4, 5]                       # cluster jitter (angle, degrees)
    start = -135 if n == 4 else -90

    def ink(col):
        from morphkit import _lum
        return "#FFFFFF" if _lum(col) < 0.55 else mix(dark, "#000000", 0.25)

    def pos(i):
        ang = math.radians(start + i * 360 / n + (aj[i] if cluster else 0))
        f = rf[i] if cluster else 1.0
        return (CX + 520 * f * math.cos(ang), CY + 350 * f * math.sin(ang))

    n_deco = int(d.get("decorative", 10 if cluster else 6))
    deco = []
    for j in range(n_deco):
        ang = math.radians(start + (j + 0.5) * 360 / max(1, n_deco) + (aj[j % 8] if cluster else 0))
        f = [0.80, 1.16, 0.88, 1.10, 0.76, 1.20, 0.92, 1.06, 0.84, 1.13][j % 10]
        dd = [150, 96, 186, 78, 128, 88, 168, 72, 142, 104][j % 10]
        x = min(1830, max(90, CX + 520 * f * math.cos(ang)))
        y = min(1000, max(80, CY + 350 * f * math.sin(ang)))
        deco.append((x, y, dd, deco_cols[j % len(deco_cols)]))

    def circle(s, name, cx, cy, dd, col):
        shp = add_shape(s, name, "circle", cx - dd / 2, cy - dd / 2, dd, dd, fill=col,
                        shadow=(8, 6, 0.40))        # 4pt blur / 3pt dist / 60% transparency
        return _bubble_shadow(shp)

    def draw(s, k):
        a = 1 if k == 1 else 0
        # decorative bubbles first (bottom of the pile), hidden behind the title circle on k0
        for j, (x, y, dd, col) in enumerate(deco):
            circle(s, f"!!mbd{j}", x if k else CX, y if k else CY, dd, col)
        # content bubbles: circle + icon + title + optional body, all travelling together
        for i, it in enumerate(items):
            x, y = pos(i) if k else (CX, CY)
            dd = sizes[i] * scale
            col, fg = cols[i], ink(cols[i])
            circle(s, f"!!mbc{i}", x, y, dd, col)
            has_body = bool(it.get("body"))
            isz = 52 if has_body else 72
            iy = y - dd * 0.38 if has_body else y - dd * 0.26
            _icon(s, ctx, f"!!mbi{i}", it.get("icon") or it["title"], x - isz / 2, iy, isz, fg)
            # stack title + body by MEASURED height so they never overlap (long text shrinks, then stops)
            ty = iy + isz + 8
            tw = dd * 0.68
            tsz, th = _fit_h(it["title"], T["head"], 26, tw, 64, 0.95, min_pt=14)
            headline(s, f"!!mbh{i}", it["title"], x - tw / 2, ty, tw, th + 6, T,
                     size=tsz, color=fg, align="center", alpha=a, fit=False)
            if has_body:
                by = ty + th + 8
                bw = dd * 0.62
                bh = max(24, (y + dd * 0.42) - by)
                btxt = _clip_to_fit(it["body"], T["body"], 9, bw, bh, 1.25)
                bsz, bhh = _fit_h(btxt, T["body"], 14, bw, bh, 1.25, min_pt=9)
                body(s, f"!!mbb{i}", btxt, x - bw / 2, by, bw, bhh + 6, T,
                     size=bsz, color=fg, align="center", alpha=a)
        # centre title circle LAST = top of the pile, so k0 shows only the title
        circle(s, "!!mbcentre", CX, CY, CD, dark)
        label(s, "!!mbk", d.get("kicker", ""), CX - CD * 0.36, CY - 148, T, w=CD * 0.72,
              align="center", color=mix(bright, "#FFFFFF", 0.45), size=15)
        headline(s, "!!mbtitle", d["title"], CX - CD * 0.38, CY - 104, CD * 0.76, 190, T,
                 size=64, color="#FFFFFF", align="center", anchor="middle")
        body(s, "!!mbsub", d.get("sub", ""), CX - CD * 0.34, CY + 96, CD * 0.68, 80, T,
             size=17, color=mix(bright, "#FFFFFF", 0.6), align="center")

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.8], bg=bg, tag="morph-bubble-cluster")


# =====================================================================================
def _pie_wedge(s, name, cx, cy, r, a0, a1, fill):
    """Preset pie wedge covering the FULL circle box (rotation pivots on the centre).
    Angles in degrees, 0 = 3 o'clock, clockwise (DrawingML convention)."""
    shp = add_shape(s, name, "pie", cx - r, cy - r, 2 * r, 2 * r, fill=fill)
    geom = shp._element.spPr.find(qn("a:prstGeom"))
    av = geom.find(qn("a:avLst"))
    if av is None:
        av = _sub(geom, "a:avLst")
    for g in list(av):
        av.remove(g)
    _sub(av, "a:gd", name="adj1", fmla=f"val {int((a0 % 360) * 60000)}")
    _sub(av, "a:gd", name="adj2", fmla=f"val {int((a1 % 360) * 60000)}")
    return shp


@kit("morph-wheel-showcase", "content", "number of items (3-6)",
     data="items: [{name, kicker?, body?, image? (slot)}] (3-6), gap? (degrees, default 2.5), "
          "radius? (px, default 620)",
     variants=("left", "right"), needs_images=True,
     source="PowerPoint technique video (rotating wheel showcase)",
     summary="A big wheel of pie wedges, half off the slide edge, each wedge picture-filled "
             "(or an accent shade) with thin background gaps between them and a dark hub; "
             "every slide Morph-rotates the wheel one step so the next wedge faces the text, "
             "whose name takes that item's accent shade. Colours always come from the theme.")
def morph_wheel_showcase(ctx, d, variant):
    from morphkit import picture_fill
    T = ctx.T
    items = d["items"][:6]
    n = len(items)
    step = 360 / n
    gap = float(d.get("gap", 2.5))
    R = float(d.get("radius", 620))
    left = variant != "right"
    CX, CY = (120, 540) if left else (1800, 540)
    face = 0 if left else 180                      # angle of the wedge facing the text
    # every colour from the theme: dark ground, accent shade sequence for names/fallbacks
    dark = mix(T["bg"] if _is_dark(T) else T["accent"], "#000000", 0.45)
    hub = mix(dark, "#000000", 0.35)
    name_cols = [mix(T["accent"], "#FFFFFF", t) for t in (0.0, 0.32, 0.55, 0.16, 0.44, 0.68)]
    wedge_cols = [mix(T["accent"], "#000000", t) for t in (0.05, 0.35, 0.60, 0.20, 0.48, 0.72)]
    tx = 980 if left else 140
    imgs = [ctx.img(it.get("image")) for it in items]

    def draw(s, k):
        # wedges: same names/box every keyframe, only rotation changes -> Morph spins the wheel
        for i, it in enumerate(items):
            c = face + i * step
            shp = _pie_wedge(s, f"!!mww{i}", CX, CY, R,
                             c - step / 2 + gap / 2, c + step / 2 - gap / 2, wedge_cols[i])
            if imgs[i]:
                picture_fill(s, shp, imgs[i], ctx.focus(it.get("image")))
            shp.rotation = (-step * k) % 360
        # thin outer ring so the wheel reads as a wheel even with plain fills
        add_shape(s, "!!mwring", "circle", CX - R, CY - R, 2 * R, 2 * R,
                  fill=("#000000", 0), line=(T["accent"], 2, 0.55))
        # hub on top of the wedge tips
        add_shape(s, "!!mwhub", "circle", CX - 95, CY - 95, 190, 190, fill=hub,
                  line=(T["accent"], 2, 0.85))
        add_shape(s, "!!mwhubdot", "circle", CX - 16, CY - 16, 32, 32, fill=T["accent"])
        # text stack: only the active item visible, others faded + nudged toward the wheel
        for i, it in enumerate(items):
            on = i == k
            a = 1 if on else 0
            x = tx if on else tx + (-60 if left else 60)
            label(s, f"!!mwidx{i}", f"{i + 1:02d} / {n:02d}", x, 300, T, w=760,
                  color=mix(T["text"], dark, 0.35), size=14, alpha=a)
            label(s, f"!!mwk{i}", it.get("kicker", ""), x, 348, T, w=760,
                  color=mix(name_cols[i], "#FFFFFF", 0.35), size=16, alpha=a)
            headline(s, f"!!mwn{i}", it["name"], x, 386, 800, 250, T, size=68,
                     color=name_cols[i], alpha=a)
            body(s, f"!!mwb{i}", it.get("body", ""), x + 4, 700, 700, 240, T, size=19,
                 color=T["text"], alpha=a)
        ctx.furniture(s, color=T["text"])

    return scene(ctx.prs, n, draw, dur=1.8, bg=dark, tag="morph-wheel-showcase")


# =====================================================================================
def _align_blip(el_root, path, box, canvas=(0, 0, 1920, 1080), focus=(0.5, 0.5)):
    """Re-map every blipFill under el_root so the photo is cover-fitted to `canvas`
    and `box` shows exactly its own window of that canvas. Used so sliced /
    knockout layers stay continuous with the full-slide photo."""
    from morphkit import _img_size
    iw, ih = _img_size(path)
    cx, cy, cw, ch = canvas
    scale = max(cw / iw, ch / ih)
    dw, dh = iw * scale, ih * scale
    ox = cx - (dw - cw) * focus[0]
    oy = cy - (dh - ch) * focus[1]
    x, y, w, h = box
    l = min(0.999, max(0.0, (x - ox) / dw))
    t = min(0.999, max(0.0, (y - oy) / dh))
    r = min(0.999, max(0.0, 1 - (x + w - ox) / dw))
    b = min(0.999, max(0.0, 1 - (y + h - oy) / dh))
    for bf in el_root.iter(qn("a:blipFill")):
        sr = bf.find(qn("a:srcRect"))
        if sr is None:
            sr = _sub(bf, "a:srcRect")
        sr.set("l", str(int(l * 100000))); sr.set("t", str(int(t * 100000)))
        sr.set("r", str(int(r * 100000))); sr.set("b", str(int(b * 100000)))


def _dash(shape, val="dash"):
    ln = shape._element.spPr.find(qn("a:ln"))
    if ln is not None:
        _sub(ln, "a:prstDash", val=val)
    return shape


def _crop_window(img, box, canvas, workdir, tag, focus=(0.5, 0.5)):
    """Pre-crop the photo window that `box` occupies on `canvas` (cover-fit) into a
    temp image with the box's exact aspect. Shape fills then map 1:1 in every
    renderer (some ignore blipFill srcRect and stretch the whole photo)."""
    import hashlib
    import os
    from PIL import Image
    iw, ih = Image.open(img).size
    cx, cy, cw, ch = canvas
    scale = max(cw / iw, ch / ih)
    dw, dh = iw * scale, ih * scale
    ox = cx - (dw - cw) * focus[0]
    oy = cy - (dh - ch) * focus[1]
    x, y, w, h = box
    l = max(0, int((x - ox) / scale)); t = max(0, int((y - oy) / scale))
    r = min(iw, int((x + w - ox) / scale)); b = min(ih, int((y + h - oy) / scale))
    key = hashlib.md5(f"{img}|{box}|{canvas}|{focus}".encode()).hexdigest()[:10]
    out = os.path.join(workdir, "_tex", f"crop_{tag}_{key}.jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if not os.path.exists(out):
        Image.open(img).convert("RGB").crop((l, t, r, b)).save(out, quality=92)
    return out


def _glyph_shape(s, name, word, font_family, size_pt, box, fill, clip_x=None):
    """The word as filled glyph outlines (custGeom) inside `box`, centred.
    Renders identically everywhere, unlike text picture-fill."""
    from fontTools.ttLib import TTFont
    from fontTools.pens.basePen import BasePen
    from morphkit import PX, _el, _font_file
    f = TTFont(_font_file(font_family, True))
    try:
        from fontTools.ttLib.removeOverlaps import removeOverlaps
        removeOverlaps(f)
    except Exception:
        pass
    gs, cmap, upm = f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm
    hmtx = f["hmtx"]
    px = size_pt * 2.0
    sc = px / upm
    glyphs = [cmap.get(ord(ch)) for ch in word]
    adv = [hmtx[g][0] * sc if g else px * 0.3 for g in glyphs]
    total = sum(adv)
    cap = f["OS/2"].sCapHeight if hasattr(f["OS/2"], "sCapHeight") and f["OS/2"].sCapHeight else upm * 0.7
    x, y, w, h = box
    x0 = x + (w - total) / 2
    base = y + h / 2 + cap * sc / 2
    subpaths = []

    class Pen(BasePen):
        def __init__(self, gs, ox):
            super().__init__(gs); self.ox = ox; self.cur = None
        def _p(self, pt):
            return (self.ox + pt[0] * sc, base - pt[1] * sc)
        def _moveTo(self, pt):
            self.cur = [("M", self._p(pt))]; subpaths.append(self.cur)
        def _lineTo(self, pt):
            self.cur.append(("L", self._p(pt)))
        def _curveToOne(self, p1, p2, p3):
            self.cur.append(("C", self._p(p1), self._p(p2), self._p(p3)))
        def _qCurveToOne(self, p1, p2):
            self.cur.append(("Q", self._p(p1), self._p(p2)))
        def _closePath(self):
            self.cur.append(("Z",))
        _endPath = _closePath

    ox = x0
    for g, a in zip(glyphs, adv):
        if g:
            gs[g].draw(Pen(gs, ox))
        ox += a
    if clip_x is not None:
        # keep only the part of the glyphs where x >= clip_x(y): flatten curves,
        # then Sutherland-Hodgman clip each contour per horizontal band against
        # the (convex) band quad right of the boundary curve
        def flatten(sp):
            pts, cur = [], None
            for seg in sp:
                if seg[0] in ("M", "L"):
                    cur = seg[1]; pts.append(cur)
                elif seg[0] == "C":
                    p0 = cur
                    for j in range(1, 13):
                        t = j / 12
                        pts.append(tuple((1-t)**3*p0[i] + 3*(1-t)**2*t*seg[1][i] +
                                         3*(1-t)*t*t*seg[2][i] + t**3*seg[3][i] for i in (0, 1)))
                    cur = seg[3]
                elif seg[0] == "Q":
                    p0 = cur
                    for j in range(1, 13):
                        t = j / 12
                        pts.append(tuple((1-t)**2*p0[i] + 2*(1-t)*t*seg[1][i] +
                                         t*t*seg[2][i] for i in (0, 1)))
                    cur = seg[2]
            return pts

        def clip_poly(poly, quad):
            def inside(p, a, b):
                return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0]) <= 0
            def inter(p, q, a, b):
                d1 = (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0])
                d2 = (b[0]-a[0])*(q[1]-a[1]) - (b[1]-a[1])*(q[0]-a[0])
                t = d1 / (d1 - d2) if d1 != d2 else 0
                return (p[0] + (q[0]-p[0])*t, p[1] + (q[1]-p[1])*t)
            out = poly
            for i in range(len(quad)):
                a, b = quad[i], quad[(i+1) % len(quad)]
                if not out:
                    break
                inp, out = out, []
                for j in range(len(inp)):
                    cur, prv = inp[j], inp[j-1]
                    if inside(cur, a, b):
                        if not inside(prv, a, b):
                            out.append(inter(prv, cur, a, b))
                        out.append(cur)
                    elif inside(prv, a, b):
                        out.append(inter(prv, cur, a, b))
            return out

        clipped = []
        bands = 16
        for sp in subpaths:
            poly = flatten(sp)
            if len(poly) < 3:
                continue
            for bi in range(bands):
                y0 = y + h * bi / bands; y1 = y + h * (bi + 1) / bands
                quad = [(clip_x(y0), y0), (1920, y0), (1920, y1), (clip_x(y1), y1)]
                # quad must be CCW for inside() sign: reorder to clockwise-on-screen
                quad = [quad[0], quad[3], quad[2], quad[1]]
                piece = clip_poly(poly, quad)
                if len(piece) >= 3:
                    clipped.append([("M", piece[0])] + [("L", q) for q in piece[1:]] + [("Z",)])
        subpaths = clipped
    shp = add_shape(s, name, "rect", x, y, w, h, fill=fill)
    spPr = shp._element.spPr
    geom = spPr.find(qn("a:prstGeom"))
    cg = _el("a:custGeom")
    for t in ("a:avLst", "a:gdLst", "a:ahLst", "a:cxnLst"):
        _sub(cg, t)
    _sub(cg, "a:rect", l="l", t="t", r="r", b="b")
    pl = _sub(cg, "a:pathLst")
    path = _sub(pl, "a:path", w=int(w * PX), h=int(h * PX))
    def pt(parent, p):
        _sub(parent, "a:pt", x=int((p[0] - x) * PX), y=int((p[1] - y) * PX))
    for sp in subpaths:
        for seg in sp:
            if seg[0] == "M":
                pt(_sub(path, "a:moveTo"), seg[1])
            elif seg[0] == "L":
                pt(_sub(path, "a:lnTo"), seg[1])
            elif seg[0] == "C":
                c = _sub(path, "a:cubicBezTo"); [pt(c, q) for q in seg[1:]]
            elif seg[0] == "Q":
                c = _sub(path, "a:quadBezTo"); [pt(c, q) for q in seg[1:]]
            elif seg[0] == "Z":
                _sub(path, "a:close")
    spPr.remove(geom)
    spPr.insert(1, cg)
    return shp


@kit("morph-chevron-zigzag", "content", "number of steps (3-6)",
     data="title, kicker?, steps: [{title, body?, icon?}] (3-6)",
     variants=("zigzag", "rise"), source="PowerPoint technique video (chevron staircase)",
     summary="Small right-pointing chevrons stair-step across a light slide, alternating "
             "up and down, joined by a thin dashed line, each with a heading above and "
             "body below; every slide Morph-highlights the next chevron in the theme "
             "accent (bigger, filled) while the rest stay muted. Colours from the theme.")
def morph_chevron_zigzag(ctx, d, variant):
    T = ctx.T
    steps = d["steps"][:6]
    n = len(steps)
    bg = T["bg"]
    ink_dark = T["text"]
    muted = mix(T["accent"], "#FFFFFF", 0.55)
    x0, x1 = 300, 1620
    xs = [x0 + (x1 - x0) * (i / max(1, n - 1)) for i in range(n)]
    if variant == "rise":
        ys = [780 - 290 * (i / max(1, n - 1)) for i in range(n)]
    else:
        ys = [500 if i % 2 == 0 else 730 for i in range(n)]

    hw = min(360, (x1 - x0) / max(1, n - 1) - 16)       # headings: two lines, one shared size, own column
    hz = min(_fit_h(q["title"], T["head"], 25, hw - 6, 106, 1.05, 14)[0] for q in steps)

    def draw(s, k):
        label(s, "!!mczk", d.get("kicker", ""), 112, 128, T, w=1500, color=T["accent"], size=14)
        headline(s, "!!mcztitle", d["title"], 112, 164, 1696, 104, T, size=48, color=ink_dark)
        # dashed connector between chevrons, trimmed so it never crosses text
        for i in range(n - 1):
            ax, ay, bx, by = xs[i], ys[i], xs[i + 1], ys[i + 1]
            f0, f1 = (0.42, 0.60) if n > 4 else (0.32, 0.70)
            p1 = (ax + (bx - ax) * f0, ay + (by - ay) * f0)
            p2 = (ax + (bx - ax) * f1, ay + (by - ay) * f1)
            _dash(add_path(s, f"!!mczline{i}", [p1, p2], width=2.5,
                           color=mix(T["accent"], "#FFFFFF", 0.35)))
        for i, st in enumerate(steps):
            on = i == k
            w, h = (210, 150) if on else (150, 108)
            col = T["accent"] if on else T["surface"]
            add_shape(s, f"!!mczc{i}", "chevron", xs[i] - w / 2, ys[i] - h / 2, w, h,
                      fill=col, line=None if on else (muted, 2, 0.9),
                      shadow=(10, 5, 0.25) if on else (6, 3, 0.15), adj=[0.42])
            display(s, f"!!mczn{i}", str(i + 1), xs[i] - 42, ys[i] - 42, 110, 84, T,
                    size=44 if on else 34, color=T["on_accent"] if on else muted, align="center")
            headline(s, f"!!mczh{i}", st["title"], xs[i] - hw / 2, ys[i] - h / 2 - 118, hw, 106, T,
                     size=hz, line_spacing=1.05, anchor="bottom", fit=False, color=T["accent"] if on else ink_dark, align="center")
            body(s, f"!!mczb{i}", st.get("body", ""), xs[i] - hw / 2, ys[i] + h / 2 + 18, hw, 160, T,
                 size=18, color=ink_dark if on else T["muted"], align="center")
        ctx.furniture(s, color=ink_dark)

    return scene(ctx.prs, n, draw, dur=1.4, bg=bg, tag="morph-chevron-zigzag")


# =====================================================================================
@kit("morph-diagonal-slices", "opener", "2",
     data="title, title2?, kicker?, body?, image? (slot), strips? (5-7, default 6)",
     variants=("left", "right"), needs_images=True,
     source="PowerPoint technique video (photo diagonal slices)",
     summary="A full-slide photo cut into diagonal parallelogram strips with thin gaps "
             "and a staggered offset; a solid diagonal panel carries the first title line "
             "while the second line runs over the photo. The strips start spread and "
             "staggered, then Morph into alignment. No photo = theme gradient strips. "
             "Colours always come from the theme.")
def morph_diagonal_slices(ctx, d, variant):
    from morphkit import picture_fill
    T = ctx.T
    n = max(5, min(7, int(d.get("strips", 6))))
    img = ctx.img(d.get("image"))
    right = variant == "right"
    slant = 260
    gap = 14
    sw = (1920 + slant) / n                      # strip pitch across the slide
    solid = mix(T["bg"] if _is_dark(T) else T["accent"], "#000000", 0.30)
    shades = [mix(T["accent"], "#000000", t) for t in (0.45, 0.25, 0.05, 0.35, 0.15, 0.55, 0.0)]

    def fx(x):                                    # mirror for the right variant
        return 1920 - x if right else x

    def strip_pts(i, spread, stagger):
        x = -slant + i * sw + spread * (i - (n - 1) / 2) * 46
        y = stagger * (90 if i % 2 else -60)
        pts = [(x + slant, y - 40), (x + sw - gap + slant, y - 40),
               (x + sw - gap, y + 1120), (x, y + 1120)]
        return [(fx(px), py) for px, py in pts]

    def draw(s, k):
        spread = 0 if k else 1
        stagger = 0 if k else 1
        for i in range(n):
            pts = strip_pts(i, spread, stagger)
            shp = add_path(s, f"!!mdss{i}", pts, width=0, closed=True,
                           fill={"linear": 90, "stops": [(0, shades[i], 1),
                                                          (1, mix(shades[i], "#FFFFFF", 0.35), 1)]})
            if img:
                # photo window from the ALIGNED position, pre-cropped so the slices
                # carry one continuous photo in every renderer
                fx0 = -slant + i * sw
                box = (min(fx(fx0), fx(fx0 + sw - gap + slant)), -40, sw - gap + slant, 1160)
                win = _crop_window(img, box, (-300, -200, 2520, 1480), ctx.workdir,
                                   f"slice{i}", focus=ctx.focus(d.get("image")))
                picture_fill(s, shp, win)
        # solid diagonal panel (narrower on k0, opens on k1)
        pw = 1240 if k else 1060                   # one outline that slides (a widening freeform would stretch)
        panel = [(pw - 1740, 0), (pw, 0), (pw - 420, 1080), (pw - 1740, 1080)]
        add_path(s, "!!mdspanel", [(fx(px), py) for px, py in panel], width=0,
                 closed=True, fill=(solid, 0.96))
        tx = 1080 if right else 120
        align = "right" if right else "left"
        a = 1 if k else 0.0
        label(s, "!!mdsk", d.get("kicker", ""), tx, 250, T, w=720,
              color=mix(T["accent"], "#FFFFFF", 0.35), size=15, align=align)
        display(s, "!!mdst1", d["title"], tx, 300, 760, 150, T, size=96,
                color="#FFFFFF", align=align)
        if d.get("title2"):
            display(s, "!!mdst2", d["title2"], tx, 448, 720, 150, T,
                    size=96, color=mix(T["accent"], "#FFFFFF", 0.30), align=align)
        body(s, "!!mdsb", d.get("body", ""), tx + (0 if not right else 60), 640, 620, 160, T,
             size=18, color=mix("#FFFFFF", solid, 0.25), align=align, alpha=a)
        ctx.furniture(s, color="#FFFFFF")

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.8], bg=solid, tag="morph-diagonal-slices")


# =====================================================================================
@kit("knockout-curve-title", "opener", "1 (2 with variant shift)",
     data="title (one big word), kicker?, body?, image? (slot)",
     variants=("still", "shift"), needs_images=True,
     source="PowerPoint technique video (curve knockout title, BREEZE style)",
     summary="One giant word across a smooth curve boundary: solid theme colour on one "
             "side, photo on the other. Letters over the photo are white; letters over "
             "the solid side are filled with the photo itself (knockout). Variant shift "
             "Morphs the curve across on a second slide. No photo = theme accent "
             "gradient. Colours always come from the theme.")
def knockout_curve_title(ctx, d, variant):
    T = ctx.T
    img = ctx.img(d.get("image"))
    solid = T["bg"]
    ink_dark = T["text"]
    word = d["title"].upper()
    # fit the word across most of the slide
    from morphkit import _font_file
    size = 200
    try:
        import fonts as _fonts
        fam = T.get("display") or "Anton"
        w100 = _fonts.measure(word, fam, 100, bold=True)
        size = max(80, min(260, 100 * 1560 / max(w100, 1)))
    except Exception:
        pass
    tx, ty, tw, th = 180, 360, 1560, 340

    def curve_pts(shift):
        # solid region: left of a smooth S-curve (quadratic bezier, sampled)
        x_top, x_bot, x_mid = 1050 + shift, 760 + shift, 620 + shift
        pts = [(shift - 400, 0), (x_top, 0)]
        for j in range(1, 25):
            t = j / 24
            # quadratic bezier top -> mid control -> bottom
            x = (1 - t) ** 2 * x_top + 2 * (1 - t) * t * x_mid + t ** 2 * x_bot
            pts.append((x, 1080 * t))
        pts.append((shift - 400, 1080))
        return pts

    def draw(s, k):
        shift = 260 if (variant == "shift" and k == 1) else 0
        # 1) photo (or theme gradient) everywhere
        if img:
            add_image(s, "!!kctphoto", img, 0, 0, 1920, 1080, fit="cover",
                      focus=ctx.focus(d.get("image")))
        else:
            add_shape(s, "!!kctphoto", "rect", 0, 0, 1920, 1080,
                      fill={"linear": 35, "stops": [(0, mix(T["accent"], "#000000", 0.35), 1),
                                                     (0.55, T["accent"], 1),
                                                     (1, mix(T["accent"], "#FFFFFF", 0.45), 1)]})
        fam = T.get("display") or "Anton"
        # 2) solid curve region
        add_path(s, "!!kctsolid", curve_pts(shift), width=0, closed=True, fill=solid)
        # 3) photo-filled word, aligned to the full-slide photo: knocks out over
        #    the solid side, blends over the photo side
        if img:
            from morphkit import picture_fill
            shp = _glyph_shape(s, "!!kctfill", word, fam, size, (tx, ty, tw, th), "#FFFFFF")
            win = _crop_window(img, (tx, ty, tw, th), (0, 0, 1920, 1080), ctx.workdir,
                               "kct", focus=ctx.focus(d.get("image")))
            picture_fill(s, shp, win)
        else:
            # no photo: letters filled with the theme accent gradient (knockout look
            # on the solid side; over the gradient side they read as a darker echo)
            _glyph_shape(s, "!!kctfill", word, fam, size, (tx, ty, tw, th),
                         {"linear": 35,
                          "stops": [(0, mix(T["accent"], "#000000", 0.35), 1),
                                    (0.55, T["accent"], 1),
                                    (1, mix(T["accent"], "#FFFFFF", 0.45), 1)]})
        # 4) white word clipped to the photo side of the curve, on top
        def boundary(yy):
            t = max(0.0, min(1.0, yy / 1080))
            return (1-t)**2 * 1050 + 2*(1-t)*t * 620 + t**2 * 760     # same letters on both slides
        _glyph_shape(s, "!!kctwhite", word, fam, size, (tx, ty, tw, th),
                     "#FFFFFF" if img else T["on_accent"],
                     clip_x=boundary)
        label(s, "!!kctk", d.get("kicker", ""), 120, 120, T, w=700,
              color=T["accent"], size=15)
        body(s, "!!kctb", d.get("body", ""), 120, 760, 560, 180, T, size=18,
             color=T["muted"])
        ctx.furniture(s, color=ink_dark)

    n_slides = 2 if variant == "shift" else 1
    return scene(ctx.prs, n_slides, draw, dur=1.8, bg=solid, tag="knockout-curve-title")


# =====================================================================================
@kit("morph-donut-menu", "content", "number of items (3-6)",
     data="title, kicker?, items: [{title, body?, kicker?, icon?}] (3-6)",
     variants=("left", "right"), source="PowerPoint technique video (donut arc menu)",
     summary="A big gradient donut ring half off the slide edge carries the item icons "
             "along its arc; the active icon sits in a dark circle with a white outline "
             "and a connector line to a large gradient card holding its title and text. "
             "Every slide Morph-moves the active circle to the next icon. All colours "
             "come from the theme accent, never hardcoded.")
def morph_donut_menu(ctx, d, variant):
    T = ctx.T
    items = d["items"][:6]
    n = len(items)
    sgn = 1 if variant != "right" else -1
    bg = T["bg"]
    ink_dark = T["text"]
    dark = mix(T["accent"], "#000000", 0.45)
    mid = T["accent"]
    light = mix(T["accent"], "#FFFFFF", 0.38)
    cx = 230 if sgn > 0 else 1920 - 230
    cy, R, thick = 540, 575, 168
    rm = R - thick / 2
    spread = 58 if n > 3 else 46
    angs = [(-spread + 2 * spread * i / max(1, n - 1)) for i in range(n)]
    pos = [(cx + sgn * rm * math.cos(math.radians(a)),
            cy + rm * math.sin(math.radians(a))) for a in angs]
    card_x = 880 if sgn > 0 else 140
    card_w, card_y, card_h = 900, 252, 576

    def draw(s, k):
        # decorative inner ring + the gradient donut, half off-canvas
        add_shape(s, "!!mdmring2", "circle", cx - (R - thick - 30), cy - (R - thick - 30),
                  2 * (R - thick - 30), 2 * (R - thick - 30), fill=None,
                  line=(mix(T["accent"], "#FFFFFF", 0.55), 2.5, 0.8))
        add_shape(s, "!!mdmring", "donut", cx - R, cy - R, 2 * R, 2 * R,
                  fill={"linear": 90, "stops": [(0, dark), (0.52, mid), (1, light)]},
                  shadow=(26, 10, 0.28), adj=[thick / (2 * R)])
        # connector from the active circle to the card
        ax, ay = pos[k]
        x_from = ax + sgn * 92
        x_to = (card_x - 26) if sgn > 0 else (card_x + card_w + 26)
        add_shape(s, "!!mdmconn", "pill", min(x_from, x_to), ay - 2.5,
                  abs(x_to - x_from), 5, fill=mix(T["accent"], "#000000", 0.25))
        add_shape(s, "!!mdmdot", "circle", x_to - 9, ay - 9, 18, 18,
                  fill=mix(T["accent"], "#000000", 0.25))
        # active dark circle (moves along the arc)
        add_shape(s, "!!mdmactive", "circle", ax - 86, ay - 86, 172, 172,
                  fill=dark, line=("#FFFFFF", 6), shadow=(20, 8, 0.35))
        # icons ride the arc; the active one grows and lightens
        for i, it in enumerate(items):
            on = i == k
            sz = 88 if on else 62
            _icon(s, ctx, f"!!mdmi{i}", it.get("icon") or it["title"],
                  pos[i][0] - sz / 2, pos[i][1] - sz / 2, sz,
                  mix(T["accent"], "#FFFFFF", 0.5) if on else "#FFFFFF")
        # scene header above the card
        label(s, "!!mdmk", d.get("kicker", ""), card_x + 8, 104, T, w=880,
              color=T["accent"], size=15)
        headline(s, "!!mdmtitle", d["title"], card_x, 140, 900, 84, T, size=50,
                 color=ink_dark)
        # gradient content card
        add_shape(s, "!!mdmcard", "round", card_x, card_y, card_w, card_h, radius=48,
                  fill={"linear": 120, "stops": [(0, mix(T["accent"], "#000000", 0.62)),
                                                 (1, mix(T["accent"], "#000000", 0.32))]},
                  shadow=(34, 14, 0.30))
        display(s, "!!mdmnum", f"{k + 1:02d}", card_x + card_w - 280, card_y + card_h - 185,
                220, 160, T, size=118, color=mix(T["accent"], "#FFFFFF", 0.30),
                align="right", alpha=0.5)
        it = items[k]
        label(s, "!!mdmck", it.get("kicker") or f"{k + 1:02d} / {n:02d}",
              card_x + 72, card_y + 66, T, w=700, color=mix(T["accent"], "#FFFFFF", 0.72),
              size=16)
        headline(s, "!!mdmch", it["title"], card_x + 68, card_y + 100, 770, 180, T,
                 size=56, color="#FFFFFF")
        add_shape(s, "!!mdmrule", "pill", card_x + 72, card_y + 296, 120, 6,
                  fill=("#FFFFFF", 0.85))
        body(s, "!!mdmcb", it.get("body", ""), card_x + 72, card_y + 332, 595, 190, T,
             size=21, color=mix("#FFFFFF", T["accent"], 0.12))
        ctx.furniture(s, color=ink_dark, brand=False)

    return scene(ctx.prs, n, draw, dur=1.3, bg=bg, tag="morph-donut-menu")


# =====================================================================================
@kit("morph-swipe-cards", "content", "number of items (3-6)",
     data="kicker?, items: [{title, subtitle?, image? (slot)}] (3-6)",
     variants=("light", "dark"), needs_images=True,
     source="PowerPoint technique video (swipe card stack)",
     summary="A portrait photo card stands centre stage with the neighbouring cards "
             "tilted behind it on both sides, thin accent bars at the slide edges, and "
             "the item title, subtitle and page dots below. Every slide Morph-swipes "
             "the next card into the centre. No photo = theme gradient card with a big "
             "letter. All colours come from the theme.")
def morph_swipe_cards(ctx, d, variant):
    T = ctx.T
    items = d["items"][:6]
    n = len(items)
    dark_bg = variant == "dark"
    bg = T["bg"]                       # always the theme canvas
    ink_dark = T["text"]
    muted = T["muted"]
    cx, cy = 960, 462
    # offset -> (dx, dy, scale, rotation, alpha)
    slots = {0: (0, 0, 1.0, 0, 1.0), 1: (505, 40, 0.84, 7, 1.0), -1: (-505, 40, 0.84, -7, 1.0),
             2: (880, 84, 0.70, 12, 0.0), -2: (-880, 84, 0.70, -12, 0.0)}
    imgs = [ctx.img(it.get("image")) for it in items]

    def draw(s, k):
        # accent side bars
        add_shape(s, "!!mscbarl", "rect", 0, 0, 24, 1080,
                  fill=mix(T["accent"], "#000000", 0.28))
        add_shape(s, "!!mscbarr", "rect", 1920 - 24, 0, 24, 1080, fill=T["accent"])
        label(s, "!!msck", d.get("kicker", ""), 560, 44, T, w=800, color=T["accent"],
              size=15, align="center")
        for i, it in enumerate(items):
            o = max(-2, min(2, i - k))
            dx, dy, sc, rot, alpha = slots[o]
            w, h = 560 * sc, 700 * sc
            x, y = cx + dx - w / 2, cy + dy - h / 2
            frame = add_shape(s, f"!!mscf{i}", "round", x - 14, y - 14, w + 28, h + 28,
                              radius=42, fill=("#FFFFFF", max(alpha, 0.001)),
                              shadow=((30, 12, 0.30) if o == 0 else (18, 8, 0.20)) if alpha else None)
            frame.rotation = rot
            if imgs[i]:
                pic = add_image(s, f"!!mscp{i}", imgs[i], x, y, w, h, mask="round",
                                radius=34, alpha=max(alpha, 0.001))
                pic.rotation = rot
            else:
                card_shp = add_shape(
                    s, f"!!mscp{i}", "round", x, y, w, h, radius=34,
                    fill={"linear": 120,
                          "stops": [(0, mix(T["accent"], "#000000", 0.35), max(alpha, 0.001)),
                                    (0.55, T["accent"], max(alpha, 0.001)),
                                    (1, mix(T["accent"], "#FFFFFF", 0.4), max(alpha, 0.001))]})
                card_shp.rotation = rot
                inner = add_shape(s, f"!!mscin{i}", "round", x + 26, y + 26, w - 52, h - 52,
                                  radius=26, fill=None,
                                  line=("#FFFFFF", 2.5, max(alpha, 0.001) * 0.55))
                inner.rotation = rot
                letter = display(s, f"!!mscl{i}", it["title"][:1].upper(),
                                 cx + dx - 150, cy + dy - 170, 300, 340, T, size=240,
                                 color="#FFFFFF", align="center", alpha=max(alpha, 0.001) * 0.9)
                letter.rotation = rot
        it = items[k]
        headline(s, "!!msctitle", it["title"], 460, 842, 1000, 76, T, size=48,
                 color=ink_dark, align="center")
        body(s, "!!mscsub", it.get("subtitle", ""), 560, 922, 800, 44, T, size=19,
             color=muted, align="center")
        # page dots: active is a long accent pill
        widths = [46 if i == k else 13 for i in range(n)]
        total = sum(widths) + 16 * (n - 1)
        x = 960 - total / 2
        for i in range(n):
            add_shape(s, f"!!mscdot{i}", "pill", x, 992, widths[i], 13,
                      fill=T["accent"] if i == k else muted)
            x += widths[i] + 16
        ctx.furniture(s, color=ink_dark)

    return scene(ctx.prs, n, draw, dur=1.2, bg=bg, tag="morph-swipe-cards")
