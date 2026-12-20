"""
backgrounds.py — procedural cinematic imagery when no AI image tool is available.

    python3 backgrounds.py glow   out.png  --theme midnight [--seed 3]
    python3 backgrounds.py paper  out.png  --theme swiss
    python3 backgrounds.py blur   in.png out.png [--radius 60] [--darken 0.25]
    python3 backgrounds.py layers outdir   --theme ember [--seed 7]   # 4 parallax PNG layers

Or import: from backgrounds import glow_bg, paper_bg, blurred, parallax_layers
All outputs are 1920x1080 (layers are 2304x1296 so they can be scaled/moved).
"""
from __future__ import annotations

import argparse
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from morphkit import PRESETS  # noqa: E402

W, H = 1920, 1080


def _rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def _bgr(h):
    return _rgb(h)[::-1]


def _vignette(img, strength):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.414
    m = 1 - strength * np.clip(d, 0, 1) ** 1.8
    return (img.astype(np.float32) * m[..., None]).clip(0, 255).astype(np.uint8)


def _grain(img, amount, rng):
    n = rng.normal(0, 255 * amount, img.shape[:2]).astype(np.float32)
    return (img.astype(np.float32) + n[..., None]).clip(0, 255).astype(np.uint8)


def glow_bg(out, theme="noir", seed=1, blobs=None, grain=0.02, vignette=0.35, w=W, h=H):
    """Dark base + large soft colour glows + film grain + vignette."""
    t = PRESETS[theme] if isinstance(theme, str) else theme
    rng = np.random.default_rng(seed)
    sw, sh = w // 4, h // 4
    base = np.zeros((sh, sw, 3), np.float32) + _bgr(t["bg"])
    if blobs is None:
        # restrained mesh: one soft accent bloom + one quieter secondary, low strength
        blobs = [(t["accent"], (rng.uniform(0.6, 0.9), rng.uniform(0.6, 0.95)), 0.55, 0.16),
                 (t["accent2"], (rng.uniform(0.1, 0.4), rng.uniform(0.0, 0.3)), 0.45, 0.07),
                 (t.get("surface", t.get("bg2")), (0.5, 0.5), 0.9, 0.6)]
    for col, (cx, cy), r, k in blobs:
        layer = np.zeros((sh, sw), np.float32)
        cv2.circle(layer, (int(cx * sw), int(cy * sh)), int(r * sw * 0.5), 1.0, -1, cv2.LINE_AA)
        layer = cv2.GaussianBlur(layer, (0, 0), r * sw * 0.35)
        base += layer[..., None] * (_bgr(col) - base) * k
    img = cv2.resize(base.clip(0, 255).astype(np.uint8), (w, h), interpolation=cv2.INTER_CUBIC)
    img = _vignette(img, vignette)
    img = _grain(img, grain, rng)
    cv2.imwrite(out, img)
    return out


def paper_bg(out, theme="ivory", seed=1, grain=0.012, w=W, h=H):
    t = PRESETS[theme] if isinstance(theme, str) else theme
    rng = np.random.default_rng(seed)
    img = np.zeros((h, w, 3), np.uint8) + _bgr(t["bg"]).astype(np.uint8)
    img = _vignette(img, 0.08)
    img = _grain(img, grain, rng)
    cv2.imwrite(out, img)
    return out


def blurred(src, out, radius=60, darken=0.2):
    """Heavily blurred copy (for frosted glass via slide background)."""
    img = cv2.imread(src)
    h, w = img.shape[:2]
    small = cv2.resize(img, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), radius / 4)
    img = cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)
    if darken:
        img = cv2.addWeighted(img, 1 - darken, np.zeros_like(img), darken, 0)
    cv2.imwrite(out, img)
    return out


def _ridge(n, rng, rough, octaves=5):
    y = np.zeros(n, np.float32)
    amp, freq = 1.0, 2
    for _ in range(octaves):
        pts = rng.uniform(-1, 1, freq + 2)
        xs = np.linspace(0, freq + 1, n)
        y += amp * np.interp(xs, np.arange(freq + 2), pts)
        amp *= rough
        freq *= 2
    return y


def parallax_layers(outdir, theme="noir", seed=7, w=2304, h=1296):
    """Sky + 3 mountain ridges as separate transparent PNGs (back -> front):
    layer4_sky.png, layer3_far.png, layer2_mid.png, layer1_front.png.
    Same size & position, so they line up when stacked at the same box."""
    os.makedirs(outdir, exist_ok=True)
    t = PRESETS[theme] if isinstance(theme, str) else theme
    rng = np.random.default_rng(seed)
    # sky
    glow_bg(os.path.join(outdir, "layer4_sky.png"), t, seed=seed,
            blobs=[(t["accent"], (0.62, 0.42), 0.55, 0.8), (t["accent2"], (0.6, 0.5), 0.3, 0.7)],
            vignette=0.35, w=w, h=h)
    bg, acc = _bgr(t["bg"]), _bgr(t["accent"])
    specs = [("layer3_far.png", 0.55, 0.18, 0.55, 0.45),
             ("layer2_mid.png", 0.68, 0.22, 0.30, 0.55),
             ("layer1_front.png", 0.82, 0.20, 0.08, 0.62)]
    for fname, base_y, amp, haze, rough in specs:
        r = _ridge(w, rng, rough)
        r = (r - r.min()) / (np.ptp(r) + 1e-6)
        ys = (base_y - amp * r) * h
        poly = np.vstack([np.stack([np.arange(w), ys], 1), [[w, h], [0, h]]]).astype(np.int32)
        mask = np.zeros((h, w), np.uint8)
        cv2.fillPoly(mask, [poly], 255, cv2.LINE_AA)
        # vertical gradient: rim-lit top (hazy accent) -> dark bottom
        g = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
        top = bg * (1 - haze) + acc * haze * 0.9
        col = (top * (1 - g) + bg * 0.6 * g)
        rgb = np.broadcast_to(col, (h, w, 3)).clip(0, 255).astype(np.uint8)
        rgba = np.dstack([rgb, mask])
        cv2.imwrite(os.path.join(outdir, fname), rgba)
    return outdir


def logo_png(out, text="A", bg="#FFFFFF", fg="#0B1B3F", size=800, ring=None, font=None):
    """Placeholder round logo/monogram (transparent PNG) when the user has no logo.
    Always prefer the user's real logo (PNG/SVG) — ask for it."""
    from PIL import Image, ImageDraw, ImageFont
    import subprocess
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((0, 0, size - 1, size - 1), fill=tuple(int(c) for c in _rgb(bg)) + (255,))
    if ring:
        w = size // 30
        d.ellipse((w * 2, w * 2, size - w * 2, size - w * 2), outline=tuple(int(c) for c in _rgb(ring)) + (255,), width=w)
    if font is None:
        try:
            font = subprocess.run(["fc-match", "-f", "%{file}", "Montserrat:bold"],
                                  capture_output=True, text=True).stdout.strip()
        except Exception:
            font = None
    try:
        f = ImageFont.truetype(font, int(size * 0.42 / max(1, len(text)) ** 0.5))
        try:
            f.set_variation_by_name("Bold")
        except Exception:
            pass
    except Exception:
        f = ImageFont.load_default()
    d.text((size / 2, size / 2), text, font=f, fill=tuple(int(c) for c in _rgb(fg)) + (255,), anchor="mm")
    img.save(out)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["glow", "paper", "blur", "layers"])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--theme", default="noir")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--radius", type=float, default=60)
    ap.add_argument("--darken", type=float, default=0.2)
    a = ap.parse_args()
    if a.mode == "glow":
        glow_bg(a.paths[0], a.theme, a.seed)
    elif a.mode == "paper":
        paper_bg(a.paths[0], a.theme, a.seed)
    elif a.mode == "blur":
        blurred(a.paths[0], a.paths[1], a.radius, a.darken)
    else:
        parallax_layers(a.paths[0], a.theme, a.seed)
    print("ok")
