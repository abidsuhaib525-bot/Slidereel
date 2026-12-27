"""
check_deck.py — audit a .pptx for Morph correctness.

    python3 check_deck.py deck.pptx [--verbose] [--expect 30]

Reports per slide: transition (MORPH/fade/none + duration), shape count, and
problems that silently ruin Morph:
  ERROR  duplicate shape names on one slide (Morph can't pair them reliably)
  WARN   default names like "Rectangle 4" / "TextBox 7" (pairing becomes guesswork)
  WARN   morph slide where NOTHING matches the previous slide (just a fade)
  WARN   same name but different object kind (pic vs shape) -> crossfade, not morph
  ERROR  text that clearly overflows its box (>40px) or sits on other text (real fonts); smaller cases WARN
  WARN   a mechanic (scene tag) used > 3 times, or the same mechanic in two scenes in a row
  ERROR  slide count differs from --expect N (the user's requested count)
  WARN   a Morph longer than 2.5 s (feels like a cutscene; pro range 0.75-2 s, see references/pro_morph.md)
  WARN   a native chart on a Morph slide (charts only crossfade; build bars from shapes or Paste-as-Picture)
  WARN   the same !! text changes font size >30% between keyframes (keep the pt size, morph the box/position)
  WARN   a line/shape drawn over (or strikethrough-behind) visible text: thin shapes crossing the
         used text rect, or a filled shape later in z-order covering >20% of a text
  INFO   elements that appear/disappear (they fade instead of moving — park them
         off-canvas on the neighbour slide if you want a fly-in)
Exit code 1 if any ERROR.
"""
import re
import sys
import zipfile

from lxml import etree

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "p14": "http://schemas.microsoft.com/office/powerpoint/2010/main",
    "p159": "http://schemas.microsoft.com/office/powerpoint/2015/09/main",
}
DEFAULT = re.compile(r"^(Rectangle|TextBox|Text Box|Picture|Oval|Freeform|Group|Straight Connector|"
                     r"Rounded Rectangle|Title|Subtitle|Content Placeholder|Google Shape|Shape)\s*\d*$", re.I)


def _has_notes(z, slide_path):
    rels = slide_path.replace("slides/", "slides/_rels/") + ".rels"
    try:
        r = z.read(rels).decode()
    except KeyError:
        return False
    m = re.search(r'Target="\.\./notesSlides/(notesSlide\d+\.xml)"', r)
    if not m:
        return False
    txt = re.findall(r"<a:t>([^<]*)</a:t>", z.read("ppt/notesSlides/" + m.group(1)).decode())
    return any(t.strip() for t in txt)


def slide_order(z):
    pres = etree.fromstring(z.read("ppt/presentation.xml"))
    rels = etree.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
    rmap = {r.get("Id"): r.get("Target") for r in rels}
    out = []
    for s in pres.findall(".//p:sldIdLst/p:sldId", NS):
        t = rmap[s.get("{%s}id" % NS["r"])]
        out.append("ppt/" + t.lstrip("/").replace("ppt/", ""))
    return out


def norm(n):
    return n[2:] if n.startswith("!!") else n


def shapes(root):
    tree = root.find(".//p:cSld/p:spTree", NS)
    res = []
    for el in tree:
        tag = etree.QName(el).localname
        if tag not in ("sp", "pic", "grpSp", "graphicFrame", "cxnSp"):
            continue
        nv = el.find(".//p:cNvPr", NS)
        res.append((nv.get("name", ""), tag))
    return res


def transition(root):
    m = root.find(".//p159:morph", NS)
    tr = root.find(".//p:transition", NS)
    if m is not None:
        t = m.getparent()
        d = t.get("{%s}dur" % NS["p14"])
        return "MORPH", (int(d) / 1000 if d else None), m.get("option"), t.get("advTm")
    if tr is not None and len(tr):
        d = tr.get("{%s}dur" % NS["p14"])
        return etree.QName(tr[0]).localname, (int(d) / 1000 if d else None), None, tr.get("advTm")
    return "none", None, None, None


# ---------------------------------------------------------------- text layout lint
PX = 6350.0


def _text_rects(root, slide_w_px=1920, slide_h_px=1080, width_scale=1.0):
    """Visible text shapes -> list of (name, box, used_rect, overflow_px). Uses the real fonts."""
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import fonts
    except Exception:
        return []
    A = NS["a"]
    out = []
    tree = root.find(".//p:cSld/p:spTree", NS)
    for sp in tree.findall("p:sp", NS):
        tx = sp.find("p:txBody", NS)
        if tx is None:
            continue
        xf = sp.find("p:spPr/a:xfrm", NS)
        if xf is None or min(int(xf.get("rot") or 0) % 21600000, -int(xf.get("rot") or 0) % 21600000) > 8 * 60000:
            continue
        off, ext = xf.find("a:off", NS), xf.find("a:ext", NS)
        x, y = int(off.get("x")) / PX, int(off.get("y")) / PX
        w, h = int(ext.get("cx")) / PX, int(ext.get("cy")) / PX
        if x >= slide_w_px or y >= slide_h_px or x + w <= 0 or y + h <= 0:
            continue                                   # parked off-canvas
        bp = tx.find("a:bodyPr", NS)
        wrap_ = bp is None or bp.get("wrap") != "none"
        anchor = (bp.get("anchor") if bp is not None else None) or "t"
        lins = int(bp.get("lIns", 91440)) / PX if bp is not None else 14.4
        rins = int(bp.get("rIns", 91440)) / PX if bp is not None else 14.4
        tins = int(bp.get("tIns", 45720)) / PX if bp is not None else 7.2
        bins = int(bp.get("bIns", 45720)) / PX if bp is not None else 7.2
        tw = max(1, (w - lins - rins) * width_scale)   # <1.0 simulates a wider substitute font
        used_w = used_h = 0
        visible = False
        broken = []
        algn = "l"
        for p in tx.findall("a:p", NS):
            runs = p.findall("a:r", NS)
            ppr = p.find("a:pPr", NS)
            if ppr is not None and ppr.get("algn"):
                algn = ppr.get("algn")
            if not runs:
                epr = p.find("a:endParaRPr", NS)
                sz = int(epr.get("sz", 1800)) / 100 if epr is not None else 18
                used_h += sz * 2 * 1.2
                continue
            r0 = runs[0].find("a:rPr", NS)
            sz = int(r0.get("sz", 1800)) / 100 if r0 is not None else 18
            lat = r0.find("a:latin", NS) if r0 is not None else None
            fam = lat.get("typeface") if lat is not None else "Calibri"
            bold = r0 is not None and r0.get("b") == "1"
            spc = int(r0.get("spc", 0)) / 100 if r0 is not None else 0
            text = "".join((r.findtext("a:t", default="", namespaces=NS)) for r in runs)
            for r in runs:
                rp = r.find("a:rPr", NS)
                al = rp.find(".//a:alpha", NS) if rp is not None else None
                if al is None or int(al.get("val")) > 5000:
                    visible = True
            lead = 1.2
            ln = ppr.find("a:lnSpc", NS) if ppr is not None else None
            if ln is not None:
                if ln.find("a:spcPts", NS) is not None:
                    lead = int(ln.find("a:spcPts", NS).get("val")) / 100 / sz
                elif ln.find("a:spcPct", NS) is not None:
                    lead = int(ln.find("a:spcPct", NS).get("val")) / 100000 * 1.2
            bw, bh, _ = fonts.text_block(text, fam, sz, tw, bold=bold, spacing_pt=spc, leading=lead,
                                         wrap_text=wrap_)
            if wrap_:
                for word in text.split():
                    if fonts.measure(word, fam, sz, bold, spacing_pt=spc) > tw * 1.01:
                        broken.append(word)
            used_w, used_h = max(used_w, bw), used_h + bh
        if width_scale != 1.0 and not wrap_:
            used_w = used_w / width_scale   # unwrapped lines simply get wider under substitution
        if not visible:
            continue
        name = sp.find(".//p:cNvPr", NS).get("name", "")
        ux = x + lins + {"l": 0, "ctr": (tw - min(used_w, tw if wrap_ else used_w)) / 2,
                         "r": tw - min(used_w, tw if wrap_ else used_w)}.get(algn, 0)
        uw = used_w if not wrap_ else min(used_w, tw)
        if not wrap_:
            ux = x + lins + {"l": 0, "ctr": (tw - used_w) / 2, "r": tw - used_w}.get(algn, 0)
        inner_h = h - tins - bins
        uy = y + tins + {"t": 0, "ctr": (inner_h - used_h) / 2, "b": inner_h - used_h}.get(anchor, 0)
        overflow = max(0, used_h - inner_h) + (max(0, used_w - tw) if not wrap_ else 0)
        out.append((name, (x, y, w, h), (ux, uy, uw, used_h), overflow, broken))
    return out


def _small_text(root):
    """Visible, on-canvas text: [(name, smallest run pt, text)] — includes rotated notes and labels."""
    out = []
    for sp in root.iterfind(".//p:cSld/p:spTree/p:sp", NS):
        xf, tx = sp.find("p:spPr/a:xfrm", NS), sp.find("p:txBody", NS)
        if xf is None or tx is None:
            continue
        nm = sp.find(".//p:cNvPr", NS).get("name", "")
        if norm(nm) in FURNITURE or nm.startswith("amb-"):
            continue
        off, ext = xf.find("a:off", NS), xf.find("a:ext", NS)
        x, y = int(off.get("x")) / PX, int(off.get("y")) / PX
        w, h = int(ext.get("cx")) / PX, int(ext.get("cy")) / PX
        if x >= 1920 or y >= 1080 or x + w <= 0 or y + h <= 0:
            continue
        sizes, words = [], ""
        for r in tx.iterfind(".//a:r", NS):
            t = r.findtext("a:t", default="", namespaces=NS)
            rp = r.find("a:rPr", NS)
            al = rp.find(".//a:alpha", NS) if rp is not None else None
            if not t.strip() or (al is not None and int(al.get("val")) < 5000):
                continue
            words += t
            sizes.append(int(rp.get("sz", 1800)) / 100 if rp is not None else 18)
        if sizes:
            out.append((nm, min(sizes), words))
    return out


def _overlap(a, b):
    ax, ay, aw, ah = a; bx, by, bw, bh = b
    ix = max(0, min(ax + aw, bx + bw) - max(ax, bx))
    iy = max(0, min(ay + ah, by + bh) - max(ay, by))
    return ix * iy if min(ix, iy) > 14 else 0       # ignore descender/leading kisses


FURNITURE = {"brand", "pageno", "szpill", "szi"}


def geometry(root, emu_per_px=6350):
    """name -> (x, y, w, h, rot, alpha_hidden) in px for top-level shapes."""
    tree = root.find(".//p:cSld/p:spTree", NS)
    out = {}
    for el in tree:
        tag = etree.QName(el).localname
        if tag not in ("sp", "pic", "grpSp", "cxnSp"):
            continue
        nv = el.find(".//p:cNvPr", NS)
        xf = el.find("p:spPr/a:xfrm", NS)
        if xf is None:
            xf = el.find("p:grpSpPr/a:xfrm", NS)
        if xf is None:
            continue
        off, ext = xf.find("a:off", NS), xf.find("a:ext", NS)
        if off is None or ext is None:
            continue
        g = [int(off.get("x")) / emu_per_px, int(off.get("y")) / emu_per_px,
             int(ext.get("cx")) / emu_per_px, int(ext.get("cy")) / emu_per_px, int(xf.get("rot", 0)) / 60000]
        out[norm(nv.get("name", ""))] = g
    return out


def _text_sizes(root):
    """norm(name) -> (font size pt, box w px, box h px) of the first run of every text shape."""
    out = {}
    tree = root.find(".//p:cSld/p:spTree", NS)
    if tree is None:
        return out
    for sp in tree.findall(".//p:sp", NS):
        tx = sp.find("p:txBody", NS)
        if tx is None:
            continue
        rPr = tx.find(".//a:r/a:rPr", NS)
        if rPr is None:
            continue
        nv = sp.find(".//p:cNvPr", NS)
        xf = sp.find("p:spPr/a:xfrm", NS)
        if nv is not None and rPr.get("sz") and xf is not None:
            ext = xf.find("a:ext", NS)
            w = int(ext.get("cx")) / 6350 if ext is not None else 0
            h = int(ext.get("cy")) / 6350 if ext is not None else 0
            out[norm(nv.get("name", ""))] = (int(rPr.get("sz")) / 100, w, h)
    return out


def _shape_boxes(root, emu_per_px=6350):
    """Top-level shapes in z-order with rotated AABBs: (name, tag, (x,y,w,h), filled, alpha0, has_text)."""
    import math as _math
    tree = root.find(".//p:cSld/p:spTree", NS)
    out = []
    if tree is None:
        return out
    for el in tree:
        tag = etree.QName(el).localname
        if tag not in ("sp", "pic", "grpSp", "graphicFrame", "cxnSp"):
            continue
        nv = el.find(".//p:cNvPr", NS)
        xf = el.find("p:spPr/a:xfrm", NS)
        if xf is None:
            xf = el.find("p:grpSpPr/a:xfrm", NS)
        if xf is None:
            continue
        off, ext = xf.find("a:off", NS), xf.find("a:ext", NS)
        if off is None or ext is None:
            continue
        x, y = int(off.get("x")) / emu_per_px, int(off.get("y")) / emu_per_px
        w, h = int(ext.get("cx")) / emu_per_px, int(ext.get("cy")) / emu_per_px
        rot = int(xf.get("rot", 0)) / 60000
        if rot % 360:
            th = _math.radians(rot); cx, cy = x + w / 2, y + h / 2
            pts = [(cx + dx * _math.cos(th) - dy * _math.sin(th), cy + dx * _math.sin(th) + dy * _math.cos(th))
                   for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
            xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
            x, y, w, h = min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)
        filled = alpha0 = False
        spPr = el.find("p:spPr", NS)
        if spPr is not None:
            for ch in spPr:
                if etree.QName(ch).localname in ("solidFill", "gradFill", "blipFill", "pattFill"):
                    filled = True
                    a = ch.find(".//a:alpha", NS)
                    if a is not None and int(a.get("val", 100000)) < 3000:
                        alpha0 = True
        g_ = el.find("p:spPr/a:prstGeom", NS)
        if g_ is not None and (g_.get("prst") in ("blockArc", "donut", "arc") or (rot % 180 and min(int(ext.get("cx")), int(ext.get("cy"))) < 14 * emu_per_px)):
            filled = False                 # hollow ring or tilted stroke: its bounding box is mostly empty
        has_text = tag == "sp" and el.find(".//p:txBody//a:t", NS) is not None
        out.append(((nv.get("name", "") if nv is not None else ""), tag, (x, y, w, h), filled, alpha0, has_text))
    return out


CHART_EL = "{http://schemas.openxmlformats.org/drawingml/2006/chart}chart"


def motion_strength(pg, cg):
    """Largest visible change between two keyframes (px; rotation counted as arc length)."""
    best = 0.0
    for n in set(pg) & set(cg):
        if n in FURNITURE or n.startswith("amb-"):   # furniture and the ambient layer don't count
            continue
        a, b = pg[n], cg[n]
        on = lambda g: g[0] + g[2] > 0 and g[0] < 1920 and g[1] + g[3] > 0 and g[1] < 1080
        if not (on(a) or on(b)):
            continue
        move = ((a[0] + a[2] / 2 - b[0] - b[2] / 2) ** 2 + (a[1] + a[3] / 2 - b[1] - b[3] / 2) ** 2) ** 0.5
        size = max(abs(a[2] - b[2]), abs(a[3] - b[3]))
        rot = abs(a[4] - b[4]) % 360
        rot = min(rot, 360 - rot) / 360 * 3.14 * max(a[2], a[3])
        best = max(best, move, size, min(rot, 2000))
    return best


AM3D = "http://schemas.microsoft.com/office/drawing/2017/model3d"


def models3d(root, emu_per_px=6350):
    """[(name, x, y, w, h, roty, rotx)] for native 3D models on a slide."""
    out = []
    for m in root.iter("{%s}model3d" % AM3D):
        gf = m.getparent().getparent().getparent()          # graphicData > graphic > graphicFrame
        nv = gf.find(".//p:cNvPr", NS)
        off = gf.find("p:xfrm/a:off", NS)
        ext = gf.find("p:xfrm/a:ext", NS)
        rot = m.find(".//{%s}rot" % AM3D)
        out.append((nv.get("name", "") if nv is not None else "", int(off.get("x")) / emu_per_px,
                    int(off.get("y")) / emu_per_px, int(ext.get("cx")) / emu_per_px, int(ext.get("cy")) / emu_per_px,
                    int(rot.get("ay", 0)) / 60000 if rot is not None else 0,
                    int(rot.get("ax", 0)) / 60000 if rot is not None else 0))
    return out


def _rubber(path):
    from pptx import Presentation
    from motion import frozen
    try:
        return frozen(Presentation(path))
    except Exception:
        return []


def main(path, verbose=False, expect=None):
    z = zipfile.ZipFile(path)
    errors = warns = 0
    prev = None
    order = slide_order(z)
    morphs = 0
    tags = []
    weak = flat = 0
    moves = []
    prev_geo = {}
    prev_models = []
    prev_sizes = {}
    prev_used_h = {}
    notes_missing = 0
    for i, sp in enumerate(order, 1):
        root = etree.fromstring(z.read(sp))
        shp = shapes(root)
        kind, dur, opt, adv = transition(root)
        morphs += kind == "MORPH"
        names = [n for n, _ in shp]
        line = f"Slide {i:>2}: {kind:<6}" + (f" {dur:.1f}s" if dur else "      ") + \
               (f" {opt}" if opt and opt != "byObject" else "") + (f" auto@{int(adv)/1000:.1f}s" if adv else "") + \
               f"  shapes={len(shp)}"
        msgs = []
        seen = {}
        for n, t in shp:
            key = norm(n)
            if key in seen:
                msgs.append(f"  ERROR duplicate name '{n}'"); errors += 1
            seen[key] = t
        defaults = [n for n in names if DEFAULT.match(n)]
        if defaults:
            msgs.append(f"  WARN  default names: {defaults[:6]}{' …' if len(defaults) > 6 else ''}"); warns += 1
        geo = geometry(root)
        mods = models3d(root)
        for m in mods:                                   # 3D models morph too: orbit counts as rotation
            geo[norm(m[0])] = [m[1], m[2], m[3], m[4], m[5]]
            if norm(m[0]) not in {norm(n) for n, _ in shp}:
                shp.append((m[0], "graphicFrame"))
        if len(mods) > 1:
            msgs.append(f"  WARN  {len(mods)} 3D models on one slide — keep ONE hero model (heavy file, confusing morph)")
            warns += 1
        if mods and prev_models:
            a3, b3 = prev_models[0], mods[0]
            if a3[0] != b3[0]:
                msgs.append(f"  WARN  3D model renamed '{a3[0]}' -> '{b3[0]}' — it will not morph"); warns += 1
            ar = (b3[3] * b3[4]) / max(1, a3[3] * a3[4])
            dy = abs((b3[5] - a3[5] + 180) % 360 - 180)
            if 0.67 < ar < 1.5 and dy < 30:
                msgs.append(f"  WARN  3D camera barely changes (area ×{ar:.2f}, orbit {dy:.0f}°) — "
                            "change size ≥1.5× or orbit 30–90°"); warns += 1
            if dy > 100:
                msgs.append(f"  WARN  3D orbit jumps {dy:.0f}° — over ~90° disorients; add a keyframe"); warns += 1
        prev_models = mods
        if kind == "MORPH" and dur and dur > 2.5:
            msgs.append(f"  WARN  Morph runs {dur:.1f}s — over ~2s it feels like a cutscene the presenter "
                        f"waits for; pro range is 0.75-1.5s for content, up to ~2s for a camera move")
            warns += 1
        if kind == "MORPH" and any(el.tag == CHART_EL for el in root.iter()):
            msgs.append("  WARN  native chart on a Morph slide — charts do not morph, they crossfade; "
                        "build the bars from shapes (recipes R12) or freeze the chart as a picture for zoom moves")
            warns += 1
        sizes = _text_sizes(root)
        rects_all = _text_rects(root)   # reused by the text-layout checks below
        cur_used_h = {norm(nm): used[3] for nm, _bx, used, _ov, _br in rects_all}
        if kind == "MORPH" and prev_sizes:
            worst = None
            for nm in set(sizes) & set(prev_sizes):
                a, aw, ah = prev_sizes[nm]; b, bw, bh = sizes[nm]
                if a and b and max(a, b) / min(a, b) > 1.3 and (worst is None or max(a, b) / min(a, b) > worst[3]):
                    # A safe "zoom morph": the GLYPH height scales with the font (no vertical
                    # reflow mid-flight) and the box width narrows no faster than the glyphs (no
                    # mid-morph re-wrap). Box height alone misjudges bottom-anchored hero titles
                    # whose box is deliberately taller than the glyphs.
                    fr = b / a
                    uh_a, uh_b = prev_used_h.get(nm, 0), cur_used_h.get(nm, 0)
                    hr = (uh_b / uh_a) if uh_a and uh_b else (bh / ah if ah and bh else 0)
                    zoom_morph = bool(aw and bw) and hr and abs(hr - fr) / fr < 0.15 and (bw / aw) >= fr * 0.85
                    worst = (nm, a, b, max(a, b) / min(a, b), zoom_morph)
            if worst:
                if worst[4]:
                    msgs.append(f"  info  '{worst[0]}' shrinks {worst[1]:.0f}pt -> {worst[2]:.0f}pt with its box "
                                f"(zoom morph — fine in PowerPoint 365, crossfades elsewhere)")
                else:
                    msgs.append(f"  WARN  '{worst[0]}' changes font size {worst[1]:.0f}pt -> {worst[2]:.0f}pt: "
                                f"keep the point size the same on both keyframes and morph position/box instead "
                                f"(size morphs crossfade and re-wrap outside PowerPoint 365)")
                    warns += 1
        prev_sizes = sizes
        prev_used_h = cur_used_h
        parked = sum(1 for n, g in geo.items() if not (g[0] + g[2] > 0 and g[0] < 1920 and g[1] + g[3] > 0 and g[1] < 1080))
        if parked > 110:
            msgs.append(f"  WARN  {parked} parked (off-canvas) objects — drop the ones neither neighbour needs"); warns += 1
        if kind == "MORPH" or i == 1:
            has_notes = any(n.startswith("ppt/notesSlides/") for n in z.namelist()) and _has_notes(z, sp)
            notes_missing += 0 if has_notes else 1
        visible = [n for n, g in geo.items() if n not in FURNITURE and not n.startswith("amb-") and g[0] + g[2] > 0 and g[0] < 1920
                   and g[1] + g[3] > 0 and g[1] < 1080]
        if len(visible) == 0:
            msgs.append("  WARN  slide has NO visible content (everything parked off-canvas or transparent) — "
                        "a blank frame reads as a glitch; give it a title beat, or park content just entering the edge")
            warns += 1; flat += 1
        elif len(visible) < 4:
            msgs.append(f"  info  only {len(visible)} visible objects — fine for a poster beat, flat if it is a content slide")
            flat += 1
        if kind == "MORPH" and prev is not None:
            ms = motion_strength(prev_geo, geo)
            pk_ = {norm(n) for n, _ in prev}; ck_ = {norm(n) for n, _ in shp}
            changed = len({n for n in (pk_ ^ ck_) - FURNITURE if not n.startswith("amb-")})
            if ms < 60 and changed <= 2:
                msgs.append(f"  WARN  weak motion: biggest change is {int(ms)}px — this keyframe barely moves "
                            "(use a kit, or give it a real move: travel, scale, rotate, reveal)")
                warns += 1; weak += 1
            moves.append(ms)
            pk = {norm(n): t for n, t in prev}
            ck = {norm(n): t for n, t in shp}
            common = set(pk) & set(ck)
            if not common:
                msgs.append("  WARN  Morph slide shares NO names with previous slide -> plain crossfade (fine at a scene change, otherwise check names)"); warns += 1
            for n in sorted(common):
                if pk[n] != ck[n]:
                    msgs.append(f"  WARN  '{n}' changes kind {pk[n]} -> {ck[n]} (crossfades)"); warns += 1
            new = sorted(set(ck) - set(pk)); gone = sorted(set(pk) - set(ck))
            if verbose or len(new) + len(gone) <= 6:
                if new:
                    msgs.append(f"  info  fades in: {new}")
                if gone:
                    msgs.append(f"  info  fades out: {gone}")
            else:
                msgs.append(f"  info  {len(new)} fade in, {len(gone)} fade out")
            msgs.append(f"  info  morphing pairs: {len(common)}")
        # text layout: overflow + overlaps (measured with the real fonts)
        rects = rects_all
        for nm, box, used, ov, broken in rects:
            if ov > 40:
                msgs.append(f"  ERROR text overflows its box by ~{int(ov)}px: '{nm}' — it will run into "
                            "other text; shorten it, widen the box or fit=True")
                errors += 1
            elif ov > 12:
                msgs.append(f"  WARN  text overflows its box by ~{int(ov)}px: '{nm}' (shorten, widen, or fit=True)")
                warns += 1
            if broken:
                msgs.append(f"  WARN  word too wide for its box, it will break mid-word: {broken[:3]} in '{nm}'")
                warns += 1
        for i_ in range(len(rects)):
            for j_ in range(i_ + 1, len(rects)):
                a_, b_ = rects[i_][2], rects[j_][2]
                inter = _overlap(a_, b_)
                small = min(a_[2] * a_[3], b_[2] * b_[3]) or 1
                if inter > 0.15 * small and inter > 1500:
                    msgs.append(f"  ERROR text overlaps: '{rects[i_][0]}' x '{rects[j_][0]}' — the words sit "
                                "on top of each other; stack them by measured height or shorten one")
                    errors += 1
                elif inter > 0.04 * small and inter > 300:
                    msgs.append(f"  WARN  text overlaps: '{rects[i_][0]}' x '{rects[j_][0]}'")
                    warns += 1
        # Font-substitution simulation: measure every block ~18% wider (as if the audience's
        # PowerPoint/LibreOffice lacks the deck fonts and substitutes a wider face) and flag stacks that
        # only collide that way — fragile layout, invisible to real-font measurement.
        real_by = {nm: used for nm, _b, used, _o, _br in rects}
        sim = _text_rects(root, width_scale=0.75)
        sim_warned = 0
        for i_ in range(len(sim)):
            for j_ in range(i_ + 1, len(sim)):
                if real_by.get(sim[i_][0]) and real_by.get(sim[j_][0]) and \
                        _overlap(real_by[sim[i_][0]], real_by[sim[j_][0]]) > 0:
                    continue   # already warned above with real fonts
                a_, b_ = sim[i_][2], sim[j_][2]
                inter = _overlap(a_, b_)
                small = min(a_[2] * a_[3], b_[2] * b_[3]) or 1
                if inter > 0.10 * small and inter > 600 and sim_warned < 2:
                    msgs.append(f"  WARN  '{sim[i_][0]}' x '{sim[j_][0]}' collide if the font is substituted "
                                f"(simulated wider type) — bottom-anchor the title or give the stack air")
                    warns += 1; sim_warned += 1
        boxes = _shape_boxes(root)
        zof = {b[0]: i for i, b in enumerate(boxes)}
        hits = []
        for nm, _box, used, _ov, _br in rects:
            zi = zof.get(nm, -1)
            uarea = max(used[2] * used[3], 1)
            for bi, (bnm, btag, bb, bfilled, balpha0, btext) in enumerate(boxes):
                if bnm == nm or btext or balpha0 or "mask" in bnm:
                    continue
                bx, by, bw, bh = bb
                if bx + bw <= 0 or by + bh <= 0 or bx >= 1920 or by >= 1080:
                    continue
                ix = max(0, min(bx + bw, used[0] + used[2]) - max(bx, used[0]))
                iy = max(0, min(by + bh, used[1] + used[3]) - max(by, used[1]))
                if ix <= 0 or iy <= 0:
                    continue
                if bh <= 12 and bw >= 70 and ix > 40 and iy >= max(1.0, bh * 0.5):
                    hits.append(f"line '{bnm}' crosses text '{nm}'")
                elif bw <= 12 and bh >= 70 and iy > 30 and ix >= max(1.0, bw * 0.5):
                    hits.append(f"line '{bnm}' crosses text '{nm}'")
                elif bi > zi and bfilled and btag in ("sp", "pic") and ix * iy > 0.2 * uarea and ix * iy > 400:
                    hits.append(f"shape '{bnm}' covers text '{nm}'")
        for htxt in hits[:6]:
            bad = htxt.startswith("shape")
            msgs.append(f"  {'ERROR' if bad else 'WARN '} {htxt} — move it clear of the text or draw it behind "
                        "(shapes/lines must never cross glyphs)")
            errors += bad; warns += not bad
        for nm, sz, txt in _small_text(root):
            if sz < 11 or (len(txt) >= 40 and sz < 13):
                msgs.append(f"  ERROR text too small to read from the back row: '{nm}' {sz:.0f}pt — \"{txt[:40]}\" "
                            "(shorten it, split the slide, or use a roomier kit)")
                errors += 1
            elif len(txt) >= 40 and sz < 15:
                msgs.append(f"  WARN  small body text: '{nm}' {sz:.0f}pt (aim for 16pt+)")
                warns += 1
            if txt.rstrip().endswith(("…", "...")):
                msgs.append(f"  WARN  text looks cut off: '{nm}' ends with an ellipsis — show the full sentence")
                warns += 1
        if len(hits) > 6:
            msgs.append(f"  WARN  …and {len(hits) - 6} more shape-over-text hits on this slide")
            warns += 1
        cs = root.find("p:cSld", NS)
        tag = (cs.get("name") or "")
        if tag.startswith("mk:"):
            tags.append((i, tag.split(":")[1]))
        print(line)
        for m in msgs:
            print(m)
        prev = shp
        prev_geo = geo
    # variety report (scenes tagged via scene(tag=...))
    if tags:
        scenes = []
        for i, t in tags:
            if not scenes or scenes[-1][1] != t or scenes[-1][2] != i - 1:
                scenes.append([i, t, i])
            else:
                scenes[-1][2] = i
        from collections import Counter
        c = Counter(t for _, t, _ in scenes)
        print(f"\nScenes / mechanics ({len(scenes)} scenes, {len(c)} different mechanics):")
        for a_, t, b_ in scenes:
            print(f"  slides {a_}-{b_}: {t}")
        for t, n in c.items():
            if n > 3:   # a motif may return (with variation); more than 3 times becomes a template
                print(f"  WARN  mechanic '{t}' used in {n} scenes — a recurring motif is fine, but change its camera/scale/state (ideation.md §5)")
                warns += 1
        for k_ in range(1, len(scenes)):
            if scenes[k_][1] == scenes[k_ - 1][1]:
                print(f"  WARN  two scenes in a row use '{scenes[k_][1]}'")
                warns += 1
    if moves:
        moves.sort()
        print(f"\nMotion: median biggest move per transition {int(moves[len(moves) // 2])}px, "
              f"{weak} weak transitions, {flat} sparse slides")
        if weak > max(1, len(moves) // 8):
            print("  WARN  many weak transitions — the deck will feel static; build those scenes from kits")
            warns += 1
    if notes_missing:
        print(f"\nSpeaker notes: {notes_missing} slide(s) without notes — add \"notes\" to the plan scenes "
              "(narration carries what a minimal morph slide does not say)")
    for i_, nm_, d_ in _rubber(path)[:12]:
        print(f"  ERROR rubber shape on slide {i_}: '{nm_}' changes its freeform outline, so PowerPoint stretches it "
              "(it swells, then snaps). Use presets, bars (add_line) or keep the outline constant")
        errors += 1
    if len(order) > 4 and morphs < 0.85 * (len(order) - 1):
        print(f"\n  WARN  only {morphs} of {len(order)} slides arrive by Morph: the deck will feel like plain fades. Build with "
              "build_from_plan.py (it links scenes) or call motion.link()")
        warns += 1
    if expect is not None and len(order) != expect:
        print(f"\nERROR  deck has {len(order)} slides, the user asked for {expect}")
        errors += 1
    print(f"\n{len(order)} slides, {morphs} with Morph, {errors} errors, {warns} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(errors="replace")
    exp = int(sys.argv[sys.argv.index("--expect") + 1]) if "--expect" in sys.argv else None
    sys.exit(main(sys.argv[1], "--verbose" in sys.argv, exp))
