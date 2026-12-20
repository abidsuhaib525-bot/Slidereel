"""
plan_deck.py — the Scene Library planner.

    python3 plan_deck.py list                       # every kit: role, slides, data, variants
    python3 plan_deck.py families                   # the style families (DESIGN.md) and their kit chains
    python3 plan_deck.py suggest --slides 20 --family heritage --members 6 --history work/ideas_used.json
                                                    # -> work/deck_plan.json skeleton that adds up EXACTLY
    python3 plan_deck.py record work/deck_plan.json --history work/ideas_used.json
                                                    # after delivery: remember family/kits/variants used

The skeleton fixes the structure (kits, variants, item counts → exact slide count). The agent then fills
every "data" field with real content, image slots and anchors, and runs build_from_plan.py.
"""
import argparse
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))


# ---- slide maths for every kit ------------------------------------------------------------------
def kit_slides(kit, variant=None, n=None, data=None):
    """Slides a scene produces. n = number of items (tabs/parts/topics/members) where it matters."""
    data = data or {}
    if kit in ("curtain-ribbons", "diagonal-welcome", "slash-reveal", "credits-roll", "icon-circles",
               "diamond-trio", "numbered-steps", "portrait-circles"):
        return 2
    if kit == "knockout-pan":
        return 2 + (1 if data.get("photo2") else 0) + (1 if data.get("exit") == "fly" else 0)
    if kit == "hex-collage":
        return 3 if (variant or "spotlight") == "spotlight" else 2
    if kit == "section-zoom":
        return 2 if variant == "quick" else 3
    if kit == "hex-hub":
        return 1
    if kit in ("hero-tabs", "glass-pills"):
        return 1 + n
    if kit in ("part-wheel", "ring-dial", "block-reflow"):
        return n
    if kit == "model-orbit":
        return 1 + n
    if kit == "pocket-cards":
        per = 4 if n > 5 else n
        groups = [min(per, n - i) for i in range(0, n, per)]
        return sum(2 if variant == "batch" else 1 + g for g in groups)
    if kit == "custom":
        return n or 2
    raise KeyError(kit)


# item ranges (min, max) for kits whose length is flexible
RANGE = {"hero-tabs": (3, 7), "glass-pills": (1, 4), "part-wheel": (3, 6), "ring-dial": (4, 8),
         "block-reflow": (2, 5), "model-orbit": (2, 6),
         "custom": (1, 4)}

# ---- style families (mirrors DESIGN.md) ----------------------------------------------------------
# Each chain item: kit, variant(s) to rotate, "flex" items can grow/shrink to hit the budget.
FAMILIES = {
    "heritage": {
        "mood": "sacred / historic / cultural — calm, reverent, gold on deep colour, Arabic or calligraphic opener",
        "chain": [("curtain-ribbons", ["waves", "straight"]), ("knockout-pan", ["bar"]),
                  ("glass-pills", ["right", "left"]), ("part-wheel", ["glass"]), ("hex-collage", ["spotlight"]),
                  ("TEAM", None), ("knockout-pan", ["clean"])],
        "pool": ["ring-dial", "numbered-steps", "icon-circles"],
    },
    "showcase": {
        "mood": "class project / tech / energetic — poster words, hard diagonals, fast auto-advances",
        "chain": [("diagonal-welcome", ["top", "bottom"]), ("knockout-pan", ["bar"]), ("slash-reveal", ["right", "left"]),
                  ("TEAM", None), ("ring-dial", ["left", "right"]), ("part-wheel", ["solid", "glass"]),
                  ("credits-roll", ["up"])],
        "pool": ["numbered-steps", "block-reflow", "diamond-trio", "icon-circles", "hex-collage"],
    },
    "atlas": {
        "mood": "country / place / travel / product tour — big hero photo, tab navigation, every tab a photo",
        "chain": [("hero-tabs", ["circles", "pills"]), ("hex-collage", ["spotlight"]), ("TEAM", None),
                  ("knockout-pan", ["clean"])],
        "pool": ["part-wheel", "numbered-steps", "icon-circles", "glass-pills"],
    },
    "zoom-map": {
        "mood": "structured talk with chapters — a hub you can click, each chapter zooms open, crisp content",
        "chain": [("hex-hub", ["honeycomb", "row"]), ("SECTIONS", None), ("TEAM", None), ("credits-roll", ["up"])],
        "pool": ["icon-circles", "diamond-trio", "numbered-steps", "ring-dial", "glass-pills"],
    },
    "editorial": {
        "mood": "business / pitch / science — confident type, one dial, steps and numbers, few photos",
        "chain": [("slash-reveal", ["left", "right"]), ("ring-dial", ["right", "left"]), ("numbered-steps", ["stack", "zigzag"]),
                  ("icon-circles", ["row", "arc"]), ("diamond-trio", ["triangle", "row"]), ("TEAM", None),
                  ("knockout-pan", ["clean"])],
        "pool": ["block-reflow", "glass-pills", "part-wheel", "hex-collage"],
    },
    "object": {
        "mood": "a product, device, animal, building or artefact you can turn in your hands — a real 3D model is the hero",
        "chain": [("model-orbit", ["cinematic", "calm"]), ("block-reflow", ["swiss", "bauhaus"]),
                  ("numbered-steps", ["stack", "zigzag"]), ("TEAM", None), ("credits-roll", ["up"])],
        "pool": ["icon-circles", "diamond-trio", "ring-dial"],
    },
    "chapters": {
        "mood": "story / history / literature — a wheel of chapters, cinematic photos, fly-through ending",
        "chain": [("knockout-pan", ["bar"]), ("part-wheel", ["glass"]), ("glass-pills", ["left", "right"]),
                  ("hex-collage", ["spotlight"]), ("TEAM", None), ("credits-roll", ["up"])],
        "pool": ["ring-dial", "numbered-steps", "diamond-trio"],
    },
}


AMBIENT = {"heritage": ["spotlight", "orbs"], "showcase": ["slashes", "blocks"], "atlas": ["lines", "rings"],
           "zoom-map": ["rings", "lines"], "editorial": ["lines", "blocks"], "chapters": ["orbs", "spotlight"],
           "object": ["orbit", "rings"]}


def load_history(path):
    if path and os.path.exists(path):
        try:
            return json.load(open(path, encoding="utf-8"))
        except Exception:
            pass
    return {}


def suggest(slides, family=None, members=0, history=None, seed=None, sections=3, team_kit=None):
    hist = history or {}
    rng = random.Random(seed)
    used_fam = hist.get("families", [])
    used_var = set(hist.get("kit_variants", []))
    if not family:
        fams = [f for f in FAMILIES if f not in used_fam[-3:]] or list(FAMILIES)
        family = rng.choice(fams)
    fam = FAMILIES[family]
    scenes = []
    for kit, variants in fam["chain"]:
        if kit == "TEAM":
            if members:
                tk = team_kit or ("pocket-cards" if members <= 8 and "pocket-cards" not in hist.get("kits", [])[-2:]
                                  else "portrait-circles")
                v = "batch" if (tk == "pocket-cards" and members > 4 and slides < 22) else ("each" if tk == "pocket-cards" else "grid")
                scenes.append({"kit": tk, "variant": v, "n": members, "fixed": True})
            continue
        if kit == "SECTIONS":
            content = [k for k in fam["pool"]]
            rng.shuffle(content)
            for i in range(sections):
                scenes.append({"kit": "section-zoom", "variant": "hex" if i % 2 == 0 else "circle", "anchor": f"s{i + 1}"})
                scenes.append({"kit": content[i % len(content)], "variant": None})
            continue
        vs = [v for v in variants if f"{kit}:{v}" not in used_var] or variants
        scenes.append({"kit": kit, "variant": vs[0]})
    for sc in scenes:
        if sc["kit"] in RANGE and "n" not in sc:
            sc["n"] = RANGE[sc["kit"]][0]

    def total():
        return sum(kit_slides(s["kit"], s.get("variant"), s.get("n"),
                              {"exit": s.get("exit"), "photo2": s.get("photo2")}) for s in scenes)

    # grow: flexible items first, then extra kits from the pool (never the same kit twice in a row)
    pool = [k for k in fam["pool"] if k not in {s["kit"] for s in scenes}] + list(fam["pool"])
    guard = 0
    while total() < slides and guard < 200:
        guard += 1
        flex = [s for s in scenes if s["kit"] in RANGE and s["n"] < RANGE[s["kit"]][1] and not s.get("fixed")]
        ko = [s for s in scenes if s["kit"] == "knockout-pan" and not s.get("exit")]
        if flex:
            min(flex, key=lambda s: s["n"] / RANGE[s["kit"]][1])["n"] += 1
        elif ko and slides - total() >= 1:
            ko[0]["exit"] = "fly"
        elif pool:
            k = pool.pop(0)
            pos = max(1, len(scenes) - 2)
            if scenes[pos - 1]["kit"] == k:
                pos -= 1
            sc = {"kit": k, "variant": None}
            if k in RANGE:
                sc["n"] = RANGE[k][0]
            if total() + kit_slides(k, None, sc.get("n")) > slides:
                if k not in RANGE:
                    continue
            scenes.insert(pos, sc)
        else:
            break
    # shrink: flexible items, then drop optional scenes from the middle
    guard = 0
    while total() > slides and guard < 200:
        guard += 1
        flex = [s for s in scenes if s["kit"] in RANGE and s["n"] > RANGE[s["kit"]][0] and not s.get("fixed")]
        if flex:
            max(flex, key=lambda s: s["n"])["n"] -= 1
            continue
        hc = [s for s in scenes if s["kit"] == "hex-collage" and s.get("variant") != "static"]
        sz = [s for s in scenes if s["kit"] == "section-zoom" and s.get("variant") != "quick"]
        pc = [s for s in scenes if s["kit"] == "pocket-cards" and s.get("variant") == "each"]
        if pc:
            pc[0]["variant"] = "batch"
        elif sz:
            sz[0]["variant"] = "quick"
        elif hc:
            hc[0]["variant"] = "static"
        else:
            drop = [i for i, s in enumerate(scenes[1:-1], 1) if not s.get("fixed") and s["kit"] != "section-zoom"]
            if not drop:
                break
            scenes.pop(drop[len(drop) // 2])
    if total() > slides and sections > 1 and any(s["kit"] == "section-zoom" for s in scenes):
        return suggest(slides, family, members, history, seed, sections - 1, team_kit)
    # exact fit with a custom beat if still short (a signature moment)
    gap = slides - total()
    if gap > 0:
        scenes.insert(max(1, len(scenes) // 2), {"kit": "custom", "n": gap, "note": "SIGNATURE MOMENT — design it"})
    return family, scenes, total() if gap <= 0 else total()


TEMPLATES = {
    "curtain-ribbons": {"pre_text": "", "kicker": "", "title": "", "subtitle": ""},
    "knockout-pan": {"word": "", "photo": "slot_id", "kicker": "", "sub": ""},
    "diagonal-welcome": {"word": "WELCOME", "kicker": "", "sub": ""},
    "slash-reveal": {"line1": "Presented by", "line2": ""},
    "hero-tabs": {"title": "", "kicker": "", "sub": "", "hero": "slot_id",
                  "tabs": "N × {name, icon, heading, body, image: slot_id}"},
    "glass-pills": {"photo": "slot_id", "items": "N × {kicker, title, body}"},
    "part-wheel": {"parts": "N × {title, body, kicker?, photo: slot_id}"},
    "ring-dial": {"image": "slot_id?", "topics": "N × {title, body, icon, image?: slot_id}"},
    "hex-hub": {"title": "", "photo": "slot_id", "sections": "[{title, icon, anchor}]"},
    "section-zoom": {"title": "", "icon": "", "sub": "", "photo": "slot_id"},
    "pocket-cards": {"title": "Group members", "members": "N × {name, sub}"},
    "portrait-circles": {"title": "Our team", "members": "N × {name, role, photo?: slot_id}"},
    "credits-roll": {"title": "Thank you", "sub": "", "lines": []},
    "hex-collage": {"images": "4-7 slot ids", "kicker": "", "title": "", "body": ""},
    "icon-circles": {"kicker": "", "title": "", "items": "3 × {icon, title, body}"},
    "diamond-trio": {"kicker": "", "title": "", "items": "3 × {icon, title, body}"},
    "numbered-steps": {"kicker": "", "title": "", "steps": "3-5 × {title, body}"},
    "custom": {"file": "work/signature.py", "func": "build"},
    "model-orbit": {"model": "<.glb path | slot | Khronos sample>", "title": "", "kicker": "", "sub": "",
                    "character": False, "shots": "N × {kicker, title, body}"},
    "block-reflow": {"statements": "N × {kicker, title, body, number?}"},
}


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("list")
    sub.add_parser("families")
    s = sub.add_parser("suggest")
    s.add_argument("--slides", type=int, required=True)
    s.add_argument("--family")
    s.add_argument("--members", type=int, default=0)
    s.add_argument("--sections", type=int, default=3)
    s.add_argument("--history")
    s.add_argument("--seed", type=int)
    s.add_argument("--out", default="work/deck_plan.json")
    r = sub.add_parser("record")
    r.add_argument("plan")
    r.add_argument("--history", required=True)
    a = ap.parse_args()

    if a.cmd == "list":
        from kits import KITS
        for name, k in sorted(KITS.items(), key=lambda kv: (kv[1]["role"], kv[0])):
            print(f"\n{name}  [{k['role']}]  slides: {k['slides']}  variants: {', '.join(k['variants'])}"
                  + ("  (needs images)" if k["needs_images"] else ""))
            print(f"   {k['summary']}")
            print(f"   data: {k['data']}")
            print(f"   from: {k['source']}")
    elif a.cmd == "families":
        for f, d in FAMILIES.items():
            chain = " → ".join(k for k, _ in d["chain"])
            print(f"\n{f}: {d['mood']}\n   {chain}\n   extra kits: {', '.join(d['pool'])}")
    elif a.cmd == "suggest":
        hist = load_history(a.history)
        fam, scenes, tot = suggest(a.slides, a.family, a.members, hist, a.seed, a.sections)
        amb_used = hist.get("ambients", [])[-1:] if hist else []
        amb = next((x for x in AMBIENT.get(fam, ["lines"]) if x not in amb_used), AMBIENT.get(fam, ["lines"])[0])
        plan = {"title": "", "brand": "", "out": "work/deck.pptx", "expect": a.slides, "family": fam,
                "ambient": amb,
                "theme": {"base": "custom", "bg": "#", "accent": "#", "head": "<Family@weight>",
                          "body": "<Family>", "mono": "<Family>"},
                "images": {"folder": "work/images", "style": "photo", "topic": "", "slots": []},
                "scenes": []}
        print(f"family: {fam} — {FAMILIES[fam]['mood']}   ambient scene layer: {amb}")
        run = 0
        for sc in scenes:
            n = kit_slides(sc["kit"], sc.get("variant"), sc.get("n"), {"exit": sc.get("exit")})
            run += n
            extra = f" n={sc['n']}" if "n" in sc else ""
            print(f"  {run - n + 1:>2}-{run:<2} {sc['kit']:<17} {sc.get('variant') or '':<10}{extra}"
                  f"{'  exit=fly' if sc.get('exit') else ''}{'  ' + sc['note'] if sc.get('note') else ''}")
            entry = {"kit": sc["kit"], "variant": sc.get("variant"), "data": dict(TEMPLATES.get(sc["kit"], {}))}
            if "n" in sc:
                entry["items"] = sc["n"]
            if sc.get("exit"):
                entry["data"]["exit"] = "fly"
            if sc.get("anchor"):
                entry["anchor"] = sc["anchor"]
            plan["scenes"].append(entry)
        print(f"TOTAL {run} (asked {a.slides})")
        os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
        json.dump(plan, open(a.out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        print("skeleton ->", a.out, "  (fill every data field; keep the item counts or re-run --count)")
    elif a.cmd == "record":
        plan = json.load(open(a.plan, encoding="utf-8"))
        h = load_history(a.history)
        h.setdefault("families", []).append(plan.get("family", "custom"))
        amb = plan.get("ambient")
        h.setdefault("ambients", []).append(amb if isinstance(amb, str) else (amb or {}).get("set", "none"))
        h.setdefault("kits", []).extend(s["kit"] for s in plan["scenes"])
        h.setdefault("kit_variants", []).extend(f"{s['kit']}:{s.get('variant')}" for s in plan["scenes"])
        th = plan.get("theme", {})
        for role in ("head", "display", "body"):
            if th.get(role):
                h.setdefault("fonts", []).append(th[role].split("@")[0])
        if th.get("accent"):
            h.setdefault("accents", []).append(th["accent"])
        if th.get("bg"):
            h.setdefault("canvases", []).append(th["bg"])
        json.dump(h, open(a.history, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        print("recorded in", a.history)
    else:
        ap.print_help()


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(errors="replace")
    main()
