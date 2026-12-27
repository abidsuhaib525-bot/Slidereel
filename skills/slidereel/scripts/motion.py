"""
motion.py — makes a whole deck move, and lets you SEE the movement.

link(prs)       run by build_from_plan.py after every build:
                1. scene changes become Morphs: the last frame of one scene and the first frame of the next are paired
                   (title with title, card with card, disc with disc), so shapes turn into the next scene's shapes;
                2. anything that would only fade in or out gets a travelling partner: new cards, icons and their words
                   fly in from the nearest edge as one unit, loose text rises into place, old objects leave the other way.
frozen(prs)     finds freeforms whose outline changes between two Morph slides. PowerPoint stretches those like a rubber
                picture (a flat line first swells, then snaps into the curve), so kits must not do it.

    python3 motion.py deck.pptx out.gif [--slides 3-6]     # in-between frames of the Morphs, LibreOffice only
    python3 motion.py deck.pptx sheet.png --sheet          # the same as a contact sheet (start, 25 %, 50 %, 75 %, end)
"""
from __future__ import annotations

import copy
import math
import os
import re
import sys

from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

A = "http://schemas.openxmlformats.org/drawingml/2006/main"
P = "http://schemas.openxmlformats.org/presentationml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
P159 = "http://schemas.microsoft.com/office/powerpoint/2015/09/main"
NS = {"a": A, "p": P, "r": R}
PX = 6350
W, H = 1920, 1080


# ------------------------------------------------------------------------------------ reading slides
class Obj:
    """One top-level object of a slide, in px."""

    def __init__(self, el, z):
        self.el, self.z = el, z
        self.tag = etree.QName(el).localname
        self.nv = el.find(".//p:cNvPr", NS)
        self.name = self.nv.get("name", "") if self.nv is not None else ""
        self.xf = el.find("p:spPr/a:xfrm", NS)
        if self.xf is None:
            self.xf = el.find("p:grpSpPr/a:xfrm", NS)
        self.ok = self.xf is not None and self.xf.find("a:off", NS) is not None
        if not self.ok:
            return
        o, e = self.xf.find("a:off", NS), self.xf.find("a:ext", NS)
        self.x, self.y, self.w, self.h = int(o.get("x")) / PX, int(o.get("y")) / PX, int(e.get("cx")) / PX, int(e.get("cy")) / PX
        self.rot = int(self.xf.get("rot", 0)) / 60000
        g = el.find("p:spPr/a:prstGeom", NS)
        self.geom = g.get("prst") if g is not None else ("free" if el.find("p:spPr/a:custGeom", NS) is not None else self.tag)
        self.text = "".join(t.text or "" for t in el.iterfind(".//a:t", NS)).strip()
        sz = [int(r.get("sz", 1800)) / 100 for r in el.iterfind(".//a:r/a:rPr", NS)]
        self.pt = max(sz or [0])

    @property
    def on(self):
        return self.ok and self.x < W and self.y < H and self.x + self.w > 0 and self.y + self.h > 0

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    def move(self, dx, dy):
        o = self.xf.find("a:off", NS)
        o.set("x", str(int((self.x + dx) * PX)))
        o.set("y", str(int((self.y + dy) * PX)))


def objects(slide):
    out = []
    for z, el in enumerate(slide.shapes._spTree):
        if etree.QName(el).localname in ("sp", "pic", "grpSp"):
            o = Obj(el, z)
            if o.ok and not o.name.startswith(("amb-", "!!amb")):
                out.append(o)
    return out


def _hidden(o):
    """Fully transparent on this slide."""
    al = [int(a.get("val", 100000)) for a in o.el.iterfind(".//a:alpha", NS)]
    fills = o.el.find("p:spPr/a:solidFill", NS)
    if o.text:
        runs = o.el.findall(".//a:r/a:rPr", NS)
        return bool(runs) and all((r.find(".//a:alpha", NS) is not None and int(r.find(".//a:alpha", NS).get("val")) < 3000) for r in runs)
    return fills is not None and bool(al) and max(al) < 3000


def is_morph(slide):
    return slide._element.find(".//{%s}morph" % P159) is not None


# ------------------------------------------------------------------------------------ linking
def _pair(A_, B_, used, calm=False):
    """Match shapes without words across a scene change: same preset outline, similar size, near each other."""
    pairs = []
    cand = [a for a in A_ if not a.text and a.geom not in ("free", "pic", "grpSp") and a.w * a.h > 900 and a.on and not _hidden(a)]
    for b in sorted([b for b in B_ if not b.text and b.geom not in ("free", "pic", "grpSp") and b.w * b.h > 900 and b.on and not _hidden(b)],
                    key=lambda q: -q.w * q.h):
        best, cost = None, 1e9
        for a in cand:
            if a.name in used or a.geom != b.geom:
                continue
            if min(a.w, a.h) < 14 or min(b.w, b.h) < 14:      # rules only pair with rules
                if not (min(a.w, a.h) < 14 and min(b.w, b.h) < 14 and (a.w > a.h) == (b.w > b.h)):
                    continue
            ratio = abs(math.log((a.w * a.h) / (b.w * b.h)))
            if calm and (min(a.w, a.h, b.w, b.h) < 14 or abs(a.rot - b.rot) > 1 or ratio > 1.6
                         or abs(math.log((a.w / a.h) / (b.w / b.h))) > 0.45):
                continue                                       # no tilting, squashing or stray rules on the way
            if a.geom in ("ellipse", "arc", "blockArc") and abs(math.log((a.w / a.h) / (b.w / b.h))) > 0.5:
                continue                                       # a disc never becomes a flat oval
            c = ratio * 320 + math.hypot(a.cx - b.cx, a.cy - b.cy) * 0.6
            if c < cost and ratio < 3.4:
                best, cost = a, c
        if best is not None:
            pairs.append((b.name, best.name))
            used.add(best.name)
    return pairs


def _titles(objs):
    top = [o for o in objs if o.text and o.on and not _hidden(o) and o.y < 420 and not o.name.endswith(("brand", "pageno"))]
    if not top:
        return None, None
    t = max(top, key=lambda o: o.pt)
    small = [o for o in top if o is not t and o.y <= t.y + 4 and 12 <= o.pt <= 18 and t.y - o.y < 130 and abs(o.x - t.x) < 60]
    return t, (max(small, key=lambda o: o.y) if small else None)


def _clone(o, src, dst):
    """Copy an object to another slide (pictures keep their media)."""
    el = copy.deepcopy(o.el)
    for n in el.iter():
        for k, v in list(n.attrib.items()):
            if k.startswith("{%s}" % R):
                try:
                    rel = src.part.rels[v]
                    if n.tag.endswith(("hlinkClick", "hlinkHover")):
                        continue
                    n.set(k, dst.part.relate_to(rel._target, rel.reltype))
                except Exception:
                    pass
    for h in list(el.iter("{%s}hlinkClick" % A, "{%s}hlinkHover" % A)):
        h.getparent().remove(h)
    dst.shapes._spTree.append(el)
    ids = [int(q.get("id")) for q in dst.shapes._spTree.iter("{%s}cNvPr" % P)]
    el.find(".//p:cNvPr", NS).set("id", str(max(ids + [1]) + 1))
    return Obj(el, 0)


def _fade_text(o):
    for rp in o.el.iterfind(".//a:r/a:rPr", NS):
        c = rp.find("a:solidFill", NS)
        if c is not None and len(c):
            for a in c[0].findall("a:alpha", NS):
                c[0].remove(a)
            etree.SubElement(c[0], "{%s}alpha" % A).set("val", "0")


def _vector(o, enter):
    """Off-canvas displacement: toward the nearest side, wide things from below."""
    if o.w > 900 or 700 < o.cx < 1220:
        up = o.cy < 380 and (o.w > 900 or o.w < 200)
        dy = -(o.y + o.h + 60) if up else (H - o.y + 60)
        return 0, dy
    return ((W - o.x + 60) if o.cx >= 960 else -(o.x + o.w + 60)), 0


def _clear(o, v):
    """Lengthen a displacement until the whole (possibly rotated) object is outside the slide."""
    a = math.radians(o.rot)
    hw = (abs(o.w * math.cos(a)) + abs(o.h * math.sin(a))) / 2 + 40
    hh = (abs(o.w * math.sin(a)) + abs(o.h * math.cos(a))) / 2 + 40
    dx, dy = v
    if dx > 0:
        dx = max(dx, W + hw - o.cx)
    elif dx < 0:
        dx = min(dx, -hw - o.cx)
    elif dy > 0:
        dy = max(dy, H + hh - o.cy)
    else:
        dy = min(dy, -hh - o.cy)
    return dx, dy


def _ghosts(names, objs, src, dst, enter, cap, stay=(), mode="full"):
    """Put partners of `names` (visible on src) on dst, outside the canvas or transparent."""
    vis = [o for o in objs if o.name in names and o.on and not _hidden(o)]
    boxes = [o for o in vis if not o.text and o.w * o.h > 9000]
    vec = {}
    for o in vis:
        host = [b for b in boxes if b is not o and b.x - 8 <= o.cx <= b.x + b.w + 8 and b.y - 8 <= o.cy <= b.y + b.h + 8 and b.w * b.h > o.w * min(o.h, 200) * 0.6]
        host = [b for b in host if b.x > -20 and b.x + b.w < W + 20] or host      # a backdrop orb carries nothing
        root = max(host, key=lambda b: b.w * b.h) if host else (o if not o.text or o in boxes else None)
        vec[id(o)] = _vector(root, enter) if root is not None else None
    n = 0
    for o in sorted(vis, key=lambda q: -(q.w * q.h) if not q.text else -1e9):
        if n >= cap:
            break
        if mode != "full" and (vec[id(o)] is None or (min(o.w, o.h) < 24 and not any(b is not o and b.x - 8 <= o.cx <= b.x + b.w + 8 and b.y - 8 <= o.cy <= b.y + b.h + 8 for b in boxes))):
            continue                                   # loose words, dots and rules fade in where they stand
        g = _clone(o, src, dst)
        v = vec[id(o)]
        if v is None:
            # loose words: the new column rises from below while the old one leaves upward like a film reel, or
            # sideways when a headline stays above it: two texts never sit on top of each other half way through
            if enter:
                g.move(0, H)
            elif o.w > 1000 or not any(t.x < o.x + o.w and t.x + t.w * 0.9 > o.x and t.y < o.y for t in stay):
                g.move(0, -H)
            else:
                g.move((W - o.x + 40) if o.cx > 960 else -(o.x + o.w + 40), 0)
        else:
            g.move(*_clear(o, v))
        n += 1
    return n


def link(prs, scenes, morph_scenes=True, dur=1.2, mode="calm"):
    """scenes: [(first, last)] 0-based slide ranges. Returns (scene links, partners added).
    calm (default): inside a scene the kit's own choreography is left alone and words change by a soft fade in place; only at a
    scene change do new cards travel in, carrying their words. full: every arrival and departure travels (loud, for short decks)."""
    from morphkit import set_morph
    slides = list(prs.slides)
    linked = 0
    if morph_scenes:
        for (a0, a1), (b0, b1) in zip(scenes, scenes[1:]):
            A_, B_ = objects(slides[a1]), objects(slides[b0])
            in_b = {o.name for i in range(b0, b1 + 1) for o in objects(slides[i])}
            ren, used = {}, set()
            (ta, ka), (tb, kb) = _titles(A_), _titles(B_)
            for x, y in ((ta, tb), (ka, kb)):
                if x is not None and y is not None and x.text == y.text and x.name != y.name and x.name not in in_b:
                    ren[y.name] = x.name
                    used.add(x.name)
            for bn, an in _pair(A_, B_, used, mode != "full"):
                if an not in in_b and bn not in ren and bn != an:
                    ren[bn] = an
            for i in range(b0, b1 + 1):
                for o in objects(slides[i]):
                    if o.name in ren:
                        o.nv.set("name", ren[o.name])
            sld = slides[b0]._element
            adv = sld.find(".//p:transition", NS)
            tm = adv.get("advTm") if adv is not None else None
            set_morph(slides[b0], dur, "byObject", advance_after=int(tm) / 1000 if tm is not None else None)
            linked += 1
    # one name, two different texts: PowerPoint would cross-fade them on the same spot. Give the new text its own name.
    for i in range(1, len(slides) if mode == "full" else 1):
        if not is_morph(slides[i]):
            continue
        prev = {o.name: o for o in objects(slides[i - 1])}
        for o in objects(slides[i]):
            q = prev.get(o.name)
            if q is not None and o.text and q.text and o.text != q.text and not o.name.endswith("pageno") and o.el.find("p:spPr/a:prstGeom", NS) is not None \
                    and not _hidden(o) and not _hidden(q) and max(len(o.text), len(q.text)) > 3 and "byChar" not in etree.tostring(slides[i]._element).decode() \
                    and "byWord" not in etree.tostring(slides[i]._element).decode():
                old, new = o.name, re.sub(r"~\d+$", "", o.name) + f"~{i}"
                for j in range(i, len(slides)):              # rename as long as the same words stay on screen
                    m = next((z for z in objects(slides[j]) if z.name == old), None)
                    if m is None or m.text != o.text:
                        break
                    m.nv.set("name", new)
    # partners: read every slide first, then add, so a ghost never becomes the source of another ghost
    O = [objects(s) for s in slides]
    jobs = {}
    starts = {b0 for b0, _ in scenes[1:]}
    for i in range(1, len(slides)):
        if not is_morph(slides[i]):
            continue
        if mode != "full" and i not in starts:
            continue
        na, nb = {o.name for o in O[i - 1]}, {o.name for o in O[i]}
        jobs.setdefault(i - 1, []).append((nb - na, i, True, 42 if mode == "full" else 90))
        if mode == "full":
            jobs.setdefault(i, []).append((na - nb, i - 1, False, 24))
    added = 0
    for dst, lst in jobs.items():
        have = {o.name for o in O[dst]}
        for names, src, enter, cap in sorted(lst, key=lambda q: not q[2]):
            names = names - have
            same = {(o.name, o.text) for o in O[dst]}
            stay = [o for o in O[src] if o.text and o.pt >= 24 and (o.name, o.text) in same and o.on]
            added += _ghosts(names, O[src], slides[src], slides[dst], enter, cap, stay, mode)
            have |= names
    return linked, added


# ------------------------------------------------------------------------------------ outline check
def _outline(o):
    pts = []
    for path in o.el.iterfind(".//a:custGeom//a:path", NS):
        w, h = float(path.get("w") or 1) or 1, float(path.get("h") or 1) or 1
        pts += [(int(p.get("x")) / w, int(p.get("y")) / h) for p in path.iter("{%s}pt" % A)]
    return pts


def frozen(prs):
    """[(slide number, name, size of the change 0-1)] for freeforms that change outline during a Morph."""
    out, prev = [], None
    for i, s in enumerate(prs.slides, 1):
        cur = {o.name: o for o in objects(s) if o.geom == "free"}
        if prev and is_morph(s):
            for n, o in cur.items():
                q = prev.get(n)
                if q is None or not (o.on or q.on) or _hidden(o) or _hidden(q):
                    continue
                a, b = _outline(q), _outline(o)
                d = 1.0 if len(a) != len(b) else max([math.hypot(x0 - x1, y0 - y1) for (x0, y0), (x1, y1) in zip(a, b)] or [0])
                flat = min(q.w, q.h) < 14 or min(o.w, o.h) < 14
                squash = max(q.w / max(o.w, 1), o.w / max(q.w, 1)) * max(q.h / max(o.h, 1), o.h / max(q.h, 1)) if flat else 1
                if d > 0.04 or squash > 6:
                    out.append((i, n, round(min(1, d), 2)))
        prev = cur
    return out


# ------------------------------------------------------------------------------------ simulated Morph
def _hexmix(a, b, t):
    return "".join("%02X" % round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (0, 2, 4))


def _alpha(el, f):
    for c in el.iter("{%s}srgbClr" % A):
        a = c.find("a:alpha", NS)
        if a is None:
            a = etree.SubElement(c, "{%s}alpha" % A)
            a.set("val", "100000")
        a.set("val", str(int(int(a.get("val")) * f)))
    for b in el.iter("{%s}blip" % A):
        a = b.find("a:alphaModFix", NS)
        if a is None:
            a = etree.Element("{%s}alphaModFix" % A)
            a.set("amt", "100000")
            b.insert(0, a)
        a.set("amt", str(int(int(a.get("amt")) * f)))


def _ease(t):
    return t * t * (3 - 2 * t)


def inbetween(prs, i, t):
    """Append a slide that approximates the Morph from slide i-1 to slide i at time t (0-1)."""
    slides = list(prs.slides)
    a, b = slides[i - 1], slides[i]
    e = _ease(t)
    new = prs.slides.add_slide(prs.slide_layouts[6])
    bg = b._element.find("p:cSld/p:bg", NS)
    if bg is not None:
        bg2 = copy.deepcopy(bg)
        for n in bg2.iter():
            for k, v in list(n.attrib.items()):
                if k.startswith("{%s}" % R):
                    rel = b.part.rels[v]
                    n.set(k, new.part.relate_to(rel._target, rel.reltype))
        c = new._element.find("p:cSld", NS)
        c.insert(0, bg2)
    A_ = {o.name: o for o in [Obj(x, 0) for x in a.shapes._spTree if etree.QName(x).localname in ("sp", "pic", "grpSp")] if o.ok}
    B_ = [o for o in [Obj(x, 0) for x in b.shapes._spTree if etree.QName(x).localname in ("sp", "pic", "grpSp")] if o.ok]
    nb = {o.name for o in B_}
    for o in A_.values():
        if o.name not in nb and o.on:
            g = _clone(o, a, new)
            _alpha(g.el, max(0, 1 - 2 * e))
    for o in B_:
        q = A_.get(o.name)
        if q is None:
            if o.on:
                g = _clone(o, b, new)
                _alpha(g.el, max(0, 2 * e - 1))
            continue
        x, y, w, h = (u + (v - u) * e for u, v in ((q.x, o.x), (q.y, o.y), (q.w, o.w), (q.h, o.h)))
        if x > W or y > H or x + w < 0 or y + h < 0:
            continue
        dr = (o.rot - q.rot + 180) % 360 - 180
        same = q.text == o.text
        same_shape = o.geom != "free" or _outline(o) == _outline(q)
        for src_o, src_s, f in (((o, b, 1.0),) if same and same_shape else ((q, a, 1 - e), (o, b, e))):
            g = _clone(src_o, src_s, new)
            off, ext = g.xf.find("a:off", NS), g.xf.find("a:ext", NS)
            off.set("x", str(int(x * PX))); off.set("y", str(int(y * PX)))
            ext.set("cx", str(max(1, int(w * PX)))); ext.set("cy", str(max(1, int(h * PX))))
            g.xf.set("rot", str(int(((q.rot + dr * e) % 360) * 60000)))
            if f < 1:
                _alpha(g.el, f)
            elif q.tag == o.tag:
                ca, cb = q.el.findall(".//a:srgbClr", NS), g.el.findall(".//a:srgbClr", NS)
                if len(ca) == len(cb):
                    for u, v in zip(ca, cb):
                        v.set("val", _hexmix(u.get("val"), v.get("val"), e))
                        au, av = u.find("a:alpha", NS), v.find("a:alpha", NS)
                        if au is not None or av is not None:
                            p0 = int(au.get("val")) if au is not None else 100000
                            p1 = int(av.get("val")) if av is not None else 100000
                            if av is None:
                                av = etree.SubElement(v, "{%s}alpha" % A)
                            av.set("val", str(int(p0 + (p1 - p0) * e)))
                gu, gv = q.el.findall("p:spPr/a:prstGeom/a:avLst/a:gd", NS), g.el.findall("p:spPr/a:prstGeom/a:avLst/a:gd", NS)
                if len(gu) == len(gv):
                    for u, v in zip(gu, gv):
                        m0, m1 = re.match(r"val (-?\d+)", u.get("fmla", "")), re.match(r"val (-?\d+)", v.get("fmla", ""))
                        if m0 and m1:
                            v.set("fmla", f"val {int(int(m0[1]) + (int(m1[1]) - int(m0[1])) * e)}")
                su, sv = q.el.findall(".//a:r/a:rPr", NS), g.el.findall(".//a:r/a:rPr", NS)
                if len(su) == len(sv):
                    for u, v in zip(su, sv):
                        if u.get("sz") and v.get("sz"):
                            v.set("sz", str(int(int(u.get("sz")) + (int(v.get("sz")) - int(u.get("sz"))) * e)))
    return new


def preview(path, out, which=None, sheet=False, steps=(0.25, 0.5, 0.75)):
    """Render the in-betweens of the deck's Morphs to a GIF or a contact sheet."""
    import glob
    import subprocess
    import tempfile

    from PIL import Image
    from pptx import Presentation
    prs = Presentation(path)
    n = len(prs.slides)
    todo = [i for i in range(1, n) if is_morph(list(prs.slides)[i]) and (which is None or i + 1 in which)]
    order = []
    if sheet is False:
        steps = (0.12, 0.25, 0.38, 0.5, 0.62, 0.75, 0.88)
    k = n
    for i in todo:
        row = [i - 1]
        for t in steps:
            inbetween(prs, i, t)
            row.append(k)
            k += 1
        order.append(row + [i])
    d = tempfile.mkdtemp()
    p = os.path.join(d, "x.pptx")
    prs.save(p)
    subprocess.run([sys.executable, os.path.join(HERE, "render.py"), p, os.path.join(d, "f")], check=True, stdout=subprocess.DEVNULL)
    fs = sorted(glob.glob(os.path.join(d, "f", "slide-*.png")), key=lambda f: int(re.findall(r"(\d+)\.png$", f)[0]))
    if sheet:
        w, h = 384, 216
        im = Image.new("RGB", (w * len(order[0]), h * len(order)), "#222222")
        for r, row in enumerate(order):
            for c, q in enumerate(row):
                im.paste(Image.open(fs[q]).convert("RGB").resize((w - 4, h - 4)), (c * w, r * h))
        im.save(out)
    else:
        fr, du = [], []
        for row in order:
            for j, q in enumerate(row):
                fr.append(Image.open(fs[q]).convert("RGB").resize((960, 540)))
                du.append(900 if j in (0, len(row) - 1) else 110)
        fr[0].save(out, save_all=True, append_images=fr[1:], duration=du, loop=0)
    return out


if __name__ == "__main__":
    which = None
    if "--slides" in sys.argv:
        a, _, b = sys.argv[sys.argv.index("--slides") + 1].partition("-")
        which = set(range(int(a), int(b or a) + 1))
    print(preview(sys.argv[1], sys.argv[2], which, "--sheet" in sys.argv))
