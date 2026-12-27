"""
morphkit — build cinematic, Morph-driven PowerPoint decks with python-pptx.

Coordinates are in PIXELS on a 1920 x 1080 canvas (16:9). Font sizes are in pt.
(1 px = 0.5 pt on this canvas, so a 160 px tall line of text is ~ 80 pt.)

Core idea: every slide is a KEYFRAME. The same element carries the same
NAME on every keyframe; PowerPoint's Morph transition then animates position,
size, rotation, colour and transparency between keyframes.

Quick start
-----------
    import sys; sys.path.insert(0, "<skill>/scripts")
    from morphkit import *

    prs = new_deck(theme=PRESETS["midnight"])
    T = PRESETS["midnight"]

    def draw(s, k):                      # k = keyframe index
        add_image(s, "!!bg", "bg.png", 0, 0, 1920, 1080) if k == 0 else \
        add_image(s, "!!bg", "bg.png", -96, -54, 2112, 1188)   # slow push-in
        add_text(s, "!!title", "Hello", 160 if k else -1400, 420, 1200, 200,
                 size=110, font=T["head"], color=T["text"])

    scene(prs, 2, draw, dur=2.0)
    prs.save("out.pptx")

Everything returns the python-pptx shape so you can tweak further.
"""
from __future__ import annotations

import sys
import copy
import os
from typing import Callable, Iterable, Sequence

# Windows consoles/pipes default to cp1252: never crash on "→", "—" or Arabic in log lines.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(errors="replace")
        except Exception:
            pass


from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.util import Emu, Pt

# ---------------------------------------------------------------- constants
PX = 6350                      # EMU per px  (12192000 EMU / 1920 px)
W, H = 1920, 1080
OFF_L, OFF_R, OFF_T, OFF_B = -2200, 2300, -1300, 1400   # park positions off-canvas

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "p14": "http://schemas.microsoft.com/office/powerpoint/2010/main",
    "p159": "http://schemas.microsoft.com/office/powerpoint/2015/09/main",
}

SHAPES = {
    "rect": MSO_SHAPE.RECTANGLE,
    "round": MSO_SHAPE.ROUNDED_RECTANGLE,
    "circle": MSO_SHAPE.OVAL,
    "oval": MSO_SHAPE.OVAL,
    "pill": MSO_SHAPE.ROUNDED_RECTANGLE,
    "para": MSO_SHAPE.PARALLELOGRAM,
    "tri": MSO_SHAPE.ISOSCELES_TRIANGLE,
    "arc": MSO_SHAPE.BLOCK_ARC,
    "arch": MSO_SHAPE.ROUND_2_SAME_RECTANGLE,
    "pie": MSO_SHAPE.PIE,
    "chord": MSO_SHAPE.CHORD,
    "donut": MSO_SHAPE.DONUT,
    "hex": MSO_SHAPE.HEXAGON,
    "diamond": MSO_SHAPE.DIAMOND,
    "chevron": MSO_SHAPE.CHEVRON,
    "line_h": MSO_SHAPE.RECTANGLE,
}

# ---------------------------------------------------------------- presets
# Every preset is a complete DESIGN SYSTEM, not just colours.
#   bg / surface / line : canvas, card fill, hairline colour (lines are used at low alpha)
#   text / muted        : primary + secondary ink
#   accent / accent2    : ONE vivid accent (use on <5 % of the slide) + a quiet secondary
#   on_accent           : ink colour on top of the accent
#   head / head_b       : heading typeface (normal / bold-face family name)
#   body / mono / serif : body text, small technical labels, accent italic words
#   track               : heading letter-spacing in % of size (negative = tighter = modern)
# Fonts ship in <skill>/assets/fonts (static TTFs, OFL licence) — `python3 fonts.py install` for
# previews, `python3 fonts.py pack deck.pptx Fonts.zip` to hand them to the user.
PRESETS = {
    # Vercel/Linear-style near-black + acid lime. Tech, product, startups. DEFAULT.
    "noir": dict(bg="#0B0B0C", surface="#161618", line="#FFFFFF", text="#F4F4F2", muted="#8C8C90",
                 accent="#D7FF3A", accent2="#FFFFFF", on_accent="#0B0B0C", dark=True,
                 head="Geist SemiBold", head_b="Geist", body="Geist", mono="Geist Mono",
                 serif="Instrument Serif", light="Geist Light", track=-3.0),
    # Warm editorial ivory, serif headlines, vermilion accent. Brands, culture, strategy, education.
    "ivory": dict(bg="#F3F0E8", surface="#FFFFFF", line="#141413", text="#141413", muted="#696660",
                  accent="#C73E18", accent2="#141413", on_accent="#FFFFFF", dark=False,
                  head="Instrument Serif", head_b="Instrument Serif", body="Inter Tight",
                  mono="Geist Mono", serif="Instrument Serif", light="Inter Tight Light", track=-1.5),
    # Deep ink + ultraviolet/cyan aurora. AI, data, futuristic launches.
    "ultraviolet": dict(bg="#07060B", surface="#12101A", line="#FFFFFF", text="#F3F1FA",
                        muted="#8E8AA3", accent="#775CD9", accent2="#3DDCFF", on_accent="#FFFFFF",
                        dark=True, head="Inter Tight SemiBold", head_b="Inter Tight", body="Inter Tight",
                        mono="Geist Mono", serif="Instrument Serif", light="Inter Tight Light", track=-3.0),
    # Swiss modern: paper white, black type, Klein blue. Reports, finance, consulting, research.
    "klein": dict(bg="#FAFAF8", surface="#FFFFFF", line="#0A0A0A", text="#0A0A0A", muted="#6B6B6B",
                  accent="#1F3BFF", accent2="#0A0A0A", on_accent="#FFFFFF", dark=False,
                  head="Inter Tight SemiBold", head_b="Inter Tight", body="Inter Tight",
                  mono="Geist Mono", serif="Instrument Serif", light="Inter Tight Light", track=-3.5),
    # Warm premium dark green + sand. Sustainability, hospitality, luxury, real estate.
    "forest": dict(bg="#0F1411", surface="#18201B", line="#FFFFFF", text="#ECE8DD", muted="#8F978C",
                   accent="#E3CFA4", accent2="#9DBF8A", on_accent="#0F1411", dark=True,
                   head="Bricolage Grotesque SemiBold", head_b="Bricolage Grotesque", body="Inter Tight",
                   mono="Geist Mono", serif="Instrument Serif", light="Inter Tight Light", track=-2.5),
    # Deep emerald + warm gold, elegant serif. Heritage, religion, history, culture, ceremonies.
    "emerald": dict(bg="#0A1411", surface="#13201A", line="#FFFFFF", text="#F1EDE2", muted="#8F9A90",
                    accent="#D9B26A", accent2="#6FAF8E", on_accent="#0A1411", dark=True,
                    head="Instrument Serif", head_b="Instrument Serif", body="Inter Tight",
                    mono="Geist Mono", serif="Instrument Serif", light="Inter Tight Light", track=-1.0),
}
for _t in PRESETS.values():           # compatibility aliases used by older build scripts
    _t.setdefault("bg2", _t["surface"]); _t.setdefault("panel", _t["surface"])
DEFAULT_PRESET = "noir"
SAFE_FONTS = {"head": "Segoe UI Semibold", "head_b": "Segoe UI", "body": "Segoe UI", "mono": "Consolas",
              "serif": "Georgia", "light": "Segoe UI Light"}   # only if fonts cannot be installed


# ---------------------------------------------------------------- helpers
def E(v: float) -> Emu:
    return Emu(int(round(v * PX)))


def _hex(c: str) -> str:
    c = c.lstrip("#").upper()
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return c


def _el(tag: str, **attrs) -> etree._Element:
    pfx, local = tag.split(":")
    el = etree.Element("{%s}%s" % (NS[pfx], local))
    for k, v in attrs.items():
        el.set(k, str(v))
    return el


def _sub(parent, tag, **attrs):
    el = _el(tag, **attrs)
    parent.append(el)
    return el


def _color_el(color: str, alpha: float | None = None) -> etree._Element:
    """<a:srgbClr val=..><a:alpha/></a:srgbClr>; alpha 0..1 (1 = opaque)."""
    c = _el("a:srgbClr", val=_hex(color))
    if alpha is not None and alpha < 1:
        _sub(c, "a:alpha", val=int(max(0, alpha) * 100000))
    return c


def _fill_el(fill) -> etree._Element | None:
    """
    fill may be:
      None                         -> noFill
      "#hex"                       -> solid
      ("#hex", alpha)              -> solid with alpha (0..1)
      {"linear": angle_deg, "stops": [(pos0..1, "#hex", alpha?), ...]}
      {"radial": True, "stops": [...]}   (centre -> edge)
    """
    if fill is None:
        return _el("a:noFill")
    if isinstance(fill, str):
        f = _el("a:solidFill"); f.append(_color_el(fill)); return f
    if isinstance(fill, tuple):
        f = _el("a:solidFill"); f.append(_color_el(fill[0], fill[1])); return f
    if isinstance(fill, dict):
        g = _el("a:gradFill", rotWithShape="1")
        gs = _sub(g, "a:gsLst")
        for st in fill["stops"]:
            pos, col = st[0], st[1]
            a = st[2] if len(st) > 2 else None
            s = _sub(gs, "a:gs", pos=int(pos * 100000))
            s.append(_color_el(col, a))
        if fill.get("radial"):
            p = _sub(g, "a:path", path="circle")
            _sub(p, "a:fillToRect", l=50000, t=50000, r=50000, b=50000)
        else:
            ang = fill.get("linear", 90)
            _sub(g, "a:lin", ang=int((ang % 360) * 60000), scaled="0")
        return g
    raise ValueError(f"bad fill {fill!r}")


_FILL_TAGS = {qn("a:noFill"), qn("a:solidFill"), qn("a:gradFill"), qn("a:blipFill"),
              qn("a:pattFill"), qn("a:grpFill")}


def _set_sp_fill(spPr, fill):
    for ch in list(spPr):
        if ch.tag in _FILL_TAGS:
            spPr.remove(ch)
    el = _fill_el(fill)
    # insert after geometry
    idx = 0
    for i, ch in enumerate(spPr):
        if ch.tag in (qn("a:xfrm"), qn("a:custGeom"), qn("a:prstGeom")):
            idx = i + 1
    spPr.insert(idx, el)


def _set_sp_line(spPr, line):
    """line: None | "#hex" | ("#hex", width_px) | ("#hex", width_px, alpha)"""
    for ch in spPr.findall(qn("a:ln")):
        spPr.remove(ch)
    ln = _el("a:ln")
    if line is None:
        _sub(ln, "a:noFill")
    else:
        if isinstance(line, str):
            line = (line, 2)
        col, wpx = line[0], line[1]
        alpha = line[2] if len(line) > 2 else None
        ln.set("w", str(int(wpx * PX)))
        ln.set("cap", "rnd")
        f = _sub(ln, "a:solidFill"); f.append(_color_el(col, alpha))
        _sub(ln, "a:round")
    # ln goes right after the fill
    idx = 0
    for i, ch in enumerate(spPr):
        if ch.tag in _FILL_TAGS or ch.tag in (qn("a:xfrm"), qn("a:prstGeom"), qn("a:custGeom")):
            idx = i + 1
    spPr.insert(idx, ln)
    return ln


def _effects_el(glow=None, shadow=None, soft=None, blur=None):
    """glow=("#hex", radius_px, alpha) shadow=(blur_px, dist_px, alpha[, "#hex"]) soft=radius_px"""
    if not any([glow, shadow, soft, blur]):
        return None
    eff = _el("a:effectLst")
    if blur:
        _sub(eff, "a:blur", rad=int(blur * PX), grow="0")
    if glow:
        col, rad = glow[0], glow[1]
        a = glow[2] if len(glow) > 2 else 0.6
        g = _sub(eff, "a:glow", rad=int(rad * PX)); g.append(_color_el(col, a))
    if shadow:
        b, d = shadow[0], shadow[1]
        a = shadow[2] if len(shadow) > 2 else 0.35
        col = shadow[3] if len(shadow) > 3 else "#000000"
        s = _sub(eff, "a:outerShdw", blurRad=int(b * PX), dist=int(d * PX),
                 dir="5400000", algn="t", rotWithShape="0")
        s.append(_color_el(col, a))
    if soft:
        _sub(eff, "a:softEdge", rad=int(soft * PX))
    return eff


def _set_sp_effects(spPr, **kw):
    for ch in spPr.findall(qn("a:effectLst")):
        spPr.remove(ch)
    eff = _effects_el(**kw)
    if eff is None:
        return
    idx = 0
    for i, ch in enumerate(spPr):
        if ch.tag in _FILL_TAGS or ch.tag in (qn("a:xfrm"), qn("a:prstGeom"),
                                              qn("a:custGeom"), qn("a:ln")):
            idx = i + 1
    spPr.insert(idx, eff)


def _strip_style(shape):
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)


# ---------------------------------------------------------------- deck / slides
def new_deck(theme: dict | None = None) -> Presentation:
    prs = Presentation()
    prs.slide_width, prs.slide_height = E(W), E(H)
    if theme:
        set_theme(prs, theme)
    return prs


def set_theme(prs, t: dict):
    """Write fonts + colours into the theme so the deck behaves like a real template."""
    theme_part = prs.slide_master.part.part_related_by(RT.THEME)
    root = etree.fromstring(theme_part.blob)
    a = NS["a"]
    cs = root.find(".//{%s}clrScheme" % a)
    mapping = {"dk1": t.get("bg") if _is_dark(t) else t.get("text"),
               "lt1": t.get("text") if _is_dark(t) else t.get("bg"),
               "dk2": t.get("surface", t.get("bg2")) if _is_dark(t) else t.get("muted"),
               "lt2": t.get("muted") if _is_dark(t) else t.get("surface", t.get("bg2")),
               "accent1": t.get("accent"), "accent2": t.get("accent2")}
    if cs is not None:
        cs.set("name", "Morph Cinematic")
        for key, col in mapping.items():
            if not col:
                continue
            node = cs.find("{%s}%s" % (a, key))
            if node is None:
                continue
            for ch in list(node):
                node.remove(ch)
            node.append(_el("a:srgbClr", val=_hex(col)))
    for tag, font in (("majorFont", t.get("head_b", t.get("head"))), ("minorFont", t.get("body"))):
        node = root.find(".//{%s}%s/{%s}latin" % (a, tag, a))
        if node is not None and font:
            node.set("typeface", font)
    theme_part._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def _is_dark(t):
    c = _hex(t.get("bg", "#000000"))
    r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    return (0.299 * r + 0.587 * g + 0.114 * b) < 128


def blank_slide(prs, bg="#000000"):
    """New slide on the Blank layout. bg: '#hex' | gradient dict | image path."""
    layout = prs.slide_layouts[6]
    s = prs.slides.add_slide(layout)
    if isinstance(bg, str) and os.path.isfile(bg):
        set_bg_image(s, bg)
    elif bg is not None:
        set_bg(s, bg)
    return s


def set_bg(slide, fill):
    cSld = slide._element.find(qn("p:cSld"))
    old = cSld.find(qn("p:bg"))
    if old is not None:
        cSld.remove(old)
    bg = _el("p:bg"); bgPr = _sub(bg, "p:bgPr")
    bgPr.append(_fill_el(fill)); _sub(bgPr, "a:effectLst")
    cSld.insert(0, bg)


def set_bg_image(slide, path):
    """Picture as the slide BACKGROUND (needed for the glass trick: shapes with
    use_bg_fill show this picture). Use a blurred copy for frosted glass."""
    _, rId = slide.part.get_or_add_image_part(path)
    cSld = slide._element.find(qn("p:cSld"))
    old = cSld.find(qn("p:bg"))
    if old is not None:
        cSld.remove(old)
    bg = _el("p:bg"); bgPr = _sub(bg, "p:bgPr")
    bf = _sub(bgPr, "a:blipFill", dpi="0", rotWithShape="1")
    blip = _sub(bf, "a:blip"); blip.set(qn("r:embed"), rId)
    _sub(bf, "a:srcRect"); st = _sub(bf, "a:stretch"); _sub(st, "a:fillRect")
    _sub(bgPr, "a:effectLst")
    cSld.insert(0, bg)


# ---------------------------------------------------------------- transitions
def _clear_transition(sld):
    ac_tag = "{%s}AlternateContent" % NS["mc"]
    for ch in list(sld):
        if ch.tag == qn("p:transition"):
            sld.remove(ch)
        elif ch.tag == ac_tag and ch.find(".//" + qn("p:transition")) is not None:
            sld.remove(ch)


def _insert_transition(sld, el):
    # order: cSld, clrMapOvr, transition, timing, extLst
    idx = len(sld)
    for i, ch in enumerate(sld):
        if ch.tag in (qn("p:timing"), qn("p:extLst")):
            idx = i
            break
    sld.insert(idx, el)


def set_morph(slide, dur: float = 1.5, option: str = "byObject", advance_after: float | None = None):
    """Morph INTO this slide. option: byObject | byWord | byChar."""
    sld = slide._element
    _clear_transition(sld)
    ac = etree.Element("{%s}AlternateContent" % NS["mc"], nsmap={"mc": NS["mc"]})
    ch = etree.SubElement(ac, "{%s}Choice" % NS["mc"],
                          nsmap={"p159": NS["p159"], "p14": NS["p14"]})
    ch.set("Requires", "p159")
    tr = etree.SubElement(ch, qn("p:transition"))
    tr.set("spd", "slow")
    tr.set("{%s}dur" % NS["p14"], str(int(dur * 1000)))
    if advance_after is not None:
        tr.set("advTm", str(int(advance_after * 1000)))
    m = etree.SubElement(tr, "{%s}morph" % NS["p159"])
    m.set("option", option)
    fb = _sub(ac, "mc:Fallback")
    tr2 = _sub(fb, "p:transition", spd="slow")
    if advance_after is not None:
        tr2.set("advTm", str(int(advance_after * 1000)))
    _sub(tr2, "p:fade")
    _insert_transition(sld, ac)


def set_fade(slide, dur: float = 0.7, advance_after: float | None = None):
    sld = slide._element
    _clear_transition(sld)
    tr = etree.Element(qn("p:transition"), nsmap={"p14": NS["p14"]})
    tr.set("spd", "med")
    tr.set("{%s}dur" % NS["p14"], str(int(dur * 1000)))
    if advance_after is not None:
        tr.set("advTm", str(int(advance_after * 1000)))
    _sub(tr, "p:fade")
    _insert_transition(sld, tr)


# ---------------------------------------------------------------- shapes
def _place(shape, name, rot=0):
    shape.name = name
    if rot:
        shape.rotation = rot
    return shape


def add_shape(slide, name, kind, x, y, w, h, fill="#FFFFFF", line=None, rot=0,
              radius: float | None = None, glow=None, shadow=None, soft=None,
              flip_h=False, adj: Sequence[float] | None = None):
    """kind: rect|round|pill|circle|para|tri|arc|pie|chord|donut|hex|diamond|chevron
    radius: corner radius in px for round/pill.  adj: raw shape adjustments."""
    shp = slide.shapes.add_shape(SHAPES[kind], E(x), E(y), E(w), E(h))
    _strip_style(shp)
    if kind == "pill":
        shp.adjustments[0] = 0.5
    elif kind == "round" and radius is not None:
        shp.adjustments[0] = min(0.5, radius / max(1, min(w, h)))
    if adj:
        for i, v in enumerate(adj):
            shp.adjustments[i] = v
    spPr = shp._element.spPr
    _set_sp_fill(spPr, fill)
    _set_sp_line(spPr, line)
    _set_sp_effects(spPr, glow=glow, shadow=shadow, soft=soft)
    if flip_h:
        spPr.find(qn("a:xfrm")).set("flipH", "1")
    shp.text_frame.text = ""
    return _place(shp, name, rot)


def add_glass(slide, name, kind, x, y, w, h, line=("#FFFFFF", 1.5, 0.35), radius=None,
              shadow=(40, 12, 0.35), tint=None):
    """Frosted-glass panel: the shape is filled with the SLIDE BACKGROUND
    (set a blurred picture with set_bg_image / blank_slide(bg=path)).
    Optional tint=("#FFFFFF", 0.08) adds a thin colour veil on top (second shape)."""
    shp = add_shape(slide, name, kind, x, y, w, h, fill=None, line=line,
                    radius=radius, shadow=shadow)
    spPr = shp._element.spPr
    for ch in list(spPr):
        if ch.tag in _FILL_TAGS:
            spPr.remove(ch)
    shp._element.set("useBgFill", "1")
    if tint:
        add_shape(slide, name + " tint", kind, x, y, w, h, fill=tint, line=None, radius=radius)
    return shp


def add_text(slide, name, text, x, y, w, h, size=24, font=None, color="#FFFFFF",
             bold=False, italic=False, align="left", anchor="top", spacing: float = 0,
             line_spacing: float | None = None, alpha: float | None = None,
             gradient: dict | None = None, glow=None, caps=False, wrap=True, rot=0,
             runs: list | None = None, leading: float | None = None, image_fill: str | None = None,
             focus=(0.5, 0.5), fit: bool = False):
    """Text box with zero insets.
    spacing: letter spacing in pt (e.g. 4 for tracked labels, -2 for tight titles)
    runs: [(text, {"color":..,"bold":..,"font":..,"size":..}), ...] for mixed styling
          (use "\n" inside a run's text for a new paragraph).
    leading: fixed line height in pt (beats line_spacing when fonts are mixed).
    image_fill: photo path -> the LETTERS are filled with the photo (big single words:
                INTRODUCTION, THANK YOU…). Use a heavy weight and a large size.
    fit: shrink the size (never grow) until the text, measured with the real font, fits the
         box — prevents overflow/overlap. The design primitives switch this on."""
    if font and not italic:
        import fonts as _fnt
        bold = bold or font in _fnt.BOLD_HEADS
    if fit and font:
        try:
            import fonts as _fonts
            plain = "".join(t for t, _ in runs) if runs else text
            lead = (leading / size) if leading else ((line_spacing or 1.0) * 1.2)   # 100 % ≈ 1.2 × size
            new = _fonts.fit_size(plain, font, size, w, h, bold=bold, spacing_pt=spacing,
                                  leading=lead, wrap_text=wrap)
            if new < size:
                k = new / size
                if runs:
                    runs = [(t, {**st, "size": st["size"] * k} if "size" in st else st) for t, st in runs]
                if leading:
                    leading *= k
                spacing *= k
                size = new
        except Exception:
            pass
    tb = slide.shapes.add_textbox(E(x), E(y), E(w), E(h))
    tf = tb.text_frame
    bp = tf._txBody.find(qn("a:bodyPr"))
    for k in ("lIns", "tIns", "rIns", "bIns"):
        bp.set(k, "0")
    bp.set("wrap", "square" if wrap else "none")
    bp.set("anchor", {"top": "t", "middle": "ctr", "bottom": "b"}[anchor])
    for ch in list(bp):
        bp.remove(ch)
    _sub(bp, "a:noAutofit")

    base = dict(size=size, font=font, color=color, bold=bold, italic=italic,
                alpha=alpha, gradient=gradient, glow=glow, spacing=spacing, caps=caps)
    if image_fill:
        base["blip"] = (slide, image_fill, w, h, focus)
    segments = runs if runs else [(text, {})]
    # split into paragraphs
    paras: list[list[tuple[str, dict]]] = [[]]
    for t, st in segments:
        parts = t.split("\n")
        for i, part in enumerate(parts):
            if i > 0:
                paras.append([])
            if part:
                paras[-1].append((part, {**base, **st}))
    txBody = tf._txBody
    for p in txBody.findall(qn("a:p")):
        txBody.remove(p)
    algn = {"left": "l", "center": "ctr", "right": "r", "justify": "just"}[align]
    for para in paras:
        p = _sub(txBody, "a:p")
        pPr = _sub(p, "a:pPr", algn=algn)
        if leading:
            ls = _sub(pPr, "a:lnSpc"); _sub(ls, "a:spcPts", val=int(leading * 100))
        elif line_spacing:
            ls = _sub(pPr, "a:lnSpc"); _sub(ls, "a:spcPct", val=int(line_spacing * 100000))
        if not para:
            _sub(p, "a:endParaRPr", lang="en-US", sz=int(size * 100))
            continue
        for t, st in para:
            r = _sub(p, "a:r")
            r.append(_rpr(st))
            tt = _sub(r, "a:t"); tt.text = t
    return _place(tb, name, rot)


def _rpr(st):
    rPr = _el("a:rPr", lang="en-US", sz=int(st["size"] * 100), dirty="0")
    if st.get("bold"):
        rPr.set("b", "1")
    if st.get("italic"):
        rPr.set("i", "1")
    if st.get("spacing"):
        rPr.set("spc", str(int(st["spacing"] * 100)))
    if st.get("caps"):
        rPr.set("cap", "all")
    # fill
    if st.get("blip"):
        sl, pth, bw, bh, fc = st["blip"]
        rPr.append(_blipfill_el(sl, pth, bw, bh, fc))
    elif st.get("gradient"):
        rPr.append(_fill_el(st["gradient"]))
    else:
        f = _sub(rPr, "a:solidFill"); f.append(_color_el(st["color"], st.get("alpha")))
    eff = _effects_el(glow=st.get("glow"))
    if eff is not None:
        rPr.append(eff)
    if st.get("font"):
        _sub(rPr, "a:latin", typeface=st["font"])
        _sub(rPr, "a:cs", typeface=st["font"])
    return rPr


def _img_size(path):
    from PIL import Image
    with Image.open(path) as im:
        return im.size


def cover_crop(path, w, h, focus=(0.5, 0.5)):
    """(l, t, r, b) crop fractions so the image FILLS a w x h box without stretching.
    focus=(fx, fy) keeps that point of the photo in view (0..1; faces/subject)."""
    iw, ih = _img_size(path)
    ia, ba = iw / ih, w / max(h, 1e-6)
    fx, fy = focus
    if ia > ba:                       # image too wide -> crop left/right
        cut = 1 - ba / ia
        return (cut * fx, 0.0, cut * (1 - fx), 0.0)
    cut = 1 - ia / ba                 # image too tall -> crop top/bottom
    return (0.0, cut * fy, 0.0, cut * (1 - fy))


def add_image(slide, name, path, x, y, w, h, mask: str | None = None, crop=None,
              alpha: float | None = None, soft=None, shadow=None, line=None,
              fit: str = "cover", focus=(0.5, 0.5), radius: float | None = None):
    """Picture in a box. fit='cover' (default) crops to fill the box — photos are NEVER
    stretched; fit='stretch' keeps the old behaviour (use for layers/cut-outs made at the
    exact box ratio). focus=(fx,fy) chooses what stays visible when cropping.
    mask: None|'circle'|'round'|'hex'|'pill' (radius in px for 'round').
    crop=(l,t,r,b) explicit fractions override fit. alpha=0..1 picture opacity."""
    pic = slide.shapes.add_picture(path, E(x), E(y), E(w), E(h))
    if crop is None and fit == "cover":
        crop = cover_crop(path, w, h, focus)
    if crop:
        pic.crop_left, pic.crop_top, pic.crop_right, pic.crop_bottom = crop
    masks = {"circle": MSO_SHAPE.OVAL, "round": MSO_SHAPE.ROUNDED_RECTANGLE, "pill": MSO_SHAPE.ROUNDED_RECTANGLE,
             "hex": MSO_SHAPE.HEXAGON}
    if mask in masks:
        pic.auto_shape_type = masks[mask]
        geom = pic._element.find(".//" + qn("a:prstGeom"))
        if mask in ("round", "pill"):
            r = 0.5 if mask == "pill" else min(0.5, (radius or 24) / max(1, min(w, h)))
            av = geom.find(qn("a:avLst"))
            if av is None:
                av = _sub(geom, "a:avLst")
            for g in list(av):
                av.remove(g)
            _sub(av, "a:gd", name="adj", fmla=f"val {int(r * 100000)}")
    if alpha is not None and alpha < 1:
        blip = pic._element.find(".//" + qn("a:blip"))
        _sub(blip, "a:alphaModFix", amt=int(alpha * 100000))
    spPr = pic._element.spPr
    if line is not None:
        _set_sp_line(spPr, line)
    _set_sp_effects(spPr, soft=soft, shadow=shadow)
    return _place(pic, name)


def _blipfill_el(slide, path, w, h, focus=(0.5, 0.5), alpha=None, tag="a:blipFill"):
    _, rId = slide.part.get_or_add_image_part(path)
    l, t, r, b = cover_crop(path, w, h, focus)
    bf = _el(tag, dpi="0", rotWithShape="1")
    blip = _sub(bf, "a:blip"); blip.set(qn("r:embed"), rId)
    if alpha is not None and alpha < 1:
        _sub(blip, "a:alphaModFix", amt=int(alpha * 100000))
    _sub(bf, "a:srcRect", l=int(l * 100000), t=int(t * 100000), r=int(r * 100000), b=int(b * 100000))
    st = _sub(bf, "a:stretch"); _sub(st, "a:fillRect")
    return bf


def picture_fill(slide, shape, path, focus=(0.5, 0.5), alpha=None, box=None):
    """Fill ANY shape (hexagon, pill, freeform, wave, circle…) with a photo, cover-cropped
    to the shape's box. This is how image 'windows', hexagon tiles and image cards are made."""
    spPr = shape._element.spPr
    for ch in list(spPr):
        if ch.tag in _FILL_TAGS:
            spPr.remove(ch)
    w, h = box if box else (shape.width / PX, shape.height / PX)
    bf = _blipfill_el(slide, path, w, h, focus, alpha)
    idx = 0
    for i, ch in enumerate(spPr):
        if ch.tag in (qn("a:xfrm"), qn("a:custGeom"), qn("a:prstGeom")):
            idx = i + 1
    spPr.insert(idx, bf)
    return shape


def add_image_shape(slide, name, path, kind, x, y, w, h, focus=(0.5, 0.5), radius=None,
                    line=None, shadow=None, alpha=None, rot=0):
    """Shape filled with a photo: kind = round|pill|circle|hex|diamond|tri|para|chevron…"""
    shp = add_shape(slide, name, kind, x, y, w, h, fill=None, line=line, radius=radius, shadow=shadow, rot=rot)
    return picture_fill(slide, shp, path, focus, alpha)


def add_image_path(slide, name, path, points, focus=(0.5, 0.5), line=None, shadow=None):
    """Freeform polygon (waves, curtains, custom masks) filled with a photo."""
    shp = add_path(slide, name, points, width=0, closed=True, fill="#000000")
    if line:
        _set_sp_line(shp._element.spPr, line)
    if shadow:
        _set_sp_effects(shp._element.spPr, shadow=shadow)
    return picture_fill(slide, shp, path, focus)


def add_path(slide, name, points: Sequence[tuple[float, float]], width=6, color="#FFFFFF",
             alpha=None, closed=False, fill=None, glow=None):
    """Polyline / polygon through (x,y) px points. Round caps + joins.
    closed=True + fill=... gives a filled freeform (mountains, blobs, walls)."""
    fb = slide.shapes.build_freeform(E(points[0][0]), E(points[0][1]), scale=1.0)
    fb.add_line_segments([(E(px), E(py)) for px, py in points[1:]], close=closed)
    shp = fb.convert_to_shape()
    _strip_style(shp)
    spPr = shp._element.spPr
    _set_sp_fill(spPr, fill)
    if width:
        _set_sp_line(spPr, (color, width, alpha) if alpha is not None else (color, width))
        ln = spPr.find(qn("a:ln"))
        ln.set("cap", "rnd")
    else:
        _set_sp_line(spPr, None)
    _set_sp_effects(spPr, glow=glow)
    return _place(shp, name)


def add_line(slide, name, x1, y1, x2, y2, width=2, color="#FFFFFF", alpha=None):
    """Straight stroke as a thin rotated bar. A bar morphs by position, length and angle; a freeform line does not
    (PowerPoint stretches its picture, so it swells before it settles)."""
    import math
    L, th = max(1.0, math.hypot(x2 - x1, y2 - y1)), max(1.0, width)
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    if ang > 90 or ang <= -90:                     # same bar, but keep the angle small so it never spins
        ang += 180 if ang <= -90 else -180
    return add_shape(slide, name, "rect", (x1 + x2) / 2 - L / 2, (y1 + y2) / 2 - th / 2, L, th,
                     fill=(color, alpha) if alpha is not None else color, rot=ang)


def add_button(slide, name, text, x, y, w, h, fill=("#FFFFFF", 0.08), color="#FFFFFF",
               line=("#FFFFFF", 1.5, 0.35), size=14, font=None, bold=True, spacing=1, target=None):
    """Pill button with its label INSIDE the shape (so the whole pill is clickable).
    target=slide makes it a hyperlink (use link_to_slide later if the slide doesn't exist yet)."""
    shp = add_shape(slide, name, "pill", x, y, w, h, fill=fill, line=line)
    tf = shp.text_frame
    bp = tf._txBody.find(qn("a:bodyPr"))
    for k in ("lIns", "tIns", "rIns", "bIns"):
        bp.set(k, "0")
    bp.set("anchor", "ctr")
    txBody = tf._txBody
    for p in txBody.findall(qn("a:p")):
        txBody.remove(p)
    p = _sub(txBody, "a:p"); _sub(p, "a:pPr", algn="ctr")
    r = _sub(p, "a:r")
    r.append(_rpr(dict(size=size, font=font, color=color, bold=bold, spacing=spacing)))
    t = _sub(r, "a:t"); t.text = text
    if target is not None:
        link_to_slide(shp, target)
    return shp


def annular_sector(cx, cy, r_out, r_in, a0, a1, steps=48):
    """Points of a ring segment (angles in degrees, 0 = 3 o'clock, clockwise on screen)."""
    import math
    pts = []
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pts.append((cx + r_out * math.cos(a), cy + r_out * math.sin(a)))
    for i in range(steps, -1, -1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pts.append((cx + r_in * math.cos(a), cy + r_in * math.sin(a)))
    return pts


def group(slide, name, shapes: Iterable):
    """Group shapes so they morph as one unit (name the group, not the children)."""
    g = slide.shapes.add_group_shape(list(shapes))
    g.name = name
    return g


def to_back(slide, shape):
    tree = slide.shapes._spTree
    tree.remove(shape._element)
    tree.insert(2, shape._element)


def link_to_slide(shape, target_slide):
    """Make a shape clickable: jumps to target_slide (works with Morph)."""
    shape.click_action.target_slide = target_slide


def notes(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text


# ---------------------------------------------------------------- animations
def add_waterfall(slide, shapes: Sequence, step: float = 0.12, dur: float = 0.5,
                  start_delay: float = 0.0):
    """Entrance 'waterfall': shapes FADE in automatically after the slide's
    transition, each `step` seconds after the previous (all 'With Previous').
    Use sparingly — the style relies on Morph; this is for content reveals."""
    sld = slide._element
    old = sld.find(qn("p:timing"))
    if old is not None:
        sld.remove(old)
    ids = iter(range(1, 10000))
    timing = _el("p:timing")
    tnLst = _sub(timing, "p:tnLst")
    par = _sub(tnLst, "p:par")
    root = _sub(par, "p:cTn", id=next(ids), dur="indefinite", restart="never", nodeType="tmRoot")
    rc = _sub(root, "p:childTnLst")
    seq = _sub(rc, "p:seq", concurrent="1", nextAc="seek")
    main = _sub(seq, "p:cTn", id=next(ids), dur="indefinite", nodeType="mainSeq")
    mc = _sub(main, "p:childTnLst")
    outer = _sub(mc, "p:par")
    oc = _sub(outer, "p:cTn", id=next(ids), fill="hold")
    sc = _sub(oc, "p:stCondLst")
    _sub(sc, "p:cond", delay="indefinite")
    c2 = _sub(sc, "p:cond", evt="onBegin", delay="0"); _sub(c2, "p:tn", val="2")
    occ = _sub(oc, "p:childTnLst")
    inner = _sub(occ, "p:par")
    ic = _sub(inner, "p:cTn", id=next(ids), fill="hold")
    isc = _sub(ic, "p:stCondLst"); _sub(isc, "p:cond", delay="0")
    icc = _sub(ic, "p:childTnLst")
    for i, shp in enumerate(shapes):
        spid = str(shp.shape_id)
        ep = _sub(icc, "p:par")
        ec = _sub(ep, "p:cTn", id=next(ids), presetID="10", presetClass="entr", presetSubtype="0",
                  fill="hold", nodeType="withEffect")
        esc = _sub(ec, "p:stCondLst")
        _sub(esc, "p:cond", delay=int((start_delay + i * step) * 1000))
        ecc = _sub(ec, "p:childTnLst")
        st = _sub(ecc, "p:set")
        cb = _sub(st, "p:cBhvr")
        ct = _sub(cb, "p:cTn", id=next(ids), dur="1", fill="hold")
        cs = _sub(ct, "p:stCondLst"); _sub(cs, "p:cond", delay="0")
        tg = _sub(cb, "p:tgtEl"); _sub(tg, "p:spTgt", spid=spid)
        al = _sub(cb, "p:attrNameLst"); an = _sub(al, "p:attrName"); an.text = "style.visibility"
        to = _sub(st, "p:to"); _sub(to, "p:strVal", val="visible")
        ae = _sub(ecc, "p:animEffect", transition="in", filter="fade")
        cb2 = _sub(ae, "p:cBhvr")
        _sub(cb2, "p:cTn", id=next(ids), dur=int(dur * 1000))
        tg2 = _sub(cb2, "p:tgtEl"); _sub(tg2, "p:spTgt", spid=spid)
    pv = _sub(seq, "p:prevCondLst"); c = _sub(pv, "p:cond", evt="onPrev", delay="0")
    tg = _sub(c, "p:tgtEl"); _sub(tg, "p:sldTgt")
    nx = _sub(seq, "p:nextCondLst"); c = _sub(nx, "p:cond", evt="onNext", delay="0")
    tg = _sub(c, "p:tgtEl"); _sub(tg, "p:sldTgt")
    # timing goes after transition, before extLst
    idx = len(sld)
    for i, ch in enumerate(sld):
        if ch.tag == qn("p:extLst"):
            idx = i
            break
    sld.insert(idx, timing)


# ---------------------------------------------------------------- scenes
def scene(prs, n: int, draw: Callable, dur: float = 1.5, bg="#000000",
          first: str = "morph", option: str = "byObject", durations: Sequence[float] | None = None,
          notes_list: Sequence[str] | None = None, auto: Sequence[int] = (), tag: str | None = None):
    """Create n keyframe slides. draw(slide, k) must draw EVERY element of the
    scene on every keyframe, with the SAME names, in the SAME z-order —
    only the properties change (park hidden ones off-canvas).
    first: 'morph' | 'fade' | 'none' — transition into the first keyframe.
    auto: keyframe indices that continue automatically right after they land
          (two-beat reveals: beat A = shapes reshape, beat B = content arrives).
    tag: short name of the MECHANIC this scene uses ("orbit-rotate", "river-line",
         "scale-balance"…). Stored in the slides; check_deck.py reports repeats so the deck
         stays varied.
    Returns the list of slides."""
    out = []
    for k in range(n):
        s = blank_slide(prs, bg)
        if tag:
            s._element.find(qn("p:cSld")).set("name", f"mk:{tag}:{k}")
        draw(s, k)
        d = durations[k] if durations else dur
        if k == 0 and first == "fade":
            set_fade(s, 0.8)
        elif k == 0 and first == "none":
            pass
        else:
            set_morph(s, d, option, advance_after=0 if k in auto else None)
        if k in auto and k == 0 and first != "morph":
            set_fade(s, 0.8, advance_after=0)
        if notes_list and k < len(notes_list) and notes_list[k]:
            notes(s, notes_list[k])
        out.append(s)
    return out


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1: str, c2: str, t: float) -> str:
    """Blend two hex colours (t=0 -> c1, t=1 -> c2). Prefer this over text alpha for
    'dimmed' states: it renders identically everywhere (LibreOffice mangles
    semi-transparent text) and Morph animates colour changes smoothly."""
    a, b = _hex(c1), _hex(c2)
    out = [round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (0, 2, 4)]
    return "#" + "".join(f"{v:02X}" for v in out)


# ---------------------------------------------------------------- motif helpers
def panel_pts(x, y, w, h, r=40, notch: tuple | None = None, steps: int = 6):
    """Rounded-rectangle outline as polygon points with a CONSTANT point count, so
    the same panel can morph between keyframes (resize, re-round, open/close a tab).
    notch=(centre_x, width, depth) cuts a rounded tab into the TOP edge (a header
    'bite' like a folder tab). Without notch the tab points collapse onto the edge."""
    import math
    r = max(1, min(r, w / 2, h / 2))
    def arc(cx, cy, a0):
        return [(cx + r * math.cos(math.radians(a0 + 90 * i / steps)),
                 cy + r * math.sin(math.radians(a0 + 90 * i / steps))) for i in range(steps + 1)]
    if notch:
        ncx, nw, nd = notch
    else:
        ncx, nw, nd = x + w / 2, 2, 0
    nl, nr = ncx - nw / 2, ncx + nw / 2
    k = min(nd, nw / 4) * 0.9
    top = [(nl - k, y), (nl, y + nd * 0.15), (nl + k * 0.6, y + nd), (nr - k * 0.6, y + nd),
           (nr, y + nd * 0.15), (nr + k, y)]
    pts = arc(x + r, y + r, 180) + top + arc(x + w - r, y + r, 270) + \
        arc(x + w - r, y + h - r, 0) + arc(x + r, y + h - r, 90)
    return pts


def add_panel(slide, name, x, y, w, h, r=40, notch=None, fill="#FFFFFF", line=None,
              shadow=(50, 18, 0.30), glow=None):
    """Morphable 'stage' panel (see panel_pts). Keep using the same name on every slide."""
    shp = add_path(slide, name, panel_pts(x, y, w, h, r, notch), width=0, closed=True,
                   fill=fill, glow=glow)
    _set_sp_effects(shp._element.spPr, glow=glow, shadow=shadow)
    if line:
        _set_sp_line(shp._element.spPr, line)
    return shp


def add_rings(slide, prefix, cx, cy, radii: Sequence[float], fills: Sequence, lines=None,
              glow=None):
    """Concentric discs, drawn biggest first: prefix0 (outer) ... prefixN (inner).
    fills/lines are per ring (cycled). Scale radii between keyframes for a 'bloom'."""
    out = []
    order = sorted(range(len(radii)), key=lambda i: -radii[i])
    for i in order:
        r = max(radii[i], 0.5)
        f = fills[i % len(fills)]
        ln = lines[i % len(lines)] if lines else None
        out.append(add_shape(slide, f"{prefix}{i}", "circle", cx - r, cy - r, 2 * r, 2 * r,
                             fill=f, line=ln, glow=glow if i == 0 else None))
    return out


def orbit_point(cx, cy, R, deg):
    import math
    a = math.radians(deg)
    return cx + R * math.cos(a), cy + R * math.sin(a)


# ---------------------------------------------------------------- design primitives
# Use these instead of raw add_text for furniture — they encode the modern type rules
# (tight headings, mono labels, serif-italic accent words, muted body, light big numbers).
def _trk(T, size, extra=0.0):
    return round(size * (T.get("track", -2.0) + extra) / 100, 1)


def headline(s, name, text, x, y, w, h, T, size=64, accent: str | None = None, color=None,
             align="left", anchor="top", line_spacing=0.95, alpha=None, fit=True):
    """Big statement. Wrap words to emphasise in *asterisks*: they are set in the serif
    italic (or in the accent colour when accent="color"). e.g. "Busywork, *automated.*" """
    import re
    if T.get("case") == "upper":
        text = text.upper()
    if accent is None:
        accent = T.get("accent_style")          # bold voices colour the accent words instead
    parts = re.split(r"(\*[^*]+\*)", text)
    runs = []
    for p in parts:
        if not p:
            continue
        if p.startswith("*"):
            word = p[1:-1]
            if accent == "color":
                runs.append((word, {"color": T["accent"], "font": T["head"]}))
            else:
                runs.append((word, {"font": T["serif"], "italic": True, "spacing": 0, "bold": False,
                                    "size": size * 1.06}))
        else:
            runs.append((p, {}))
    caps = T.get("case") == "upper" or T.get("voice") in ("bold", "condensed", "wide")
    pad = size * 2 * 0.12 if caps else 0          # px; fitted INSIDE the box, so the pad never causes overflow
    shp = add_text(s, name, text, x, y, w, h - pad, size=size, font=T["head"], color=color or T["text"],
                   bold=T.get("head_bold", False),
                   spacing=_trk(T, size), leading=size * line_spacing * T.get("leading", 1.0),
                   align=align, anchor=anchor, runs=runs, alpha=alpha, fit=fit)
    if caps:
        # tall display caps with tight leading rise above the box top in some renderers:
        # pad the top so a label placed just above never collides
        shp.height = E(h)
        bp = shp.text_frame._txBody.find(qn("a:bodyPr"))
        bp.set("tIns", str(int(pad * PX)))
    return shp


def label(s, name, text, x, y, T, w=700, color=None, size=12, align="left", alpha=None):
    """Small technical label: mono, uppercase, slight tracking. e.g. '01 — STRATEGY'.
    The box is two lines tall so a long label wraps (and auto-fits) instead of overflowing;
    one-line labels are top-anchored, so the taller box never changes the rendered look."""
    return add_text(s, name, text.upper(), x, y, w, size * 5.0, size=size, font=T["mono"],
                    color=color or T["muted"], spacing=1, align=align, alpha=alpha, fit=True)


def body(s, name, text, x, y, w, h, T, size=17, color=None, align="left", alpha=None):
    return add_text(s, name, text, x, y, w, h, size=size, font=T["body"], color=color or T["muted"],
                    line_spacing=1.25, align=align, alpha=alpha, fit=True)


def display(s, name, text, x, y, w, h, T, size=200, color=None, align="left", anchor="top", alpha=None,
            image_fill=None, focus=(0.5, 0.5)):
    """POSTER word in the theme's display face (Anton / Bebas / Archivo Black / Unbounded…):
    INTRODUCTION, PART 01, THANK YOU, big section words. Uppercase, tight, auto-fitted."""
    return add_text(s, name, text.upper(), x, y, w, h, size=size, font=T.get("display", "Anton"),
                    color=color or T["text"], spacing=T.get("display_track", 0) * size / 100,
                    leading=size * 0.92, align=align, anchor=anchor, wrap=False, alpha=alpha,
                    image_fill=image_fill, focus=focus, fit=True)


def big_number(s, name, text, x, y, w, h, T, size=150, color=None, align="left", alpha=None):
    """Huge figures. Refined voices: LIGHT weight, tight tracking (premium). Bold voices: the
    display face (Anton/Oswald/Unbounded) — punchy. Auto-fits the box width."""
    loud = T.get("voice") in ("bold", "condensed", "wide")
    font = T.get("display") if loud else T["light"]
    return add_text(s, name, text, x, y, w, h, size=size, font=font, color=color or T["text"],
                    spacing=0 if loud else _trk(T, size, -1.5), align=align, wrap=False, alpha=alpha,
                    fit=True)


def card(s, name, x, y, w, h, T, radius=20, active=False, fill=None):
    """Surface card with a hairline border (no glow, no heavy shadow)."""
    if active:
        return add_shape(s, name, "round", x, y, w, h, radius=radius, fill=fill or T["accent"], line=None)
    return add_shape(s, name, "round", x, y, w, h, radius=radius, fill=fill or T["surface"],
                     line=(T["line"], 1, 0.10 if T.get("dark", True) else 0.12))


def hairline(s, name, x, y, w, T, alpha=None):
    return add_line(s, name, x, y, x + w, y, width=1, color=T["line"],
                    alpha=alpha if alpha is not None else (0.14 if T.get("dark", True) else 0.18))


def pill_w(text, T, size=13):
    """Width a mono pill needs for `text` (+padding), clamped — so pills fit their words."""
    try:
        import fonts as _fonts
        need = _fonts.measure(text.upper(), T["mono"], size, spacing_pt=1) + 64
    except Exception:
        need = len(text) * size * 1.35 + 64
    return max(280.0, min(780.0, need))


def pill(s, name, text, x, y, w, T, h=52, solid=True, size=13, target=None):
    """Accent CTA / nav pill (mono label inside). The text auto-fits the pill width, so a
    long word shrinks instead of spilling over the pill's rounded ends."""
    try:
        import fonts as _fonts
        size = _fonts.fit_size(text.upper(), T["mono"], size, max(w - 48, 40), h, spacing_pt=1,
                               wrap_text=False)
    except Exception:
        pass
    if solid:
        return add_button(s, name, text.upper(), x, y, w, h, fill=T["accent"], color=T["on_accent"],
                          line=None, size=size, font=T["mono"], bold=False, spacing=1, target=target)
    return add_button(s, name, text.upper(), x, y, w, h, fill=(T["text"], 0.0), color=T["text"],
                      line=(T["line"], 1, 0.3), size=size, font=T["mono"], bold=False, spacing=1,
                      target=target)


# TYPE VOICES — the same colour system can speak in different typographic voices.
#   refined  : the preset's own (Geist / Inter Tight / Instrument Serif) — calm, premium
#   bold     : Anton headlines, UPPERCASE, accent words coloured — punchy, poster-like
#   condensed: Oswald Bold headlines — strong but more readable for long titles
#   wide     : Unbounded Bold — techy, futuristic, very modern
#   classic  : Playfair Display Bold — elegant, editorial, heritage
VOICES = {
    # NOTE: font names must be real PowerPoint family names. Bold/Regular weights belong to the
    # base family (use bold=True); every other weight is its own family ("Oswald SemiBold").
    "refined": {},
    "bold": dict(head="Anton", head_b="Anton", display="Anton", track=0.5, case="upper",
                 accent_style="color", leading=1.0),
    "condensed": dict(head="Oswald SemiBold", head_b="Oswald", display="Oswald SemiBold", track=0, case="upper",
                      accent_style="color", leading=1.08),
    "wide": dict(head="Unbounded SemiBold", head_b="Unbounded", display="Unbounded Black", track=-2.0,
                 accent_style="color", leading=1.08),
    "classic": dict(head="Playfair Display SemiBold", head_b="Playfair Display", display="Playfair Display Black",
                    track=-1.0, leading=1.08),
}
for _t in PRESETS.values():
    _t.setdefault("display", "Anton")


# FONT PAIRS — a theme's typographic personality, independent of its colours. `pair=` in make_theme.
#   Only shipped fonts. head = headline face, body/mono/serif/light as in PRESETS.
FONT_PAIRS = {
    "swiss":     dict(head="Inter Tight SemiBold", head_b="Inter Tight", body="Inter Tight", mono="Geist Mono",
                      serif="Instrument Serif", light="Inter Tight Light", track=-3.5),
    "geist":     dict(head="Geist SemiBold", head_b="Geist", body="Geist", mono="Geist Mono",
                      serif="Instrument Serif", light="Geist Light", track=-3.0),
    "editorial": dict(head="Instrument Serif", head_b="Instrument Serif", body="Inter Tight", mono="Geist Mono",
                      serif="Instrument Serif", light="Inter Tight Light", track=-1.0),
    "classic":   dict(head="Playfair Display SemiBold", head_b="Playfair Display", body="Inter Tight",
                      mono="Geist Mono", serif="Playfair Display", light="Inter Tight Light", track=-1.0),
    "grotesk":   dict(head="Bricolage Grotesque SemiBold", head_b="Bricolage Grotesque", body="Inter Tight",
                      mono="Geist Mono", serif="Instrument Serif", light="Inter Tight Light", track=-2.5),
    "techno":    dict(head="Unbounded SemiBold", head_b="Unbounded", body="Geist", mono="Geist Mono",
                      serif="Instrument Serif", light="Geist Light", track=-2.0),
    "poster":    dict(head="Anton", head_b="Anton", body="Inter Tight", mono="Geist Mono", serif="Instrument Serif",
                      light="Inter Tight Light", track=0.5, case="upper", accent_style="color", leading=1.0),
    "condensed": dict(head="Oswald SemiBold", head_b="Oswald", body="Inter Tight", mono="Geist Mono",
                      serif="Instrument Serif", light="Inter Tight Light", track=0, case="upper",
                      accent_style="color", leading=1.08),
}


def _lum(c):
    a = _hex(c)
    r, g, b = (int(a[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def _contrast(c1, c2):
    a, b = sorted((_lum(c1), _lum(c2)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def derive_colors(bg, accent, text=None, accent2=None):
    """Complete colour system from just a canvas + one accent (what a designer would do by hand).
    Dark canvas -> warm/cool-matched near-white text; light canvas -> near-black text tinted to the
    canvas hue. Surface is one step off the canvas, muted ink is 55 % of the way to the text, and
    on_accent is whichever of black/white reads better on the accent."""
    if text is None:
        # Pick whichever pole (near-white / near-black tint of the canvas) actually READS on
        # this bg: on mid-tone canvases a luminance threshold alone can choose the side that
        # tops out below 4.5:1, while the other pole clears it comfortably.
        _tw, _tb = mix(bg, "#FFFFFF", 0.93), mix(bg, "#000000", 0.92)
        text = _tw if _contrast(_tw, bg) >= _contrast(_tb, bg) else _tb
    dark = _lum(text) > _lum(bg)
    surface = mix(bg, "#FFFFFF", 0.06) if dark else mix(bg, "#FFFFFF", 0.65)
    on_accent = "#FFFFFF" if _contrast(accent, "#FFFFFF") >= _contrast(accent, "#0B0B0C") else "#0B0B0C"
    # muted carries body copy, so guarantee it reads on the canvas (>= 4.5:1) for ANY custom
    # bg/text pair: blend toward the text colour until it clears the bar. The 0.9 cap only
    # binds on pathological mid-tone canvases, where muted≈text is the right trade.
    _mk = 0.5
    muted = mix(bg, text, _mk)
    # 6.5:1 on canvas AND card: projectors wash greys out, 4.5 looked faded on a wall
    while min(_contrast(muted, bg), _contrast(muted, surface)) < 6.5 and _mk < 0.9:
        _mk += 0.05
        muted = mix(bg, text, _mk)
    return dict(bg=bg, surface=surface, line=text if not dark else "#FFFFFF", text=text,
                muted=muted, accent=accent,
                accent2=accent2 or mix(accent, text, 0.5), on_accent=on_accent, dark=dark,
                bg2=surface, panel=surface)


def make_theme(base="noir", voice: str | None = None, pair: str | None = None, **overrides):
    """A topic/brand variant of a preset — or a fully CUSTOM theme designed for the topic:
        make_theme("noir", accent="#00B37E")                  # tweak a preset
        make_theme("emerald", voice="bold")                   # same colours, Anton poster headlines
        make_theme("custom", bg="#0A1020", accent="#7FE7FF", pair="techno")   # topic-designed
    If `bg` is overridden, surface / text / muted / line / on_accent / dark are re-derived from it so
    the theme stays coherent (pass them explicitly to pin them). `base="custom"` starts from noir's
    structure. `pair` picks a font personality from FONT_PAIRS; `voice` still overrides the headline."""
    t = dict(PRESETS["noir" if base == "custom" else base])
    if "bg" in overrides or base == "custom":
        d = derive_colors(overrides.get("bg", t["bg"]), overrides.get("accent", t["accent"]),
                          overrides.get("text"), overrides.get("accent2"))
        t.update(d)
    if pair:
        t.update(FONT_PAIRS[pair]); t["pair"] = pair
    if voice:
        t.update(VOICES[voice]); t["voice"] = voice
    # topic-designed type: head="Fraunces@600", body="Manrope", display=…, mono=…, serif=…  (any Google Font,
    # fetched + named by typeset.py). Plain bundled family names pass straight through.
    roles = {k: overrides.pop(k) for k in ("head", "body", "display", "mono", "serif", "light", "arabic")
             if k in overrides}
    if roles:
        import typeset
        style = {k: overrides.pop(k) for k in ("case", "track", "leading", "accent_style") if k in overrides}
        ts, warns = typeset.type_system(**roles, **style)
        t.update(ts); t["pair"] = "designed"
        if roles.get("head") and "display" not in roles and t.get("case") == "upper":
            t["display"] = t["head"]
    t.update(overrides)
    t.setdefault("bg2", t["surface"]); t.setdefault("panel", t["surface"])
    import fonts as _fnt
    _fnt.BOLD_HEADS.clear()
    if t.get("head_bold") and t["head"] not in (t.get("body"), t.get("mono")):
        _fnt.BOLD_HEADS.add(t["head"])
    if "on_accent" not in overrides and "accent" in overrides and "bg" not in overrides and base != "custom":
        t["on_accent"] = "#FFFFFF" if _contrast(t["accent"], "#FFFFFF") >= _contrast(t["accent"], "#0B0B0C") else "#0B0B0C"
    return t


# ---------------------------------------------------------------- knockout text
def _font_file(family_hint="Inter Tight", bold=True):
    """Find a TTF for knockout text: bundled fonts first, then fc-match."""
    try:
        import fonts as _fonts
        p = _fonts.font_file(family_hint, bold=bold)
        if p:
            return p
    except Exception:
        pass
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts")
    key = family_hint.replace(" ", "")
    for cand in ([f"{key}-Bold.ttf", f"{key}-SemiBold.ttf"] if bold else []) + [f"{key}-Regular.ttf", f"{key}.ttf"]:
        p = os.path.join(here, cand)
        if os.path.exists(p):
            return p
    import subprocess
    out = subprocess.run(["fc-match", "-f", "%{file}", family_hint + (":bold" if bold else "")],
                         capture_output=True, text=True).stdout.strip()
    return out


def add_knockout(slide, name, text, size=220, fill="#0B0B0C", font_family="Inter Tight", bold=True,
                 center=(960, 540), tracking=-0.02, canvas=(0, 0, 1920, 1080), zoom=1.0,
                 zoom_at=None, zoom_letter: int | None = None, alpha=None):
    """A solid layer with the WORD CUT OUT of it (shape 'subtract' like PowerPoint's Merge
    Shapes): whatever is behind — a photo, a video — shows through the letters.
    Put the photo underneath, the knockout on top.
    zoom>1 scales the whole layer around zoom_at (px) or around the centre of letter number
    zoom_letter (pick a letter whose centre is solid ink: I, T, H, L, E…) — use it on the NEXT
    keyframe (zoom 6–10) to fly THROUGH the letter into the photo."""
    from fontTools.ttLib import TTFont
    from fontTools.pens.basePen import BasePen
    f = TTFont(_font_file(font_family, bold))
    try:                                       # overlapping contours would punch holes (even-odd)
        from fontTools.ttLib.removeOverlaps import removeOverlaps
        removeOverlaps(f)
    except Exception:                          # pip install skia-pathops to enable
        pass
    gs, cmap, upm = f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm
    hmtx = f["hmtx"]
    px_size = size * 2.0                       # pt -> px on the 1920 canvas
    sc = px_size / upm
    glyphs = [cmap.get(ord(ch)) for ch in text]
    adv = [hmtx[g][0] * sc if g else px_size * 0.3 for g in glyphs]
    trk = tracking * px_size
    total = sum(adv) + trk * (len(text) - 1)
    asc = f["OS/2"].sCapHeight if hasattr(f["OS/2"], "sCapHeight") and f["OS/2"].sCapHeight else upm * 0.7
    x0 = center[0] - total / 2
    base = center[1] + asc * sc / 2
    cx, cy, cw, ch = canvas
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
    spans = []
    for g, a in zip(glyphs, adv):
        n0 = len(subpaths)
        if g:
            gs[g].draw(Pen(gs, ox))
        spans.append((n0, len(subpaths)))
        ox += a + trk
    if zoom_letter is not None and zoom_at is None:
        a_, b_ = spans[zoom_letter]
        pts = [q for sp in subpaths[a_:b_] for seg in sp for q in seg[1:]]
        if pts:
            xs, ys = [q[0] for q in pts], [q[1] for q in pts]
            zoom_at = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
    # zoom transform (about zoom_at)
    zx, zy = zoom_at or center
    T_ = lambda p: (zx + (p[0] - zx) * zoom, zy + (p[1] - zy) * zoom)
    rect = [T_((cx, cy)), T_((cx + cw, cy + ch))]
    bx, by = rect[0]
    bw, bh = rect[1][0] - bx, rect[1][1] - by
    shp = add_shape(slide, name, "rect", bx, by, bw, bh, fill=(fill, alpha) if alpha is not None else fill)
    spPr = shp._element.spPr
    geom = spPr.find(qn("a:prstGeom"))
    cg = _el("a:custGeom")
    for t in ("a:avLst", "a:gdLst", "a:ahLst", "a:cxnLst"):
        _sub(cg, t)
    _sub(cg, "a:rect", l="l", t="t", r="r", b="b")
    pl = _sub(cg, "a:pathLst")
    W_, H_ = int(bw * PX), int(bh * PX)
    path = _sub(pl, "a:path", w=W_, h=H_)
    def pt(parent, p):
        q = T_(p)
        _sub(parent, "a:pt", x=int((q[0] - bx) * PX), y=int((q[1] - by) * PX))
    # outer canvas
    m = _sub(path, "a:moveTo"); _sub(m, "a:pt", x=0, y=0)
    for X, Y in ((W_, 0), (W_, H_), (0, H_)):
        l = _sub(path, "a:lnTo"); _sub(l, "a:pt", x=X, y=Y)
    _sub(path, "a:close")
    for sp in subpaths:
        for seg in sp:
            if seg[0] == "M":
                pt(_sub(path, "a:moveTo"), seg[1])
            elif seg[0] == "L":
                pt(_sub(path, "a:lnTo"), seg[1])
            elif seg[0] == "C":
                c = _sub(path, "a:cubicBezTo"); [pt(c, p) for p in seg[1:]]
            elif seg[0] == "Q":
                c = _sub(path, "a:quadBezTo"); [pt(c, p) for p in seg[1:]]
            else:
                _sub(path, "a:close")
    spPr.replace(geom, cg)
    return shp


try:                                   # icons live in their own module; re-export for convenience
    from icons import add_icon, find_icons   # noqa: E402,F401
except Exception:                      # pragma: no cover
    pass
