"""
pro_kits.py — kits distilled from the widely-taught PowerPoint Morph playbook
(Microsoft's Morph tips & tricks, BrightCarbon's Morph camera/spotlight tricks,
XelPlus/Leila Gharani's zoom-spotlight-timeline examples, Nuts & Bolts' Prezi-like
camera tours and One Skill's interactive Morph tours).

Only the TECHNIQUE was learned (camera moves over one canvas, spotlight by moving
the crop not the picture, one-by-one timeline builds, words/characters morphing at
a constant font size). No tutorial's text, images, templates or branding are used.
Every kit follows house rules: theme colours only (never fixed colours), real
fonts through the measuring system, texture fallback when a photo is missing, and
the same !!names in the same draw order on every keyframe.
"""
from __future__ import annotations

import math
import os
import re

from kits import kit
from morphkit import (add_image, add_path, add_shape, add_text, big_number, body, headline, label, mix, scene)

W, H = 1920, 1080


def _dims(path):
    from PIL import Image
    with Image.open(path) as im:
        return im.size


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def _fit_body_size(texts, family, desired, w, h, min_pt=8.5):
    """Largest size <= desired at which the LONGEST body fits w x h.

    Computed once per build so every keyframe uses the same point size (a font-size morph
    looks wrong). add_text(fit=True) floors at 10pt, which still overflows a dense timeline
    card under long copy — so dense kits pre-fit here and draw with fit=False at this size,
    letting type degrade gracefully (smaller, never spilling past the card) instead.
    leading matches line_spacing=1.15 (1.15 x 1.2 = 1.38)."""
    try:
        import fonts
        longest = max(texts, key=len) if texts else ""
        return fonts.fit_size(longest, family, desired, w, h * 0.96, leading=1.38, min_pt=min_pt)
    except Exception:
        return desired


def _bottom_shade(s, name, T, y=640, strength=0.92):
    """Theme-coloured veil that deepens toward the bottom edge (same every keyframe)."""
    add_shape(s, name, "rect", 0, y, W, H - y,
              fill={"linear": 270, "stops": [(0, T["bg"], strength), (0.45, T["bg"], strength * 0.45),
                                             (1, T["bg"], 0.04)]})


def _grey_copy(ctx, path):
    """Theme-tinted desaturated copy of a photo — the grey field a spotlight lens cuts into."""
    from images import grade
    base = re.sub(r"\W", "", os.path.splitext(os.path.basename(str(path)))[0])[:24] or "img"
    tid = (ctx.T["bg"] + ctx.T["accent"]).replace("#", "")
    out = os.path.join(ctx.workdir, "_tex", f"grey_{base}_{tid}.jpg")
    if not os.path.exists(out):
        try:
            grade(str(path), out, ctx.T, "mono", 0.72)
        except Exception:
            out = str(path)          # graceful: spotlight over the colour original still works
    return out


# =====================================================================================
def _fit_h(text, family, size, w, max_h, leading=1.2, min_pt=12):
    """(size, height px): largest size <= `size` whose wrapped text fits w x max_h, with the real font."""
    try:
        import fonts as _f
        sz = _f.fit_size(text, family, size, w, max_h, leading=leading, min_pt=min_pt)
        return sz, _f.text_block(text, family, sz, w, leading=leading)[1]
    except Exception:
        return size, max_h


@kit("camera-tour", "navigation", "1 + stops + 1 (stops 2-6)",
     data="image (slot — hi-res: long side ≥1920×max zoom px, see references/pro_morph.md), "
          "title?, kicker?, sub?, stops: [{kicker?, title, body?, focus:[fx,fy] 0..1 in the image, "
          "zoom? 1.5-4, angle? -20..20}]",
     variants=("centre", "left"), needs_images=True,
     source="BrightCarbon Morph camera + XelPlus picture-zoom + Nuts & Bolts Prezi-like tours (technique only)",
     summary="Prezi-style camera over ONE canvas: the whole map/photo/poster is shown, then the same picture "
             "Morph-pans, zooms (and tilts a little) from stop to stop, and zooms back out to the overview.")
def camera_tour(ctx, d, variant):
    T = ctx.T
    stops = d["stops"][:6]
    n = len(stops)
    img = ctx.photo(d.get("image"), "cam")
    iw, ih = _dims(img)
    s0 = min(W / iw, H / ih)                       # overview: whole canvas fits the slide
    target = (1240, 470) if variant == "left" else (960, 470)   # where the focus lands when zoomed
    align = "left" if variant == "left" else "center"
    tx, tw = (ctx.M, 900) if variant == "left" else (360, 1200)

    def geom(k):
        if k == 0 or k == n + 1:                   # overview states
            s, fx, fy, ang, tgt = s0, 0.5, 0.5, 0.0, (960, 540)
        else:
            st = stops[k - 1]
            s = s0 * _clamp(float(st.get("zoom", 2.2)), 1.2, 4.0)
            fx, fy = (st.get("focus") or (0.5, 0.5))
            ang = _clamp(float(st.get("angle", 0)), -20, 20)
            tgt = target
        # vector from image centre to the focus point, rotated clockwise (PowerPoint rotation)
        vx, vy = (fx * iw - iw / 2) * s, (fy * ih - ih / 2) * s
        th = math.radians(ang)
        rx, ry = vx * math.cos(th) - vy * math.sin(th), vx * math.sin(th) + vy * math.cos(th)
        cx, cyy = tgt[0] - rx, tgt[1] - ry         # image centre after the rotation about itself
        w, h = iw * s, ih * s
        return cx - w / 2, cyy - h / 2, w, h, ang

    def draw(s, k):
        x, y, w, h, ang = geom(k)
        pic = add_image(s, "!!cam", img, x, y, w, h, fit="stretch")   # box == image ratio: never stretched
        if ang:
            pic.rotation = ang
        _bottom_shade(s, "!!camshade", T)
        ov = k == 0 or k == n + 1
        # Title is BOTTOM-anchored to a fixed baseline above the sub: if the font is missing and
        # PowerPoint substitutes a wider one, the title wraps to two lines and grows UP into the
        # photo instead of spilling down onto the sub-line (the classic overlay collision).
        label(s, "!!camok", d.get("kicker", ""), 0, 505, T, w=W, align="center", color=T["accent"],
              alpha=1 if ov else 0)
        headline(s, "!!camot", d.get("title", ""), 260, 584, 1400, 324, T, size=72, align="center",
                 anchor="bottom", alpha=1 if ov else 0)
        body(s, "!!camos", d.get("sub", ""), 460, 924, 1000, 54, T, size=20, align="center", color=T["text"],
             alpha=1 if ov else 0)
        for i, st in enumerate(stops):
            off = 0 if k == i + 1 else (1100 if k == 0 or i + 1 > k else -1100)
            label(s, f"!!camk{i}", st.get("kicker") or f"{i + 1:02d} / {n:02d}", tx, 532 + off, T, w=tw,
                  align=align, color=T["accent"])
            headline(s, f"!!camt{i}", st["title"], tx, 596 + off, tw, 304, T, size=58, align=align,
                     anchor="bottom")
            body(s, f"!!camb{i}", st.get("body", ""), tx, 916 + off, tw, 80, T, size=19, align=align,
                 color=T["text"])
        label(s, "!!camct", f"{k:02d} / {n + 1:02d}" if 0 < k <= n else f"00 / {n + 1:02d}", W - 232, 56, T,
              w=120, align="right", color=T["text"])
        ctx.furniture(s, page=False)

    return scene(ctx.prs, n + 2, draw, durations=[1.2] + [1.6] * n + [1.6], bg=T["bg"],
                 first="fade", tag="camera-tour")


# =====================================================================================
@kit("spotlight-tour", "content", "1 + stops + 1 (stops 2-6)",
     data="image (slot), stops: [{kicker?, title, body?, focus:[fx,fy] 0..1 in the image, "
          "radius? lens radius px (default 330)}], title? (overview caption), sub?",
     variants=("circle", "rect"), needs_images=True,
     source="XelPlus spotlight-one-person + BrightCarbon Morph magnifier (technique only)",
     summary="Everyone grey, one thing in colour: a full-colour overview, then a lens of colour — same picture, "
             "aligned — opens on each stop while the rest of the photo goes grey; ends with the full picture back.")
def spotlight_tour(ctx, d, variant):
    T = ctx.T
    stops = d["stops"][:6]
    n = len(stops)
    img = ctx.photo(d.get("image"), "spot")
    grey = _grey_copy(ctx, img)
    iw, ih = _dims(img)
    s = max(W / iw, H / ih)                        # cover display: fills the slide, aligned for both copies
    dw, dh = iw * s, ih * s
    ox, oy = (W - dw) / 2, (H - dh) / 2
    ring_kind = "circle" if variant == "circle" else "round"

    def lens(st):
        fx, fy = (st.get("focus") or (0.5, 0.5))
        r = float(st.get("radius", 330))
        hw, hh = (r * 1.5, r) if variant == "rect" else (r, r)
        cx = _clamp(ox + fx * dw, hw + 8, W - hw - 8)
        cy = _clamp(oy + fy * dh, hh + 8, H - hh - 8)
        crop = (_clamp((cx - hw - ox) / dw, 0, 1), _clamp((cy - hh - oy) / dh, 0, 1),
                _clamp(1 - (cx + hw - ox) / dw, 0, 1), _clamp(1 - (cy + hh - oy) / dh, 0, 1))
        return cx - hw, cy - hh, 2 * hw, 2 * hh, crop

    def draw(s, k):
        add_image(s, "!!spotbg", grey, ox, oy, dw, dh, fit="stretch")
        if k == 0 or k == n + 1:
            add_image(s, "!!spotfg", img, ox, oy, dw, dh, fit="stretch", crop=(0, 0, 0, 0))
            add_shape(s, "!!spotring", ring_kind, -300, -300, W + 600, H + 600,
                      fill=(T["accent"], 0), line=(T["accent"], 3, 0))
        else:
            x, y, w, h, crop = lens(stops[k - 1])
            add_image(s, "!!spotfg", img, x, y, w, h, fit="stretch", crop=crop,
                      mask="circle" if variant == "circle" else "round", radius=36,
                      line=(T["accent"], 2.5, 0.9))
            add_shape(s, "!!spotring", ring_kind, x - 7, y - 7, w + 14, h + 14,
                      fill=(T["accent"], 0), line=(T["accent"], 3, 0.95))
        _bottom_shade(s, "!!spotshade", T, y=760, strength=0.85)
        ov = k == 0 or k == n + 1
        label(s, "!!spotok", d.get("kicker", ""), ctx.M, 576, T, color=T["accent"], alpha=1 if ov else 0)
        headline(s, "!!spotot", d.get("title", ""), ctx.M, 640, 1100, 292, T, size=54, anchor="bottom",
                 alpha=1 if ov else 0)
        body(s, "!!spos", d.get("sub", ""), ctx.M, 948, 1000, 50, T, size=18, color=T["text"],
             alpha=1 if ov else 0)
        for i, st in enumerate(stops):
            off = 0 if k == i + 1 else (1100 if k == 0 or i + 1 > k else -1100)
            label(s, f"!!spotk{i}", st.get("kicker") or f"{i + 1:02d} / {n:02d}", ctx.M, 592 + off, T,
                  color=T["accent"])
            headline(s, f"!!spott{i}", st["title"], ctx.M, 648 + off, 1100, 284, T, size=52, anchor="bottom")
            body(s, f"!!spotb{i}", st.get("body", ""), ctx.M, 948 + off, 1000, 70, T, size=18, color=T["text"])
        ctx.furniture(s, page=False)

    return scene(ctx.prs, n + 2, draw, durations=[1.2] + [1.5] * n + [1.5], bg=T["bg"],
                 first="fade", tag="spotlight-tour")


# =====================================================================================
@kit("morph-timeline", "data", "1 + points (points 3-7)",
     data="kicker?, title, points: [{date?, title, body?}] (3-7)",
     variants=("horizontal", "vertical"),
     source="XelPlus animated timeline + One Skill interactive timeline (technique only)",
     summary="A line draws itself across the slide and the milestones light up one by one — each card grows out "
             "of its node while a walker dot travels the line, so the story builds left-to-right (or top-to-bottom).")
def morph_timeline(ctx, d, variant):
    T, M = ctx.T, ctx.M
    pts = d["points"][:7]
    n = len(pts)

    if variant == "vertical":
        LX = 430
        # First card top (y0 - CH/2) must clear the headline block (185 + 100 = 285) with margin:
        # at y0=350/n=4 the card top was 262 and its border cut through the headline's descenders.
        y0, y1 = 392, (922 if n >= 4 else 890)
        ys = [y0 + (y1 - y0) * i / max(n - 1, 1) for i in range(n)]
        spacing = (y1 - y0) / max(n - 1, 1)
        CW = 1920 - M - 560
        CH = float(_clamp(spacing - 14, 76, 176))
        tsize = 25 if CH >= 140 else 20 if CH >= 105 else 17
        try:
            import fonts as _f
            _tsizes = [_f.fit_size(p["title"], T["head"], tsize, 540 * 0.74, CH * 0.62 * 0.96,
                                   leading=1.14, min_pt=12) for p in pts]
        except Exception:
            _tsizes = [tsize] * n
        _bodies = [p.get("body", "") for p in pts]
        bsize = _fit_body_size(_bodies, T["body"], 20, CW - 600, CH * 0.86 / 1.2)
        _tsizes = [min(_tsizes)] * n

        def draw(s, k):
            label(s, "!!tlk", d.get("kicker", ""), M, 128, T, w=1500, color=T["accent"])
            headline(s, "!!tlhead", d["title"], M, 172, 1696, 104, T, size=50, line_spacing=1.0)
            add_shape(s, "!!tlline", "rect", LX - 3, y0, 6, (y1 - y0) + 30, fill=mix(T["bg"], T["text"], 0.25))
            shown = k
            prog_h = 30 if shown == 0 else (ys[min(shown, n) - 1] - y0 + 30)
            add_shape(s, "!!tlprog", "rect", LX - 3, y0, 6, prog_h, fill=T["accent"])
            wy = y0 if shown == 0 else ys[min(shown, n) - 1]
            add_shape(s, "!!tlwalk", "circle", LX - 13, wy - 13, 26, 26, fill=T["accent"])
            for i, p in enumerate(pts):
                on = i < shown
                a = 1 if on else 0
                cx, cy = (560, ys[i] - CH / 2) if on else (LX - 22, ys[i] - 22)
                cw, chh = (CW, CH) if on else (44, 44)
                add_shape(s, f"!!tlc{i}", "round", cx, cy, cw, chh, radius=24, fill=T["surface"],
                          line=(T["accent"], 1.5, 0.9) if on else (T["line"], 1, 0.25))
                headline(s, f"!!tlt{i}", p["title"], 596, ys[i] - CH / 2 + 8, 520, CH - 16, T,
                         size=_tsizes[i], alpha=a, anchor="middle", line_spacing=1.05)
                add_text(s, f"!!tlb{i}", p.get("body", ""), 1140, ys[i] - CH / 2 + 6, CW - 600, CH - 12,
                         size=bsize, font=T["body"], color=T["muted"], line_spacing=1.08, alpha=a, anchor="middle")
                add_shape(s, f"!!tln{i}", "circle", LX - 27, ys[i] - 27, 54, 54,
                          fill=T["accent"] if on else T["surface"],
                          line=None if on else (T["line"], 1.2, 0.4))
                label(s, f"!!tldate{i}", p.get("date", ""), M, ys[i] - 14, T, w=240, align="right",
                      color=T["accent"], alpha=a)
            ctx.furniture(s)
    else:
        LY = 636
        # Cards alternate above/below the line, so same-side neighbours sit 2*spacing apart.
        # Size CW from that budget AND keep the outer nodes CW/2 inside the margins: the old
        # fixed node range + wider cards made edge cards clamp inward and land ON TOP of their
        # same-side neighbour's text — the classic shape-over-text bug under long copy.
        A = W - 2 * M
        CW = float(_clamp((2 * A - 24 * (n - 1)) / (n + 1), 300, 520))
        x0, x1 = M + CW / 2, W - M - CW / 2
        xs = [x0 + (x1 - x0) * i / max(n - 1, 1) for i in range(n)]
        CH = 270
        tsize = 27 if CW >= 460 else 23
        try:
            import fonts as _f
            _tsizes = [_f.fit_size(p["title"], T["head"], tsize, (CW - 44) * 0.74, 92,
                                   leading=1.14, min_pt=13) for p in pts]
        except Exception:
            _tsizes = [tsize] * n
        _bodies = [p.get("body", "") for p in pts]
        _tz = min(_tsizes)                                  # siblings share one title size
        _tsizes = [_tz] * n
        _tth = max(_fit_h(p["title"], T["head"], _tz, CW - 52, 200, 1.0, _tz)[1] for p in pts)
        BY = 60 + _tth + 14                                 # body starts under the tallest measured title
        bsize = _fit_body_size(_bodies, T["body"], 19, CW - 48, (CH - BY - 14) / 1.2)

        def draw(s, k):
            label(s, "!!tlk", d.get("kicker", ""), M, 128, T, w=1500, color=T["accent"])
            headline(s, "!!tlhead", d["title"], M, 172, 1696, 104, T, size=50, line_spacing=1.0)
            add_shape(s, "!!tlline", "rect", x0, LY - 3, x1 - x0, 6, fill=mix(T["bg"], T["text"], 0.25))
            shown = k
            wx = x0 if shown == 0 else xs[min(shown, n) - 1]
            add_shape(s, "!!tlprog", "rect", x0, LY - 3, max(wx - x0, 6), 6, fill=T["accent"])
            add_shape(s, "!!tlwalk", "circle", wx - 13, LY - 13, 26, 26, fill=T["accent"])
            for i, p in enumerate(pts):
                on = i < shown
                a = 1 if on else 0
                above = i % 2 == 0
                fx = _clamp(xs[i] - CW / 2, M, W - M - CW)
                fy = (LY - 60 - CH) if above else (LY + 60)
                cx, cy = (fx, fy) if on else (xs[i] - 22, LY - 22)
                cw, chh = (CW, CH) if on else (44, 44)
                add_shape(s, f"!!tlc{i}", "round", cx, cy, cw, chh, radius=24, fill=T["surface"],
                          line=(T["accent"], 1.5, 0.9) if on else (T["line"], 1, 0.25))
                if above:
                    add_shape(s, f"!!tltick{i}", "rect", xs[i] - 2, fy + CH, 4, 60 if on else 1, fill=T["accent"])
                else:
                    add_shape(s, f"!!tltick{i}", "rect", xs[i] - 2, LY, 4, 60 if on else 1, fill=T["accent"])
                label(s, f"!!tld{i}", p.get("date", "") or f"{i + 1:02d}", fx + 22, fy + 16, T,
                      w=CW - 44, color=T["accent"], alpha=a)
                headline(s, f"!!tlt{i}", p["title"], fx + 22, fy + 58, CW - 44, _tth + 10, T, size=_tsizes[i], alpha=a,
                         line_spacing=1.0, fit=False)
                add_text(s, f"!!tlb{i}", p.get("body", ""), fx + 22, fy + BY, CW - 44, CH - BY - 8,
                         size=bsize, font=T["body"], color=T["muted"], line_spacing=1.15, alpha=a)
                add_shape(s, f"!!tln{i}", "circle", xs[i] - 27, LY - 27, 54, 54,
                          fill=T["accent"] if on else T["surface"],
                          line=None if on else (T["line"], 1.2, 0.4))
            ctx.furniture(s)

    return scene(ctx.prs, n + 1, draw, durations=[1.0] + [1.3] * n, bg=ctx.tex("timeline"),
                 first="fade", tag="morph-timeline")


# =====================================================================================
@kit("text-morph", "opener", "phrases (2-5)",
     data="kicker?, phrases: [{text, sub?}] (2-5), size? (pt, default: fitted — the SAME size on every "
          "phrase, see the same-size rule in references/pro_morph.md)",
     variants=("byWord", "byChar", "byObject"),
     source="Microsoft Morph effect options (Words/Characters) + One Skill inverted morph text (technique only)",
     summary="One textbox, several phrases: words or whole letters travel and rearrange into the next phrase "
             "(anagram opener/closer), at a constant font size, with the sub-lines stacking like a carousel.")
def text_morph(ctx, d, variant):
    T = ctx.T
    phrases = d["phrases"][:5]
    n = len(phrases)
    fam = T.get("display") or T.get("head_b") or T.get("head") or "Inter Tight"
    size = float(d.get("size", 150))
    try:                                   # one size for ALL phrases: fit the longest, keep it everywhere
        import fonts
        for ph in phrases:
            # fitted at 0.75 x width: under a wider substitute font the phrase must stay on
            # one line inside its box, never wrapping down into the sub-labels below
            size = min(size, fonts.fit_size(ph["text"], fam, size, 1500 * 0.75, 240, bold=True, wrap_text=False))
    except Exception:
        pass

    def draw(s, k):
        if d.get("kicker"):
            label(s, "!!tmk", d["kicker"], 0, 250, T, w=W, align="center", color=T["accent"])
        col = T["accent"] if k == n - 1 and n > 1 else T["text"]
        add_text(s, "!!tmtext", phrases[k]["text"], 210, 390, 1500, 240, size=size, font=fam, color=col,
                 bold=True, align="center", anchor="middle")
        for i, ph in enumerate(phrases):
            y = 660 + (i - k) * 1100
            body(s, f"!!tmsub{i}", ph.get("sub", ""), 460, y, 1000, 60, T, size=21, align="center",
                 color=T["text"])
        total_w = n * 34 + (n - 1) * 16
        x = 960 - total_w / 2
        for i in range(n):
            w = 58 if i == k else 34
            add_shape(s, f"!!tmdot{i}", "pill", x, 900, w, 14, fill=T["accent"] if i == k else mix(T["bg"], T["text"], 0.35))
            x += w + 16
        ctx.furniture(s, page=False)

    option = variant if variant in ("byWord", "byChar", "byObject") else "byObject"
    return scene(ctx.prs, n, draw, durations=[1.2] + [1.7] * (n - 1), bg=T["bg"],
                 first="fade", option=option, tag="text-morph")


@kit("split-welcome", "opener", "2",
     data="word, sub?, kicker?, image? (photo on the open side); variant left|right")
def split_welcome(ctx, d, variant):
    """Two-panel opener: an accent panel sweeps in from the side carrying the deck's word
    (bottom-anchored over its sub-line), while the open side holds a photo — or, without one,
    a ghost initial + ring that drift gently. Panel side flips with variant="right"."""
    T = ctx.T
    word = d["word"]
    right = variant == "right"
    PW = 1050
    px = (W - PW) if right else 0
    wx = px + 70
    try:
        import fonts as _f
        _ws = _f.fit_size(word, T["head"], 112, 900 * 0.75, 290, leading=0.95, min_pt=30)
    except Exception:
        _ws = 112
    ghost = (word or "?")[0].upper()
    ph = ctx.img(d.get("image")) if d.get("image") else None
    ix = 30 if right else PW + 30
    gx = 20 if right else W - 880

    def draw(s, k):
        on = k == 1
        x0 = px if on else (px + PW if right else px - PW)
        add_shape(s, "!!swp", "rect", x0, 0, PW, H, fill=T["accent"])
        if ph:
            add_image(s, "!!swimg", ph, ix + (-36 if right else 36) * (0 if on else 1), 90, 810, 900,
                      focus=ctx.focus(d.get("image")))
        rx = (300 if right else 1180) + (30 if on else 0)
        add_shape(s, "!!swr", "circle", rx, 270, 480, 480, fill=None, line=(T["accent"], 2, 0.5))
        if not ph:
            add_text(s, "!!swg", ghost, gx, 120, 860, 820, size=330, font=T["head"], color=T["accent"],
                     alpha=0.16, align="center", anchor="middle")
        a = 1 if on else 0
        label(s, "!!swk", d.get("kicker", ""), wx, 516, T, w=880, color=T["on_accent"], alpha=a)
        headline(s, "!!sww", word, wx, 556, 900, 300, T, size=_ws, color=T["on_accent"],
                 anchor="bottom", alpha=a)
        body(s, "!!sws", d.get("sub", ""), wx, 876, 860, 80, T, size=19, color=T["on_accent"], alpha=a)
        ctx.furniture(s)

    return scene(ctx.prs, 2, draw, durations=[1.2, 1.6], bg=T["bg"], first="fade", tag="split-welcome")


@kit("quote-focus", "content", "quotes (1-3)",
     data="quotes: [{text, by}] (1-3)")
def quote_focus(ctx, d, variant):
    """Editorial quote divider: one serif statement at a constant size (fitted once to the
    longest quote at substitution width), attribution crossfading underneath and dot pills
    advancing — the text-morph mechanics in a quieter, left-aligned voice."""
    T = ctx.T
    quotes = d["quotes"][:3]
    n = len(quotes)
    fam = T.get("serif") or T["head"]
    texts = [q["text"] for q in quotes]
    try:
        import fonts as _f
        _qs = min((_f.fit_size(t, fam, 54, 1250 * 0.75, 310, leading=1.05, min_pt=20) for t in texts),
                  default=54)
    except Exception:
        _qs = 54

    def draw(s, k):
        add_text(s, "!!qtg", "\u201c", 115, 120, 230, 280, size=110, font=fam, color=T["accent"])
        add_shape(s, "!!qtr", "rect", 140, 392, 120, 8, fill=T["accent"])
        add_text(s, "!!qtt", texts[k], 140, 430, 1250, 330, size=_qs, font=fam, italic=True,
                 color=T["text"], leading=_qs * 1.05, anchor="bottom")
        for i, q in enumerate(quotes):
            label(s, f"!!qta{i}", q.get("by", ""), 140, 812 + (i - k) * 1100, T, w=900, color=T["muted"])
        total_w = n * 34 + (n - 1) * 16
        x = 960 - total_w / 2
        for i in range(n):
            w = 58 if i == k else 34
            add_shape(s, f"!!qtd{i}", "pill", x, 950, w, 14,
                      fill=T["accent"] if i == k else mix(T["bg"], T["text"], 0.35))
            x += w + 16
        ctx.furniture(s, page=False)

    return scene(ctx.prs, n, draw, durations=[1.2] + [1.6] * (n - 1), bg=T["bg"],
                 first="fade", tag="quote-focus")


@kit("ticker-divider", "navigation", "2",
     data="number?, title, words: [str] (4-6), caption?")
def ticker_divider(ctx, d, variant):
    """Section divider with a drifting topic ticker: number + title above, an accent band
    carrying the section's topics slides sideways between the two keyframes (a marquee beat
    built from plain Morph movement)."""
    T = ctx.T
    words = [str(w) for w in d.get("words", [])][:6]
    try:
        import fonts as _f
        _ts = _f.fit_size(d["title"], T["head"], 56, 1250 * 0.75, 104, leading=0.95, min_pt=24)
    except Exception:
        _ts = 56

    def draw(s, k):
        headline(s, "!!tknum", d.get("number", "01"), 130, 120, 460, 180, T, size=92, color=T["accent"])
        headline(s, "!!tkt", d["title"], 140, 336, 1250, 110, T, size=_ts, anchor="bottom")
        add_shape(s, "!!tkb", "rect", 0, 486, W, 118, fill=T["accent"])
        sh = 360 if k else 0
        for i, w in enumerate(words):
            label(s, f"!!tkw{i}", w, 140 + i * 360 - sh, 526, T, w=330, color=T["on_accent"], size=16)
        label(s, "!!tkc", d.get("caption", ""), 140, 656, T, w=1100, color=T["muted"])
        ctx.furniture(s)

    return scene(ctx.prs, 2, draw, durations=[1.2, 1.4], bg=T["bg"], first="fade", tag="ticker-divider")


@kit("bento-grid", "data", "items (3-6)",
     data="kicker?, title, items: [{title, body?, stat?}] (3-6)")
def bento_grid(ctx, d, variant):
    """Bento dashboard: a tile grid where the featured tile fills with the accent and widens while its
    row-mates contract. Every tile keeps its stat, title and body on EVERY slide (nothing hidden in tiny
    type); point sizes are fitted once against the narrowest tile, so text never changes size mid-morph."""
    T = ctx.T
    items = d["items"][:6]
    n = len(items)
    cols = 2 if n in (2, 4) else 3
    split = [items[i:i + cols] for i in range(0, n, cols)]
    rows = len(split)
    X0, Y0, W_, H_, GAP = 112, 306, 1696, 684, 24
    rh = (H_ - (rows - 1) * GAP) / rows

    def layout(k):
        rects = []
        for i in range(n):
            r_ = i // cols
            row_items = [j for j in range(n) if j // cols == r_]
            shares = [1.35 if j == k else 1.0 for j in row_items]
            tot = sum(shares)
            avail = W_ - GAP * (len(row_items) - 1)
            pos = row_items.index(i)
            x = X0 + sum(avail * s_ / tot + GAP for s_ in shares[:pos])
            rects.append((x, Y0 + r_ * (rh + GAP), avail * shares[pos] / tot, rh))
        return rects

    minw = [min(layout(k)[i][2] for k in range(n)) - 64 for i in range(n)]
    has_stat = any(it.get("stat") for it in items)
    tight = rows > 1 and has_stat               # two rows with figures: smaller figure row, so bodies keep a readable size
    sh = (76 if tight else 104) if has_stat else 0
    ts = [_fit_h(it["title"], T["head"], 24 if tight else 28, minw[i], 104, 1.15, 18) for i, it in enumerate(items)]
    tsz = min(t[0] for t in ts)
    ts = [_fit_h(it["title"], T["head"], tsz, minw[i], 200, 1.15, tsz)[1] for i, it in enumerate(items)]
    bsz = min([_fit_h(it.get("body") or " ", T["body"], 20, minw[i], rh - 46 - sh - ts[i] - 14, 1.3, 13)[0]
               for i, it in enumerate(items)])
    hs = _fit_h(d["title"], T["head"], 48, 1690, 110, 0.95, 28)[0]

    def draw(s, k):
        label(s, "!!bnk", d.get("kicker", ""), 112, 128, T, w=1500, color=T["accent"])
        headline(s, "!!bnt", d["title"], 112, 174, 1696, 112, T, size=hs)
        for i, it in enumerate(items):
            x, y, w, h = layout(k)[i]
            feat = i == k
            ink = T["on_accent"] if feat else T["text"]
            add_shape(s, f"!!bn{i}", "round", x, y, w, h, radius=24,
                      fill=T["accent"] if feat else T["surface"],
                      line=(T["accent"], 1.5, 0.9 if feat else 0.25))
            used = (sh if it.get("stat") else 0) + ts[i] + (14 + _fit_h(it["body"], T["body"], bsz, w - 64, 900, 1.3, bsz)[1]
                                                            if it.get("body") else 0)
            yy = y + max(22, (h - used) / 2 if h < 420 else 36)
            if it.get("stat"):
                headline(s, f"!!bns{i}", it["stat"], x + 32, yy, w - 64, 68 if tight else 92, T, size=34 if tight else 44,
                         color=T["on_accent"] if feat else T["accent"])
                yy += sh
            headline(s, f"!!bntt{i}", it["title"], x + 32, yy, w - 64, ts[i] + 6, T, size=tsz, color=ink,
                     line_spacing=1.0, fit=False)
            if it.get("body"):
                add_text(s, f"!!bnbd{i}", it["body"], x + 32, yy + ts[i] + 14, w - 64, y + h - 20 - (yy + ts[i] + 14),
                         size=bsz, font=T["body"], color=ink if feat else T["muted"], line_spacing=1.08)
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[1.2] + [1.4] * (n - 1), bg=T["bg"],
                 first="fade", tag="bento-grid")


@kit("accordion", "content", "panels (2-5)",
     data="kicker?, title, panels: [{title, body}] (2-5)")
def accordion(ctx, d, variant):
    """Horizontal accordion: one panel stands wide and lit while its neighbours narrow —
    every rect morphs, titles are pre-fitted once against the narrowest any panel gets,
    and only the open panel carries body text."""
    T = ctx.T
    panels = d["panels"][:5]
    n = len(panels)
    X0, Y0, W_, H_, GAP = 112, 320, 1696, 640, 16

    def layout(k):
        shares = [2.5 if i == k else 1.0 for i in range(n)]
        tot = sum(shares)
        avail = W_ - GAP * (n - 1)
        out, x = [], X0
        for sh_ in shares:
            w = avail * sh_ / tot
            out.append((x, w))
            x += w + GAP
        return out

    minw = min(w for k in range(n) for _, w in layout(k))
    try:
        import fonts as _f
        _ts = min(_f.fit_size(p["title"], T["head"], 30, minw - 56, 200, leading=1.1, min_pt=12) for p in panels)
        _hs = _f.fit_size(d["title"], T["head"], 48, 1500 * 0.75, 84, leading=0.95, min_pt=22)
    except Exception:
        _ts, _hs = 26, 48
    _th = max(_fit_h(p["title"], T["head"], _ts, minw - 56, 400, 1.1, _ts)[1] for p in panels)
    _maxw = max(w for _, w in layout(0))
    _bs = min(_fit_h(p.get("body") or " ", T["body"], 25, _maxw - 64, H_ - 170 - _th - 56, 1.3, 14)[0]
              for p in panels)

    def draw(s, k):
        label(s, "!!ack", d.get("kicker", ""), 112, 150, T, color=T["accent"])
        headline(s, "!!act", d["title"], 112, 180, 1500, 96, T, size=_hs, anchor="bottom")
        for i, p in enumerate(panels):
            x, w = layout(k)[i]
            feat = i == k
            add_shape(s, f"!!ac{i}", "round", x, Y0, w, H_, radius=20,
                      fill=T["accent"] if feat else T["surface"],
                      line=(T["accent"], 1.5, 0.9 if feat else 0.25))
            headline(s, f"!!acn{i}", f"{i + 1:02d}", x + 28, Y0 + 30, w - 56, 110, T, size=50,
                     color=T["on_accent"] if feat else T["accent"], fit=False)
            headline(s, f"!!actt{i}", p["title"], x + 28, Y0 + 170, w - 56, _th + 8, T, size=_ts,
                     color=T["on_accent"] if feat else T["text"], line_spacing=1.0, fit=False)
            if feat:
                add_text(s, f"!!acb{i}", p.get("body", ""), x + 28, Y0 + 170 + _th + 26, w - 64,
                         H_ - 170 - _th - 56, size=_bs, font=T["body"], color=T["on_accent"], line_spacing=1.08)
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[1.2] + [1.5] * (n - 1), bg=T["bg"],
                 first="fade", tag="accordion")


@kit("path-journey", "data", "points (2-6)",
     data="kicker?, title, points: [{label?, title, body?}] (2-6)")
def path_journey(ctx, d, variant):
    """A winding road: segments light up behind a travelling dot, each milestone keeps its short title at the
    road, and the current stop's FULL text is read on a wide panel below (never clipped with an ellipsis)."""
    import math as _m
    from morphkit import add_line
    T = ctx.T
    pts = d["points"][:6]
    n = len(pts)
    step = 1460 / max(1, n - 1)
    nodes = [(230 + step * i if n > 1 else 960, 520 + 52 * _m.sin(i * 1.85)) for i in range(n)]
    tw = min(360, step - 24) if n > 1 else 600
    ts = min(_fit_h(p["title"], T["head"], 22, tw, 84, 1.1, 14)[0] for p in pts)
    th = [_fit_h(p["title"], T["head"], ts, tw, 400, 1.1, ts)[1] for p in pts]
    hs = _fit_h(d["title"], T["head"], 46, 1696, 104, 0.95, 28)[0]
    PY, PH = 700, 280
    bs = min(_fit_h(p.get("body") or " ", T["body"], 25, 1180, PH - 70, 1.3, 15)[0] for p in pts)

    def draw(s, k):
        label(s, "!!pjk", d.get("kicker", ""), 112, 128, T, w=1500, color=T["accent"])
        headline(s, "!!pjt", d["title"], 112, 174, 1696, 108, T, size=hs)
        for i in range(n - 1):
            lit = i < k
            add_line(s, f"!!pjseg{i}", nodes[i][0], nodes[i][1], nodes[i + 1][0], nodes[i + 1][1],
                     width=5, color=T["accent"] if lit else mix(T["text"], T["bg"], 0.75))
        for i, (nx, ny) in enumerate(nodes):
            lit = i <= k
            add_shape(s, f"!!pjn{i}", "circle", nx - 15, ny - 15, 30, 30,
                      fill=T["accent"] if lit else T["surface"], line=(T["accent"], 2, 0.9 if lit else 0.4))
        tx, ty = nodes[k]
        add_shape(s, "!!pjdot", "circle", tx - 30, ty - 30, 60, 60, fill=T["accent"], line=(T["bg"], 4, 1))
        for i, p in enumerate(pts):
            nx, ny = nodes[i]
            x = min(max(nx - tw / 2, 112), 1808 - tw)
            add_text(s, f"!!pjtt{i}", p["title"], x, ny - 48 - th[i], tw, th[i] + 6, size=ts, font=T["head"],
                     color=T["accent"] if i == k else (T["text"] if i < k else T["muted"]),
                     align="left" if x <= 113 else ("right" if x >= 1807 - tw else "center"), line_spacing=0.92)
        p = pts[k]
        add_shape(s, "!!pjp", "round", 112, PY, 1696, PH, radius=26, fill=T["surface"], line=(T["accent"], 1.5, 0.4))
        big_number(s, f"!!pjnum{k}", f"{k + 1:02d}", 152, PY + 62, 300, 170, T, size=80, color=T["accent"])
        if p.get("label"):
            label(s, f"!!pjlb{k}", p["label"], 156, PY + 28, T, w=360, color=T["muted"], size=13)
        add_text(s, f"!!pjb{k}", p.get("body") or p["title"], 540, PY + 35, 1210, PH - 70, size=bs, font=T["body"],
                 color=T["text"], line_spacing=1.08, anchor="middle")
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[1.2] + [1.4] * (n - 1), bg=T["bg"],
                 first="fade", tag="path-journey")


@kit("big-signoff", "opener", "3",
     data="word, sub?, contacts: [str] (2-4)")
def big_signoff(ctx, d, variant):
    """Sign-off closer that is NOT a credits roll: the word rises from below the slide and
    settles centre-stage, then steps aside to the top-left as contact labels rise into a row.
    One of the four closers in plan_deck.CLOSERS — rotate it; never end every deck the same way."""
    T = ctx.T
    contacts = [str(c) for c in d.get("contacts", [])][:4]
    try:
        import fonts as _f
        _ws = _f.fit_size(d["word"], T["head"], 130, 1500 * 0.75, 290, leading=0.95, min_pt=36)
    except Exception:
        _ws = 130

    def draw(s, k):
        wy = (1150, 330, 200)[k]
        headline(s, "!!sgword", d["word"], 140, wy, 1500, 300, T, size=_ws, anchor="bottom",
                 alpha=1 if k else 0)
        body(s, "!!sgsub", d.get("sub", ""), 140, 660, 1000, 60, T, size=19,
             alpha=1 if k == 2 else 0)
        for i, c in enumerate(contacts):
            cy = (1900 + i * 160, 1250 + i * 160, 850)[k]
            label(s, f"!!sgc{i}", c, 140 + i * 440, cy, T, w=430, color=T["muted"], size=11)
        ctx.furniture(s, page=False)

    return scene(ctx.prs, 3, draw, durations=[1.2, 1.6, 1.6], bg=T["bg"],
                 first="fade", tag="big-signoff")


@kit("letter-build", "opener", "3",
     data="word (<=10 chars), sub?, kicker?")
def letter_build(ctx, d, variant):
    """Kinetic-type opener: the word's letters drop/rise in from the top and bottom edges
    and lock into place one by one, then the assembled word steps up as kicker/sub arrive.
    One letter per textbox at a constant size — the 2026 kinetic-typography beat, Morph-built."""
    T = ctx.T
    word = d["word"][:10]
    try:
        import fonts as _f
        _ls = _f.fit_size(word, T["head"], 150, 1500 * 0.75, 260, leading=0.95, min_pt=40)
        disp = [ch.upper() if T.get("case") == "upper" else ch for ch in word]
        adv = [_f.measure(ch, T["head"], _ls, bold=bool(T.get("head_bold"))) for ch in disp]
    except Exception:
        _ls, adv = 130, [110] * len(word)
    total = sum(adv)
    x0 = (W - total) / 2
    xs, acc = [], x0
    for a_ in adv:
        xs.append(acc)
        acc += a_

    def draw(s, k):
        for i, ch in enumerate(word):
            y = (110 if i % 2 == 0 else 760, 430, 360)[k]
            headline(s, f"!!lb{i}", ch, xs[i], y, adv[i] + 6, 300, T, size=_ls, fit=False)
        label(s, "!!lbk", d.get("kicker", ""), 0, 240, T, w=W, align="center",
              color=T["accent"], alpha=1 if k == 2 else 0)
        body(s, "!!lbs", d.get("sub", ""), 460, 700, 1000, 60, T, size=19, align="center",
             alpha=1 if k == 2 else 0)
        ctx.furniture(s, page=False)

    return scene(ctx.prs, 3, draw, durations=[1.2, 1.5, 1.4], bg=T["bg"],
                 first="fade", tag="letter-build")


@kit("door-open", "opener", "2",
     data="word, sub?, kicker?, image? (revealed behind the doors)")
def door_open(ctx, d, variant):
    """Two-panel door opener: closed accent doors (with handles and a centre seam) fill the
    opening frame; Morph slides them apart to reveal the photo/word behind. A hero beat
    built from plain rects — the door-swing tutorial effect, house-ruled."""
    T = ctx.T
    ph = ctx.img(d.get("image")) if d.get("image") else None
    try:
        import fonts as _f
        _ws = _f.fit_size(d["word"], T["head"], 96, 1400 * 0.75, 240, leading=0.95, min_pt=28)
    except Exception:
        _ws = 96

    def draw(s, k):
        if ph:
            add_image(s, "!!drimg", ph, 0, 0, W, H, focus=ctx.focus(d.get("image")))
        else:
            add_shape(s, "!!drimg", "rect", 0, 0, W, H, fill=mix(T["surface"], T["accent"], 0.25))
        label(s, "!!drk", d.get("kicker", ""), 0, 300, T, w=W, align="center",
              color=T["accent"], alpha=1 if k else 0)
        headline(s, "!!drw", d["word"], 260, 430, 1400, 260, T, size=_ws, anchor="middle",
                 align="center", alpha=1 if k else 0)
        body(s, "!!drs", d.get("sub", ""), 510, 720, 900, 60, T, size=19, align="center",
             alpha=1 if k else 0)
        off = 960 if k else 0
        add_shape(s, "!!drdL", "rect", -off, 0, 960, H, fill=T["accent"])
        add_shape(s, "!!drdR", "rect", 960 + off, 0, 960, H, fill=T["accent"])
        add_shape(s, "!!drhL", "pill", 905 - off, 490, 18, 100, fill=T["bg"])
        add_shape(s, "!!drhR", "pill", 997 + off, 490, 18, 100, fill=T["bg"])
        ctx.furniture(s)

    return scene(ctx.prs, 2, draw, durations=[1.2, 1.8], bg=T["bg"], first="fade", tag="door-open")


@kit("filmstrip-rail", "content", "items (3-6)",
     data="kicker?, title, items: [{title, body?, stat?, image?}] (3-6)")
def filmstrip_rail(ctx, d, variant):
    """Carousel rail: cards lie on a horizontal strip; the featured card moves to centre, grows and opens its
    full body while neighbours slide off the edges. Cards without photo or stat carry a big index number, so
    no card is ever an empty box."""
    T = ctx.T
    items = d["items"][:6]
    n = len(items)
    hs = _fit_h(d["title"], T["head"], 48, 1696, 110, 0.95, 28)[0]
    FW, FH, SW, SH = 860, 640, 480, 480
    ph_ = [ctx.img(it.get("image")) if it.get("image") else None for it in items]
    ts = min(_fit_h(it["title"], T["head"], 34, SW - 80, 170, 1.1, 20)[0] for it in items)
    bs = min(_fit_h(it.get("body") or " ", T["body"], 23, FW - 104,
                    FH - 100 - (270 if ph_[i] else 140) - _fit_h(it["title"], T["head"], ts, FW - 104, 300, 1.1, ts)[1],
                    1.3, 14)[0] for i, it in enumerate(items))

    def draw(s, k):
        label(s, "!!frk", d.get("kicker", ""), 112, 128, T, w=1500, color=T["accent"])
        headline(s, "!!frt", d["title"], 112, 174, 1696, 112, T, size=hs)
        for i, it in enumerate(items):
            feat = i == k
            w, h = (FW, FH) if feat else (SW, SH)
            cx = 960 + (0 if feat else (1 if i > k else -1) * (FW / 2 + 44 + SW / 2 + (abs(i - k) - 1) * (SW + 44)))
            x, y = cx - w / 2, 640 - h / 2 + 8
            pad = 52 if feat else 40
            add_shape(s, f"!!fr{i}", "round", x, y, w, h, radius=28,
                      fill=T["accent"] if feat else T["surface"],
                      line=(T["accent"], 1.5, 0.9 if feat else 0.25))
            yy = y + 44
            if ph_[i]:
                add_image(s, f"!!fri{i}", ph_[i], x + 24, y + 24, w - 48, 270 if feat else 220, mask="round",
                          radius=18, focus=ctx.focus(it.get("image")))
                yy = y + (270 if feat else 220) + 48
            else:
                headline(s, f"!!frs{i}", it.get("stat") or f"{i + 1:02d}", x + pad, yy, w - 2 * pad, 120, T, size=58,
                         color=T["on_accent"] if feat else T["accent"])
                yy += 140
            th = _fit_h(it["title"], T["head"], ts, w - 2 * pad, 400, 1.1, ts)[1]
            headline(s, f"!!frtt{i}", it["title"], x + pad, yy, w - 2 * pad, th + 8, T, size=ts, line_spacing=1.0,
                     color=T["on_accent"] if feat else T["text"], fit=False)
            if feat and it.get("body"):
                add_text(s, f"!!frb{i}", it["body"], x + pad, yy + th + 18, w - 2 * pad, y + h - 28 - (yy + th + 18),
                         size=bs, font=T["body"], color=T["on_accent"], line_spacing=1.08)
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[1.2] + [1.4] * (n - 1), bg=T["bg"],
                 first="fade", tag="filmstrip-rail")


@kit("ring-close", "opener", "3",
     data="word, sub?")
def ring_close(ctx, d, variant):
    """Radial-pulse closer: three rings expand from the centre in waves while the sign-off
    word settles in the middle and the sub-line lands last. The calm, circular bookend —
    one of five closers in plan_deck.CLOSERS, rotated like the opener."""
    T = ctx.T
    try:
        import fonts as _f
        _ws = _f.fit_size(d["word"], T["head"], 120, 1400 * 0.75, 240, leading=0.95, min_pt=32)
    except Exception:
        _ws = 120
    RADII = [(90, 150, 215), (190, 310, 435), (310, 510, 715)]

    def draw(s, k):
        for j, r_ in enumerate(RADII[k]):
            add_shape(s, f"!!rc{j}", "circle", 960 - r_, 540 - r_, 2 * r_, 2 * r_, fill=None,
                      line=(T["accent"], 2.5, (0.85, 0.5, 0.25)[j]))
        headline(s, "!!rcw", d["word"], 260, 400, 1400, 280, T, size=_ws, anchor="middle",
                 align="center", alpha=1 if k else 0)
        body(s, "!!rcs", d.get("sub", ""), 510, 730, 900, 60, T, size=19, align="center",
             alpha=1 if k == 2 else 0)
        ctx.furniture(s, page=False)

    return scene(ctx.prs, 3, draw, durations=[1.2, 1.6, 1.6], bg=T["bg"],
                 first="fade", tag="ring-close")


@kit("image-word", "opener", "3",
     data="word, sub?, kicker?, image? (photo fill inside the letters)")
def image_word(ctx, d, variant):
    """Inverted-text opener: a giant word filled with a photo (or the accent, without one)
    rises from below, settles centre-stage, then steps up as kicker/sub arrive — the
    inverted morph text effect, constant point size throughout."""
    T = ctx.T
    ph = ctx.img(d.get("image")) if d.get("image") else None
    try:
        import fonts as _f
        _ws = _f.fit_size(d["word"], T["head"], 150, (1640 - 60) * 0.75, 285, leading=0.95, min_pt=40)
    except Exception:
        _ws = 130

    def draw(s, k):
        wy = (1150, 330, 210)[k]
        if ph:
            add_text(s, "!!iwword", d["word"], 140, wy, 1640, 380, size=_ws, font=T["head"],
                     bold=bool(T.get("head_bold")), align="center", anchor="middle", image_fill=ph)
        else:
            headline(s, "!!iwword", d["word"], 140, wy, 1640, 380, T, size=_ws, align="center",
                     anchor="middle", color=T["accent"])
        label(s, "!!iwk", d.get("kicker", ""), 0, 170, T, w=W, align="center",
              color=T["accent"], alpha=1 if k == 2 else 0)
        body(s, "!!iws", d.get("sub", ""), 510, 710, 900, 60, T, size=19, align="center",
             alpha=1 if k == 2 else 0)
        ctx.furniture(s, page=False)

    return scene(ctx.prs, 3, draw, durations=[1.2, 1.6, 1.5], bg=T["bg"],
                 first="fade", tag="image-word")


@kit("chapter-menu", "content", "2",
     data="kicker?, title, tiles: [{title, sub?}] (4-6)")
def chapter_menu(ctx, d, variant):
    """Agenda menu slide: chapter tiles rise from below the edge and settle into a full grid (4 tiles = 2x2,
    5 = 3+2 stretched, 6 = 3x2, so no orphan tile), each with a big index number, title and one-line sub."""
    T = ctx.T
    tiles = d["tiles"][:6]
    n = len(tiles)
    cols = 2 if n in (2, 4) else 3
    rows = (n + cols - 1) // cols
    GAP, X0, Y0, W_, H_ = 28, 112, 304, 1696, 680
    th = (H_ - (rows - 1) * GAP) / rows
    geo = []
    for i in range(n):
        r_ = i // cols
        m = min(cols, n - r_ * cols)
        w = (W_ - (m - 1) * GAP) / m
        geo.append((X0 + (i % cols) * (w + GAP), Y0 + r_ * (th + GAP), w, th))
    tw = min(g[2] for g in geo) - 72
    ts = min(_fit_h(t["title"], T["head"], 34, tw, 96, 1.1, 20)[0] for t in tiles)
    ss = min(_fit_h(t.get("sub") or " ", T["body"], 20, tw, 64, 1.3, 14)[0] for t in tiles)
    hs = _fit_h(d["title"], T["head"], 48, 1696, 110, 0.95, 28)[0]

    def draw(s, k):
        label(s, "!!cmk", d.get("kicker", ""), 112, 128, T, w=1500, color=T["accent"])
        headline(s, "!!cmt", d["title"], 112, 174, 1696, 112, T, size=hs)
        for i, t in enumerate(tiles):
            gx, gy, w, h = geo[i]
            ty = gy if k else gy + 700 + (i % cols) * 90
            hh = _fit_h(t["title"], T["head"], ts, w - 72, 300, 1.1, ts)[1]
            sh = _fit_h(t["sub"], T["body"], ss, w - 72, 200, 1.3, ss)[1] if t.get("sub") else 0
            add_shape(s, f"!!cm{i}", "round", gx, ty, w, h, radius=26,
                      fill=T["surface"], line=(T["accent"], 1.5, 0.35))
            headline(s, f"!!cmn{i}", f"{i + 1:02d}", gx + 36, ty + 24, 220, 100, T, size=48,
                     color=T["accent"], fit=False)
            by = ty + h - 30 - sh
            if t.get("sub"):
                body(s, f"!!cms{i}", t["sub"], gx + 36, by, w - 72, sh + 6, T, size=ss, color=T["muted"])
            headline(s, f"!!cmtt{i}", t["title"], gx + 36, by - hh - 8, w - 72, hh + 4, T, size=ts,
                     line_spacing=1.0, fit=False)
        ctx.furniture(s)

    return scene(ctx.prs, 2, draw, durations=[1.2, 1.4], bg=T["bg"], first="fade", tag="chapter-menu")


@kit("funnel-flow", "data", "stages (2-5)",
     data="kicker?, title, stages: [{title, body?}] (2-5)")
def funnel_flow(ctx, d, variant):
    """Animated funnel infographic: stacked trapezoid stages narrow downward; each slide
    lights one stage (fill morphs to accent) while its annotation switches on at the right
    with a connector line. Geometry is budgeted from the funnel taper, so annotations and
    titles can never collide."""
    from morphkit import add_line
    T = ctx.T
    stages = d["stages"][:5]
    n = len(stages)
    CX, Y0, SH, GAP = 620, 310, 118, 16
    def half(t):
        return 490 + (180 - 490) * t
    try:
        import fonts as _f
        _ts = [_f.fit_size(st["title"], T["head"], 26, (2 * half(i / n) - 48) * 0.75, 44,
                           leading=0.95, min_pt=13) for i, st in enumerate(stages)]
        _hs = _f.fit_size(d["title"], T["head"], 48, 1500 * 0.75, 92, leading=0.95, min_pt=22)
    except Exception:
        _ts, _hs = [26] * n, 48

    def draw(s, k):
        label(s, "!!fnk", d.get("kicker", ""), 112, 150, T, color=T["accent"])
        headline(s, "!!fnt", d["title"], 112, 180, 1500, 96, T, size=_hs, anchor="bottom")
        for i, st in enumerate(stages):
            y = Y0 + i * (SH + GAP)
            ht, hb = half(i / n), half((i + 1) / n)
            lit = i == k
            add_path(s, f"!!fn{i}", [(CX - ht, y), (CX + ht, y), (CX + hb, y + SH), (CX - hb, y + SH)],
                     width=1.5, color=T["accent"], alpha=0.9 if lit else 0.25,
                     closed=True, fill=T["accent"] if lit else T["surface"])
            headline(s, f"!!fntt{i}", st["title"], CX - ht + 24, y + 30, 2 * ht - 48, 52, T,
                     size=_ts[i], color=T["on_accent"] if lit else T["text"], align="center")
            add_line(s, f"!!fnl{i}", CX + ht, y + SH // 2, 1150, y + 58, width=2,
                     color=T["accent"], alpha=0.9 if lit else 0.15)
            body(s, f"!!fnb{i}", st.get("body", ""), 1180, y + 14 + (0 if lit else 90), 620, 110, T,
                 size=17, color=T["text"] if lit else T["muted"], alpha=1 if lit else 0)
        _dk = CX - half(k / n) - 24
        add_shape(s, "!!fndot", "circle", _dk, Y0 + k * (SH + GAP) + SH // 2 - 14, 28, 28,
                  fill=T["accent"])
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[1.2] + [1.5] * (n - 1), bg=T["bg"],
                 first="fade", tag="funnel-flow")


@kit("parallax-pan", "opener", "2",
     data="word, sub?, kicker?")
def parallax_pan(ctx, d, variant):
    """Layered-parallax opener: three silhouette ridges and a sun pan sideways at three
    different speeds (far layers drift least) while the word settles over the foreground —
    depth from pure Morph movement, no video needed."""
    import math as _m
    T = ctx.T
    try:
        import fonts as _f
        _ws = _f.fit_size(d["word"], T["head"], 110, 1300 * 0.75, 280, leading=0.95, min_pt=30)
    except Exception:
        _ws = 110

    def ridge(base, amp, dx):
        pts = []
        xs = [-260 + 130 * j for j in range(19)]
        for j, x in enumerate(xs):
            pts.append((x + dx, base + amp * _m.sin(j * 1.7 + base)))
        pts += [(2140 + dx, H + 40), (-260 + dx, H + 40)]
        return pts

    def draw(s, k):
        dxs = [(0, 0, 0), (-140, -320, -560)][k]
        add_path(s, "!!pxfar", ridge(520, 38, dxs[0]), width=0, closed=True,
                 fill=mix(T["bg"], T["text"], 0.14))
        add_shape(s, "!!pxsun", "circle", 1420 - 60 * k, 240, 240, 240, fill=T["accent"])
        add_path(s, "!!pxmid", ridge(680, 48, dxs[1]), width=0, closed=True,
                 fill=mix(T["bg"], T["text"], 0.30))
        add_path(s, "!!pxnear", ridge(850, 34, dxs[2]), width=0, closed=True,
                 fill=mix(T["bg"], T["text"], 0.38))
        a = 1 if k else 0
        label(s, "!!pxk", d.get("kicker", ""), 112, 590, T, color=T["accent"], alpha=a)
        headline(s, "!!pxw", d["word"], 112, 640, 1300, 300, T, size=_ws, anchor="bottom", alpha=a)
        body(s, "!!pxs", d.get("sub", ""), 112, 950, 900, 56, T, size=19, alpha=a)
        ctx.furniture(s)

    return scene(ctx.prs, 2, draw, durations=[1.2, 1.8], bg=T["bg"], first="fade", tag="parallax-pan")


@kit("gradient-title", "opener", "3",
     data="word, sub?, kicker?; variant linear|radial", variants=("linear", "radial"))
def gradient_title(ctx, d, variant):
    """Glowing gradient title: a giant word filled with a theme gradient (accent -> text ->
    accent) rises from below, settles centre-stage with its glow swelling, then steps up as
    kicker and sub-line arrive — One Skill's gradient-text & glow title beat, constant pt."""
    T = ctx.T
    try:
        import fonts as _f
        _ws = _f.fit_size(d["word"], T["head"], 150, (1640 - 60) * 0.75, 285, leading=0.95, min_pt=40)
    except Exception:
        _ws = 130
    if variant == "radial":
        grad = {"radial": True, "stops": [(0, T["text"]), (0.55, T["accent"]), (1, T["accent"])]}
    else:
        grad = {"linear": 45, "stops": [(0, T["accent"]), (0.5, T["text"]), (1, T["accent"])]}

    def draw(s, k):
        wy = (1150, 330, 210)[k]
        glow = (T["accent"], (6, 16, 11)[k], (0.35, 0.7, 0.55)[k])
        add_text(s, "!!gtword", d["word"], 140, wy, 1640, 380, size=_ws, font=T["head"],
                 bold=bool(T.get("head_bold")), align="center", anchor="middle",
                 gradient=grad, glow=glow)
        label(s, "!!gtk", d.get("kicker", ""), 0, 170, T, w=W, align="center",
              color=T["accent"], alpha=1 if k == 2 else 0)
        body(s, "!!gts", d.get("sub", ""), 510, 710, 900, 60, T, size=19, align="center",
             alpha=1 if k == 2 else 0)
        ctx.furniture(s, page=False)

    return scene(ctx.prs, 3, draw, durations=[1.2, 1.6, 1.5], bg=T["bg"],
                 first="fade", tag="gradient-title")


@kit("text-slice", "opener", "3",
     data="word, sub?, kicker?")
def text_slice(ctx, d, variant):
    """Text-slice opener: the word is rendered once, cut into horizontal bands, and the bands
    fly in from alternating sides and lock into the word; a final glitch-settle steps the whole
    word up as kicker/sub arrive. Bandaid-free slices via picture crops (same picture, four
    windows) — falls back to a plain accent word when the head font file is unavailable."""
    T = ctx.T
    BANDS = 4
    path = tw = th = None
    try:
        import hashlib
        import fonts as _f
        _ws = _f.fit_size(d["word"], T["head"], 150, 1500 * 0.75, 300, leading=0.95, min_pt=40)
        fam = str(T["head"]).split("@")[0]
        fp = _f.font_file(fam, bold=bool(T.get("head_bold"))) or _f.font_file(fam)
        if fp:
            from PIL import Image, ImageDraw, ImageFont
            SS = 2
            px = max(8, int(round(_ws * 2 * SS)))
            font = ImageFont.truetype(fp, px)
            probe = ImageDraw.Draw(Image.new("RGB", (4, 4)))
            bbox = probe.textbbox((0, 0), d["word"], font=font)
            wpx, hpx = bbox[2] - bbox[0] + 8, bbox[3] - bbox[1] + 8
            img = Image.new("RGBA", (wpx, hpx), (0, 0, 0, 0))
            dr = ImageDraw.Draw(img)
            hx = d["accent"].lstrip("#")
            rgb = tuple(int(hx[i:i + 2], 16) for i in (0, 2, 4))
            dr.text((4 - bbox[0], 4 - bbox[1]), d["word"], font=font, fill=rgb + (255,))
            key = hashlib.md5(f"{d['word']}|{fam}|{_ws}|{T['accent']}".encode()).hexdigest()[:12]
            path = os.path.join(ctx.workdir, "_tex", f"slice_{key}.png")
            img.save(path)
            tw, th = wpx / SS, hpx / SS
    except Exception:
        path = None

    def draw(s, k):
        if path:
            offs = ((-520, 430, -390, 510), (0, 0, 0, 0), (-70, 45, -35, 60))[k]
            cy = (430, 430, 360)[k]
            bh = th / BANDS
            x0 = (W - tw) / 2
            for i in range(BANDS):
                add_image(s, f"!!ts{i}", path, x0 + offs[i], cy - th / 2 + i * bh, tw, bh,
                          crop=(0, i / BANDS, 0, 1 - (i + 1) / BANDS), fit="stretch")
        else:
            wy = (1150, 330, 210)[k]
            headline(s, "!!tsw", d["word"], 140, wy, 1640, 380, T, size=110, align="center",
                     anchor="middle", color=T["accent"])
        label(s, "!!tsk", d.get("kicker", ""), 0, 170, T, w=W, align="center",
              color=T["accent"], alpha=1 if k == 2 else 0)
        body(s, "!!tss", d.get("sub", ""), 510, 710, 900, 60, T, size=19, align="center",
             alpha=1 if k == 2 else 0)
        ctx.furniture(s, page=False)

    return scene(ctx.prs, 3, draw, durations=[1.2, 1.5, 1.4], bg=T["bg"],
                 first="fade", tag="text-slice")


@kit("chart-grow", "data", "bars (2-7)",
     data="kicker?, title, bars: [{label, value, display?}] (2-7)")
def chart_grow(ctx, d, variant):
    """Animated bar chart: bars grow one by one to their values (heights budgeted from the
    data range), value labels ride the growing tops, category labels stay put. Built from
    shapes, not a native chart — so Morph animates the growth instead of crossfading."""
    T = ctx.T
    bars = d["bars"][:7]
    n = len(bars)
    BASE, MAXH, MINH = 880, 440, 110
    vals = [float(b.get("value", 0) or 0) for b in bars]
    vmax = max(vals) or 1
    full = [MINH + (v / vmax) * (MAXH - MINH) for v in vals]
    slot = 1696 / n
    bw = min(170, slot * 0.5)
    try:
        import fonts as _f
        _hs = _f.fit_size(d["title"], T["head"], 48, 1500 * 0.75, 92, leading=0.95, min_pt=22)
        _vs = [_f.fit_size(str(b.get("display", b.get("value", ""))), T["head"], 34,
                           (bw + 90) * 0.75, 52, leading=0.95, min_pt=14) for b in bars]
        _ls = [_f.fit_size(b["label"], T["body"], 20, (slot - 16) * 0.75, 34, leading=0.95, min_pt=11)
               for b in bars]
    except Exception:
        _hs, _vs, _ls = 48, [34] * n, [20] * n

    def draw(s, k):
        label(s, "!!cgk", d.get("kicker", ""), 112, 150, T, color=T["accent"])
        headline(s, "!!cgt", d["title"], 112, 180, 1500, 96, T, size=_hs, anchor="bottom")
        add_shape(s, "!!cgbase", "rect", 112, BASE - 2, 1696, 4, fill=(T["text"], 0.4))
        for i, b in enumerate(bars):
            cx = 112 + slot * i + slot / 2
            grown = i <= k
            h = full[i] if grown else 10
            add_shape(s, f"!!cg{i}", "round", cx - bw / 2, BASE - h, bw, h, radius=10,
                      fill=T["accent"] if grown else T["surface"],
                      line=(T["accent"], 1.5, 0.9 if grown else 0.3))
            headline(s, f"!!cgv{i}", str(b.get("display", b.get("value", ""))),
                     cx - (bw + 90) / 2, BASE - h - 58, bw + 90, 52, T, size=_vs[i],
                     align="center", color=T["accent"] if grown else T["muted"],
                     alpha=1 if grown else 0)
            body(s, f"!!cgl{i}", b["label"], 112 + slot * i + 8, BASE + 18, slot - 16, 36, T,
                 size=_ls[i], align="center", color=T["text"] if grown else T["muted"])
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[1.2] + [1.0] * (n - 1), bg=T["bg"],
                 first="fade", tag="chart-grow")


@kit("quiz-round", "content", "2-3",
     data="kicker?, question, options: [{text}] (2-4), answer: index, explain?")
def quiz_round(ctx, d, variant):
    """Live-quiz beat: options rise in, the right answer fills with the accent and grows while
    the wrong ones dim in place, then an explanation strip rises to land the point. The game
    shown in One Skill's interactive-quiz tutorials, as a pure Morph sequence."""
    T = ctx.T
    opts = [(o["text"] if isinstance(o, dict) else str(o)) for o in d.get("options", [])][:4]
    n = len(opts)
    ans = min(int(d.get("answer", 0) or 0), n - 1) if n else 0
    explain = d.get("explain", "")
    has_ex = bool(explain)
    CW, CHh, GAP = 820, 160, 28
    x0 = (W - (2 * CW + GAP)) // 2
    y0 = 452
    try:
        import fonts as _f
        _qs = _f.fit_size(d["question"], T["head"], 44, 1696 * 0.75, 110, leading=0.95, min_pt=20)
        _os = [_f.fit_size(o, T["body"], 26, (CW - 170) * 0.9, 104, leading=1.25, min_pt=15) for o in opts]
        _es = _f.fit_size(explain or " ", T["body"], 22, 1696 * 0.75, 80, leading=0.95, min_pt=12)
    except Exception:
        _qs, _os, _es = 44, [26] * n, 22

    def draw(s, k):
        label(s, "!!qzk", d.get("kicker", ""), 112, 128, T, color=T["accent"])
        headline(s, "!!qzt", d["question"], 112, 182, 1696, 150, T, size=_qs)
        for i, o in enumerate(opts):
            r_, c_ = divmod(i, 2)
            gx = x0 + c_ * (CW + GAP)
            gy = y0 + r_ * (CHh + GAP)
            win = k >= 1 and i == ans
            lose = k >= 1 and i != ans
            if win:
                gx -= 13; gy -= 9; cw, ch = CW + 26, CHh + 18
            else:
                cw, ch = CW, CHh
            # wrong answers dim IN PLACE: sinking them pushed row 1 under the winner in row 2
            ty = gy + (1050 + c_ * 80 if k == 0 else 0)
            dim = mix(T["bg"], T["surface"], 0.45)
            add_shape(s, f"!!qz{i}", "round", gx, ty, cw, ch, radius=20,
                      fill=T["accent"] if win else (dim if lose else T["surface"]),
                      line=(T["accent"], 2, 1 if win else 0.35))
            cy = ty + ch / 2
            add_shape(s, f"!!qzc{i}", "circle", gx + 28, cy - 27, 54, 54,
                      fill=T["accent"] if win else (dim if lose else T["surface"]),
                      line=(T["accent"], 1.5, 0.9))
            headline(s, f"!!qzl{i}", "ABCD"[i], gx + 28, cy - 20, 54, 40, T, size=24,
                     align="center", fit=False,
                     color=T["on_accent"] if win else (mix(T["accent"], dim, 0.6) if lose else T["accent"]))
            add_text(s, f"!!qzo{i}", o, gx + 112, ty + 14, cw - 140, ch - 28, size=_os[i], font=T["body"],
                     line_spacing=1.25, anchor="middle", fit=True,
                     color=T["on_accent"] if win else (mix(T["text"], dim, 0.5) if lose else T["text"]))
        if has_ex:
            ey = 880 if k == 2 else 880 + 520
            add_shape(s, "!!qze", "round", 112, ey, 1696, 96, radius=18, fill=T["surface"],
                      line=(T["accent"], 1.5, 0.4))
            body(s, "!!qzx", explain, 140, ey + 16, 1650, 64, T, size=_es,
                 alpha=1 if k == 2 else 0)
        ctx.furniture(s)

    return scene(ctx.prs, 3 if has_ex else 2, draw,
                 durations=[1.2, 1.4] + ([1.4] if has_ex else []), bg=T["bg"],
                 first="fade", tag="quiz-round")


@kit("wipe-reveal", "content", "3",
     data="image (slot), title, sub?, before?, after?")
def wipe_reveal(ctx, d, variant):
    """Before/after slider: a greyscale copy of the photo wipes away left-to-right behind a
    travelling accent handle (the classic AI-image before/after beat), then a caption band
    lands the verdict. Without a photo it degrades to tinted panels on the same geometry."""
    T = ctx.T
    ph = ctx.img(d.get("image")) if d.get("image") else None
    gray = None
    if ph:
        try:
            import hashlib
            from PIL import Image
            key = hashlib.md5(str(ph).encode()).hexdigest()[:12]
            gray = os.path.join(ctx.workdir, "_tex", f"wipe_{key}.jpg")
            if not os.path.exists(gray):
                Image.open(ph).convert("L").convert("RGB").save(gray, quality=90)
        except Exception:
            gray = None
    try:
        import fonts as _f
        _ts = _f.fit_size(d["title"], T["head"], 44, 1200 * 0.75, 92, leading=0.95, min_pt=20)
    except Exception:
        _ts = 44

    def draw(s, k):
        frac = (0.78, 0.48, 0.14)[k]
        hx = frac * W
        if gray:
            add_image(s, "!!wpcol", ph, 0, 0, W, H, fit="cover")
            add_image(s, "!!wpgray", gray, 0, 0, W, H, crop=(frac, 0, 0, 0), fit="stretch")
        else:
            add_shape(s, "!!wpcol", "rect", 0, 0, W, H, fill=mix(T["bg"], T["accent"], 0.35))
            add_shape(s, "!!wpgray", "rect", hx, 0, W - hx, H, fill=mix(T["bg"], T["text"], 0.35))
        ctx.furniture(s, page=False)   # ambient behind chips/handle/caption (never over glyphs)
        add_shape(s, "!!wpbl", "round", 36, 116, 190, 56, radius=16,
                  fill=(T["bg"], 0.72), line=(T["accent"], 1.5, 0.6))
        label(s, "!!wpbt", d.get("before", "BEFORE"), 36, 134, T, w=190, align="center", color=T["text"])
        add_shape(s, "!!wpal", "round", W - 226, 116, 190, 56, radius=16,
                  fill=(T["bg"], 0.72), line=(T["accent"], 1.5, 0.6))
        label(s, "!!wpat", d.get("after", "AFTER"), W - 226, 134, T, w=190, align="center", color=T["text"])
        add_shape(s, "!!wph", "rect", hx - 5, 0, 10, 860, fill=T["accent"])
        add_shape(s, "!!wpg", "circle", hx - 27, 500, 54, 54, fill=T["accent"])
        cy = 880 if k == 2 else 880 + 260
        add_shape(s, "!!wpcapbg", "rect", 0, cy, 1180, 200, fill=(T["bg"], 0.78))
        headline(s, "!!wpcapt", d["title"], 112, cy + 28, 1044, 92, T, size=_ts,
                 color=T["text"], alpha=1 if k == 2 else 0)
        body(s, "!!wpcaps", d.get("sub", ""), 112, cy + 128, 1044, 56, T, size=19,
             color=T["muted"], alpha=1 if k == 2 else 0)

    return scene(ctx.prs, 3, draw, durations=[1.2, 1.5, 1.5], bg=T["bg"],
                 first="fade", tag="wipe-reveal")


@kit("thumb-zoom", "content", "2n+1",
     data="kicker?, title, items: [{title, body?, image?}] (2-4)")
def thumb_zoom(ctx, d, variant):
    """Scrolling slide-zoom beat, Morph-style: a rail of thumbnails; the featured thumb zooms
    to a full-bleed slide with its caption band, then returns to the rail and the next one
    zooms — the menu -> zoom -> return rhythm of One Skill's scrolling zooms, without
    depending on the Slide Zoom feature. Photo-less items zoom as big titled panels."""
    T = ctx.T
    items = d["items"][:4]
    n = len(items)
    TWd, THt, GAP = 400, 274, 24
    x0 = (W - (n * TWd + (n - 1) * GAP)) // 2
    ry = 560
    try:
        import fonts as _f
        _ts = _f.fit_size(d["title"], T["head"], 48, 1500 * 0.75, 92, leading=0.95, min_pt=22)
        _it = [_f.fit_size(it["title"], T["head"], 40, 1400 * 0.75, 80, leading=0.95, min_pt=20) for it in items]
        _ib = [_f.fit_size(it.get("body", ""), T["body"], 20, 1400 * 0.75, 60, leading=0.95, min_pt=12) for it in items]
    except Exception:
        _ts, _it, _ib = 48, [40] * n, [20] * n
    plan = []
    for i in range(n):
        plan += [("rail", i), ("zoom", i)]
    plan.append(("rail", n - 1))

    def draw(s, k):
        mode, idx = plan[k]
        rail = mode == "rail"
        label(s, "!!tzk", d.get("kicker", ""), 112, 150, T, color=T["accent"],
              alpha=1 if rail else 0)
        headline(s, "!!tzt", d["title"], 112, 180, 1500, 96, T, size=_ts, anchor="bottom",
                 alpha=1 if rail else 0)
        for i, it in enumerate(items):
            ph = ctx.img(it.get("image")) if it.get("image") else None
            rx = x0 + i * (TWd + GAP)
            if not rail and i == idx:
                bx, by, bw, bh = 0, 0, W, H
            elif not rail:
                bx, by, bw, bh = rx, ry + 1150, TWd, THt
            else:
                bx, by, bw, bh = rx, ry, TWd, THt
            if ph:
                add_image(s, f"!!tz{i}", ph, bx, by, bw, bh)
            else:
                add_shape(s, f"!!tz{i}", "round", bx, by, bw, bh, radius=18,
                          fill=mix(T["bg"], T["accent"], 0.85) if (not rail and i == idx) else T["surface"],
                          line=(T["accent"], 2, 0.9 if i == idx else 0.25))
                if not rail and i == idx:
                    ix, iy, iw_, ih = 112, 100, 300, 92
                else:
                    ix, iy, iw_, ih = bx + 24, by + 14, 200, 88
                headline(s, f"!!tzi{i}", f"{i + 1:02d}", ix, iy, iw_, ih, T, size=40,
                         color=T["accent"], fit=False)
        byy = 856 if not rail else 856 + 420
        add_shape(s, "!!tzcap", "rect", 0, byy, W, 224, fill=(T["bg"], 0.85))
        for i, it in enumerate(items):
            act = not rail and i == idx
            headline(s, f"!!tzct{i}", it["title"], 112, 884, 1400, 80, T, size=_it[i],
                     color=T["text"], alpha=1 if act else 0)
            body(s, f"!!tzcb{i}", it.get("body", ""), 112, 972, 1400, 56, T, size=_ib[i],
                 color=T["muted"], alpha=1 if act else 0)
        ctx.furniture(s)

    return scene(ctx.prs, len(plan), draw, durations=[1.2] + [1.7, 1.3] * n, bg=T["bg"],
                 first="fade", tag="thumb-zoom")


def _clip_phrase(text, family, min_pt, w, max_h, leading=1.25):
    """Trim trailing words (…) until the text fits w × max_h at min_pt: small cards hold a phrase,
    the full sentence belongs in the speaker notes."""
    import fonts as _fonts
    words = (text or "").split()
    try:
        while len(words) > 2 and _fonts.text_block(" ".join(words), family, min_pt, w, leading=leading)[1] > max_h:
            words = words[:-1]
            words[-1] = words[-1].rstrip(",.;:…") + "…"
    except Exception:
        pass
    return " ".join(words)
