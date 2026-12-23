"""
build_from_plan.py — build a whole deck from a plan file (the agent writes the plan, not coordinates).

    python3 build_from_plan.py work/deck_plan.json            # build + check
    python3 build_from_plan.py work/deck_plan.json --count    # only report slides per scene vs "expect"

Plan format (JSON):
{
  "title": "Human Rights and Obligations in Islam",
  "brand": "Islamic Studies · Group 3",
  "out": "work/deck.pptx",
  "expect": 20,
  "theme": {"base": "custom", "bg": "#0A1411", "accent": "#D9B26A", "pair": "poster"},
  "images": {"folder": "work/images", "style": "photo", "topic": "…",
             "slots": [{"id": "makkah", "subject": "…", "aspect": "16:9", "slide": 3, "use": "part-wheel bg",
                        "focus": [0.5, 0.5]}]},
  "ambient": "orbs",                 # deck-wide scene layer: orbs|slashes|orbit|spotlight|blocks|lines|rings|none
  "scenes": [
    {"kit": "curtain-ribbons", "variant": "waves", "data": {"pre_text": "بِسْمِ اللهِ…", "title": "…"},
     "notes": ["Pause on the Bismillah.", "Introduce the topic in one sentence."]},   # speaker notes per keyframe
    {"kit": "hex-hub", "data": {"photo": "makkah", "sections": [{"title": "Rights", "anchor": "rights"}]}},
    {"kit": "section-zoom", "anchor": "rights", "data": {"title": "Rights", "icon": "scale"}},
    {"kit": "custom", "file": "work/signature.py", "func": "build", "data": {…}}   # 1–2 signature moments
  ]
}
A custom scene's function gets (ctx, data) and returns its slides; give it "slides": n for --count (use morphkit + ctx like a kit).
"""
import importlib.util
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)

from morphkit import make_theme, new_deck, link_to_slide, notes  # noqa: E402
import ambient  # noqa: E402
from images import ImagePlan  # noqa: E402
from kits import KITS, Ctx, run_kit  # noqa: E402


def load_custom(path, func):
    spec = importlib.util.spec_from_file_location("custom_scene", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return getattr(mod, func)


LIST_FIELD = {"morph-cards": "slides", "hero-tabs": "tabs", "glass-pills": "items", "part-wheel": "parts", "ring-dial": "topics",
              "pocket-cards": "members", "model-orbit": "shots", "block-reflow": "statements",
              "camera-tour": "stops", "spotlight-tour": "stops", "morph-timeline": "points",
              "text-morph": "phrases", "quote-focus": "quotes", "bento-grid": "items",
              "accordion": "panels", "path-journey": "points", "filmstrip-rail": "items",
              "chapter-menu": "tiles", "funnel-flow": "stages",
              "chart-grow": "bars", "thumb-zoom": "items", "quiz-round": "options"}


def variety(plan, per):
    """Design-variety guard: a deck that leans on one kit (or on custom code) looks like one slide."""
    total = sum(k for _, k in per) or 1
    by = {}
    for kit, k in per:
        by[kit] = by.get(kit, 0) + k
    kits = [k for k in by if k != "custom"]
    need = max(5, total // 5)
    if len(kits) < need:
        print(f"  WARN  only {len(kits)} different kits for {total} slides (aim for {need}+): map more "
              "content to kits — see SKILL.md 'Content → kit map'")
    for kit, n in by.items():
        if n / total > 0.4 and total >= 10:
            print(f"  WARN  '{kit}' carries {n}/{total} slides — break it up with other kits "
                  "(dividers, steps, cards, quiz, stats)")
    if plan.get("scenes") and plan["scenes"][-1]["kit"] == "credits-roll":
        print("  note  closing on credits-roll — rotate closers across decks (plan_deck.py suggest picks one "
              "the last two decks did not use)")


def count(plan):
    """Slide maths without building (works on a half-filled skeleton)."""
    from plan_deck import kit_slides
    run = 0
    per = []
    for i, sc in enumerate(plan["scenes"], 1):
        d = sc.get("data", {}) or {}
        lst = d.get(LIST_FIELD.get(sc["kit"], ""), None)
        n = len(lst) if isinstance(lst, list) else sc.get("items")
        if sc["kit"] == "custom":
            n = sc.get("slides", sc.get("items", 2))
        k = kit_slides(sc["kit"], sc.get("variant"), n, d)
        run += k
        per.append((sc["kit"], k))
        print(f"{i:>2}  {sc['kit']:<20} {sc.get('variant') or '':<10} {run - k + 1:>2}-{run:<2} ({k})")
    variety(plan, per)
    exp = plan.get("expect")
    print(f"TOTAL {run}" + (f"  (expected {exp}{' OK' if exp == run else ' — ADJUST THE PLAN'})" if exp else ""))


def build(plan, count_only=False):
    if count_only:
        return count(plan)
    import contextlib, io
    _buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(_buf):
            count(plan)
    except Exception:
        pass
    for _l in _buf.getvalue().splitlines():
        if "WARN" in _l or "note" in _l:
            print(_l)
    th = dict(plan.get("theme", {"base": "noir"}))
    T = make_theme(th.pop("base", "noir"), voice=th.pop("voice", None), pair=th.pop("pair", None), **th)
    prs = new_deck(T)
    workdir = os.path.dirname(plan.get("out", "work/deck.pptx")) or "work"
    os.makedirs(workdir, exist_ok=True)
    ip = None
    im = plan.get("images")
    if im:
        ip = ImagePlan(im.get("folder", os.path.join(workdir, "images")), theme=T, style=im.get("style", "photo"),
                       topic=im.get("topic", plan.get("title", "")), style_words=im.get("style_words"))
        for sl in im.get("slots", []):
            sl = dict(sl)
            sid = sl.pop("id")
            subj = sl.pop("subject")
            if "focus" in sl:
                sl["focus"] = tuple(sl["focus"])
            ip.slot(sid, subj, **sl)
        ip.write()
    ctx = Ctx(prs, T, plan=ip, brand=plan.get("brand", ""), workdir=workdir,
              page_numbers=plan.get("page_numbers", True))
    report = []
    modes = []
    for i, sc in enumerate(plan["scenes"]):
        before = len(prs.slides)
        if sc["kit"] == "custom":
            fn = load_custom(sc["file"], sc.get("func", "build"))
            slides = fn(ctx, sc.get("data", {}))
            if sc.get("anchor") and slides:
                ctx.links[sc["anchor"]] = slides[0]
        else:
            run_kit(ctx, sc["kit"], sc.get("data", {}), sc.get("variant"), anchor=sc.get("anchor"))
        n = len(prs.slides) - before
        role = KITS[sc["kit"]]["role"] if sc["kit"] in KITS else sc.get("role", "content")
        modes += [ambient.ROLE_MODE.get(role, "quiet")] * n
        nts = sc.get("notes")                      # speaker notes: one string, or one per keyframe
        if nts:
            new = list(prs.slides)[before:]
            for k, sl in enumerate(new):
                txt = nts[k] if isinstance(nts, list) and k < len(nts) else (nts if isinstance(nts, str) and k == 0 else None)
                if txt:
                    notes(sl, txt)
        report.append((i + 1, sc["kit"], sc.get("variant") or "", before + 1, before + n, n))
    amb = plan.get("ambient")
    if amb and amb != "none":
        if isinstance(amb, str):
            amb = {"set": amb}
        ambient.apply(prs, amb["set"], modes, T, strength=amb.get("strength", 1.0), seed=amb.get("seed", 7))
    for shape, anchor in ctx.link_requests:
        if anchor in ctx.links:
            link_to_slide(shape, ctx.links[anchor])
    total = len(prs.slides)
    print(f"{'#':>2}  {'kit':<20} {'variant':<10} slides")
    for r in report:
        print(f"{r[0]:>2}  {r[1]:<20} {r[2]:<10} {r[3]:>2}-{r[4]:<2} ({r[5]})")
    exp = plan.get("expect")
    print(f"TOTAL {total}" + (f"  (expected {exp}{' OK' if exp == total else ' — ADJUST THE PLAN'})" if exp else ""))
    if count_only:
        return None
    out = plan.get("out", os.path.join(workdir, "deck.pptx"))
    prs.save(out)
    print("saved", out)
    if ip:
        for line in ip.report():
            print("  ", line)
    subprocess.run([sys.executable, os.path.join(HERE, "check_deck.py"), out] + (["--expect", str(exp)] if exp else []))
    return out


if __name__ == "__main__":
    plan = json.load(open(sys.argv[1], encoding="utf-8"))
    build(plan, count_only="--count" in sys.argv)
