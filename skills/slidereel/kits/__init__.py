"""
kits — the SCENE LIBRARY: tested, parametrized scene builders.

A kit turns DATA (text, items, image slots, icons) into 1..n finished keyframe slides with
all layers, timing and Morph pairing already designed. The agent composes a deck by choosing
kits in a plan (see scripts/build_from_plan.py and DESIGN.md) instead of writing coordinates.

    from kits import KITS, Ctx, run_kit
    ctx = Ctx(prs, T, plan=image_plan, brand="Islamic Studies")
    slides = run_kit(ctx, "part-wheel", {"photo": "makkah", "parts": [...]}, variant="glass")

Each kit is registered with metadata (role, slide formula, data schema, variants, source) so
`python3 scripts/kits.py list` and references/kits.md stay in sync with the code.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

KITS: dict[str, dict] = {}


def kit(name, role, slides, data, variants=("A",), source="", summary="", needs_images=False):
    """Register a kit. `slides` is a human formula ("2", "1 + n", "n (3-6)"), `data` documents
    the expected keys, `role` is one of: opener, navigation, section, content, data, team, closing."""
    def deco(fn):
        KITS[name] = dict(name=name, role=role, slides=slides, data=data, variants=list(variants),
                          source=source, summary=summary or (fn.__doc__ or "").strip().split("\n")[0],
                          needs_images=needs_images, fn=fn)
        return fn
    return deco


class Ctx:
    """Everything a kit needs: deck, theme, images, furniture, unique ids, link registry."""

    def __init__(self, prs, T, plan=None, brand="", M=112, workdir="work", page_numbers=True):
        self.prs, self.T, self.plan, self.brand, self.M = prs, T, plan, brand, M
        self.workdir = workdir
        os.makedirs(os.path.join(workdir, "_tex"), exist_ok=True)
        self._n = 0
        self.links = {}        # anchor id -> first slide of that target (resolved by build_from_plan)
        self.link_requests = []   # (shape, anchor id)
        self.page_numbers = page_numbers

    # ---- ids --------------------------------------------------------------------------
    def uid(self, kitname):
        self._n += 1
        return f"!!{kitname[:6]}{self._n}"

    # ---- images -----------------------------------------------------------------------
    def img(self, slot):
        """Path of an image slot (prepared real image or labelled placeholder), or None."""
        if not slot:
            return None
        if os.path.isfile(str(slot)):
            return slot
        if self.plan is not None and slot in self.plan.slots:
            return self.plan.get(slot)
        return None

    def focus(self, slot):
        if self.plan is not None and slot in getattr(self.plan, "slots", {}):
            return self.plan.focus(slot)
        return (0.5, 0.5)

    def tex(self, key="a", light=None):
        """Theme texture (soft glow / paper) used when an image is not available."""
        from backgrounds import glow_bg, paper_bg
        tid = (self.T["bg"] + self.T["accent"]).replace("#", "")
        p = os.path.join(self.workdir, "_tex", f"{key}_{tid}{'' if light is None else ('_l' if light else '_d')}.jpg")
        if not os.path.exists(p):
            from morphkit import _is_dark
            dark = _is_dark(self.T) if light is None else not light
            (glow_bg if dark else paper_bg)(p, self.T, seed=abs(hash(key)) % 97)
        return p

    def accent_tex(self, key="acc"):
        """Accent-colour gradient image: the fallback 'photo' when letters/shapes must contrast with the canvas."""
        p = os.path.join(self.workdir, "_tex", f"acc_{key}_{(self.T['accent'] + self.T['text']).replace('#', '')}.jpg")
        if not os.path.exists(p):
            import numpy as np
            from PIL import Image
            from morphkit import mix
            def rgb(h):
                h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
            a, b = rgb(self.T["accent"]), rgb(mix(self.T["accent"], self.T["text"], 0.45))
            w, h = 1920, 1080
            t = (np.linspace(0, 1, w)[None, :] * 0.7 + np.linspace(0, 1, h)[:, None] * 0.3)[..., None]
            img = a * (1 - t) + b * t + np.random.default_rng(3).normal(0, 4, (h, w, 1))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            Image.fromarray(np.clip(img, 0, 255).astype("uint8")).save(p, quality=90)
        return p

    def photo(self, slot, key="p"):
        return self.img(slot) or self.tex(key)

    def blurred(self, path, key):
        from backgrounds import blurred
        out = os.path.join(self.workdir, "_tex", f"blur_{key}.jpg")
        if not os.path.exists(out):
            blurred(path, out, radius=60, darken=0.35)
        return out

    def icon(self, query, default="sparkles"):
        from icons import find_icons, _nodes
        if query in _nodes():
            return query
        query = {"waves": "waves-horizontal", "wave": "waves-horizontal"}.get(query, query)
        if query in _nodes():
            return query
        import re
        base = re.sub(r"-\d+$", "", query or "")      # "building-2" -> "building" (a bare 2 used to match dice)
        if base in _nodes():
            return base
        query = re.sub(r"[-_\d]+", " ", query or "").strip()
        r = find_icons(query or default)
        return r[0] if r else default

    # ---- shared furniture: same names on every slide so they stay put ------------------
    section = None   # set by the section-zoom kit: (title, icon) -> header pill on following slides

    def furniture(self, s, page=True, color=None, brand=True):
        from morphkit import label, pill, pill_w
        T = self.T
        if self.section:
            title, icon = self.section
            pw = pill_w(title, T, 13)
            pill(s, "!!szpill", title, 960 - pw / 2, 108, pw, T, solid=True, size=13)
            from icons import add_icon
            add_icon(s, "!!szi", self.icon(icon or title), 960 - 28, 40, 56, color=T["text"], stroke=1.6)
        if self.brand and brand:
            label(s, "!!brand", self.brand, self.M, 56, T, color=color or T["text"], size=12, w=900)
        if page and self.page_numbers:
            n = len(self.prs.slides)
            label(s, "!!pageno", f"{n:02d}", 1920 - self.M - 120, 1080 - 70, T, w=120, align="right",
                  color=color)

    def link(self, shape, anchor):
        self.link_requests.append((shape, anchor))


def run_kit(ctx, name, data, variant=None, anchor=None):
    if name not in KITS:
        raise KeyError(f"unknown kit '{name}'. Available: {', '.join(sorted(KITS))}")
    k = KITS[name]
    if k["role"] not in ("content",):
        ctx.section = None          # the section header pill only rides along content kits
    slides = k["fn"](ctx, data, variant or k["variants"][0])
    if anchor and slides:
        ctx.links[anchor] = slides[0]
    return slides


from . import user_kits  # noqa: E402,F401  (registers the kits)
from . import library_kits  # noqa: E402,F401
from . import pro_kits  # noqa: E402,F401  (camera-tour, spotlight-tour, morph-timeline, text-morph)
from . import showcase_kits  # noqa: E402,F401  (v1.5 showcase kits)
from . import content_kits  # noqa: E402,F401  (morph-cards: dense content)
from . import pinterest_kits  # noqa: E402,F401  (v1.8 paper / scrapbook / editorial looks)
from . import studio_kits  # noqa: E402,F401  (v1.9 studio / subject designs)
from . import scene_kits  # noqa: E402,F401  (v2.0 topic actors: crowd, tank, city)
