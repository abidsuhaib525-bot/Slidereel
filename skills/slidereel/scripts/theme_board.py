"""
theme_board.py — STEP 1 of every job: show the user 4–5 theme options for THEIR topic,
rendered with THEIR title, and let them pick one before anything else is built.

    python3 theme_board.py OUTDIR --title "Human Rights in Islam" --sub "Rights, duties and balance" \\
        --kicker "Islamic Studies" \\
        --theme "emerald|Emerald & Gold|Elegant serif, heritage feel" \\
        --theme "ivory:accent=#0E6B4F|Ivory Manuscript|Warm paper, deep green accent" \\
        --theme "noir:accent=#D9B26A|Night & Gold|Modern dark, gold accent" \\
        --theme "klein:accent=#0E6B4F|Clean Academic|White, structured, Swiss" \\
        --image hero.jpg            # optional photo to show the image direction

Each --theme is  base[:key=value[:key=value]]|Display name|one-line description
base is a preset (noir, ivory, ...) OR `custom` — a palette designed for THIS topic:
    --theme "custom:bg=#0A1020:accent=#7FE7FF:pair=techno|Fibre at Night|ink-blue dark, light-pulse cyan"
Keys: bg, accent, [accent2, text, on_accent] and a DESIGNED type system (any Google Font, fetched on demand):
    head=Fraunces@600  body=Manrope  [display=Fraunces@900  mono=JetBrains Mono  serif=Fraunces@400i
    arabic=Reem Kufi@600  case=upper|none  track=-1.5  leading=1.05]
    e.g. --theme "custom:bg=#14100C:accent=#E0A458:head=Young Serif:body=Figtree:mono=DM Mono|Clay & Ember|…"
pair=swiss|geist|editorial|classic|grotesk|techno|poster|condensed and voice=… still work but are only offline
fallbacks — design the type from the topic (references/typography.md). Everything else is derived.
The script prints WARN lines when the options are not different enough; fix those before sending.
Output: OUTDIR/Theme_Options.png (one row per theme: cover + content slide) and
        OUTDIR/Theme_Options.pptx. Send the PNG, ask the user to choose (number or name).
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from morphkit import *               # noqa
from backgrounds import glow_bg, paper_bg  # noqa


def parse(spec):
    parts = spec.split("|")
    base, *kv = parts[0].split(":")
    over = dict(x.split("=", 1) for x in kv)
    name = parts[1] if len(parts) > 1 else base.title()
    desc = parts[2] if len(parts) > 2 else ""
    return make_theme(base, **over), name, desc


def _hue(c):
    import colorsys
    c = c.lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    h, l, sat = colorsys.rgb_to_hls(r, g, b)[0], 0, colorsys.rgb_to_hls(r, g, b)[2]
    return h * 360, sat


def diversity(themes, history=None):
    """Tell the truth about how different the options really are. Returns a list of warnings.
    Any two options must differ on at least two of: canvas lightness, accent hue family, type
    personality, canvas hue. Options that repeat the previous decks' accent/canvas are flagged."""
    warns = []
    n = len(themes)
    for i in range(n):
        for j in range(i + 1, n):
            A, B = themes[i][0], themes[j][0]
            ha, sa = _hue(A["accent"]); hb, sb = _hue(B["accent"])
            dh = min(abs(ha - hb), 360 - abs(ha - hb))
            diffs = 0
            diffs += A["dark"] != B["dark"]                                   # canvas light vs dark
            diffs += dh >= 60 or abs(sa - sb) > 0.5                          # accent hue family
            diffs += (A["head"] != B["head"]) or (A.get("case") != B.get("case"))   # type personality
            diffs += sum(abs(int(A["bg"][k:k + 2], 16) - int(B["bg"][k:k + 2], 16)) for k in (1, 3, 5)) > 90  # canvas colour
            if diffs < 2 or (diffs == 2 and A["dark"] == B["dark"] and dh < 60):
                warns.append(f"options {i + 1} ('{themes[i][1]}') and {j + 1} ('{themes[j][1]}') feel alike "
                             f"(differ on only {diffs}/4 axes: canvas light/dark, accent hue, type, canvas colour) — "
                             f"redesign one from a different WORLD of the topic")
    if all(t[0]["dark"] for t in themes) or not any(t[0]["dark"] for t in themes):
        warns.append("all options share the same canvas lightness — include at least one of the other")
    if len({t[0]["head"] for t in themes}) < min(3, n):
        warns.append("fewer than 3 different headline typefaces across options")
    fams = [(t[0].get("type") or {}).get("head") or t[0]["head"] for t in themes]
    fams = [f.split("@")[0] for f in fams]
    if len(set(fams)) < len(fams):
        warns.append("two options use the same headline family — each world deserves its own voice")
    try:
        import typeset
        for T, name, _ in themes:
            h = ((T.get("type") or {}).get("head") or "").split("@")[0]
            if not h:
                warns.append(f"'{name}' uses a preset pair ({T.get('pair', 'default')}), not a designed type system "
                             f"— pick faces from the topic (typeset.py suggest)")
            elif h in typeset.OVERUSED:
                warns.append(f"'{name}' headline '{h}' is in every AI deck — fine only if it is truly the best voice")
    except Exception:
        pass
    if history:
        recent = [f.split("@")[0] for f in history.get("fonts", [])[-8:]]
        for T, name, _ in themes:
            h = ((T.get("type") or {}).get("head") or T["head"]).split("@")[0]
            if h in recent:
                warns.append(f"'{name}' reuses headline font '{h}' from a recent deck of this user — choose another")
        used = {a.lower() for a in history.get("accents", [])} | {b.lower() for b in history.get("canvases", [])}
        for T, name, _ in themes:
            hit = {T["accent"].lower(), T["bg"].lower()} & used
            if hit:
                warns.append(f"'{name}' reuses colour(s) {sorted(hit)} from an earlier deck of this user — pick fresh ones")
    return warns


def build(out, title, sub, kicker, themes, image=None, points=None):
    os.makedirs(out, exist_ok=True)
    points = points or ["Why it matters", "What we found", "What comes next"]
    M = 112
    prs = new_deck(themes[0][0])
    for i, (T, name, desc) in enumerate(themes):
        bg = os.path.join(out, f"_bg{i}.jpg")
        (glow_bg if T["dark"] else paper_bg)(bg, T, seed=5 + i)
        # cover
        s = blank_slide(prs, bg)
        if image:
            add_image(s, "!!hero", image, 760, 0, 1160, 1080)
            add_shape(s, "!!scrim", "rect", 700, 0, 600, 1080,
                      fill={"linear": 0, "stops": [(0, T["bg"], 1), (1, T["bg"], 0)]})
        label(s, "!!brand", kicker, M, 72, T, color=T["text"], size=13)
        label(s, "!!k", f"{i + 1:02d} — {name}", M, 330, T, color=T["accent"], w=900)
        headline(s, "!!h", title, M, 380, 1100 if image else 1500, 400, T, size=96 if len(title) < 28 else 76)
        body(s, "!!b", sub, M, 800, 900, 80, T, size=20)
        pill(s, "!!cta", "Begin →", M, 940, 200, T)
        # content
        s = blank_slide(prs, bg)
        label(s, "!!brand", kicker, M, 72, T, color=T["text"], size=13)
        label(s, "!!k", "01 — Overview", M, 160, T, color=T["accent"])
        headline(s, "!!h", "Three ideas, *one story.*", M, 215, 1000, 110, T, size=58)
        for j, ptxt in enumerate(points[:3]):
            y = 400 + j * 170
            hairline(s, f"!!l{j}", M, y, 760, T)
            label(s, f"!!n{j}", f"0{j + 1}", M, y + 40, T, color=T["accent"] if j == 0 else T["muted"])
            headline(s, f"!!p{j}", ptxt, M + 90, y + 26, 680, 70, T, size=36,
                     color=T["text"] if j == 0 else mix(T["bg"], T["text"], .55))
        if image:
            add_image(s, "!!img", image, 1000, 330, 808, 620, mask="round", radius=24)
        else:
            card(s, "!!c", 1000, 330, 808, 620, T)
            big_number(s, "!!num", "87%", 1060, 420, 700, 260, T, size=200)
            body(s, "!!cap", "A single figure, one sentence of context.", 1060, 820, 600, 60, T)
        label(s, "!!desc", desc, M, 1000, T, w=1600)
    pptx = os.path.join(out, "Theme_Options.pptx")
    prs.save(pptx)
    # render + compose
    subprocess.run([sys.executable, os.path.join(HERE, "render.py"), pptx, os.path.join(out, "_prev"), "--cols", "2"],
                   check=True, stdout=subprocess.DEVNULL)
    import cv2
    import numpy as np
    import glob
    import re as _re
    prev = sorted(glob.glob(os.path.join(out, "_prev", "slide-*.png")),
                  key=lambda f: int(_re.findall(r"(\d+)\.png$", f)[0]))
    rows = []
    for i, (T, name, desc) in enumerate(themes):
        ims = [cv2.resize(cv2.imread(prev[2 * i + k]), (800, 450)) for k in range(2)]
        bar = np.full((64, 1616, 3), 22, np.uint8)
        cv2.putText(bar, f"{i + 1}. {name}", (16, 42), cv2.FONT_HERSHEY_SIMPLEX, 1.05, (255, 255, 255), 2, cv2.LINE_AA)
        rows += [bar, np.hstack([ims[0], np.full((450, 16, 3), 22, np.uint8), ims[1]]),
                 np.full((18, 1616, 3), 22, np.uint8)]
    png = os.path.join(out, "Theme_Options.png")
    cv2.imwrite(png, np.vstack(rows))
    return png


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--title", required=True)
    ap.add_argument("--sub", default="")
    ap.add_argument("--kicker", default="Presentation")
    ap.add_argument("--theme", action="append", required=True)
    ap.add_argument("--image")
    ap.add_argument("--point", action="append")
    ap.add_argument("--history", help="ideas_used.json from earlier decks (avoid repeating colours)")
    a = ap.parse_args()
    th = [parse(t) for t in a.theme]
    hist = None
    if a.history and os.path.exists(a.history):
        import json
        raw = json.load(open(a.history, encoding="utf-8")) if a.history.endswith(".json") else {}
        hist = {"accents": list(raw.get("accents", [])), "canvases": list(raw.get("canvases", [])),
                "fonts": list(raw.get("fonts", []))}
        for x in raw.get("themes", []):      # older ideas_used.json format
            hist["accents"].append(x.get("accent", "")); hist["canvases"].append(x.get("bg", ""))
            if x.get("head"):
                hist["fonts"].append(x["head"])
    for w in diversity(th, hist):
        print("WARN ", w)
    print(build(a.out, a.title, a.sub, a.kicker, th, a.image, a.point))
