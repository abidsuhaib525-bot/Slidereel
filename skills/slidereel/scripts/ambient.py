"""
ambient.py — the deck-wide SCENE LAYER: a small set of abstract actors (orbs, slashes, a planet, blocks,
lines, rings, a spotlight) that live behind every slide under the SAME names, re-composed on each slide.

Why: kits are self-contained scenes, so a cut between two kits used to be a plain crossfade. With a scene
layer, the background keeps moving through every cut — the deck feels like one continuous film.
(Idea learned from the OfficeCLI morph-ppt style library, Apache-2.0: "scene actors" that persist across
the whole deck and recompose per slide. Re-implemented here for morphkit.)

Used by build_from_plan.py via the plan key:
    "ambient": "orbs" | "slashes" | "orbit" | "spotlight" | "blocks" | "lines" | "rings" | "none"
    "ambient": {"set": "orbs", "strength": 1.0, "seed": 7}

Rules it follows (so it never fights the content):
- content slides → QUIET: actors rest in safe zones (corners / edges / off-canvas bleed), low opacity;
- opener / section / closing slides → BOLD: one hero actor grows big beside the title;
- every transition moves ≥ 3 actors by ≥ 250 px (or rotates them ≥ 15°), so the layer is never static;
- drawn at the very back, same order on every slide; full-bleed photos simply cover it.
"""
from __future__ import annotations

import math
import random

from morphkit import add_shape, mix, _is_dark

SETS = ("orbs", "slashes", "orbit", "spotlight", "blocks", "lines", "rings")

# corner / edge anchor points for quiet mode (centre of the actor, px on 1920×1080)
QUIET_ANCHORS = [(-140, -120), (2060, -120), (-140, 1200), (2060, 1200), (960, -200), (960, 1280),
                 (-260, 540), (2180, 540), (-160, 300), (2080, 780), (640, -190), (1300, 1270)]
# bold hero positions BLEED off an edge, so the big actor never sits behind a centred or left title
BOLD_ANCHORS = [(1840, 250), (1820, 880), (1960, 540), (960, 1230), (1500, -120)]


def _actors(kind, T):
    """[(name, shape kind, base w, base h, fill(mode)->fill, line(mode)->line)]"""
    acc, txt, bg = T["accent"], T["text"], T["bg"]
    acc2 = T.get("accent2") or mix(acc, txt, 0.45)
    dark = _is_dark(T)

    def radial(c, a):
        return {"radial": True, "stops": [(0, c, a), (0.55, c, a * 0.45), (1, c, 0)]}
    if kind == "orbs":
        return [("orb1", "circle", 760, 760, lambda m: radial(acc, .34 if m == "bold" else .22), None),
                ("orb2", "circle", 620, 620, lambda m: radial(mix(acc, txt, .35), .20 if m == "bold" else .14), None),
                ("orb3", "circle", 520, 520, lambda m: radial(acc2, .16 if m == "bold" else .11), None)]
    if kind == "slashes":
        return [("sl1", "rect", 1500, 46, lambda m: (acc, .95 if m == "bold" else .55), None),
                ("sl2", "rect", 1300, 10, lambda m: (txt, .55 if m == "bold" else .25), None),
                ("sl3", "rect", 1100, 22, lambda m: (acc2, .8 if m == "bold" else .35), None)]
    if kind == "orbit":
        return [("planet", "circle", 420, 420,
                 lambda m: {"radial": True, "stops": [(0, mix(acc, txt, .25), .95), (.7, acc, .55), (1, mix(acc, bg, .6), .2)]}
                 if m == "bold" else {"radial": True, "stops": [(0, acc, .35), (1, acc, .05)]}, None),
                ("halo", "circle", 640, 640, lambda m: None, lambda m: (acc, 1.5, .45 if m == "bold" else .22)),
                ("star1", "circle", 12, 12, lambda m: (txt, .9), None),
                ("star2", "circle", 8, 8, lambda m: (txt, .7), None),
                ("star3", "circle", 16, 16, lambda m: (acc, .9), None)]
    if kind == "spotlight":
        hi = txt if dark else acc
        return [("beam", "circle", 1000, 1300, lambda m: radial(hi, .16 if m == "bold" else .09), None),
                ("floor", "circle", 1500, 260, lambda m: radial(hi, .14 if m == "bold" else .07), None),
                ("glint", "circle", 380, 380, lambda m: radial(acc, .22 if m == "bold" else .12), None)]
    if kind == "blocks":
        return [("blk1", "rect", 520, 1080, lambda m: (acc, .80 if m == "bold" else .85), None),
                ("blk2", "rect", 260, 260, lambda m: (mix(acc, txt, .55), .9 if m == "bold" else .25), None),
                ("bar", "rect", 900, 14, lambda m: (txt, .8 if m == "bold" else .35), None),
                ("dot1", "circle", 120, 120, lambda m: (acc2, .95 if m == "bold" else .6), None),
                ("dot2", "circle", 34, 34, lambda m: (txt, .9), None)]
    if kind == "lines":
        return [("h1", "rect", 1300, 2, lambda m: (txt, .45 if m == "bold" else .22), None),
                ("h2", "rect", 900, 2, lambda m: (txt, .35 if m == "bold" else .16), None),
                ("v1", "rect", 2, 120, lambda m: (txt, .45 if m == "bold" else .22), None),
                ("v2", "rect", 2, 120, lambda m: (acc, .8 if m == "bold" else .45), None),
                ("d1", "circle", 22, 22, lambda m: (acc, 1), None),
                ("d2", "circle", 12, 12, lambda m: (txt, .7), None)]
    if kind == "rings":
        return [("r1", "circle", 1000, 1000, lambda m: None, lambda m: (acc, 2, .5 if m == "bold" else .26)),
                ("r2", "circle", 640, 640, lambda m: None, lambda m: (txt, 1.2, .3 if m == "bold" else .14)),
                ("rdot", "circle", 46, 46, lambda m: (acc, .95), None)]
    raise KeyError(kind)


def _near(prev_xy, rng, used):
    """A quiet anchor 300–1300 px from where the actor was: real travel, but no screen-crossing jumps."""
    c = [a for a in QUIET_ANCHORS if a not in used and 300 <= math.hypot(a[0] - prev_xy[0], a[1] - prev_xy[1]) <= 1300]
    c = c or [a for a in QUIET_ANCHORS if a not in used] or QUIET_ANCHORS
    return rng.choice(c)


def _layout(kind, actors, mode, rng, prev=None):
    """{name: (cx, cy, w, h, rot)} for one slide."""
    out = {}
    anchors = QUIET_ANCHORS[:]
    rng.shuffle(anchors)
    if prev:
        used = []
        for i, a in enumerate(actors):
            if a[0] in prev:
                anchors[i] = _near(prev[a[0]][:2], rng, used)
                used.append(anchors[i])
    bold = mode == "bold"
    for i, (nm, shp, w, h, _, _) in enumerate(actors):
        s = rng.uniform(1.15, 1.6) if bold and i == 0 else rng.uniform(0.75, 1.15)
        ww, hh = w * s, h * s
        rot = 0
        if kind == "slashes":
            rot = rng.choice([-1, 1]) * rng.uniform(18, 58)
            # bold slashes anchor at the EDGES (never the centre): a 1500px bar centred mid-slide
            # sweeps straight through the title zone behind the text — edge anchors keep the
            # diagonal drama in the corners where no headline sits.
            cx, cy = rng.choice(BOLD_ANCHORS) if bold else anchors[i]
            ww *= 0.72 if bold else 0.8
        elif kind == "lines":
            # Lines hug the page edges ONLY (top strip y=26, bottom strip y=1054, side margins
            # x<88 / x>1832): a hairline crossing the headline/kicker/brand zone reads as a
            # strikethrough behind the glyphs — the classic "line through the text" bug.
            if nm.startswith("h"):
                cx, cy = rng.uniform(500, 1420), rng.choice([26, 1054])
            elif nm.startswith("v"):
                # short ticks in the BOTTOM corners only: a tall vertical at any x can cross a
                # centred full-width title, but the bottom corners (below the content zone,
                # clear of the page number at bottom-right) are always empty.
                cx, cy, hh = rng.choice([60, 1860]), 990, 120
            else:
                cx, cy = anchors[i]
                cx, cy = min(max(cx, 60), 1860), min(max(cy, 60), 1020)
        elif kind == "blocks":
            side = "R" if bold else rng.choice(["L", "R"])          # bold block stays right: titles sit left/centre
            if nm == "blk1":
                ww = (rng.uniform(240, 340) if bold else rng.uniform(24, 56))
                hh = 1080 if rng.random() < .7 else rng.uniform(500, 800)
                cx = ww / 2 if side == "L" else 1920 - ww / 2
                cy = 540 if hh == 1080 else rng.choice([hh / 2, 1080 - hh / 2])
            elif nm == "bar":
                ww, hh = rng.uniform(500, 1100), (14 if bold else 6)
                cx, cy = rng.uniform(ww / 2, 1920 - ww / 2), rng.choice([26, 1054])   # edge strips only, never through text
            else:
                cx, cy = anchors[i]
        elif kind == "orbit" and nm.startswith("star"):
            cx, cy = rng.uniform(80, 1840), rng.uniform(60, 1020)
        elif kind == "orbit" and nm == "halo":
            p = out["planet"]
            ww = hh = max(p[2], p[3]) * rng.uniform(1.45, 1.8)
            cx, cy = p[0], p[1]
        elif bold and i == 0:
            cx, cy = rng.choice(BOLD_ANCHORS)
        else:
            cx, cy = anchors[i]
        out[nm] = (cx, cy, ww, hh, rot)
    return out


def _moved(a, b):
    n = 0
    for k in a:
        if k in b:
            d = math.hypot(a[k][0] - b[k][0], a[k][1] - b[k][1])
            ds = max(abs(a[k][2] - b[k][2]), abs(a[k][3] - b[k][3]))
            dr = abs(a[k][4] - b[k][4])
            n += d > 250 or ds > 0.3 * max(a[k][2], a[k][3], 1) or dr >= 15
    return n


def plan_layer(kind, n_slides, modes, T, seed=7):
    """Layouts for every slide: guarantees ≥ 3 (or all, if fewer) actors really move per transition."""
    actors = _actors(kind, T)
    need = min(3, len(actors))
    rng = random.Random(seed)
    layouts, prev = [], None
    for i in range(n_slides):
        for _ in range(40):
            lay = _layout(kind, actors, modes[i], rng, prev)
            if prev is None or _moved(prev, lay) >= need:
                break
        layouts.append(lay)
        prev = lay
    return actors, layouts


def apply(prs, kind, modes, T, strength=1.0, seed=7):
    """Insert the scene layer at the back of every slide (same names, same order)."""
    if not kind or kind == "none":
        return
    slides = list(prs.slides)
    actors, layouts = plan_layer(kind, len(slides), modes, T, seed)
    for s, lay, mode in zip(slides, layouts, modes):
        tree = s.shapes._spTree
        made = []
        for nm, shp, w, h, fill_fn, line_fn in actors:
            cx, cy, ww, hh, rot = lay[nm]
            fill = fill_fn(mode)
            if strength != 1.0:
                fill = _scale_alpha(fill, strength)
            line = line_fn(mode) if line_fn else None
            sh = add_shape(s, f"!!amb-{nm}", shp, cx - ww / 2, cy - hh / 2, ww, hh, fill=fill, line=line, rot=rot)
            made.append(sh._element)
        for k, el in enumerate(made):            # move to the back, keep the order
            tree.remove(el)
            tree.insert(2 + k, el)


def _scale_alpha(fill, k):
    if isinstance(fill, tuple):
        return (fill[0], max(0, min(1, fill[1] * k)))
    if isinstance(fill, dict):
        f = dict(fill)
        f["stops"] = [(st[0], st[1], max(0, min(1, (st[2] if len(st) > 2 else 1) * k))) for st in fill["stops"]]
        return f
    return fill


ROLE_MODE = {"opener": "bold", "section": "bold", "closing": "bold"}
