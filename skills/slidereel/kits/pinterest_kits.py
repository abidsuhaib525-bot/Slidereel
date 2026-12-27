"""
pinterest_kits.py — "Pinterest-style" scenes: paper, tape, polaroids, folders, arches, retro windows, tickets.

Rules of this module
  * Objects are real things (a note, a folder, a receipt) with paper, tape and soft shadows — not dark cards.
  * Colours: the theme accent stays the strong colour; 4 matching paper tints come from the nearest curated
    palette (or data["palette"]), so a scene has several colours that still belong together.
  * Every design works WITHOUT photos: an empty photo slot becomes a tinted tile with a big line icon.
  * Text is measured, siblings share one size, and body text never goes below ~15 pt.
  * Tilts stay <= 6 degrees on anything that must be read.
"""
from __future__ import annotations

import colorsys
import math
import os
import random
import re

from icons import add_icon
from kits import kit
from morphkit import (_contrast, _hex, _set_sp_effects, add_image, add_path, add_shape, add_text, headline, label, mix,
                      scene)

W, H = 1920, 1080
INK = "#231D1A"
HAND = "Caveat"                       # bundled handwriting face (OFL)

# cream paper + four tints that sit together; "hue" = accent hues (degrees) the set flatters
PALETTES = {
    "cherry":     dict(hue=355, paper="#FCF5EA", tints=["#F6C5CC", "#BFD9EA", "#F8E08E", "#CFE0BC"]),
    "terracotta": dict(hue=18, paper="#F9F0E3", tints=["#EDBE9E", "#B4C3A4", "#F2D88F", "#E9C9C0"]),
    "retro":      dict(hue=38, paper="#FAF1DB", tints=["#F6C25B", "#F3A989", "#A9D3C8", "#F7DFA6"]),
    "matcha":     dict(hue=95, paper="#F7F2E3", tints=["#C3D1A6", "#F3CDBF", "#F6E19F", "#DCE6D2"]),
    "mint":       dict(hue=165, paper="#F4F5EC", tints=["#B5DDD0", "#F7D7A8", "#F4C6C6", "#CFE4EE"]),
    "blueberry":  dict(hue=220, paper="#F5F3EC", tints=["#BCD4F2", "#F7E68F", "#D8CBF1", "#F7CDBE"]),
    "lilac":      dict(hue=275, paper="#F8F3F8", tints=["#D9C9F1", "#F7C8DA", "#D2E5C7", "#FBE3A4"]),
    "bubblegum":  dict(hue=325, paper="#FDF4F3", tints=["#F9C3DA", "#C9D6F6", "#FAE39A", "#CDE9DD"]),
}


# ------------------------------------------------------------------------------------ helpers
def _pal(ctx, d):
    """Paper palette for this scene: named in the data, else the set whose hue is nearest the accent."""
    T = ctx.T
    name = d.get("palette")
    if name not in PALETTES:
        h = _hex(T["accent"])
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        hue, _, sat = colorsys.rgb_to_hls(r, g, b)
        hue *= 360
        name = "terracotta" if sat < 0.12 else min(
            PALETTES, key=lambda n: min(abs(PALETTES[n]["hue"] - hue), 360 - abs(PALETTES[n]["hue"] - hue)))
    p = dict(PALETTES[name])
    a = T["accent"]
    while _contrast(a, p["paper"]) < 4.6:              # the accent as INK on paper must still be readable
        a = mix(a, "#000000", 0.12)
    p.update(ink=INK, soft=mix(INK, p["paper"], 0.28), pen=a, strong=T["accent"], on=T["on_accent"])
    return p


def _room(fam, w):
    # handwriting is much narrower than any substitute: leave air so a PC without Caveat still fits
    return w * 0.76 if fam == HAND else w


def _fit(text, fam, size, w, h, lead=1.2, lo=13):
    import fonts
    w = _room(fam, w)
    t = (text or " ").replace("*", "")
    sz = fonts.fit_size(t, fam, size, w, h, leading=lead, min_pt=lo)
    return sz, fonts.text_block(t, fam, sz, w, leading=lead)[1]


def _hfit(T, text, size, w, h, lead=1.0, lo=26):
    """Measured headline: like _fit, but *starred* words are measured in the serif italic they are really set in,
    and the headline tracking is counted, so the line count (and the gap below) is the true one."""
    import fonts
    import re
    from morphkit import _trk
    serif = T.get("accent_style") != "color"
    text = text.upper() if T.get("case") == "upper" else text
    toks = []
    for part in re.split(r"(\*[^*]+\*)", text or " "):
        star = part.startswith("*") and len(part) > 1
        toks += [(q, star) for q in part.strip("*").split()]
    sz = float(size)
    while True:
        tr = _trk(T, sz)
        lines, cur, big = 1, 0.0, 0.0
        for q, star in toks:
            fam, z = (T["serif"], sz * 1.06) if star and serif else (T["head"], sz)
            ww = fonts.measure(q, fam, z, italic=star and serif, spacing_pt=tr)
            big = max(big, ww)
            sp = fonts.measure(" ", T["head"], sz, spacing_pt=tr)
            if cur and cur + sp + ww > w * 0.985:
                lines, cur = lines + 1, ww
            else:
                cur += (sp if cur else 0) + ww
        th = lines * sz * 2 * lead
        if (th <= h and big <= w) or sz <= lo:
            return int(sz * 100) / 100, th
        sz *= 0.96


def _same(texts, fam, size, w, h, lead=1.2, lo=13):
    """One size for a family of siblings: the smallest that any of them needs."""
    ws = w if isinstance(w, (list, tuple)) else [w] * len(texts)
    hs = h if isinstance(h, (list, tuple)) else [h] * len(texts)
    return min([_fit(t, fam, size, a, b, lead, lo)[0] for t, a, b in zip(texts, ws, hs)] or [size])


def _short(t, n=22):
    """Tab / caption version of a long title: its first clause (the full title is shown when the item opens)."""
    import re
    t = t.replace("*", "")
    if len(t) <= n:
        return t
    t = re.split(r",|:| - | and | & | of | for ", t)[0].strip()
    while len(t) > n and " " in t:
        t = t.rsplit(" ", 1)[0]
    return t


def _tall(text, fam, size, w, lead=1.2):
    import fonts
    return fonts.text_block((text or " ").replace("*", ""), fam, size, _room(fam, w), leading=lead)[1]


def _txt(s, name, text, x, y, w, h, size, font, color, lead=1.2, **kw):
    """Text at an already measured size; `lead` means the same thing as in the measuring helpers."""
    return add_text(s, name, text, x, y, w, h, size=size, font=font, color=color, line_spacing=lead / 1.2, **kw)


def _desk(ctx, kind, tone=None):
    """Background sheet: 'grid' | 'dots' | 'gingham' | 'plain' on the theme canvas (or on `tone`)."""
    from PIL import Image, ImageDraw
    T = ctx.T
    base = tone or T["bg"]
    line = mix(base, "#FFFFFF" if _contrast(base, "#FFFFFF") > _contrast(base, "#000000") else "#000000", 0.075)
    p = os.path.join(ctx.workdir, "_tex", f"desk_{kind}_{base[1:]}.png")
    if not os.path.exists(p):
        im = Image.new("RGB", (W, H), base)
        dr = ImageDraw.Draw(im)
        if kind == "grid":
            for v in range(0, W, 60):
                dr.line([(v, 0), (v, H)], fill=line, width=2)
            for v in range(0, H, 60):
                dr.line([(0, v), (W, v)], fill=line, width=2)
        elif kind == "dots":
            for a in range(30, W, 60):
                for b in range(30, H, 60):
                    dr.ellipse([a - 3, b - 3, a + 3, b + 3], fill=mix(base, line, 1.0))
        elif kind == "gingham":
            m = mix(base, line, 0.55)
            for v in range(0, W, 120):
                dr.rectangle([v, 0, v + 59, H], fill=m)
            for v in range(0, H, 120):
                for u in range(0, W, 120):
                    dr.rectangle([u, v, u + 59, v + 59], fill=line)
                    dr.rectangle([u + 60, v, u + 119, v + 59], fill=m)
        im.save(p)
    return p


class Sheet:
    """A tilted piece of paper; children are placed in its own coordinates and rotate with it."""

    def __init__(self, s, x, y, w, h, rot=0.0):
        self.s, self.x, self.y, self.w, self.h, self.rot = s, x, y, w, h, rot
        a = math.radians(rot)
        self.c, self.sn = math.cos(a), math.sin(a)

    def at(self, lx, ly, w, h):
        dx, dy = lx + w / 2 - self.w / 2, ly + h / 2 - self.h / 2
        cx = self.x + self.w / 2 + dx * self.c - dy * self.sn
        cy = self.y + self.h / 2 + dx * self.sn + dy * self.c
        return cx - w / 2, cy - h / 2

    def shape(self, name, kind="rect", lx=0, ly=0, w=None, h=None, fill="#FFFFFF", rot=0, **kw):
        w, h = w or self.w, h or self.h
        x, y = self.at(lx, ly, w, h)
        return add_shape(self.s, name, kind, x, y, w, h, fill=fill, rot=self.rot + rot, **kw)

    def text(self, name, text, lx, ly, w, h, size, font, color, lead=1.2, **kw):
        x, y = self.at(lx, ly, w, h)
        return _txt(self.s, name, text, x, y, w, h, size, font, color, lead, rot=self.rot, **kw)

    def pic(self, ctx, name, slot, lx, ly, w, h, tint, pen, icon, radius=0):
        """Photo if there is one, else a tinted tile + large line icon (same names on every keyframe)."""
        x, y = self.at(lx, ly, w, h)
        img = ctx.img(slot) if slot else None
        if img:
            p = add_image(self.s, name, img, x, y, w, h, mask="round" if radius else None, radius=radius or None,
                          focus=ctx.focus(slot))
            p.rotation = self.rot
        else:
            add_shape(self.s, name, "round" if radius else "rect", x, y, w, h, fill=tint, radius=radius or None,
                      rot=self.rot)
            z = min(w, h) * 0.46
            ix, iy = self.at(lx + w / 2 - z / 2, ly + h / 2 - z / 2, z, z)
            g = add_icon(self.s, name + "i", ctx.icon(icon), ix, iy, z, color=pen, stroke=1.25)
            try:
                g.rotation = self.rot
            except Exception:
                pass


SH = (16, 7, 0.22)                    # soft paper shadow


def _tape(sh, name, lx, ly, w=170, h=46, color="#F3E3B0", rot=-4):
    return sh.shape(name, "rect", lx, ly, w, h, fill=(color, 0.82), rot=rot)


def _torn(s, name, x, y, w, h, fill, seed=1, edges="tb", rot=0, amp=11, shadow=True):
    """Paper with ripped edges. Fixed point count, so two torn sheets with one name morph."""
    r = random.Random(seed)
    n = 30

    def edge(on):
        return [r.uniform(-amp, amp) if on and 0 < i < n else 0 for i in range(n + 1)]
    t, rr, b, l = (edge(e in edges) for e in "trbl")
    pts = [(x + w * i / n, y + t[i]) for i in range(n + 1)] + [(x + w + rr[i], y + h * i / n) for i in range(1, n + 1)] \
        + [(x + w - w * i / n, y + h + b[i]) for i in range(1, n + 1)] + [(x + l[i], y + h - h * i / n) for i in range(1, n)]
    p = add_path(s, name, pts, width=0, closed=True, fill=fill)
    p.rotation = rot
    if shadow:
        _set_sp_effects(p._element.spPr, shadow=SH)
    return p


def _spark(s, name, cx, cy, r, color, rot=0):
    """Four-point sparkle."""
    pts = []
    for i in range(32):                              # astroid: a crisp star, not a plus sign
        a = math.pi * 2 * i / 32
        ca, sa = math.cos(a), math.sin(a)
        pts.append((cx + r * math.copysign(abs(ca) ** 2.7, ca), cy + r * math.copysign(abs(sa) ** 2.7, sa)))
    p = add_path(s, name, pts, width=0, closed=True, fill=color)
    p.rotation = rot
    return p


def _squiggle(s, name, x, y, w, color, amp=9, waves=4, width=6):
    pts = [(x + w * i / 48, y + amp * math.sin(math.pi * 2 * waves * i / 48)) for i in range(49)]
    return add_path(s, name, pts, width=width, color=color)


def _head(s, T, key, d, x=112, y=128, w=1696, size=50, h=112, color=None):
    """Kicker + measured title. Returns the y where content may start."""
    if d.get("kicker"):
        label(s, f"!!{key}k", d["kicker"], x, y, T, w=min(w, 1500), color=T["accent"], size=13)
    sz, th = _hfit(T, d.get("title", " "), size, w - 10, h, 1.0, 26)
    headline(s, f"!!{key}t", d.get("title", " "), x, y + 44, w, th + 8, T, size=sz, line_spacing=1.0, fit=False)
    return y + 44 + th + 32


# ------------------------------------------------------------------------------------ openers / dividers
@kit("scrapbook-cover", "opener", "2",
     data="title, kicker?, sub?, by?, images? [slot] (0-2), icons? [name] (2), palette?",
     source="Pinterest scrapbook / junk-journal look (own drawing)",
     summary="Scrapbook cover: a ripped paper sheet with the title lands alone, then slides right while two "
             "taped polaroids, a colour swatch and hand-drawn sparkles drop in around it.")
def scrapbook_cover(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    imgs = (list(d.get("images") or []) + [None, None])[:2]
    ics = (list(d.get("icons") or []) + ["sparkles", "book-open"])[:2] if len(d.get("icons") or []) < 2 else d["icons"][:2]
    sz, th = _hfit(T, d["title"], 84, 870, 330, 1.0, 28)
    ssz, sh_ = _fit(d.get("sub"), HAND, 44, 860, 110, 1.05, 24)

    def draw(s, k):
        # colour swatch strips behind everything
        for i, t in enumerate(P["tints"]):
            add_shape(s, f"!!sbs{i}", "rect", (-420 if k == 0 else 0), 220 + i * 170, 330 - i * 48, 150, fill=t)
        a = Sheet(s, *((-720, 60) if k == 0 else (150, 128)), 440, 520, -6)
        a.shape("!!sba", fill="#FFFFFF", shadow=SH)
        a.pic(ctx, "!!sbap", imgs[0], 28, 28, 384, 384, P["tints"][0], P["pen"], ics[0])
        _tape(a, "!!sbat", 140, -22, color=P["tints"][2])
        b = Sheet(s, *((-640, 1150) if k == 0 else (372, 508)), 400, 466, 5)
        b.shape("!!sbb", fill="#FFFFFF", shadow=SH)
        b.pic(ctx, "!!sbbp", imgs[1], 26, 26, 348, 340, P["tints"][1], P["pen"], ics[1])
        _tape(b, "!!sbbt", 110, -22, color=P["tints"][3], rot=3)
        x = 410 if k == 0 else 800
        _torn(s, "!!sbpaper", x, 190, 1020, 690, P["paper"], seed=4, edges="tblr", rot=1.2 if k else -0.8)
        tot = (54 if d.get("kicker") else 0) + th + 44 + (sh_ + 16 if d.get("sub") else 0) + (54 if d.get("by") else 0)
        y = 535 - tot / 2
        if d.get("kicker"):
            label(s, "!!sbk", d["kicker"], x + 80, y, T, w=860, color=P["pen"], size=14)
            y += 54
        headline(s, "!!sbt", d["title"], x + 80, y, 880, th + 10, T, size=sz, color=P["ink"], line_spacing=1.0, fit=False, accent="serif")
        y += th + 22
        _squiggle(s, "!!sbq", x + 84, y + 4, 300, P["pen"])
        y += 26
        if d.get("sub"):
            _txt(s, "!!sbu", d["sub"], x + 80, y, 860, sh_ + 6, ssz, HAND, P["ink"], 1.05, bold=True)
            y += sh_ + 16
        if d.get("by"):
            label(s, "!!sbb2", d["by"], x + 80, y + 10, T, w=860, color=P["soft"], size=14)
        _spark(s, "!!sbx0", 1770 if k else 2050, 170, 58, P["strong"], rot=0 if k else 90)
        _spark(s, "!!sbx1", 1694 if k else 2100, 262, 26, P["tints"][2], rot=0 if k else 90)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.4], bg=_desk(ctx, "grid"), first="fade", tag="scrapbook-cover")


@kit("magazine-cover", "opener", "2",
     data="masthead (<= 10 letters), title, sub?, issue?, lines? [str] (2-3), image?, icon?, palette?",
     source="Pinterest editorial / magazine-mockup look (own drawing)",
     summary="Your topic as a magazine: first the masthead fills the whole slide, then the camera pulls back to "
             "the printed cover on a desk with the title and cover lines set beside it.")
def magazine_cover(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    mast = d["masthead"].upper()
    lines = (d.get("lines") or [])[:3]
    f = T.get("display") or T["head"]
    big = _fit(mast, f, 330, 1660, 760, 1.0, 60)[0]
    small = _fit(mast, f, 150, 560, 240, 1.0, 24)[0]
    tsz, th = _hfit(T, d["title"], 66, 920, 320, 1.0, 34)
    ssz, sh_ = _fit(d.get("sub"), T["body"], 24, 880, 110, 1.3, 17)
    lsz = _same(lines, HAND, 34, 850, 72, 1.05, 20) if lines else 30

    def draw(s, k):
        m = Sheet(s, -40, -40, 2000, 1160, 0) if k == 0 else Sheet(s, 1130, 116, 640, 850, 3)
        m.shape("!!mgp", fill=P["tints"][0], shadow=SH)
        aw = 1100 if k == 0 else 440
        ah = 700 if k == 0 else 500
        ax, ay = m.at(m.w / 2 - aw / 2, m.h - ah, aw, ah)
        _arch(s, "!!mga", ax, ay, aw, ah, P["strong"], rot=m.rot)
        z = 420 if k == 0 else 230
        if ctx.img(d.get("image")):
            m.pic(ctx, "!!mgi", d["image"], m.w / 2 - z * .75, m.h - z * 1.35, z * 1.5, z * 1.2, P["tints"][1], P["pen"], "image", 20)
        else:
            ix, iy = m.at(m.w / 2 - z / 2, m.h - ah * 0.72, z, z)
            add_icon(s, "!!mgi", ctx.icon(d.get("icon") or d["title"]), ix, iy, z, color=P["on"], stroke=1.1)
        size = big if k == 0 else small
        hh = size * 2 * 1.05
        if k == 0:
            _txt(s, "!!mgm", mast, 130, 150, 1660, hh, size, f, P["ink"], 1.0, align="center")
            label(s, "!!mgn", d.get("issue", "The presentation issue"), 130, 92, T, w=1660, color=P["ink"], size=15, align="center")
        else:
            m.text("!!mgm", mast, 30, 52, 580, hh, size, f, P["ink"], 1.0, align="center")
            m.text("!!mgn", d.get("issue", "The presentation issue").upper(), 40, 24, 560, 32, 12, T["mono"], P["ink"],
                   align="center")
        # headline block on the desk
        dx = 0 if k else -1300
        tot = th + 26 + (sh_ + 24 if d.get("sub") else 0) + len(lines) * 76
        y = 540 - tot / 2
        headline(s, "!!mgt", d["title"], 112 + dx, y, 930, th + 8, T, size=tsz, line_spacing=1.0, fit=False)
        y += th + 26
        if d.get("sub"):
            _txt(s, "!!mgs", d["sub"], 112 + dx, y, 890, sh_ + 6, ssz, T["body"], T["muted"], 1.3)
            y += sh_ + 24
        for i in range(len(lines)):
            _spark(s, f"!!mgb{i}", 130 + dx, y + 36, 16, T["accent"])
            _txt(s, f"!!mgl{i}", lines[i], 166 + dx, y, 860, 74, lsz, HAND, T["text"], 1.05, bold=True)
            y += 76

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.6], bg=_desk(ctx, "plain"), first="fade", tag="magazine-cover")


def _arch(s, name, x, y, w, h, fill, rot=0, shadow=False):
    """Doorway arch: a preset outline, so it morphs cleanly at any width."""
    return add_shape(s, name, "arch", x, y, w, h, fill=fill, rot=rot, adj=[0.5, 0.0], shadow=SH if shadow else None)


@kit("torn-divider", "section", "2",
     data="num, title, by?, sub?, palette?",
     source="Pinterest torn-paper collage look (own drawing)",
     summary="Section divider: two ripped sheets cover the slide with the part number, then tear apart to the top "
             "and bottom edges and the part title is standing in the gap.")
def torn_divider(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    ctx.section = None
    sz, th = _hfit(T, d["title"], 92, 1550, 300, 1.0, 40)
    ssz, sh_ = _fit(d.get("sub"), T["body"], 25, 1200, 100, 1.3, 17)

    def draw(s, k):
        tot = th + (sh_ + 26 if d.get("sub") else 0) + (58 if d.get("by") else 0)
        y = 540 - tot / 2
        if k:
            if d.get("by"):
                label(s, "!!tdb", d["by"], 180, y, T, w=1560, color=T["accent"], size=16, align="center")
                y += 58
            headline(s, "!!tdt", d["title"], 180, y, 1560, th + 10, T, size=sz, align="center", line_spacing=1.0, fit=False)
            if d.get("sub"):
                _txt(s, "!!tds", d["sub"], 360, y + th + 26, 1200, sh_ + 6, ssz, T["body"], T["muted"], 1.3, align="center")
        _torn(s, "!!tdc", -60, -140 if k == 0 else -880, 2040, 720, P["tints"][0], seed=11, edges="b", amp=20)
        _torn(s, "!!tdd", -60, 505 if k == 0 else 1005, 2040, 720, P["tints"][1], seed=12, edges="t", amp=20)
        _torn(s, "!!tda", -60, -200 if k == 0 else -960, 2040, 720, P["paper"], seed=13, edges="b", amp=22)
        _torn(s, "!!tde", -60, 620 if k == 0 else 1050, 2040, 720, P["strong"], seed=14, edges="t", amp=22)
        if k == 0:
            _txt(s, "!!tdn", str(d["num"]), 160, 80, 1000, 420, 170, T.get("display") or T["head"], P["ink"], 1.0)
            _txt(s, "!!tdh", d["title"].replace("*", ""), 160, 760, 1600, 200, _fit(d["title"], HAND, 64, 1600, 190, 1.0, 34)[0],
                 HAND, P["on"], 1.0, bold=True)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.3], bg=_desk(ctx, "dots"), first="fade", tag="torn-divider")


# ------------------------------------------------------------------------------------ content
@kit("polaroid-wall", "content", "items (3-5)",
     data="kicker?, title, items: [{title, body, image?, icon?}] (3-5), palette?",
     source="Pinterest polaroid / photo-wall look (own drawing)",
     summary="A row of taped polaroids; each slide one is picked up, straightens and grows on the left while its "
             "story is written beside it. Icons on tinted tiles replace missing photos.")
def polaroid_wall(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    items = d["items"][:5]
    n = len(items)
    tsz = _same([i["title"] for i in items], T["head"], 44, 960, 130, 1.05, 26)
    th = max(_tall(i["title"], T["head"], tsz, 960, 1.05) for i in items)
    bsz = _same([i.get("body") for i in items], T["body"], 25, 960, 300 - th * 0.6, 1.35, 16)
    csz = _same([i["title"] for i in items], HAND, 34, 420, 60, 1.0, 20)

    def draw(s, k):
        top = _head(s, T, "pw", d, size=46, h=100)
        slot = 0
        for i, it in enumerate(items):
            on = i == k
            if on:
                sh = Sheet(s, 130, top + 12, 520, 600, -3)
            else:
                sh = Sheet(s, 770 + slot * 250, 790, 206, 236, [4, -3, 5, -4][slot % 4])
                slot += 1
            sh.shape(f"!!pwf{i}", fill="#FFFFFF", shadow=SH)
            q = sh.w * 0.065
            sh.pic(ctx, f"!!pwp{i}", it.get("image"), q, q, sh.w - 2 * q, sh.h * 0.77, P["tints"][i % 4], P["pen"],
                   it.get("icon") or it["title"])
            tw = 180 if on else 84
            _tape(sh, f"!!pwt{i}", sh.w / 2 - tw / 2, -tw * 0.13, tw, tw * 0.27, P["tints"][(i + 2) % 4])
            if on:
                sh.text(f"!!pwc{i}", it["title"], 40, sh.h * 0.85, 440, 72, csz, HAND, P["ink"], 1.0, bold=True, align="center")
        it = items[k]
        y = top + 16
        _txt(s, f"!!pwh{k}", it["title"], 770, y, 1000, th + 8, tsz, T["head"], T["accent"], 1.05)
        _txt(s, f"!!pwb{k}", it.get("body", ""), 770, y + th + 20, 980, 760 - (y + th + 20), bsz, T["body"], T["text"], 1.35)
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.3] * (n - 1), bg=_desk(ctx, "grid"), first="fade", tag="polaroid-wall")


@kit("folder-tabs", "content", "items (3-5)",
     data="kicker?, title, items: [{title, body, tab? (short), points? [str] (<=4), icon?}] (3-5), palette?",
     source="Pinterest file-folder look (own drawing)",
     summary="Coloured file folders: the next folder slides up over the last one and its page is read full width, "
             "while every tab stays visible as the navigation.")
def folder_tabs(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    items = d["items"][:5]
    n = len(items)
    FY, tabw = 392, 1696 / n
    tabs = [i.get("tab") or _short(i["title"]) for i in items]
    tz = _same(tabs, T["head"], 22, tabw - 90, 48, 1.0, 14)
    tsz = _same([i["title"] for i in items], T["head"], 44, 1060, 116, 1.05, 26)

    def draw(s, k):
        _head(s, T, "ft", d, size=46, h=96)
        tabtext = []
        for i, it in enumerate(items):
            up = i <= k
            y = FY if up else 1046
            col = P["tints"][i % 4] if i % 5 != 4 else P["strong"]
            tx = 112 + i * tabw
            w = tabw - 14
            # tab and body are separate shapes: the tabs stay readable, the bodies overlap like real folders
            add_shape(s, f"!!ftg{i}", "round", tx, y - 76, w, 110, radius=22, fill=col, shadow=(8, -2, 0.12))
            add_shape(s, f"!!ftf{i}", "rect", 112, y, 1696, 700, fill=col, shadow=(14, -3, 0.18))
            tabtext.append((i, tx, y, w, P["ink"] if col != P["strong"] else P["on"]))
        # the page inside the open folder
        it = items[k]
        pts = (it.get("points") or [])[:4]
        add_shape(s, "!!ftp", "round", 152, FY + 36, 1616, 530, radius=14, fill=P["paper"], shadow=(8, 3, 0.14))
        thh = _tall(it["title"], T["head"], tsz, 1060, 1.05)
        _txt(s, f"!!fth{k}", it["title"], 212, FY + 84, 1090, thh + 8, tsz, T["head"], P["ink"], 1.05)
        y = FY + 84 + thh + 22
        room = FY + 545 - y
        pz = 23.0                                    # shrink the list until it leaves room for the paragraph
        need = min(150, _tall(it.get("body"), T["body"], 16, 1070, 1.35) + 22) if it.get("body") else 0
        while True:
            ptot = sum(_tall(q, T["body"], pz, 1010, 1.25) + 14 for q in pts)
            if ptot + need <= room or pz <= 14:
                break
            pz -= 0.5
        bz, bh = _fit(it.get("body"), T["body"], 25, 1070, max(60, room - ptot - 20), 1.35, 15)
        if it.get("body"):
            _txt(s, f"!!ftb{k}", it["body"], 212, y, 1090, bh + 6, bz, T["body"], P["soft"], 1.35)
            y += bh + 22
        for j, q in enumerate(pts):
            hq = _tall(q, T["body"], pz, 1010, 1.25)
            _spark(s, f"!!fts{k}_{j}", 228, y + pz * 1.25, 14, P["pen"])
            _txt(s, f"!!ftq{k}_{j}", q, 264, y, 1030, hq + 4, pz, T["body"], P["ink"], 1.25)
            y += hq + 14
        note = Sheet(s, 1370, FY + 88, 340, 390, 3 if k % 2 else -3)
        note.shape("!!ftn", fill=P["tints"][(k + 2) % 4], shadow=SH)
        _tape(note, "!!ftz", 95, -20, 150, 40, P["tints"][(k + 1) % 4])
        ix, iy = note.at(80, 60, 180, 180)
        add_icon(s, f"!!fti{k}", ctx.icon(it.get("icon") or it["title"]), ix, iy, 180, color=P["pen"], stroke=1.3)
        note.text(f"!!ftm{k}", f"{k + 1} / {n}", 20, 290, 300, 80, 40, HAND, P["ink"], 1.0, bold=True, align="center")
        for i, tx, y, w, c in tabtext:
            _txt(s, f"!!ftl{i}", tabs[i], tx + 30, y - 70, w - 60, 60, tz, T["head"], c, 1.0, anchor="middle", align="center")
        ctx.furniture(s, page=False)

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.3] * (n - 1), bg=ctx.T["bg"], first="fade", tag="folder-tabs")


@kit("sticky-wall", "content", "2",
     data="kicker?, title, items: [{title, body?}] (3-6), palette?",
     source="Pinterest sticky-note wall look (own drawing)",
     summary="A pad of sticky notes beside the title peels off and lands as a full wall of notes, handwritten "
             "headings on top and readable body text below.")
def sticky_wall(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    items = d["items"][:6]
    n = len(items)
    cols = {3: 3, 4: 2, 5: 3, 6: 3}.get(n, n)
    rows = math.ceil(n / cols)
    X0, Y0, GX, GY = 124, 316, 40, 40
    rh = (690 - (rows - 1) * GY) / rows
    geo = []
    for i in range(n):
        r = i // cols
        m = min(cols, n - r * cols)
        w = (1672 - (m - 1) * GX) / m
        geo.append((X0 + (i % cols) * (w + GX), Y0 + r * (rh + GY), w, rh))
    ws = [g[2] - 84 for g in geo]
    tz = _same([i["title"] for i in items], HAND, 54, ws, 104 if rows > 1 else 200, 0.95, 28)
    ths = [_tall(i["title"], HAND, tz, ws[j], 0.95) + 4 for j, i in enumerate(items)]
    bz = _same([i.get("body") for i in items], T["body"], 23, ws, [rh - 76 - t for t in ths], 1.3, 14)

    def draw(s, k):
        if k == 0:
            sz, th = _hfit(T, d["title"], 76, 910, 420, 1.0, 36)
            if d.get("kicker"):
                label(s, "!!swk", d["kicker"], 112, 500 - th / 2 - 56, T, w=880, color=T["accent"], size=14)
            headline(s, "!!swt", d["title"], 112, 500 - th / 2, 920, th + 10, T, size=sz, line_spacing=1.0, fit=False)
            _squiggle(s, "!!swq", 116, 500 + th / 2 + 44, 300, T["accent"])
        else:
            _head(s, T, "sw", d, size=46, h=96)
            _squiggle(s, "!!swq", 2000, 200, 300, T["accent"])
        for i, it in enumerate(items):
            rot = [-1.6, 1.2, -0.8, 1.8, -1.2, 0.9][i]
            if k == 0:
                sh = Sheet(s, 1180 + i * 14, 300 + i * 12, 470, 470, 9 - i * 4)
            else:
                sh = Sheet(s, *geo[i], rot)
            col = P["tints"][i % 4]
            sh.shape(f"!!swn{i}", fill=col, shadow=SH)
            sh.shape(f"!!swb{i}", ly=0, h=30, fill=mix(col, "#000000", 0.07))
            if k:
                sh.text(f"!!swh{i}", it["title"], 42, 44, ws[i], ths[i] + 6, tz, HAND, P["ink"], 0.95, bold=True)
                if it.get("body"):
                    sh.text(f"!!swd{i}", it["body"], 42, 52 + ths[i], ws[i], rh - 66 - ths[i], bz, T["body"], P["ink"], 1.3)
        ctx.furniture(s)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.4], bg=_desk(ctx, "dots"), first="fade", tag="sticky-wall")


@kit("notebook-notes", "content", "pages (1-4)",
     data="pages: [{title, body?, lines: [str] (2-6), kicker?, icon?}] (1-4), palette?",
     source="Pinterest study-notes / bullet-journal look (own drawing)",
     summary="An open ring-bound notebook: the topic and its definition on the left page, a ticked list on the "
             "ruled right page; each slide turns the page. Best for definitions + key points.")
def notebook_notes(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    pages = d["pages"][:4]
    n = len(pages)
    X, Y, PW, PH = 112, 130, 834, 850

    def draw(s, k):
        add_shape(s, "!!nbc", "round", X - 22, Y - 20, 1740, PH + 40, radius=30, fill=P["strong"], shadow=(26, 12, 0.3))
        for side, x in (("l", X), ("r", X + PW + 28)):
            add_shape(s, f"!!nbp{side}", "round", x, Y, PW, PH, radius=14, fill=P["paper"])
        # the turning leaf: right side before its slide, left after it
        for i in range(n):
            tl = i < k
            add_shape(s, f"!!nbf{i}", "round", X + 8 if tl else X + PW + 28 + PW - 24 + i * 5, Y + 14, 16, PH - 28, radius=8,
                      fill=P["tints"][i % 4])
        for j in range(11):
            yy = Y + 46 + j * 74
            add_shape(s, f"!!nbh{j}", "pill", X + PW - 24, yy, 76, 16, fill=mix("#FFFFFF", "#6B6B70", 0.45))
        pg = pages[k]
        lines = pg["lines"][:6]
        lx = X + 78
        lw = PW - 150
        y = Y + 70
        if pg.get("kicker"):
            label(s, f"!!nbk{k}", pg["kicker"], lx, y, T, w=lw, color=P["pen"], size=14)
            y += 54
        tz, th = _fit(pg["title"], T["head"], 56, lw, 250, 1.02, 30)
        # highlighter swipe under the last title line
        last = th / max(1, round(th / (tz * 2 * 1.02)))
        import fonts
        ww = fonts.measure(fonts.wrap(pg["title"].replace("*", ""), T["head"], tz, lw)[-1], T["head"], tz)
        add_shape(s, "!!nbm", "rect", lx - 10, y + th - last * 0.52, min(ww + 24, lw), last * 0.44, fill=P["tints"][2])
        headline(s, f"!!nbt{k}", pg["title"], lx, y, lw + 10, th + 8, T, size=tz, color=P["ink"], line_spacing=1.02, fit=False, accent="serif")
        y += th + 34
        if pg.get("body"):
            bz, bh = _fit(pg["body"], T["body"], 25, lw, Y + PH - 60 - y, 1.4, 16)
            _txt(s, f"!!nbb{k}", pg["body"], lx, y, lw + 6, bh + 6, bz, T["body"], P["soft"], 1.4)
            y += bh
        if Y + PH - y > 260:
            add_icon(s, f"!!nbi{k}", ctx.icon(pg.get("icon") or pg["title"]), lx, Y + PH - 230, 170, color=P["pen"], stroke=1.3)
        rx = X + PW + 28 + 60
        _txt(s, "!!nbkey", d.get("list_title", "Key points"), rx, Y + 66, 620, 80, 44, HAND, P["pen"], 1.0, bold=True)
        room = PH - 200
        rh = min(138, room / len(lines))
        z = _same(lines, T["body"], 24, PW - 210, rh - 16, 1.22, 15)
        for j, t in enumerate(lines):
            yy = Y + 166 + j * rh
            add_shape(s, f"!!nbx{j}", "round", rx, yy + rh / 2 - 19, 38, 38, radius=9, fill=P["tints"][j % 4])
            add_path(s, f"!!nby{j}", [(rx + 9, yy + rh / 2 - 1), (rx + 17, yy + rh / 2 + 9), (rx + 33, yy + rh / 2 - 15)],
                     width=5, color=P["ink"])
            add_shape(s, f"!!nbr{j}", "rect", rx, yy + rh - 1, PW - 130, 2, fill=mix(P["paper"], P["pen"], 0.22))
            _txt(s, f"!!nbl{k}_{j}", t, rx + 66, yy + 4, PW - 200, rh - 8, z, T["body"], P["ink"], 1.22, anchor="middle")
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.3] * (n - 1), bg=ctx.T["bg"], first="fade", tag="notebook-notes")


@kit("editorial-spread", "content", "items (1-4)",
     data="items: [{title, body, kicker?, image?, stat?, icon?}] (1-4), palette?",
     source="Pinterest editorial-layout look: rule of thirds, tall rounded photo (own drawing)",
     summary="Magazine spread: one tall rounded photo (or colour panel with a big figure) fills a third of the "
             "slide and swaps sides on every slide while a large headline and one calm paragraph fill the rest.")
def editorial_spread(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    items = d["items"][:4]
    n = len(items)
    tz = _same([i["title"] for i in items], T["head"], 72, 960, 300, 1.0, 36)
    bz = _same([i.get("body") for i in items], T["body"], 26, 860, [560 - _tall(i["title"], T["head"], tz, 960, 1.0) for i in items],
               1.4, 17)

    def draw(s, k):
        it = items[k]
        left = k % 2 == 0
        px = 112 if left else 1208
        tx = 850 if left else 112
        panel = Sheet(s, px, 130, 600, 830)
        add_shape(s, "!!esb", "round", px + (44 if left else -44), 174, 600, 830, radius=60, fill=P["tints"][(k + 1) % 4])
        img = ctx.img(it.get("image"))
        if img:
            add_image(s, f"!!esp{k}", img, px, 130, 600, 830, mask="round", radius=60, focus=ctx.focus(it.get("image")))
        else:
            add_shape(s, "!!esp", "round", px, 130, 600, 830, radius=60, fill=P["strong"])
            if it.get("stat"):
                q = _fit(it["stat"], T.get("display") or T["head"], 130, 500, 300, 1.0, 20)[0]
                _txt(s, f"!!esn{k}", it["stat"], px + 50, 130, 500, 830, q, T.get("display") or T["head"], P["on"], 1.0,
                     anchor="middle", align="center")
            else:
                add_icon(s, f"!!esi{k}", ctx.icon(it.get("icon") or it["title"]), px + 150, 395, 300, color=P["on"], stroke=1.0)
        th = _tall(it["title"], T["head"], tz, 960, 1.0)
        bh = _tall(it.get("body"), T["body"], bz, 860, 1.4)
        y = 556 - (56 + th + 40 + bh) / 2
        label(s, f"!!esk{k}", it.get("kicker") or f"{k + 1:02d}", tx, y, T, w=940, color=T["accent"], size=15)
        headline(s, f"!!est{k}", it["title"], tx, y + 56, 970, th + 8, T, size=tz, line_spacing=1.0, fit=False)
        add_shape(s, "!!esl", "rect", tx, y + 56 + th + 18, 120, 5, fill=T["accent"])
        _txt(s, f"!!esd{k}", it.get("body", ""), tx, y + 56 + th + 44, 870, bh + 8, bz, T["body"], T["muted"], 1.4)
        ctx.furniture(s, page=left)
        del panel

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.4] * (n - 1), bg=T["bg"], first="fade", tag="editorial-spread")


@kit("arch-gallery", "content", "items (3-5)",
     data="kicker?, title, items: [{title, body, icon?}] (3-5), palette?",
     source="Pinterest boho-arch look (own drawing)",
     summary="A colonnade of coloured arches: the current doorway opens wide with its text inside while the "
             "others stay narrow with an icon and their name underneath.")
def arch_gallery(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    items = d["items"][:5]
    n = len(items)
    G, BIG = 30, 740
    small = (1696 - BIG - G * (n - 1)) / (n - 1)
    BASE = 900
    caps = [i.get("tab") or _short(i["title"], 26) for i in items]
    cap = _same(caps, T["head"], 21, small - 6, 78, 1.1, 13)
    iw = BIG - 180
    tz = _same([i["title"] for i in items], T["head"], 38, iw, 100, 1.05, 24)
    bz = _same([i.get("body") for i in items], T["body"], 23, iw, [270 - _tall(i["title"], T["head"], tz, iw, 1.05) * .5 for i in items], 1.3, 15)

    def draw(s, k):
        _head(s, T, "ag", d, size=46, h=96)
        x = 112
        for i, it in enumerate(items):
            on = i == k
            w = BIG if on else small
            h = 660 if on else 440
            col = P["paper"] if on else P["tints"][i % 4]
            _arch(s, f"!!aga{i}", x, BASE - h + (60 if on else 0), w, h, col, shadow=True)
            z = 132 if on else min(110, small * 0.5)
            iy = BASE - h + (60 if on else 0) + (92 if on else 180)
            add_icon(s, f"!!agi{i}", ctx.icon(it.get("icon") or it["title"]), x + w / 2 - z / 2, iy, z, color=P["pen"], stroke=1.4)
            if on:
                th = _tall(it["title"], T["head"], tz, iw, 1.05)
                y = iy + z + 22
                _txt(s, f"!!agh{i}", it["title"], x + 90, y, iw, th + 6, tz, T["head"], P["ink"], 1.05, align="center")
                _txt(s, f"!!agb{i}", it.get("body", ""), x + 90, y + th + 14, iw, BASE + 46 - (y + th + 14), bz, T["body"], P["soft"], 1.3,
                     align="center")
            else:
                _txt(s, f"!!agc{i}", caps[i], x + 3, BASE + 14, small - 6, 90, cap, T["head"], T["text"], 1.1, align="center")
            x += w + G
        ctx.furniture(s, page=False)

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.3] * (n - 1), bg=T["bg"], first="fade", tag="arch-gallery")


@kit("retro-windows", "content", "items (3-5)",
     data="kicker?, title, items: [{title, body, url?, image?, icon?}] (3-5), palette?",
     source="Pinterest Y2K / retro-desktop look (own drawing)",
     summary="Old-school desktop windows with title bars: the active window opens large on the left and trades "
             "places with the small ones stacked on the right. Suits tech, web, media topics.")
def retro_windows(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    items = d["items"][:5]
    n = len(items)
    tz = _same([i["title"] for i in items], T["head"], 44, 640, 170, 1.05, 24)
    bz = _same([i.get("body") for i in items], T["body"], 24, 640, [450 - _tall(i["title"], T["head"], tz, 640, 1.05) for i in items], 1.35, 15)
    sh_ = (680 - 24 * (n - 2)) / (n - 1)
    sz = _same([i["title"] for i in items], T["head"], 23, 330, min(90, sh_ - 80), 1.1, 14)

    def draw(s, k):
        top = _head(s, T, "rw", d, size=46, h=96)
        top = max(top, 300)
        slot = 0
        for i, it in enumerate(items):
            on = i == k
            if on:
                x, y, w, h = 112, top, 1180, 980 - top
            else:
                hh = (980 - top - 24 * (n - 2)) / (n - 1)
                x, y, w, h = 1336, top + slot * (hh + 24), 472, hh
                slot += 1
            bar = 62 if on else 44
            col = P["tints"][i % 4]
            add_shape(s, f"!!rws{i}", "rect", x + 12, y + 12, w, h, fill=mix(T["bg"], "#000000", 0.45))
            add_shape(s, f"!!rwf{i}", "rect", x, y, w, h, fill=P["paper"], line=(P["ink"], 3, 1))
            add_shape(s, f"!!rwb{i}", "rect", x, y, w, bar, fill=col, line=(P["ink"], 3, 1))
            for j in range(3):
                q = 20 if on else 14
                add_shape(s, f"!!rwd{i}{j}", "circle", x + w - 34 - j * (q + 12), y + bar / 2 - q / 2, q, q,
                          fill=P["paper"] if j else P["strong"], line=(P["ink"], 2, 1))
            if on:
                _txt(s, f"!!rwu{i}", it.get("url") or "-".join(re.findall(r"[a-z0-9]+", it["title"].lower())[:4]) + ".html", x + 24, y + 6, w - 200, bar - 12,
                     15, T["mono"], P["ink"], 1.2, anchor="middle")
                m = Sheet(s, x, y, w, h)
                m.pic(ctx, f"!!rwp{i}", it.get("image"), 40, bar + 40, 360, h - bar - 80, P["tints"][(i + 1) % 4], P["pen"],
                      it.get("icon") or it["title"])
                th = _tall(it["title"], T["head"], tz, 640, 1.05)
                _txt(s, f"!!rwh{i}", it["title"], x + 450, y + bar + 48, 680, th + 8, tz, T["head"], P["ink"], 1.05)
                yy = y + bar + 48 + th + 22
                _txt(s, f"!!rwt{i}", it.get("body", ""), x + 450, yy, 670, y + h - 24 - yy, bz, T["body"], P["soft"], 1.35)
            else:
                z = min(64, h - bar - 24)
                add_icon(s, f"!!rwp{i}i", ctx.icon(it.get("icon") or it["title"]), x + 26, y + bar + (h - bar - z) / 2, z, color=P["pen"],
                         stroke=1.5)
                _txt(s, f"!!rwc{i}", it["title"], x + 114, y + bar + 4, 340, h - bar - 8, sz, T["head"], P["ink"], 1.1, anchor="middle")
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.3] * (n - 1), bg=_desk(ctx, "grid"), first="fade", tag="retro-windows")


@kit("ticket-stubs", "data", "2",
     data="kicker?, title, items: [{label (step/date/time), title, body?}] (3-5), palette?",
     source="Pinterest vintage-ticket look (own drawing)",
     summary="Steps or a schedule as perforated tickets that slide in from alternating sides and lock into a "
             "column: big stub label on the left, title and detail on the right.")
def ticket_stubs(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    items = d["items"][:5]
    n = len(items)

    def draw(s, k):
        top = max(300, _head(s, T, "ts", d, size=48, h=96))
        g = 20
        h = min(190, (985 - top - g * (n - 1)) / n)
        lz = _same([str(i.get("label", j + 1)) for j, i in enumerate(items)], T.get("display") or T["head"], 40, 280, h - 40, 1.0, 18)
        tz = _same([i["title"] for i in items], T["head"], 28, 500, h - 30, 1.1, 18)
        bz = _same([i.get("body") for i in items], T["body"], 22, 700, h - 28, 1.25, 15)
        for i, it in enumerate(items):
            x = 112 if k else 900 + i * 60            # first a fanned pile at the right, then the full column
            y = top + i * (h + g) if k else top + 60 + i * 74
            col = P["tints"][i % 4]
            R = 20
            c = x + 350                                  # notch column
            half = [(c + R * math.cos(a), y + R * math.sin(a)) for a in [math.pi * j / 10 for j in range(10, -1, -1)]]
            half2 = [(c + R * math.cos(a), y + h - R * math.sin(a)) for a in [math.pi * j / 10 for j in range(0, 11)]]
            p = add_path(s, f"!!tsp{i}", [(x, y)] + half + [(x + 1696, y), (x + 1696, y + h)] + half2 + [(x, y + h)], width=0,
                         closed=True, fill=col)
            _set_sp_effects(p._element.spPr, shadow=(10, 4, 0.18))
            for j in range(6):
                add_shape(s, f"!!tsd{i}{j}", "rect", c - 2, y + 28 + j * (h - 56) / 6 + 3, 4, (h - 56) / 12, fill=mix(col, P["ink"], 0.45))
            if not k:
                continue
            _txt(s, f"!!tsl{i}", str(it.get("label", i + 1)), x + 34, y + 10, 284, h - 20, lz, T.get("display") or T["head"], P["ink"],
                 1.0, anchor="middle", align="center")
            has = bool(it.get("body"))
            _txt(s, f"!!tst{i}", it["title"], x + 400, y + 10, 510 if has else 1240, h - 20, tz, T["head"], P["ink"], 1.1, anchor="middle")
            if has:
                _txt(s, f"!!tsb{i}", it["body"], x + 940, y + 10, 712, h - 20, bz, T["body"], P["ink"], 1.25, anchor="middle")
        ctx.furniture(s)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.4], bg=T["bg"], first="fade", tag="ticket-stubs")


@kit("receipt-roll", "data", "2",
     data="title, kicker?, body?, shop? (heading on the receipt), rows: [{label, value}] (3-7), total: {label, value}, palette?",
     source="Pinterest receipt look (own drawing)",
     summary="Numbers, costs or a recap printed as a long shop receipt: it feeds out of the slot, line by line, down "
             "to a bold total, with the takeaway headline beside it.")
def receipt_roll(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    rows = d["rows"][:7]
    n = len(rows)
    RX, RW, RY = 1120, 640, 96
    rh = min(82, 520 / n)
    full = 150 + n * rh + 190
    tsz, th = _hfit(T, d["title"], 66, 870, 330, 1.02, 34)
    bz, bh = _fit(d.get("body"), T["body"], 25, 840, 270, 1.4, 16)
    vz = _same([r["value"] for r in rows], T["mono"], 21, 200, rh - 8, 1.1, 14)
    lz = _same([r["label"] for r in rows], T["mono"], 19, 340, rh - 6, 1.1, 14)

    def draw(s, k):
        h = full if k else 170
        r = random.Random(3)
        m = 24
        add_shape(s, "!!rcp", "rect", RX, RY, RW, h, fill=P["paper"], shadow=(22, 10, 0.26))
        zig = [(RX, RY + h - 4), (RX + RW, RY + h - 4)] + [(RX + RW - RW * i / m, RY + h + (0 if i % 2 else 16)) for i in range(m + 1)]
        add_path(s, "!!rcz", zig, width=0, closed=True, fill=P["paper"])
        add_shape(s, "!!rcs", "pill", RX - 60, RY - 26, RW + 120, 40, fill=mix(T["bg"], T["text"], 0.22))
        _txt(s, "!!rch", (d.get("shop") or "Summary").upper(), RX + 40, RY + 44, RW - 80, 62,
             _fit((d.get("shop") or "Summary").upper(), T["head"], 28, RW - 80, 56, 1.0, 16)[0], T["head"], P["ink"], 1.0, align="center")
        if k:
            y = RY + 124
            for i, q in enumerate(rows):
                add_shape(s, f"!!rcd{i}", "rect", RX + 44, y + i * rh, RW - 88, 2, fill=mix(P["paper"], P["ink"], 0.2))
                _txt(s, f"!!rcl{i}", q["label"], RX + 44, y + i * rh + 2, 344, rh - 2, lz, T["mono"], P["ink"], 1.1, anchor="middle")
                _txt(s, f"!!rcv{i}", q["value"], RX + 392, y + i * rh + 2, 204, rh - 2, vz, T["mono"], P["ink"], 1.1, anchor="middle",
                     align="right")
            y += n * rh + 8
            add_shape(s, "!!rct", "rect", RX + 44, y, RW - 88, 92, fill=P["strong"])
            tot = d.get("total") or {"label": "Total", "value": str(n)}
            _txt(s, "!!rctl", tot["label"], RX + 66, y + 4, 280, 84, _fit(tot["label"], T["head"], 25, 280, 76, 1.05, 15)[0], T["head"], P["on"],
                 1.05, anchor="middle")
            _txt(s, "!!rctv", tot["value"], RX + 350, y + 4, 226, 84, _fit(tot["value"], T["head"], 34, 226, 76, 1.0, 16)[0], T["head"], P["on"],
                 1.0, anchor="middle", align="right")
            bx = RX + 44
            for j in range(34):
                bw = r.choice([4, 6, 10, 12])
                if bx + bw > RX + RW - 44:
                    break
                add_shape(s, f"!!rcb{j}", "rect", bx, y + 112, bw, 44, fill=P["ink"])
                bx += bw + r.choice([4, 7, 9])
        tot_h = th + (bh + 34 if d.get("body") else 0) + 56
        y = 540 - tot_h / 2
        label(s, "!!rck", d.get("kicker", "The bill"), 112, y, T, w=860, color=T["accent"], size=15)
        headline(s, "!!rcq", d["title"], 112, y + 56, 880, th + 8, T, size=tsz, line_spacing=1.02, fit=False)
        if d.get("body"):
            _txt(s, "!!rcx", d["body"], 112, y + 56 + th + 34, 850, bh + 6, bz, T["body"], T["muted"], 1.4)
        ctx.furniture(s)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.6], bg=T["bg"], first="fade", tag="receipt-roll")


@kit("color-blocks", "data", "items (2-4)",
     data="items: [{stat, title, body?}] (2-4), kicker?, palette?",
     source="Pinterest colour-block poster look (own drawing)",
     summary="Full-bleed colour blocks, one per number: the current block swells to most of the slide with a giant "
             "figure and its meaning, the others wait as slim columns.")
def color_blocks(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    items = d["items"][:4]
    n = len(items)
    f = T.get("display") or T["head"]
    BIG = 1180 if n > 1 else 1920
    small = (1920 - BIG) / max(1, n - 1)
    big = _same([i["stat"] for i in items], f, 230, BIG - 230, 440, 1.0, 60)
    lit = _same([i["stat"] for i in items], f, 60, small - 50, 130, 1.0, 20)
    tz = _same([i["title"] for i in items], T["head"], 46, BIG - 240, 116, 1.05, 26)
    bz = _same([i.get("body") for i in items], T["body"], 26, BIG - 330, 190, 1.35, 16)
    cz = _same([i["title"] for i in items], T["head"], 21, small - 50, 150, 1.12, 13)
    cols = [P["strong"], P["tints"][0], P["tints"][2], P["tints"][1]]

    def draw(s, k):
        x = 0
        for i, it in enumerate(items):
            on = i == k
            w = BIG if on else small
            ink = P["on"] if i == 0 else P["ink"]
            add_shape(s, f"!!cbk{i}", "rect", x, 0, w + 1, 1080, fill=cols[i])
            if on:
                th = _tall(it["title"], T["head"], tz, BIG - 240, 1.05)
                bh = _tall(it.get("body"), T["body"], bz, BIG - 330, 1.35) if it.get("body") else 0
                y = 990 - bh
                if bh:
                    _txt(s, f"!!cbb{i}", it["body"], x + 112, y, BIG - 320, bh + 8, bz, T["body"], ink, 1.35)
                y -= th + 24
                _txt(s, f"!!cbt{i}", it["title"], x + 112, y, BIG - 230, th + 8, tz, T["head"], ink, 1.05)
                sh_ = big * 2
                _txt(s, f"!!cbs{i}", it["stat"], x + 106, min(y - sh_ - 6, 300), BIG - 200, sh_ + 6, big, f, ink, 1.0)
                label(s, "!!cbq", d.get("kicker") or f"{i + 1} / {n}", x + 112, 110, T, w=BIG - 240, color=ink, size=15)
            else:
                _txt(s, f"!!cbm{i}", it["stat"], x + 26, 110, small - 50, 130, lit, f, ink, 1.0)
                _txt(s, f"!!cbc{i}", it["title"], x + 26, 810, small - 50, 180, cz, T["head"], ink, 1.12, anchor="bottom")
            x += w

    return scene(ctx.prs, n, draw, durations=[1.0] + [1.3] * (n - 1), bg=T["bg"], first="fade", tag="color-blocks")


@kit("versus-paper", "content", "2",
     data="title, kicker?, left: {title, points [str] (2-5)}, right: {title, points [str] (2-5)}, verdict?, palette?",
     source="Pinterest torn-paper collage look (own drawing)",
     summary="Comparison: two ripped sheets meet behind a round VS sticker, then pull apart into two readable columns "
             "with a verdict strip taped across the bottom.")
def versus_paper(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    L, R = d["left"], d["right"]
    m = max(len(L["points"]), len(R["points"]))
    ver = d.get("verdict")
    bot = 880 if ver else 985

    def draw(s, k):
        top = max(300, _head(s, T, "vp", d, size=46, h=96))
        hz = _same([L["title"], R["title"]], T["head"], 40, 600, 100, 1.05, 24)
        hh = max(_tall(q["title"], T["head"], hz, 600, 1.05) for q in (L, R))
        y0 = top + 44 + hh + 24
        rh = min(120, (bot - 30 - y0) / m)
        pz = _same(L["points"] + R["points"], T["body"], 24, 640, rh - 10, 1.22, 15)
        for q, key, x, x0, col in ((L, "l", 112, 420, P["tints"][0]), (R, "r", 984, 700, P["tints"][1])):
            _torn(s, f"!!vp{key}", x if k else x0, top if k else top + 40, 824, (bot - top) if k else 560, col,
                  seed=21 if key == "l" else 22, edges="tblr", rot=0 if k else (-5 if key == "l" else 5))
            if k:
                _txt(s, f"!!vph{key}", q["title"], x + 64, top + 44, 640, hh + 6, hz, T["head"], P["ink"], 1.05)
                for j, t in enumerate(q["points"][:5]):
                    yy = y0 + j * rh
                    if key == "l":
                        add_shape(s, f"!!vpd{key}{j}", "circle", x + 64, yy + rh / 2 - 9, 18, 18, fill=P["pen"])
                    else:
                        add_shape(s, f"!!vpd{key}{j}", "diamond", x + 62, yy + rh / 2 - 12, 24, 24, fill=P["pen"])
                    _txt(s, f"!!vpt{key}{j}", t, x + 108, yy, 660, rh, pz, T["body"], P["ink"], 1.22, anchor="middle")
        c = 300 if k == 0 else 118
        cy = top + 320 if k == 0 else top + 60
        add_shape(s, "!!vpc", "circle", 960 - c / 2, cy - c / 2, c, c, fill=P["strong"], shadow=SH)
        _txt(s, "!!vpv" + ("" if k == 0 else "s"), "VS", 960 - c / 2, cy - c / 2, c, c, 82 if k == 0 else 30, T.get("display") or T["head"], P["on"], 1.0,
             anchor="middle", align="center")
        if ver:
            st = Sheet(s, 300, 908 if k else 1130, 1320, 92, -0.6)
            st.shape("!!vpx", fill=P["tints"][2], shadow=(10, 4, 0.18))
            st.text("!!vpy", ver, 40, 6, 1240, 80, _fit(ver, HAND, 36, 1230, 76, 1.0, 22)[0], HAND, P["ink"], 1.0, bold=True, anchor="middle",
                    align="center")
        ctx.furniture(s)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.4], bg=_desk(ctx, "plain"), first="fade", tag="versus-paper")


@kit("pin-board", "content", "2",
     data="title, kicker?, items: [{title, body?, image?, icon?, stat?}] (4-6), palette?",
     source="Pinterest home-feed masonry look (own drawing)",
     summary="A masonry board of rounded pins in different heights: the feed scrolls up and settles, the title card "
             "being the first pin. Good for examples, tools, features, a moodboard.")
def pin_board(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    items = d["items"][:6]
    n = len(items)
    G = 28
    cols = 4 if n > 4 else 3
    cw = (1696 - G * (cols - 1)) / cols
    # which pins live in which column (title card heads column 0)
    colmap = {4: [[0], [1, 2], [3]], 5: [[0], [1, 2], [3], [4]], 6: [[0], [1, 2], [3], [4, 5]]}.get(n, [[i] for i in range(n)])
    share = {4: [[1], [.56, .44], [1]], 5: [[1], [.44, .56], [1], [1]], 6: [[1], [.56, .44], [1], [.42, .58]]}.get(n)
    Y0, HH = 128, 850
    TH = 330
    geo = {}
    for c, ids in enumerate(colmap):
        y, room = Y0, HH
        if c == 0:
            y, room = Y0 + TH + G, HH - TH - G
        room -= G * (len(ids) - 1)
        for j, i in enumerate(ids):
            h = room * (share[c][j] if share else 1 / len(ids))
            geo[i] = (112 + c * (cw + G), y, cw, h)
            y += h + G
    iw = cw - 64
    tz = _same([i["title"] for i in items], T["head"], 28, iw, 110, 1.08, 18)
    ths = [_tall(i["title"], T["head"], tz, iw, 1.08) for i in items]
    # the picture gives way to the words, never the other way round
    bzs = _same([i.get("body") for i in items], T["body"], 21, iw, [geo[j][3] - 60 - ths[j] - (0 if geo[j][3] < 420 else 150) for j in range(n)],
                1.28, 14)

    def draw(s, k):
        off = [0, 420, 760, 520]
        add_shape(s, "!!pbt", "round", 112, Y0, cw, TH, radius=34, fill=P["strong"])
        zz, tth = _hfit(T, d["title"], 46, cw - 76, TH - (120 if d.get("kicker") else 70), 1.02, 17)
        if d.get("kicker"):
            label(s, "!!pbk", d["kicker"], 148, Y0 + 32, T, w=cw - 72, color=P["on"], size=13)
        headline(s, "!!pbh", d["title"], 148, Y0 + TH - 36 - tth, cw - 66, tth + 6, T, size=zz, color=P["on"], line_spacing=1.02, fit=False,
                 accent="serif")
        for i, it in enumerate(items):
            x, y, w, h = geo[i]
            c = next(c for c, ids in enumerate(colmap) if i in ids)
            y += 0 if k else off[c] + (260 if c == 0 else 0)
            tint = P["tints"][i % 4]
            bh = _tall(it["body"], T["body"], bzs, iw, 1.28) if it.get("body") else 0
            words = ths[i] + (bh + 12 if bh else 0) + 56
            add_shape(s, f"!!pbc{i}", "round", x, y, w, h, radius=34, fill=P["paper"] if h - words > 130 else tint, shadow=(12, 5, 0.16))
            ph = h - words - 16
            if ph > 110:
                m = Sheet(s, x, y, w, h)
                if it.get("stat") and not ctx.img(it.get("image")):
                    m.shape(f"!!pbp{i}", "round", 16, 16, w - 32, ph, fill=tint, radius=24)
                    q = _fit(it["stat"], T.get("display") or T["head"], 90, w - 90, ph - 30, 1.0, 26)[0]
                    m.text(f"!!pbs{i}", it["stat"], 40, 16, w - 80, ph, q, T.get("display") or T["head"], P["ink"], 1.0, anchor="middle", align="center")
                else:
                    m.pic(ctx, f"!!pbp{i}", it.get("image"), 16, 16, w - 32, ph, tint, P["pen"], it.get("icon") or it["title"], 24)
            ty = y + h - words + 26 if ph > 110 else y + (h - words) / 2 + 28
            _txt(s, f"!!pbn{i}", it["title"], x + 32, ty, iw + 4, ths[i] + 6, tz, T["head"], P["ink"], 1.08)
            if bh:
                _txt(s, f"!!pbb{i}", it["body"], x + 32, ty + ths[i] + 12, iw + 4, bh + 6, bzs, T["body"], P["soft"] if ph > 110 else P["ink"], 1.28)
        ctx.furniture(s, page=bool(k))

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.5], bg=T["bg"], first="fade", tag="pin-board")


@kit("highlight-table", "data", "focus rows (1-4)",
     data="title, kicker?, head: [str] (2-4), rows: [[str]] (2-6), widths? [n], focus: [row index] (1-4), notes_line? [str] per focus, palette?",
     source="Pinterest study-notes look (own drawing)",
     summary="A clean table on ruled paper: a marker-pen stripe sweeps from row to row, so the audience knows which line "
             "is being explained; an optional handwritten remark changes with it.")
def highlight_table(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    head, rows = d["head"][:4], [r[:4] for r in d["rows"][:6]]
    focus = (d.get("focus") or [0])[:4]
    rem = d.get("notes_line") or []
    wts = d.get("widths") or [1] * len(head)
    tot = sum(wts[:len(head)])
    inner = 1696 - 96

    def draw(s, k):
        top = max(296, _head(s, T, "ht", d, size=46, h=96))
        bot = 890 if rem else 985
        _torn(s, "!!htp", 112, top, 1696, bot - top, P["paper"], seed=31, edges="b", amp=9)
        hh = 74
        rh = (bot - top - hh - 46) / len(rows)
        cw = [inner * w / tot for w in wts[:len(head)]]
        z = min(_same([r[c] for r in rows], T["head"] if c == 0 else T["body"], 24, cw[c] - 40, rh - 10, 1.18, 14) for c in range(len(head)))
        fr = focus[k]
        add_shape(s, "!!hth", "rect", 112, top, 1696, hh, fill=P["strong"])
        add_shape(s, "!!htm", "rect", 136, top + hh + 14 + fr * rh + 5, 1648, rh - 10, fill=P["tints"][2])
        x = 160
        for c, t in enumerate(head):
            _txt(s, f"!!htc{c}", t, x, top + 4, cw[c] - 30, hh - 8, _fit(t, T["head"], 22, cw[c] - 40, hh - 12, 1.0, 14)[0], T["head"], P["on"], 1.0,
                 anchor="middle")
            for r, row in enumerate(rows):
                _txt(s, f"!!htx{r}_{c}", row[c], x, top + hh + 14 + r * rh, cw[c] - 30, rh, z, T["head"] if c == 0 else T["body"],
                     P["ink"] if (r == fr or c == 0) else P["soft"], 1.18, anchor="middle")
            x += cw[c]
        for r in range(1, len(rows)):
            add_shape(s, f"!!htl{r}", "rect", 160, top + hh + 13 + r * rh, 1600, 2, fill=mix(P["paper"], P["ink"], 0.14))
        if k < len(rem):
            _txt(s, f"!!htr{k}", rem[k], 190, 908, 1500, 84, _fit(rem[k], HAND, 36, 1490, 80, 1.0, 24)[0], HAND, T["accent"], 1.0, bold=True,
                 anchor="middle")
            _spark(s, "!!hts", 146, 950, 24, T["accent"])
        ctx.furniture(s)

    return scene(ctx.prs, len(focus), draw, durations=[1.0] + [1.1] * (len(focus) - 1), bg=T["bg"], first="fade", tag="highlight-table")


@kit("envelope-letter", "closing", "2",
     data="word (e.g. Thank you), sub?, to? (line on the closed envelope), contacts? [str] (0-3), palette?",
     source="Pinterest stationery look (own drawing)",
     summary="Closing: a sealed envelope addressed to the audience opens and the letter rises out of it with the "
             "sign-off, so the last slide is an object, not a credits list.")
def envelope_letter(ctx, d, variant="A"):
    T = ctx.T
    P = _pal(ctx, d)
    sz, th = _hfit(T, d["word"], 104, 980, 260, 1.0, 44)
    ssz, sh_ = _fit(d.get("sub"), HAND, 40, 960, 110, 1.05, 24)
    con = (d.get("contacts") or [])[:3]
    X, WW = 330, 1260

    def draw(s, k):
        y, h = (230, 640) if k == 0 else (700, 640)
        body_ = P["tints"][0]
        dark = mix(body_, P["ink"], 0.14)
        add_shape(s, "!!evb", "rect", X, y, WW, h, fill=dark, shadow=(26, 12, 0.26))
        # flap behind the letter when open, folded down over the pocket when closed
        if k:
            add_path(s, "!!evo", [(X, y), (X + WW / 2, y - 330), (X + WW, y)], width=0, closed=True, fill=mix(body_, P["ink"], 0.22))
        ly, lh = (y + 60, 500) if k == 0 else (110, 950)
        add_shape(s, "!!evl", "rect", X + 70, ly, WW - 140, lh, fill=P["paper"], shadow=(14, 5, 0.2))
        if k:
            tot = th + (sh_ + 30 if d.get("sub") else 0) + 40
            yy = 390 - tot / 2
            headline(s, "!!evw", d["word"], X + 130, yy, WW - 260, th + 10, T, size=sz, color=P["ink"], align="center", line_spacing=1.0, fit=False, accent="serif")
            _squiggle(s, "!!evq", 960 - 130, yy + th + 22, 260, P["pen"])
            if d.get("sub"):
                _txt(s, "!!evs", d["sub"], X + 140, yy + th + 48, WW - 280, sh_ + 6, ssz, HAND, P["ink"], 1.05, bold=True, align="center")
        mid = y + h * 0.50
        for key, pts, f in (("p", [(X, y), (X + WW / 2, mid), (X + WW, y), (X + WW, y + h), (X, y + h)], body_),):
            p = add_path(s, f"!!ev{key}", pts, width=0, closed=True, fill=f)
            _set_sp_effects(p._element.spPr, shadow=(8, -2, 0.14))
        if k == 0:
            p = add_path(s, "!!evf", [(X, y), (X + WW / 2, y + 390), (X + WW, y)], width=0, closed=True, fill=mix(body_, "#FFFFFF", 0.25))
            _set_sp_effects(p._element.spPr, shadow=(12, 5, 0.2))
            add_shape(s, "!!evz", "circle", 960 - 66, y + 318, 132, 132, fill=P["strong"], shadow=(8, 3, 0.25))
            add_icon(s, "!!evi", "heart", 960 - 32, y + 354, 64, color=P["on"], stroke=1.8)
            to = d.get("to", "To our audience")
            _txt(s, "!!evt", to, X + 130, y + 500, WW - 260, 90, _fit(to, HAND, 46, WW - 270, 84, 1.0, 26)[0], HAND, P["ink"], 1.0, bold=True, align="center",
                 anchor="middle")
        elif con:
            w = (WW - 120) / len(con)
            q = _same(con, T["mono"], 17, w - 24, 60, 1.2, 12)
            for i, c in enumerate(con):
                _txt(s, f"!!evc{i}", c, X + 60 + i * w, 1000, w, 64, q, T["mono"], P["ink"], 1.2, align="center")
        _spark(s, "!!evx", 1700 if k else 1660, 210 if k else 190, 54, T["accent"], rot=0 if k == 0 else 90)
        _spark(s, "!!evy", 220 if k else 250, 780 if k else 900, 34, P["tints"][2], rot=0 if k == 0 else 90)

    return scene(ctx.prs, 2, draw, durations=[1.0, 1.7], bg=_desk(ctx, "gingham"), first="fade", tag="envelope-letter")
