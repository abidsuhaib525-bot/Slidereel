"""
icons.py — 2,000+ consistent line icons (Lucide, ISC licence) bundled in assets/icons.

    from icons import find_icons, add_icon
    find_icons("team")            -> ['users', 'users-round', 'user-round-check', ...]
    add_icon(slide, "!!ic_team", "users", x, y, 96, color=T["text"], stroke=1.6)

Icons are inserted as real SVG (crisp at any size, recolourable / "Convert to Shape" in
PowerPoint) with a PNG fallback for older viewers. One stroke width per deck; colour = text or
accent. CLI:  python3 icons.py search wifi   |   python3 icons.py png users out.png --color #FFFFFF
"""
from __future__ import annotations

import functools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ICON_DIR = os.path.normpath(os.path.join(HERE, "..", "assets", "icons"))


@functools.lru_cache(maxsize=1)
def _nodes():
    with open(os.path.join(ICON_DIR, "icon-nodes.json"), encoding="utf-8") as f:
        return json.load(f)


@functools.lru_cache(maxsize=1)
def _tags():
    with open(os.path.join(ICON_DIR, "tags.json"), encoding="utf-8") as f:
        return json.load(f)


_STOP = set("a an and are as at by do for from how in into is it its of on or our the their they this to vs what when "
            "which who why with your you we".split())


def _stem(w):
    for suf in ("ies", "ing", "es", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3 and not w.endswith("ss"):
            return w[:-len(suf)] + ("y" if suf == "ies" else "")
    return w


def find_icons(query: str, limit=12):
    """Rank icons by whole-word name/tag match (whole titles work: small words are ignored, plurals are
    stemmed). Fragments never match: 'and' used to hit 'transgender'. Try 2-3 synonyms if nothing fits."""
    import re
    q = [w for w in re.findall(r"[a-z0-9]+", query.lower()) if w not in _STOP and (len(w) > 1 or len(query) < 3)]
    qs = {_stem(w) for w in q}
    whole = "-".join(q)
    scores = []
    for name, tags in _tags().items():
        words = name.split("-")
        stems = {_stem(w) for w in words}
        tagw = {_stem(t) for t in tags if " " not in t}
        sc = 12 if name == whole else 0
        for i, w in enumerate(sorted(qs)):
            if w in stems:
                sc += 5
            elif len(w) >= 5 and any(x.startswith(w) or (len(x) >= 5 and w.startswith(x)) for x in stems):
                sc += 3
            if w in tagw:
                sc += 3
        if sc:
            scores.append((sc, -len(name), name))
    return [n for _, _, n in sorted(scores, reverse=True)[:limit]]


def svg(name: str, color="#FFFFFF", stroke=1.75, size=24) -> str:
    nodes = _nodes().get(name)
    if nodes is None:
        raise KeyError(f"no icon '{name}' — try find_icons()")
    parts = []
    for tag, attrs in nodes:
        a = " ".join(f'{k}="{v}"' for k, v in attrs.items() if k != "key")
        parts.append(f"<{tag} {a}/>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
            f'fill="none" stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" '
            f'stroke-linejoin="round">{"".join(parts)}</svg>')


_WARNED = False


def png(name, out, color="#FFFFFF", stroke=1.75, px=512):
    """PNG fallback for old viewers. Without cairo (common on Windows) a transparent fallback is written:
    PowerPoint 2016+ draws the SVG itself, only very old viewers would show nothing."""
    global _WARNED
    try:
        import cairosvg
        cairosvg.svg2png(bytestring=svg(name, color, stroke).encode(), write_to=out, output_width=px,
                         output_height=px)
    except (ImportError, OSError):
        from PIL import Image
        Image.new("RGBA", (8, 8), (0, 0, 0, 0)).save(out)
        if not _WARNED:
            print("icons: cairo not available — icons are embedded as SVG only (fine in PowerPoint 2016+)")
            _WARNED = True
    return out


def add_icon(slide, shape_name, icon, x, y, size=96, color="#FFFFFF", stroke=1.75, cache_dir=None):
    """Place an icon (SVG + PNG fallback) at x,y (px on the 1920 canvas), size px square."""
    from lxml import etree
    from pptx.opc.package import Part
    from pptx.opc.packuri import PackURI
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    import morphkit as mk
    if cache_dir is None:
        import tempfile
        cache_dir = os.path.join(tempfile.gettempdir(), "slidereel_icons")
    os.makedirs(cache_dir, exist_ok=True)
    key = f"{icon}_{color.strip('#')}_{stroke}"
    p = os.path.join(cache_dir, key + ".png")
    if not os.path.exists(p):
        png(icon, p, color, stroke)
    pic = mk.add_image(slide, shape_name, p, x, y, size, size, fit="stretch")
    try:                                     # embed the SVG next to the PNG (Office 2016+ uses it)
        pkg = slide.part.package
        n = len([pp for pp in pkg.iter_parts() if str(pp.partname).endswith(".svg")]) + 1
        part = Part(PackURI(f"/ppt/media/mkicon{n}_{key}.svg"), "image/svg+xml",
                    pkg, svg(icon, color, stroke).encode())
        rId = slide.part.relate_to(part, RT.IMAGE)
        blip = pic._element.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}blip")
        A = "http://schemas.openxmlformats.org/drawingml/2006/main"
        ext_lst = etree.SubElement(blip, f"{{{A}}}extLst")
        ext = etree.SubElement(ext_lst, f"{{{A}}}ext", uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}")
        sv = etree.SubElement(ext, "{http://schemas.microsoft.com/office/drawing/2016/SVG/main}svgBlip",
                              nsmap={"asvg": "http://schemas.microsoft.com/office/drawing/2016/SVG/main"})
        sv.set("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed", rId)
    except Exception:
        pass                                 # PNG alone still looks fine
    return pic


if __name__ == "__main__":
    if sys.argv[1] == "search":
        print("\n".join(find_icons(" ".join(sys.argv[2:]))))
    elif sys.argv[1] == "png":
        col = sys.argv[sys.argv.index("--color") + 1] if "--color" in sys.argv else "#FFFFFF"
        print(png(sys.argv[2], sys.argv[3], col))
