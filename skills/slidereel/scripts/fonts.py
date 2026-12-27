"""
fonts.py — bundled fonts: find, measure, install, ship.

    python3 fonts.py install                 # copy assets/fonts/*.ttf to ~/.fonts + fc-cache (for previews)
    python3 fonts.py pack deck.pptx out.zip  # Fonts.zip with ONLY the fonts the deck uses (+ licences)
    python3 fonts.py list                    # family names you can use in morphkit / presets

Measuring is what keeps text from overflowing and overlapping: morphkit.add_text(fit=True)
and check_deck.py both use measure()/wrap() with the real font files.
"""
from __future__ import annotations

import functools
import glob
import os
import re
import shutil
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.normpath(os.path.join(HERE, "..", "assets", "fonts"))
# fonts fetched on demand by typeset.py (any Google Font, instanced + renamed)
CACHE_DIR = os.environ.get("SLIDEREEL_FONT_CACHE", os.path.expanduser("~/.cache/slidereel/fonts"))


def _all_ttf():
    return glob.glob(os.path.join(FONT_DIR, "*.ttf")) + glob.glob(os.path.join(CACHE_DIR, "*.ttf"))
WEIGHTS = ["Thin", "ExtraLight", "Light", "Regular", "Medium", "SemiBold", "Bold", "ExtraBold", "Black"]


def _fam(f, fam_key):
    try:
        from fontTools.ttLib import TTFont
        nm = TTFont(f, lazy=True)["name"]
        return nm.getDebugName(16) or nm.getDebugName(1) or fam_key
    except Exception:
        return re.sub(r"(?<!^)(?=[A-Z])", " ", fam_key)


@functools.lru_cache(maxsize=None)
def _index():
    """family name as written in a pptx ('Geist SemiBold', 'Anton', 'Inter Tight') -> {regular, bold} files"""
    idx = {}
    for f in _all_ttf():
        base = os.path.splitext(os.path.basename(f))[0]          # e.g. InterTight-SemiBold, Anton-Regular
        fam_key, _, weight = base.partition("-")
        weight = weight or "Regular"
        if weight.endswith("Italic") and weight != "Italic":
            w = weight[:-6]                       # MediumItalic -> family "X Medium", italic slot
            idx.setdefault(f"{_fam(f, fam_key)} {w}" if w not in ("Bold",) else _fam(f, fam_key), {})["italic"] = f
            continue
        try:
            from fontTools.ttLib import TTFont
            nm = TTFont(f, lazy=True)["name"]
            fam = (nm.getDebugName(16) or nm.getDebugName(1) or fam_key)
        except Exception:
            fam = re.sub(r"(?<!^)(?=[A-Z])", " ", fam_key)
        if weight in ("Regular", "Bold", "Italic"):
            name = fam
        else:
            name = f"{fam} {weight}"
        slot = "bold" if weight == "Bold" else ("italic" if weight == "Italic" else "regular")
        idx.setdefault(name, {})[slot] = f
    return idx


def families():
    return sorted(_index())


def font_file(family: str, bold=False, italic=False) -> str | None:
    e = _index().get(family)
    if e:
        if italic and "italic" in e:
            return e["italic"]
        if bold and "bold" in e:
            return e["bold"]
        return e.get("regular") or e.get("bold")
    try:                                     # system font fallback
        q = family + (":bold" if bold else "") + (":italic" if italic else "")
        out = subprocess.run(["fc-match", "-f", "%{file}", q], capture_output=True, text=True).stdout.strip()
        return out or None
    except Exception:
        return None


@functools.lru_cache(maxsize=512)
def _pil(path, px):
    from PIL import ImageFont
    return ImageFont.truetype(path, max(1, int(round(px))))


# headline families whose chosen cut lives in the BOLD slot ("Newsreader" + b=1). Plain runs in them would fall back to
# another face of the family, often the italic, so every run in these families is measured and written bold.
BOLD_HEADS = set()


def measure(text, family, size_pt, bold=False, italic=False, spacing_pt=0.0):
    """Width in px (1920-canvas px; 1 pt = 2 px) of a single line."""
    bold = bold or (family in BOLD_HEADS and not italic)
    path = font_file(family, bold, italic)
    px = size_pt * 2
    if not path:
        return len(text) * px * 0.55
    f = _pil(path, px * 4)                   # measure at 4x for precision
    w = f.getlength(text) / 4
    return w + max(0, len(text) - 1) * spacing_pt * 2


def wrap(text, family, size_pt, width_px, bold=False, italic=False, spacing_pt=0.0):
    """Greedy word wrap -> list of lines (respects explicit newlines)."""
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(" "), ""
        for w in words:
            t = (cur + " " + w).strip() if cur else w
            if cur and measure(t, family, size_pt, bold, italic, spacing_pt) > width_px:
                lines.append(cur)
                cur = w
            else:
                cur = t
        lines.append(cur)
    return lines


def text_block(text, family, size_pt, width_px, bold=False, italic=False, spacing_pt=0.0,
               leading=1.2, wrap_text=True):
    """(width_px, height_px, n_lines) the text really occupies."""
    lines = wrap(text, family, size_pt, width_px, bold, italic, spacing_pt) if wrap_text else text.split("\n")
    w = max((measure(l, family, size_pt, bold, italic, spacing_pt) for l in lines), default=0)
    return w, len(lines) * size_pt * 2 * leading, len(lines)


def fit_size(text, family, size_pt, width_px, height_px, bold=False, italic=False, spacing_pt=0.0,
             leading=1.2, wrap_text=True, min_pt=10):
    """Largest size <= size_pt whose wrapped text fits the box (and never wraps a single word).

    Candidates are evaluated at the values that will actually be written to the pptx XML
    (sz and spc are stored as integer hundredths of a point, truncated). Fitting at the
    unrounded size/spacing could pass a knife-edge wrap that flips to an extra line once
    written — evaluating the truncated values keeps builder and checker in exact agreement."""
    s = size_pt
    while s > min_pt:
        sr = int(s * 100) / 100.0                      # XML sz truncation
        spc = int(spacing_pt * s / size_pt * 100) / 100.0   # XML spc truncation (scales with size)
        w, h, n = text_block(text, family, sr, width_px, bold, italic, spc, leading, wrap_text)
        longest_word = max((measure(x, family, sr, bold, italic, spc) for x in re.split(r"\s+", text) if x), default=0)
        if w <= width_px and h <= height_px and longest_word <= width_px:
            return sr
        s *= 0.95
    return min_pt


def user_font_dir():
    """Per-user font folder that LibreOffice/previews can see, or None where copying alone is not enough."""
    if sys.platform == "darwin":
        return os.path.expanduser("~/Library/Fonts")
    if sys.platform.startswith("win"):
        return None          # Windows needs a registry entry; measuring + packing use the files directly anyway
    return os.path.expanduser("~/.fonts")


def install_file(path):
    dst = user_font_dir()
    if not dst:
        return None
    os.makedirs(dst, exist_ok=True)
    shutil.copy(path, dst)
    return dst


def refresh_cache():
    if sys.platform.startswith("linux") and shutil.which("fc-cache"):
        subprocess.run(["fc-cache", "-f"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def install():
    """Make bundled + downloaded fonts visible to local renderers (LibreOffice previews).
    Text measuring never needs this: it reads the font files directly."""
    dst = None
    for f in _all_ttf():
        dst = install_file(f) or dst
    refresh_cache()
    if dst is None:
        print("fonts: on Windows install fonts by double-clicking them (or from Fonts.zip); "
              "the skill itself measures text from its own font files")
    return dst


def used_families(pptx):
    fams = set()
    with zipfile.ZipFile(pptx) as z:
        for n in z.namelist():
            if re.match(r"ppt/(slides/slide\d+|theme/theme\d+|slideMasters/.*|slideLayouts/.*)\.xml$", n):
                fams.update(re.findall(r'typeface="([^"+][^"]*)"', z.read(n).decode("utf8", "ignore")))
    return fams


def pack(pptx, out_zip):
    """Fonts.zip with only the bundled fonts this deck uses, plus their licences and a how-to."""
    files = set()
    for fam in used_families(pptx):
        e = _index().get(fam)
        if e:
            files.update(e.values())
            src = next(iter(e.values()))
            base = os.path.basename(src).split("-")[0]
            files.update(glob.glob(os.path.join(os.path.dirname(src), base + "-*.ttf")))   # all weights of that family
    bases = {os.path.basename(f).split("-")[0].lower() for f in files}
    lic = [f for f in glob.glob(os.path.join(FONT_DIR, "OFL-*.txt")) + glob.glob(os.path.join(CACHE_DIR, "OFL-*.txt"))
           if os.path.basename(f)[4:-4].lower().replace(" ", "") in bases]
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(files):
            z.write(f, os.path.join("Fonts", os.path.basename(f)))
        for f in lic:
            z.write(f, os.path.join("Fonts", "licences", os.path.basename(f)))
        z.writestr("Fonts/HOW-TO-INSTALL.txt",
                   "Close PowerPoint first.\n"
                   "Windows: select all .ttf files -> right-click -> 'Install for all users'.\n"
                   "Mac: double-click each .ttf -> Install Font.\n"
                   "Then open the presentation. All fonts are free Google Fonts (SIL Open Font License / Apache).\n")
    return out_zip, sorted(os.path.basename(f) for f in files)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "install":
        print(install())
    elif cmd == "pack":
        print(pack(sys.argv[2], sys.argv[3]))
    else:
        print("\n".join(families()))
