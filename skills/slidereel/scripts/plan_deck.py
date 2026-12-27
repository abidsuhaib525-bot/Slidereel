"""
plan_deck.py — the Scene Library planner.

    python3 plan_deck.py list                       # every kit: role, slides, data, variants
    python3 plan_deck.py families                   # the style families (DESIGN.md) and their kit chains
    python3 plan_deck.py suggest --slides 20 --family heritage --members 6 --history work/ideas_used.json
                                                    # -> work/deck_plan.json skeleton that adds up EXACTLY
    python3 plan_deck.py brief --title "Noor Haleem" --brand "Noor" --topic "traditional recipe heritage"
                                                    # -> design brief: archetype/theme/fonts/opener/closer/mechanisms for this topic
    python3 plan_deck.py suggest --slides 20 --topic "startup product launch" --title "Acme" --brand "Acme"
                                                    # -> skeleton whose family/theme/opener/closer come FROM the topic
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
    if kit == "morph-cards":
        return (n or len(data.get("slides", [])) or 3) + (1 if data.get("divider") else 0)
    if kit in ("curtain-ribbons", "diagonal-welcome", "slash-reveal", "credits-roll", "icon-circles",
               "diamond-trio", "numbered-steps", "portrait-circles", "split-welcome", "ticker-divider",
               "morph-panel-reveal", "morph-bubble-cluster", "morph-diagonal-slices",
               "door-open", "parallax-pan", "chapter-menu", "scrapbook-cover", "magazine-cover", "torn-divider",
               "sticky-wall", "ticket-stubs", "receipt-roll", "versus-paper", "pin-board", "envelope-letter", "poster-word", "mesh-cover",
               "poster-thanks", "crowd-cover", "tag-rows", "venn-overlap", "tree-chart", "glossary-tiles", "gauge-rings", "news-front", "geo-frame"):
        return 2
    if kit == "highlight-table":
        return len(data["focus"][:4]) if isinstance(data.get("focus"), list) and data["focus"] else (n or 1)
    if kit == "crowd-close":
        return 2 if variant == "walk" else 1
    if kit in ("crowd-grow", "people-share", "tank-level", "city-rise"):
        return n
    if kit == "quad-matrix":
        return 6 if variant == "focus" else 2
    if kit == "line-draw":
        return 3 if data.get("note") else 2
    if kit == "knockout-pan":
        return 2 + (1 if data.get("photo2") else 0) + (1 if data.get("exit") == "fly" else 0)
    if kit == "hex-collage":
        return 3 if (variant or "spotlight") == "spotlight" else 2
    if kit == "section-zoom":
        return 2 if variant == "quick" else 3
    if kit == "hex-hub":
        return 1
    if kit == "knockout-curve-title":
        return 2 if variant == "shift" else 1
    if kit == "big-signoff":
        return 3
    if kit in ("letter-build", "ring-close", "image-word", "gradient-title", "text-slice", "wipe-reveal"):
        return 3
    if kit in ("hero-tabs", "glass-pills"):
        return 1 + n
    if kit in ("part-wheel", "ring-dial", "block-reflow", "quote-focus", "bento-grid", "accordion", "path-journey",
              "filmstrip-rail", "funnel-flow", "chart-grow", "morph-wheel-showcase", "morph-chevron-zigzag",
              "morph-donut-menu", "morph-swipe-cards", "polaroid-wall", "folder-tabs", "notebook-notes",
              "editorial-spread", "arch-gallery", "retro-windows", "color-blocks", "chip-map", "pyramid-levels", "cycle-loop", "iso-steps",
              "layer-stack", "label-diagram", "chalkboard-lesson", "code-window", "evidence-board", "phone-screens", "game-quest"):
        return n
    if kit in ("camera-tour", "spotlight-tour"):
        return (n or 2) + 2                       # overview + one stop per item + zoom back out
    if kit == "morph-timeline":
        return 1 + (n or 3)                       # empty line, then one point lights up per slide
    if kit == "text-morph":
        return n or 2                             # one slide per phrase
    if kit == "model-orbit":
        return 1 + n
    if kit == "pocket-cards":
        per = 4 if n > 5 else n
        groups = [min(per, n - i) for i in range(0, n, per)]
        return sum(2 if variant == "batch" else 1 + g for g in groups)
    if kit == "quiz-round":
        return 3 if data.get("explain") else 2
    if kit == "thumb-zoom":
        return 2 * (n or 3) + 1
    if kit == "custom":
        return n or 2
    raise KeyError(kit)


# item ranges (min, max) for kits whose length is flexible
RANGE = {"hero-tabs": (3, 7), "glass-pills": (1, 4), "part-wheel": (3, 6), "ring-dial": (4, 8),
         "quote-focus": (1, 3), "bento-grid": (3, 6), "accordion": (2, 5), "path-journey": (2, 6),
         "filmstrip-rail": (3, 6), "funnel-flow": (2, 5), "chart-grow": (2, 7), "thumb-zoom": (2, 4),
         "block-reflow": (2, 5), "model-orbit": (2, 6), "morph-wheel-showcase": (3, 6),
         "morph-chevron-zigzag": (3, 6), "morph-donut-menu": (3, 6), "morph-swipe-cards": (3, 6),
         "camera-tour": (2, 6), "spotlight-tour": (2, 6), "morph-timeline": (3, 7), "text-morph": (2, 5),
         "polaroid-wall": (3, 5), "folder-tabs": (3, 5), "notebook-notes": (1, 4), "editorial-spread": (1, 4),
         "arch-gallery": (3, 5), "retro-windows": (3, 5), "color-blocks": (2, 4), "highlight-table": (1, 4),
         "chip-map": (2, 4), "pyramid-levels": (3, 5), "cycle-loop": (3, 6), "iso-steps": (3, 5), "layer-stack": (3, 7),
         "label-diagram": (3, 6), "chalkboard-lesson": (2, 5), "code-window": (1, 5), "evidence-board": (3, 5),
         "phone-screens": (2, 4), "game-quest": (3, 5),
         "crowd-grow": (2, 5), "people-share": (1, 4), "tank-level": (2, 5), "city-rise": (2, 5),
         "custom": (1, 4)}

# ---- style families (mirrors DESIGN.md) ----------------------------------------------------------
# Each chain item: kit, variant(s) to rotate, "flex" items can grow/shrink to hit the budget.
FAMILIES = {
    "heritage": {
        "mood": "sacred / historic / cultural — calm, reverent, gold on deep colour, Arabic or calligraphic opener",
        "chain": [("curtain-ribbons", ["waves", "straight"]), ("knockout-pan", ["bar"]),
                  ("glass-pills", ["right", "left"]), ("part-wheel", ["glass"]), ("hex-collage", ["spotlight"]),
                  ("TEAM", None), ("knockout-pan", ["clean"])],
        "pool": ["geo-frame", "news-front", "polaroid-wall", "arch-gallery", "morph-cards", "ring-dial", "numbered-steps", "icon-circles", "path-journey", "quote-focus", "accordion", "morph-panel-reveal", "wipe-reveal", "filmstrip-rail"],
    },
    "showcase": {
        "mood": "class project / tech / energetic — poster words, hard diagonals, fast auto-advances",
        "chain": [("diagonal-welcome", ["top", "bottom"]), ("knockout-pan", ["bar"]), ("slash-reveal", ["right", "left"]),
                  ("TEAM", None), ("ring-dial", ["left", "right"]), ("part-wheel", ["solid", "glass"]),
                  ("credits-roll", ["up"])],
        "pool": ["phone-screens", "game-quest", "chip-map", "retro-windows", "color-blocks", "versus-paper", "numbered-steps", "block-reflow", "diamond-trio", "icon-circles", "hex-collage", "bento-grid", "morph-chevron-zigzag", "morph-swipe-cards", "quiz-round", "funnel-flow", "morph-bubble-cluster", "wipe-reveal"],
    },
    "atlas": {
        "mood": "country / place / travel / product tour — big hero photo, tab navigation, every tab a photo",
        "chain": [("hero-tabs", ["circles", "pills"]), ("hex-collage", ["spotlight"]), ("TEAM", None),
                  ("knockout-pan", ["clean"])],
        "pool": ["glossary-tiles", "polaroid-wall", "pin-board", "editorial-spread", "part-wheel", "numbered-steps", "icon-circles", "glass-pills", "filmstrip-rail", "path-journey", "bento-grid", "morph-wheel-showcase", "thumb-zoom", "quote-focus"],
    },
    "zoom-map": {
        "mood": "structured talk with chapters — a hub you can click, each chapter zooms open, crisp content",
        "chain": [("hex-hub", ["honeycomb", "row"]), ("SECTIONS", None), ("TEAM", None), ("credits-roll", ["up"])],
        "pool": ["layer-stack", "tree-chart", "label-diagram", "folder-tabs", "notebook-notes", "highlight-table", "morph-cards", "icon-circles", "diamond-trio", "numbered-steps", "ring-dial", "glass-pills", "accordion", "bento-grid", "morph-donut-menu", "funnel-flow", "chart-grow"],
    },
    "editorial": {
        "mood": "business / pitch / science — confident type, one dial, steps and numbers, few photos",
        "chain": [("slash-reveal", ["left", "right"]), ("ring-dial", ["right", "left"]), ("numbered-steps", ["stack", "zigzag"]),
                  ("icon-circles", ["row", "arc"]), ("diamond-trio", ["triangle", "row"]), ("TEAM", None),
                  ("knockout-pan", ["clean"])],
        "pool": ["quad-matrix", "line-draw", "tag-rows", "editorial-spread", "color-blocks", "highlight-table", "versus-paper", "morph-cards", "block-reflow", "glass-pills", "part-wheel", "hex-collage", "chart-grow", "funnel-flow", "bento-grid", "accordion", "morph-panel-reveal", "quote-focus", "ticker-divider"],
    },
    "object": {
        "mood": "a product, device, animal, building or artefact you can turn in your hands — a real 3D model is the hero",
        "chain": [("model-orbit", ["cinematic", "calm"]), ("block-reflow", ["swiss", "bauhaus"]),
                  ("numbered-steps", ["stack", "zigzag"]), ("TEAM", None), ("credits-roll", ["up"])],
        "pool": ["label-diagram", "iso-steps", "color-blocks", "editorial-spread", "icon-circles", "diamond-trio", "ring-dial", "bento-grid", "morph-donut-menu", "accordion", "chart-grow", "morph-swipe-cards"],
    },
    "chapters": {
        "mood": "story / history / literature — a wheel of chapters, cinematic photos, fly-through ending",
        "chain": [("knockout-pan", ["bar"]), ("part-wheel", ["glass"]), ("glass-pills", ["left", "right"]),
                  ("hex-collage", ["spotlight"]), ("TEAM", None), ("credits-roll", ["up"])],
        "pool": ["evidence-board", "cycle-loop", "pyramid-levels", "notebook-notes", "folder-tabs", "arch-gallery", "morph-cards", "ring-dial", "numbered-steps", "diamond-trio", "path-journey", "morph-timeline", "quote-focus", "filmstrip-rail", "morph-panel-reveal", "accordion"],
    },
    "paper": {
        "mood": "Pinterest look — scrapbook, study notes, magazine: cream paper, tape, polaroids, folders, soft "
                "multi-colour tints, handwriting accents; warm, friendly, very visual even without photos",
        "chain": [("scrapbook-cover", ["A"]), ("sticky-wall", ["A"]), ("torn-divider", ["A"]), ("folder-tabs", ["A"]),
                  ("TEAM", None), ("polaroid-wall", ["A"]), ("envelope-letter", ["A"])],
        "pool": ["venn-overlap", "glossary-tiles", "notebook-notes", "pin-board", "versus-paper", "arch-gallery", "highlight-table", "ticket-stubs",
                 "editorial-spread", "color-blocks", "receipt-roll", "retro-windows", "quiz-round"],
    },
    "tour": {
        "mood": "Prezi-style camera journey — one big canvas (map, dashboard, poster, diagram) the camera "
                "pans/zooms across and zooms back out from; a colour spotlight travels a grey photo, and a "
                "timeline builds itself point by point",
        "chain": [("camera-tour", ["centre", "left"]), ("morph-timeline", ["horizontal", "vertical"]),
                  ("spotlight-tour", ["circle", "rect"]), ("TEAM", None),
                  ("text-morph", ["byChar", "byWord"]), ("credits-roll", ["up"])],
        "pool": ["polaroid-wall", "ticket-stubs", "hero-tabs", "section-zoom", "icon-circles", "numbered-steps", "bento-grid", "path-journey", "filmstrip-rail", "chart-grow", "quote-focus"],
    },
}


AMBIENT = {"paper": ["none"], "heritage": ["spotlight", "orbs"], "showcase": ["slashes", "blocks"], "atlas": ["lines", "rings"],
           "zoom-map": ["rings", "lines"], "editorial": ["lines", "blocks"], "chapters": ["orbs", "spotlight"],
           "object": ["orbit", "rings"], "tour": ["lines", "rings"]}


def load_history(path):
    if path and os.path.exists(path):
        try:
            return json.load(open(path, encoding="utf-8"))
        except Exception:
            pass
    return {}


def suggest(slides, family=None, members=0, history=None, seed=None, sections=3, team_kit=None,
            topic="", title="", brand=""):
    hist = history or {}
    rng = random.Random(seed)
    used_fam = hist.get("families", [])
    used_var = set(hist.get("kit_variants", []))
    brief = design_brief(title, brand, topic) if topic else None
    if not family and brief and brief.get("family") in FAMILIES:
        family = brief["family"]
    if not family:
        fams = [f for f in FAMILIES if f not in used_fam[-3:]] or list(FAMILIES)
        if topic:                                # "object" needs a 3D model: only when asked for by name
            from topic_themes import families_for
            fit = families_for(f"{topic} {title}")
            fams = [f for f in fit if f not in used_fam[-1:]] or fit or [f for f in fams if f != "object"] or fams
        family = rng.choice(fams)
    fam = FAMILIES[family]
    chain = list(fam["chain"])
    if brief:
        # topic-matched opener/closer lead the skeleton (only where the chain beat is one)
        if chain and chain[0][0] in OPENERS and brief["opener"] != chain[0][0]:
            chain[0] = (brief["opener"], _kit_variants(brief["opener"]))
        if chain and chain[-1][0] == "credits-roll" and brief["closer"] != "credits-roll":
            chain[-1] = (brief["closer"], _kit_variants(brief["closer"]))
    # closer rotation: never end like the last two decks did (the "Thank you" must vary)
    recent_close = hist.get("closers", [])[-2:]
    if chain and (chain[-1][0] in POOLS["close"] or chain[-1][0] == "knockout-pan"):
        cur = chain[-1][0]
        if cur in recent_close or not brief:
            options = [c for c in POOLS["close"] if c not in recent_close and c != cur] or POOLS["close"]
            pick = rng.choice(options)
            chain[-1] = (pick, _kit_variants(pick))
    scenes = []
    for kit, variants in chain:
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
            if topic:
                from topic_themes import kits_for
                mine = [k for k in kits_for(f"{topic} {title}") if k not in OPENERS and k not in CLOSERS]
                content = mine + [k for k in content if k not in mine]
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
    _fp = [k for k in fam["pool"] if k not in hist.get("kits", [])[-12:]] + \
          [k for k in fam["pool"] if k in hist.get("kits", [])[-12:]]
    _head, _tail = _fp[:len(_fp)], []
    rng.shuffle(_head)
    pool = [k for k in _head if k not in {s["kit"] for s in scenes}] + list(fam["pool"])
    if brief:
        _bp = [v for v in brief["mechanisms"].values() if v not in {s["kit"] for s in scenes}]
        _seen, _pool = set(), []
        for _k in _bp + pool:
            if _k not in _seen:
                _seen.add(_k)
                _pool.append(_k)
        pool = _pool
    if topic:                                    # props that belong to the subject come first (chalkboard for maths...)
        from topic_themes import kits_for
        mine = [k for k in kits_for(f"{topic} {title}") if k not in {s["kit"] for s in scenes} and k not in OPENERS and k not in CLOSERS]
        pool = mine + [k for k in pool if k not in mine]
    guard = 0
    while total() < slides and guard < 200:
        guard += 1
        flex = [s for s in scenes if s["kit"] in RANGE and s["n"] < RANGE[s["kit"]][1] and not s.get("fixed")]
        # variety first: keep each kit short (<= 4 items) while new mechanisms are still available
        soft = [s for s in flex if s["n"] < min(4, RANGE[s["kit"]][1])]
        ko = [s for s in scenes if s["kit"] == "knockout-pan" and not s.get("exit")]
        fresh = [k for k in pool if k not in {s["kit"] for s in scenes}]
        if soft and not fresh:
            min(soft, key=lambda s: s["n"] / RANGE[s["kit"]][1])["n"] += 1
        elif soft and rng.random() < 0.35:
            min(soft, key=lambda s: s["n"] / RANGE[s["kit"]][1])["n"] += 1
        elif fresh or (pool and not flex):
            k = (fresh or pool)[0]
            pool.remove(k)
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
        elif flex:
            min(flex, key=lambda s: s["n"] / RANGE[s["kit"]][1])["n"] += 1
        elif ko and slides - total() >= 1:
            ko[0]["exit"] = "fly"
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
        return suggest(slides, family, members, history, seed, sections - 1, team_kit,
                             topic=topic, title=title, brand=brand)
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
    "camera-tour": {"image": "slot_id (hi-res!)", "title": "", "kicker": "", "sub": "",
                    "stops": "N × {kicker?, title, body?, focus:[fx,fy], zoom?, angle?}"},
    "spotlight-tour": {"image": "slot_id", "title": "", "kicker": "", "sub": "",
                       "stops": "N × {kicker?, title, body?, focus:[fx,fy], radius?}"},
    "morph-timeline": {"kicker": "", "title": "", "points": "N × {date?, title, body?}"},
    "text-morph": {"kicker": "", "phrases": "N × {text, sub?}"},
    "split-welcome": {"word": "", "sub": "", "kicker": "", "image": "slot_id?"},
    "quote-focus": {"quotes": "N × {text, by} (1-3)"},
    "ticker-divider": {"number": "", "title": "", "words": "[str] (4-6)", "caption": ""},
    "bento-grid": {"kicker": "", "title": "", "items": "N × {stat?, title, body?} (3-6)"},
    "accordion": {"kicker": "", "title": "", "panels": "N × {title, body} (2-5)"},
    "path-journey": {"kicker": "", "title": "", "points": "N × {label?, title, body?} (2-6)"},
    "big-signoff": {"word": "", "sub": "", "contacts": "[str] (2-4)"},
    "letter-build": {"word": "≤10 chars", "sub": "", "kicker": ""},
    "door-open": {"word": "", "sub": "", "kicker": "", "image": "slot_id?"},
    "filmstrip-rail": {"kicker": "", "title": "", "items": "N × {stat?, title, body?, image?: slot_id} (3-6)"},
    "ring-close": {"word": "", "sub": ""},
    "image-word": {"word": "", "sub": "", "kicker": "", "image": "slot_id?"},
    "chapter-menu": {"kicker": "", "title": "", "tiles": "N × {title, sub?} (4-6)"},
    "funnel-flow": {"kicker": "", "title": "", "stages": "N × {title, body?} (2-5)"},
    "parallax-pan": {"word": "", "sub": "", "kicker": ""},
    "gradient-title": {"word": "", "sub": "", "kicker": "", "variant": "linear|radial"},
    "text-slice": {"word": "", "sub": "", "kicker": ""},
    "chart-grow": {"kicker": "", "title": "", "bars": "N × {label, value, display?} (2-7)"},
    "quiz-round": {"kicker": "", "question": "", "options": "N × {text} (2-4)", "answer": 0, "explain": ""},
    "scrapbook-cover": {"title": "", "kicker": "", "sub": "", "by": "", "images": "0-2 slot ids", "icons": "2 icon names"},
    "magazine-cover": {"masthead": "<=10 letters", "title": "", "sub": "", "issue": "", "lines": "[str] (2-3)", "icon": ""},
    "torn-divider": {"num": "01", "title": "", "by": "", "sub": ""},
    "polaroid-wall": {"kicker": "", "title": "", "items": "N × {title, body, icon, image?: slot_id} (3-5)"},
    "folder-tabs": {"kicker": "", "title": "", "items": "N × {title, tab (short), body, points: [str], icon} (3-5)"},
    "sticky-wall": {"kicker": "", "title": "", "items": "3-6 × {title, body}"},
    "notebook-notes": {"pages": "N × {kicker, title, body, lines: [str] (2-6), icon} (1-4)"},
    "editorial-spread": {"items": "N × {kicker, title, body, image?: slot_id, stat?, icon} (1-4)"},
    "arch-gallery": {"kicker": "", "title": "", "items": "N × {title, body, icon} (3-5)"},
    "retro-windows": {"kicker": "", "title": "", "items": "N × {title, body, icon, url?, image?: slot_id} (3-5)"},
    "ticket-stubs": {"kicker": "", "title": "", "items": "3-5 × {label, title, body}"},
    "receipt-roll": {"kicker": "", "title": "", "body": "", "shop": "", "rows": "3-7 × {label, value}",
                     "total": {"label": "Total", "value": ""}},
    "color-blocks": {"kicker": "", "items": "N × {stat, title, body} (2-4) — real figures from the source only"},
    "versus-paper": {"kicker": "", "title": "", "left": {"title": "", "points": []}, "right": {"title": "", "points": []},
                     "verdict": ""},
    "pin-board": {"kicker": "", "title": "", "items": "4-6 × {title, body, icon, image?: slot_id, stat?}"},
    "highlight-table": {"kicker": "", "title": "", "head": [], "rows": [], "focus": "[row index] (1-4)", "notes_line": []},
    "envelope-letter": {"word": "Thank you", "sub": "", "to": "", "contacts": "[str] (0-3)"},
    "crowd-cover": {"title": "", "kicker": "", "sub": "", "lead": "one sentence about ONE person", "figure": "person"},
    "crowd-grow": {"unit": "1 figure = ...", "steps": "N × {label, count (1-30), value, title, body} (2-5)"},
    "people-share": {"kicker": "", "base": "", "steps": "N × {percent, group, title, body} (1-4)"},
    "tank-level": {"kicker": "", "unit": "", "line": {"value": 0, "label": ""}, "steps": "N × {label, value, title, body} (2-5)"},
    "city-rise": {"kicker": "", "steps": "N × {stat?, stat_label?, title, body} (2-5)"},
    "crowd-close": {"word": "Thank you", "sub": "", "contacts": "[str] (0-3)"},
    "poster-word": {"word": "1 short word", "title": "", "kicker": "", "sub": ""},
    "mesh-cover": {"title": "", "kicker": "", "sub": "", "chips": "[str] (0-4)"},
    "poster-thanks": {"word": "Thank you.", "sub": "", "contacts": "[str] (0-4)"},
    "chip-map": {"kicker": "", "title": "", "center": "", "branches": "N × {title, chips: [str] (2-5)} (2-4)"},
    "tag-rows": {"kicker": "", "title": "", "rows": "2-4 × {title, tags: [str] (2-6)}"},
    "quad-matrix": {"kicker": "", "title": "", "quads": "4 × {title, points: [str] (1-4)}"},
    "pyramid-levels": {"kicker": "", "title": "", "levels": "N × {title, body} top to bottom (3-5)"},
    "venn-overlap": {"kicker": "", "title": "", "left": {"title": "", "points": []}, "right": {"title": "", "points": []},
                     "both": {"title": "", "points": []}},
    "cycle-loop": {"kicker": "", "title": "", "stages": "N × {title, body, icon} (3-6)"},
    "iso-steps": {"kicker": "", "title": "", "steps": "N × {title, body} (3-5)"},
    "layer-stack": {"kicker": "", "title": "", "layers": "N × {title, body} top to bottom (3-7)"},
    "tree-chart": {"kicker": "", "title": "", "root": {"title": ""}, "children": "2-4 × {title, items: [str] (0-4)}"},
    "glossary-tiles": {"kicker": "", "title": "", "terms": "4-8 × {term, meaning, symbol?}"},
    "gauge-rings": {"kicker": "", "title": "", "items": "2-4 × {percent, title, body} — percentages from the source only"},
    "line-draw": {"kicker": "", "title": "", "points": "3-8 × {label, value} from the source only", "unit": "", "note": ""},
    "label-diagram": {"kicker": "", "title": "", "subject": {"icon": "", "image": "slot_id?"}, "parts": "N × {title, body, at: [fx, fy]} (3-6)"},
    "chalkboard-lesson": {"title": "", "steps": "N × {math, note} (2-5)", "result": ""},
    "code-window": {"kicker": "", "title": "", "file": "", "code": "[str] (<=12 lines)", "steps": "N × {lines: [a, b], title, body} (1-5)", "output": "[str]"},
    "news-front": {"paper": "", "headline": "", "date": "", "lead": "", "columns": "2-3 × {title, body}", "icon": ""},
    "evidence-board": {"title": "", "clues": "N × {title, body, icon} (3-5)"},
    "phone-screens": {"kicker": "", "title": "", "screens": "N × {title, body, bars: [str], icon} (2-4)"},
    "game-quest": {"kicker": "", "title": "", "levels": "N × {title, body, icon} (3-5)", "reward": ""},
    "geo-frame": {"title": "", "kicker": "", "arabic": "", "body": "", "source": ""},
    "wipe-reveal": {"image": "slot_id", "title": "", "sub": "", "before": "BEFORE", "after": "AFTER"},
    "thumb-zoom": {"kicker": "", "title": "", "items": "N × {title, body?, image?: slot_id} (2-4)"},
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
    s.add_argument("--topic", default="", help="what the deck is about — drives the design brief")
    s.add_argument("--title", default="")
    s.add_argument("--brand", default="")
    r = sub.add_parser("record")
    r.add_argument("plan")
    r.add_argument("--history", required=True)
    bp = sub.add_parser("brief")
    bp.add_argument("--title", default="")
    bp.add_argument("--brand", default="")
    bp.add_argument("--topic", default="")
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
        fam, scenes, tot = suggest(a.slides, a.family, a.members, hist, a.seed, a.sections,
                                     topic=a.topic or "", title=a.title or "", brand=a.brand or "")
        amb_used = hist.get("ambients", [])[-1:] if hist else []
        amb = next((x for x in AMBIENT.get(fam, ["lines"]) if x not in amb_used), AMBIENT.get(fam, ["lines"])[0])
        plan = {"title": "", "brand": "", "out": "work/deck.pptx", "expect": a.slides, "family": fam,
                "ambient": amb,
                "motif": "none",
                "motion": "calm",
                "theme": {"base": "custom", "bg": "#", "accent": "#", "head": "<Family@weight>",
                          "body": "<Family>", "mono": "<Family>"},
                "images": {"folder": "work/images", "style": "photo", "topic": "", "slots": []},
                "scenes": []}
        print(f"family: {fam} — {FAMILIES[fam]['mood']}   ambient scene layer: {amb}")
        if a.topic:
            _b = design_brief(a.title or "", a.brand or "", a.topic)
            plan["title"], plan["brand"] = a.title or "", a.brand or ""
            # theme stays custom: it is DESIGNED from the topic in step 2 (theme_board), never a preset.
            plan["theme_hint"] = {"fallback_preset": _b["theme"], "font_mood": _b["fonts"],
                                  "note": "offline fallback only; design 4 fresh themes with theme_board.py"}
            if fam == _b["family"]:
                plan["ambient"] = _b["ambient"]
            plan["brief"] = _b
            print(f"design brief: {_b['archetype']} (matched {', '.join(_b['matched']) or '—'}) "
                  f"theme={_b['theme']} opener={_b['opener']} closer={_b['closer']} pace={_b['pace']}")
            print(f"  {_b['note']}")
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
    elif a.cmd == "brief":
        print(json.dumps(design_brief(a.title, a.brand, a.topic), indent=1, ensure_ascii=False))
    elif a.cmd == "record":
        plan = json.load(open(a.plan, encoding="utf-8"))
        h = load_history(a.history)
        h.setdefault("families", []).append(plan.get("family", "custom"))
        amb = plan.get("ambient")
        h.setdefault("ambients", []).append(amb if isinstance(amb, str) else (amb or {}).get("set", "none"))
        h.setdefault("kits", []).extend(s["kit"] for s in plan["scenes"])
        if plan["scenes"]:
            h.setdefault("openers", []).append(plan["scenes"][0]["kit"])
            h.setdefault("closers", []).append(plan["scenes"][-1]["kit"])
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



# ---------------------------------------------------------------- freshness rotation
# Websites never open the same way twice; decks should not either. These helpers pick the
# opener scene and the theme deterministically from the deck's identity, so the same deck
# always rebuilds identically but two different decks rarely open alike.
OPENERS = ["diagonal-welcome", "split-welcome", "curtain-ribbons", "slash-reveal",
           "knockout-pan", "text-morph", "hero-tabs", "letter-build", "door-open",
           "image-word", "parallax-pan", "gradient-title", "text-slice", "scrapbook-cover", "magazine-cover", "poster-word", "mesh-cover"]


def _seeded(title="", brand="", salt=""):
    import hashlib
    return int(hashlib.md5(f"{salt}|{brand}|{title}".lower().encode()).hexdigest(), 16)


def opener_for(title="", brand="", topic=""):
    """Opener kit for this deck (rotate — never reuse the previous deck's opener)."""
    if topic:
        return design_brief(title, brand, topic)["opener"]
    return OPENERS[_seeded(title, brand, "opener") % len(OPENERS)]


def theme_for(title="", brand="", topic=""):
    """Preset theme for this deck — offset from the opener pick so the pair varies together."""
    from morphkit import PRESETS
    names = sorted(PRESETS)
    if topic:
        return design_brief(title, brand, topic)["theme"]
    return names[(_seeded(title, brand, "theme") + 1) % len(names)]

POOLS = {
    "open": OPENERS,
    "proof": ["camera-tour", "spotlight-tour", "bento-grid", "hex-collage", "section-zoom", "filmstrip-rail",
              "thumb-zoom", "wipe-reveal", "polaroid-wall", "folder-tabs", "pin-board", "arch-gallery",
              "retro-windows", "editorial-spread"],
    "compare": ["versus-paper", "highlight-table", "venn-overlap", "quad-matrix"],
    "concept": ["chip-map", "tag-rows", "pyramid-levels", "cycle-loop", "layer-stack", "tree-chart", "glossary-tiles", "iso-steps"],
    "data": ["color-blocks", "ticket-stubs", "receipt-roll", "ring-dial", "morph-timeline", "path-journey", "numbered-steps", "funnel-flow", "chart-grow"],
    "agenda": ["chapter-menu"],
    "play": ["quiz-round"],
    "people": ["portrait-circles", "icon-circles", "diamond-trio", "pocket-cards"],
    "services": ["part-wheel", "glass-pills", "accordion", "hero-tabs"],
    "divider": ["quote-focus", "ticker-divider", "curtain-ribbons", "slash-reveal", "torn-divider", "geo-frame"],
    "close": ["poster-thanks", "envelope-letter", "credits-roll", "big-signoff", "ring-close", "text-morph", "letter-build", "gradient-title",
              "text-slice", "door-open", "block-reflow"],
}


def scene_pool_for(title="", brand="", topic=""):
    """One mechanism per pool, seeded by deck identity — structural freshness: consecutive
    decks share almost no scene mechanisms (no wheel-tabs-circles skeleton on repeat)."""
    if topic:
        return design_brief(title, brand, topic)["mechanisms"]
    return {pool: kits[_seeded(title, brand, pool) % len(kits)] for pool, kits in POOLS.items()}

CLOSERS = POOLS["close"]


def closer_for(title="", brand="", topic=""):
    """Closing scene for this deck — rotate it: a 'Thank you' must never end every deck the same way."""
    if topic:
        return design_brief(title, brand, topic)["closer"]
    return CLOSERS[_seeded(title, brand, "close") % len(CLOSERS)]


# ---------------------------------------------------------------- design engine (topic -> design)
# One Skill's template series teaches the lesson: Cover -> Agenda -> About -> Timeline -> Process.
# A deck's design should be DERIVED from its topic, not picked at random. The topic chooses the
# archetype; the archetype fixes the theme family, font pairing, opener/closer pools, section
# mechanisms, pace and beat structure. Inside the archetype the seeded pick still varies per
# deck, so two food decks differ — but neither looks like a tech pitch deck. Same topic + title
# + brand rebuilds identically (md5 seed), different topics never collide.


def _kit_variants(kit):
    """All registered variants of a kit (for suggest's topic-matched opener/closer swaps)."""
    try:
        from kits import KITS
        vs = KITS.get(kit, {}).get("variants") or []
    except Exception:
        vs = []
    return list(vs) or [None]


ARCHETYPES = {
    "scrapbook": {
        "family": "paper",
        "keywords": ["pinterest", "scrapbook", "aesthetic", "moodboard", "mood board", "study notes", "journal",
                     "lifestyle", "fashion", "food", "coffee", "home decor", "interior design", "diary", "kids",
                     "children", "psychology", "wellness", "self care", "memories"],
        "themes": ["ivory"],
        "openers": ["scrapbook-cover", "magazine-cover"],
        "closers": ["envelope-letter", "big-signoff"],
        "pools": {"proof": ["polaroid-wall", "folder-tabs", "pin-board", "arch-gallery"],
                  "data": ["color-blocks", "ticket-stubs", "receipt-roll"], "divider": ["torn-divider"],
                  "agenda": ["sticky-wall"], "compare": ["versus-paper", "highlight-table"]},
        "fonts": {"head": "Playfair Display SemiBold", "body": "Geist", "mono": "Geist Mono"},
        "pace": "steady",
        "structure": ["opener", "agenda", "proof", "data", "compare", "closer"],
        "mood": "a Pinterest board you can present — paper, tape, tints and handwriting accents",
    },
    "report": {
        "family": "editorial",
        "keywords": ["annual report", "financial report", "quarterly", "results", "annual",
                     "finance", "financial", "metrics", "performance review", "audit",
                     "budget", "earnings", "report", "statistics", "figures"],
        "themes": ["klein", "ivory", "noir"],
        "openers": ["slash-reveal", "split-welcome"],
        "closers": ["text-morph", "credits-roll"],
        "pools": {"data": ["funnel-flow", "morph-timeline", "ring-dial", "chart-grow"],
                  "proof": ["bento-grid", "section-zoom"], "divider": ["ticker-divider"]},
        "fonts": {"head": "Inter Tight SemiBold", "body": "Inter Tight", "mono": "Geist Mono"},
        "pace": "calm",
        "structure": ["opener", "data", "proof", "data", "closer"],
        "mood": "boardroom calm — figures first, one insight per slide, quiet confidence",
    },
    "process": {
        "family": "chapters",
        "keywords": ["how it works", "process", "workflow", "steps", "production",
                     "manufacturing", "making of", "pipeline", "procedure", "method",
                     "assembly", "step by step", "from grain", "recipe process"],
        "themes": ["klein", "forest", "ivory"],
        "openers": ["knockout-pan", "parallax-pan", "split-welcome"],
        "closers": ["credits-roll", "text-morph"],
        "pools": {"agenda": ["chapter-menu"],
                  "data": ["funnel-flow", "path-journey", "numbered-steps"],
                  "proof": ["spotlight-tour", "camera-tour"]},
        "fonts": {"head": "Oswald SemiBold", "body": "Inter Tight", "mono": "Geist Mono"},
        "pace": "steady",
        "structure": ["opener", "agenda", "data", "proof", "closer"],
        "mood": "the making-of arc — cover, a chapter menu, then each stage lights up in turn",
    },
    "heritage": {
        "family": "heritage",
        "keywords": ["recipe", "cuisine", "heritage", "culture", "cultural", "history",
                     "historical", "tradition", "traditional", "faith", "spiritual", "sacred",
                     "classical", "folk", "artisan", "handicraft", "vintage", "ancient",
                     "poetry", "poet", "calligraphy", "manuscript", "heirloom", "old city"],
        "themes": ["emerald", "forest", "noir"],
        "openers": ["curtain-ribbons", "split-welcome", "door-open"],
        "closers": ["credits-roll", "big-signoff"],
        "pools": {"proof": ["spotlight-tour", "hex-collage", "wipe-reveal"],
                  "data": ["morph-timeline", "ring-dial"],
                  "divider": ["quote-focus", "curtain-ribbons"]},
        "fonts": {"head": "Playfair Display SemiBold", "body": "Geist", "mono": "Geist Mono"},
        "pace": "calm",
        "structure": ["opener", "proof", "data", "divider", "people", "closer"],
        "mood": "reverent, gold-on-deep — one photo at a time, slow pans, serif voice",
    },
    "journey": {
        "family": "tour",
        "keywords": ["travel", "tour", "trip", "journey", "destination", "explore",
                     "exploring", "adventure", "holiday", "vacation", "trek", "hiking",
                     "mountain", "beach", "island", "road trip", "wander", "expedition"],
        "themes": ["forest", "emerald", "klein"],
        "openers": ["parallax-pan", "hero-tabs", "image-word"],
        "closers": ["big-signoff", "ring-close"],
        "pools": {"proof": ["camera-tour", "filmstrip-rail", "thumb-zoom"], "agenda": ["chapter-menu"],
                  "divider": ["quote-focus", "ticker-divider"]},
        "fonts": {"head": "Instrument Serif", "body": "Geist", "mono": "Geist Mono Medium"},
        "pace": "steady",
        "structure": ["opener", "agenda", "proof", "divider", "closer"],
        "mood": "photo-led touring — layered parallax, zoom stops, places in sequence",
    },
    "pitch": {
        "family": "showcase",
        "keywords": ["startup", "pitch deck", "product launch", "launch", "sales",
                     "marketing", "brand", "growth", "investor", "demo day", "saas",
                     "software", "platform", "business", "revenue", "customers"],
        "themes": ["ultraviolet", "noir", "klein"],
        "openers": ["letter-build", "text-morph", "diagonal-welcome", "gradient-title"],
        "closers": ["ring-close", "big-signoff"],
        "pools": {"proof": ["bento-grid", "filmstrip-rail"],
                  "data": ["funnel-flow", "ring-dial", "chart-grow"], "divider": ["ticker-divider"]},
        "fonts": {"head": "Archivo Black", "body": "Inter Tight", "mono": "Geist Mono"},
        "pace": "fast",
        "structure": ["opener", "proof", "data", "closer"],
        "mood": "poster energy — kinetic word opener, metric bento, fast beats",
    },
    "showcase": {
        "family": "showcase",
        "keywords": ["portfolio", "showcase", "gallery", "creative", "exhibition",
                     "photography", "photographer", "artwork", "campaigns", "selected work",
                     "our work", "projects", "film"],
        "themes": ["ultraviolet", "noir", "ivory"],
        "openers": ["image-word", "letter-build", "slash-reveal", "text-slice"],
        "closers": ["ring-close", "big-signoff"],
        "pools": {"proof": ["filmstrip-rail", "bento-grid", "hex-collage", "thumb-zoom"],
                  "divider": ["quote-focus"]},
        "fonts": {"head": "Unbounded SemiBold", "body": "Inter Tight", "mono": "Geist Mono Medium"},
        "pace": "fast",
        "structure": ["opener", "proof", "proof", "divider", "closer"],
        "mood": "work-as-hero — photo-filled word, the rail, big numbers",
    },
    "people": {
        "family": "chapters",
        "keywords": ["team", "introducing", "introduction", "about us", "community",
                     "school", "students", "members", "staff", "volunteers", "our people",
                     "meet the", "class of", "teachers"],
        "themes": ["ivory", "emerald", "klein"],
        "openers": ["door-open", "split-welcome"],
        "closers": ["big-signoff", "credits-roll"],
        "pools": {"people": ["portrait-circles", "pocket-cards"],
                  "divider": ["quote-focus", "ticker-divider"],
                  "proof": ["hex-collage", "glass-pills"], "play": ["quiz-round"]},
        "fonts": {"head": "Bricolage Grotesque SemiBold", "body": "Geist", "mono": "Geist Mono"},
        "pace": "steady",
        "structure": ["opener", "people", "divider", "proof", "closer"],
        "mood": "warm introductions — doors open, faces in circles, one voice at a time",
    },
    "celebration": {
        "family": "chapters",
        "keywords": ["welcome", "thank you", "birthday", "wedding", "celebration",
                     "celebrate", "festival", "party", "anniversary", "graduation",
                     "congratulations", "reunion", "happy"],
        "themes": ["ivory", "ultraviolet", "emerald"],
        "openers": ["door-open", "diagonal-welcome", "split-welcome", "gradient-title"],
        "closers": ["big-signoff", "ring-close"],
        "pools": {"divider": ["ticker-divider", "quote-focus"],
                  "proof": ["filmstrip-rail", "hex-collage"], "play": ["quiz-round"]},
        "fonts": {"head": "Bebas Neue", "body": "Geist", "mono": "Geist Mono"},
        "pace": "fast",
        "structure": ["opener", "proof", "divider", "closer"],
        "mood": "the room feels it — a swinging-door hello, ticker energy, a sign-off to remember",
    },
}

_ALL_PAIRINGS = []
for _A in ARCHETYPES.values():
    if _A["fonts"] not in _ALL_PAIRINGS:
        _ALL_PAIRINGS.append(_A["fonts"])


def classify_topic(topic="", title="", brand=""):
    """(archetype, [matched keywords]) — keyword scoring over topic + title + brand.
    Phrase keywords (containing a space) weigh double, so 'annual report' beats a stray
    'sales'. No match -> 'general' (seeded rotation, the pre-engine behaviour)."""
    text = f"{topic} {title} {brand}".lower()
    best, best_score, matched = "general", 0, []
    for name, A in ARCHETYPES.items():
        hits, score = [], 0
        for kw in A["keywords"]:
            if kw in text:
                hits.append(kw)
                score += 2 if " " in kw else 1
        if score > best_score:
            best, best_score, matched = name, score, hits
    return best, matched


def design_brief(title="", brand="", topic=""):
    """The full design decision for a deck, derived from its topic. Deterministic per
    (title, brand, topic); JSON-friendly so the planner, builder and agent all read the
    same brief. theme/fonts/opener/closer/mechanisms/ambient/pace/structure."""
    from morphkit import PRESETS
    name, matched = classify_topic(topic, title, brand)
    A = ARCHETYPES.get(name, {})

    def pick(lst, salt):
        lst = list(lst or [])
        return lst[_seeded(title, brand, salt) % len(lst)] if lst else None

    theme = pick(A.get("themes"), "brief-theme") or pick(sorted(PRESETS), "brief-theme")
    opener = pick(A.get("openers") or OPENERS, "brief-opener")
    closer = pick(A.get("closers") or CLOSERS, "brief-close")
    mech = dict(scene_pool_for(title, brand))
    for pool, kits in (A.get("pools") or {}).items():
        k = pick(kits, "brief-" + pool)
        if k:
            mech[pool] = k
    mech["open"], mech["close"] = opener, closer
    family = A.get("family")
    amb_all = sorted({a for v in AMBIENT.values() for a in v})
    ambient = pick(AMBIENT.get(family, []), "brief-ambient") or pick(amb_all, "brief-ambient")
    fonts = dict(pick(A.get("fonts") and [A["fonts"]] or _ALL_PAIRINGS, "brief-fonts")
                 or {"head": "", "body": "", "mono": ""})
    return {
        "archetype": name, "matched": matched, "topic": topic,
        "family": family, "theme": theme, "fonts": fonts,
        "opener": opener, "closer": closer, "mechanisms": mech,
        "ambient": ambient, "pace": A.get("pace", "steady"),
        "structure": A.get("structure",
                            ["opener", "agenda", "proof", "data", "people", "divider", "closer"]),
        "seed": _seeded(title, brand, "brief|" + (topic or name).lower()),
        "note": A.get("mood", "no topic keywords matched — seeded rotation across all pools"),
    }


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(errors="replace")
    main()
