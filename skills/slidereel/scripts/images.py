"""
images.py — everything about getting real images into a deck and making them look right.

The deck build script never points at random files. It asks an ImagePlan for a SLOT:

    from images import ImagePlan, prepare, grade
    plan = ImagePlan("work/images", theme=T, style="photo",
                     topic="Incredible Pakistan — culture & tourism")
    plan.slot("hero",  "Badshahi Mosque, Lahore, at dusk, wide shot", aspect="16:9", slide=1,
              use="full-bleed cover behind the title")
    plan.slot("food",  "Pakistani food spread: biryani, karahi, naan on a wooden table, top-down",
              aspect="3:2", slide=6, use="right half of the Cuisine slide")
    plan.write()                       # -> work/images/IMAGE_PLAN.md (+ .json)
    path = plan.get("hero")            # real file if present (hero.jpg/png/webp…), else a placeholder

Sourcing order the agent follows (see references/images.md):
  1. SEARCH  — web/image search for each slot's `search` query (prefer free-licence sources);
               download, save as <slot>.<ext> in the images folder.
  2. GENERATE — if the agent has an image-generation tool, generate from the slot's `prompt`.
  3. ASK     — otherwise send the user IMAGE_PLAN.md: one prompt per slot + the exact file
               name to save; when the files come back, copy them into the folder and re-run.
Every image then goes through prepare() (size/format) and optionally grade() (theme match).

CLI:
    python3 images.py prepare in.jpg out_dir [--max 2560]
    python3 images.py grade   in.jpg out.jpg --theme noir --mode match [--strength .35]
    python3 images.py sheet   images_dir out.png          # contact sheet of what you have
"""
from __future__ import annotations

import glob
import json
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from morphkit import PRESETS, mix  # noqa: E402

EXTS = (".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif", ".bmp", ".tif", ".tiff")
ASPECTS = {"16:9": (1920, 1080), "21:9": (2520, 1080), "3:2": (1800, 1200), "4:3": (1600, 1200),
           "1:1": (1400, 1400), "4:5": (1200, 1500), "2:3": (1200, 1800), "9:16": (1080, 1920),
           "3:1": (2400, 800)}

STYLES = {
    "photo": "editorial documentary photography, natural light, true-to-life colours, shot on a full-frame "
             "camera with a 35mm lens, shallow depth of field, rich detail, clean composition",
    "cinematic": "cinematic film still, dramatic soft lighting, anamorphic lens, subtle film grain, "
                 "moody colour grade, high dynamic range",
    "product": "premium studio product photography, seamless backdrop, soft box lighting, crisp reflections, "
               "minimal composition",
    "macro": "macro still-life photography, single symbolic object on a textured surface, soft window light, "
             "muted backdrop, generous negative space",
    "3d": "clean 3D render, soft global illumination, matte materials, subtle gradients, minimal scene",
    "illustration": "flat vector illustration, simple shapes, limited palette, modern editorial style",
    "aerial": "aerial drone photography, golden hour, sweeping landscape, high detail",
}
NEGATIVE = "no text, no letters, no watermark, no logos, no borders, no collage, no distorted faces or hands"


# ---------------------------------------------------------------- file prep
def prepare(src, out_dir=None, max_side=2560, quality=86, name=None):
    """Resize (long side <= max_side), fix orientation, convert to JPG unless the image has
    transparency (then PNG). Keeps decks small: never put 10 MB photos into a pptx."""
    from PIL import Image, ImageOps
    out_dir = out_dir or os.path.dirname(src)
    os.makedirs(out_dir, exist_ok=True)
    base = name or os.path.splitext(os.path.basename(src))[0]
    with Image.open(src) as im:
        try:
            im.seek(0)            # first frame of GIF/WebP animations
        except Exception:
            pass
        im = ImageOps.exif_transpose(im)
        has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        if has_alpha:                  # only keep PNG if transparency is really used
            im = im.convert("RGBA")
            has_alpha = im.getchannel("A").getextrema()[0] < 250
        im = im.convert("RGBA" if has_alpha else "RGB")
        s = max_side / max(im.size)
        if s < 1:
            im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        out = os.path.join(out_dir, base + (".png" if has_alpha else ".jpg"))
        if has_alpha:
            im.save(out)
        else:
            im.save(out, quality=quality, optimize=False, progressive=True)
    return out


def grade(src, out, theme="noir", mode="match", strength=0.35):
    """Make photos from different sources feel like one set.
    mode: 'match'  — pull shadows toward the theme bg and slightly desaturate (default)
          'mono'   — black & white with a hint of the bg tone
          'duotone'— map shadows->bg, highlights->accent (posters, section covers)
          'darken' — darken for text overlays"""
    T = PRESETS[theme] if isinstance(theme, str) else theme
    img = cv2.imread(src, cv2.IMREAD_UNCHANGED)
    alpha = img[..., 3:] if img.ndim == 3 and img.shape[2] == 4 else None
    rgb = img[..., :3].astype(np.float32)
    bg = np.array([int(T["bg"][i:i + 2], 16) for i in (5, 3, 1)], np.float32)
    ac = np.array([int(T["accent"][i:i + 2], 16) for i in (5, 3, 1)], np.float32)
    gray = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]
    if mode == "match":
        sat = rgb * (1 - strength * 0.6) + gray * (strength * 0.6)
        lum = gray / 255
        res = sat * (0.6 + 0.4 * lum) + bg * (1 - lum) * strength * 0.8
    elif mode == "mono":
        res = gray * (1 - strength * 0.3) + bg * strength * 0.3
    elif mode == "duotone":
        t = gray / 255
        duo = bg * (1 - t) + ac * t
        res = rgb * (1 - strength) + duo * strength
    else:  # darken
        res = rgb * (1 - strength)
    res = res.clip(0, 255).astype(np.uint8)
    if alpha is not None:
        res = np.dstack([res, alpha])
    cv2.imwrite(out, res, [cv2.IMWRITE_JPEG_QUALITY, 88])
    return out


def placeholder(out, w, h, theme="noir", title="Image", sub=""):
    """Obvious, tasteful stand-in for a missing image (so the layout can be reviewed and the
    user sees exactly which file is still needed)."""
    from PIL import Image, ImageDraw, ImageFont
    T = PRESETS[theme] if isinstance(theme, str) else theme
    c = lambda hx: tuple(int(hx[i:i + 2], 16) for i in (1, 3, 5))
    im = Image.new("RGB", (w, h), c(T["surface"]))
    d = ImageDraw.Draw(im)
    line = c(mix(T["surface"], T["text"], 0.12))
    for k in range(-h, w, 48):
        d.line([(k, h), (k + h, 0)], fill=line, width=1)
    d.rectangle([0, 0, w - 1, h - 1], outline=c(mix(T["surface"], T["text"], 0.3)), width=2)

    def font(sz):
        for f in ("GeistMono-Regular.ttf", "DejaVuSansMono.ttf"):
            for root in (os.path.join(os.path.dirname(__file__), "..", "assets", "fonts"), "/usr/share/fonts/truetype/dejavu"):
                p = os.path.join(root, f)
                if os.path.exists(p):
                    return ImageFont.truetype(p, sz)
        return ImageFont.load_default()
    # label in the bottom-right corner, small: slide text placed over the image stays readable
    sz = max(12, min(w, h) // 28)
    pad = sz
    d.text((w - pad, h - pad - int(sz * 1.3)), title.upper(), font=font(sz), fill=c(T["text"]), anchor="rs")
    if sub:
        d.text((w - pad, h - pad), sub, font=font(int(sz * 0.75)), fill=c(T["muted"]), anchor="rs")
    im.save(out, quality=85)
    return out


def avatar_png(out, name, theme="noir", size=600, filled=False):
    """Initials avatar (no photo): circle + initials in the display face. filled=True -> accent."""
    from PIL import Image, ImageDraw, ImageFont
    import fonts
    T = PRESETS[theme] if isinstance(theme, str) else theme
    c = lambda hx: tuple(int(hx[i:i + 2], 16) for i in (1, 3, 5))
    ini = "".join(w[0] for w in name.split()[:2]).upper() or "?"
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, size - 1, size - 1), fill=c(T["accent"] if filled else T["surface"]) + (255,),
              outline=c(mix(T["surface"], T["text"], .25)) + (255,), width=max(2, size // 150))
    f = ImageFont.truetype(fonts.font_file(T.get("display", "Anton")) or fonts.font_file("Geist SemiBold"),
                           int(size * 0.42))
    d.text((size / 2, size / 2), ini, font=f, fill=c(T["on_accent"] if filled else T["text"]) + (255,), anchor="mm")
    im.save(out)
    return out


def sheet(folder, out, cols=5, cell=360):
    files = sorted(f for f in glob.glob(os.path.join(folder, "*")) if f.lower().endswith(EXTS))
    tiles = []
    for f in files:
        im = cv2.imread(f)
        if im is None:
            continue
        hh = int(cell * im.shape[0] / im.shape[1])
        im = cv2.resize(im, (cell, min(hh, cell)), interpolation=cv2.INTER_AREA)
        tile = np.full((cell + 30, cell, 3), 30, np.uint8)
        tile[:im.shape[0]] = im
        cv2.putText(tile, os.path.basename(f)[:40], (6, cell + 22), cv2.FONT_HERSHEY_SIMPLEX, .5,
                    (230, 230, 230), 1, cv2.LINE_AA)
        tiles.append(tile)
    if not tiles:
        return None
    while len(tiles) % cols:
        tiles.append(np.full_like(tiles[0], 30))
    cv2.imwrite(out, np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]))
    return out


# ---------------------------------------------------------------- the plan
class ImagePlan:
    """One slot per image the deck needs. Slot ids become the file names."""

    def __init__(self, folder, theme="noir", style="photo", topic="", style_words: str | None = None):
        self.folder = folder
        os.makedirs(folder, exist_ok=True)
        self.T = PRESETS[theme] if isinstance(theme, str) else theme
        self.style = style
        self.topic = topic
        self.style_words = style_words or STYLES.get(style, style)
        self.slots: dict[str, dict] = {}
        self.warnings: list[str] = []

    def slot(self, sid, subject, aspect="16:9", slide=None, use="", search=None, prompt=None,
             focus=(0.5, 0.5), grade_mode=None, cutout=False, zoom=1.0):
        """subject: WHAT is in the picture (concrete, visual, no abstractions).
        aspect: the box it fills (16:9 full-bleed, 3:2 half slide, 1:1 / 4:5 portraits, 3:1 banner).
        cutout=True -> transparent PNG of the subject only (for layering/parallax).
        zoom: how far a camera-tour stop zooms into this image (1 = no zoom). A 3x zoom needs a
        source at least ~1920*3 px on the long side or the zoomed stop goes soft (pro_morph.md)."""
        w, h = ASPECTS.get(aspect, (1920, 1080))
        orient = "wide landscape" if w > h * 1.2 else ("tall portrait" if h > w * 1.2 else "square")
        if prompt is None:
            bits = [subject, self.style_words, f"{orient} composition, {aspect} aspect ratio"]
            if cutout:
                bits.append("isolated subject on a fully transparent background, clean edges")
            elif zoom and zoom > 1:
                bits.append(f"ultra high resolution, {zoom:g}x zoom will be applied, crisp fine detail everywhere")
            else:
                bits.append("leave calm negative space for text" if "full-bleed" in use or "behind" in use
                            else "subject clearly framed")
            bits.append(NEGATIVE)
            prompt = ", ".join(b for b in bits if b)
        if search is None:
            search = subject.split(",")[0] + (" png transparent" if cutout else " high resolution photo")
        self.slots[sid] = dict(id=sid, subject=subject, aspect=aspect, slide=slide, use=use, search=search,
                               prompt=prompt, focus=list(focus), grade=grade_mode, cutout=cutout, zoom=float(zoom or 1.0),
                               file=f"{sid}.{'png' if cutout else 'jpg'}")
        return self

    def found(self, sid):
        for f in glob.glob(os.path.join(self.folder, sid + ".*")):
            if f.lower().endswith(EXTS) and "_prep" not in f and "_ph" not in f:
                return f
        return None

    def missing(self):
        return [s for s in self.slots if not self.found(s)]

    def get(self, sid):
        """Path to use in the deck: prepared (+graded) real image, or a placeholder."""
        s = self.slots[sid]
        src = self.found(sid)
        if not src:
            w, h = ASPECTS.get(s["aspect"], (1920, 1080))
            return placeholder(os.path.join(self.folder, f"{sid}_ph.jpg"), w // 2, h // 2, self.T,
                               f"image: {sid}", f"save as {s['file']}")
        from PIL import Image
        with Image.open(src) as im:
            longest = max(im.size)
        need = 1400 if s["aspect"] in ("16:9", "21:9", "3:1") else 800
        zoom = float(s.get("zoom") or 1.0)
        if zoom > 1:                               # camera-tour: the zoomed stop must still be sharp
            need = max(need, int(1920 * zoom))
        if longest < need:
            self.warnings.append(f"{sid}: only {longest}px on the long side (needs ≥ {need}px for "
                                 f"'{s['use'] or s['aspect']}'" + (f" at {zoom:g}x camera zoom" if zoom > 1 else "") +
                                 ") — will look soft; find/generate a bigger one")
        out = prepare(src, os.path.join(self.folder, "_prep"), name=sid,
                      max_side=max(2560, int(1920 * zoom)) if zoom > 1 else 2560)
        if s.get("grade"):
            gout = os.path.join(self.folder, "_prep", f"{sid}_g" + os.path.splitext(out)[1])
            out = grade(out, gout, self.T, s["grade"])
        return out

    def report(self):
        """Call after building: missing slots + low-resolution warnings, for the user message."""
        lines = [f"MISSING image: {m}  (save as {self.slots[m]['file']})" for m in self.missing()]
        return lines + [f"LOW-RES: {w}" for w in dict.fromkeys(self.warnings)]

    def focus(self, sid):
        return tuple(self.slots[sid]["focus"])

    def write(self, md_name="IMAGE_PLAN.md"):
        with open(os.path.join(self.folder, "image_plan.json"), "w", encoding="utf-8") as f:
            json.dump(dict(topic=self.topic, style=self.style, slots=list(self.slots.values())), f, indent=2)
        L = [f"# Images for: {self.topic or 'your presentation'}", "",
             "Generate (ChatGPT / Gemini / Midjourney / any image tool) or find each image below,",
             "save it with **exactly the file name shown**, and send the files back.",
             "Same style for all of them = a professional-looking deck.", "",
             f"**Style used in every prompt:** {self.style_words}", ""]
        for s in self.slots.values():
            L += [f"## {s['file']}  ·  {s['aspect']}" + (f"  ·  slide {s['slide']}" if s['slide'] else ""),
                  f"*Used for:* {s['use'] or '—'}", "",
                  "**Prompt (copy-paste):**", "", "```", s["prompt"], "```", "",
                  f"**Or search Google Images for:** `{s['search']}` "
                  "(Tools → Usage rights → Creative Commons; pick ≥ 1920 px wide, no watermark)", ""]
        path = os.path.join(self.folder, md_name)
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(L))
        return path


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["prepare", "grade", "sheet"])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--max", type=int, default=2560)
    ap.add_argument("--theme", default="noir")
    ap.add_argument("--mode", dest="gmode", default="match")
    ap.add_argument("--strength", type=float, default=0.35)
    a = ap.parse_args()
    if a.mode == "prepare":
        print(prepare(a.paths[0], a.paths[1], a.max))
    elif a.mode == "grade":
        print(grade(a.paths[0], a.paths[1], a.theme, a.gmode, a.strength))
    else:
        print(sheet(a.paths[0], a.paths[1]))
