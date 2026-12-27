"""
typeset.py — topic-designed typography: any Google Font, fetched on demand, named so PowerPoint
and the measuring code agree, with a catalog to design pairings from.

    python3 typeset.py search sacred arabic heritage          # catalog fonts ranked by mood tags
    python3 typeset.py suggest --mood "heritage,sacred,calligraphic" [--history work/ideas_used.json]
                                                              # 6 contrasting head/body/mono pairings to choose from
    python3 typeset.py fetch "Fraunces@600" "Manrope@400,700" "JetBrains Mono"
    python3 typeset.py info Fraunces                          # weights, italic, scripts, mood tags

Font spec:  Family[@weights][i]     e.g.  "Fraunces@600"  "Manrope@400,700"  "Cormorant Garamond@500i"
  weights are CSS numbers (100–900). 400 and 700 become the family itself (regular/bold slots);
  every other weight becomes its own family "Fraunces SemiBold" (that is how PowerPoint lists it).

Use in a theme (make_theme / theme_board / deck_plan.json "theme"):
  head="Fraunces@600"  display="Fraunces@900"  body="Manrope"  mono="JetBrains Mono"  serif="Fraunces@400i"
  arabic="Reem Kufi@600"   (face for Arabic/Urdu lines — Bismillah, verses, Urdu titles)
  case="upper"|"none"  track=-2.0  leading=1.0
Missing keys are derived (head_b, light, display, serif). Offline → nearest bundled font + a WARN.
"""
from __future__ import annotations

import io
import json
import os
import re
import sys
import tarfile
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
CATALOG_PATH = os.path.join(ROOT, "assets", "font_catalog.json")
CACHE = os.environ.get("SLIDEREEL_FONT_CACHE", os.path.expanduser("~/.cache/slidereel/fonts"))
RAW = "https://raw.githubusercontent.com/google/fonts/main/{dir}/{slug}/{file}"
NPM = "https://registry.npmjs.org/@fontsource/{slug}/latest"

WNAME = {100: "Thin", 200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold",
         700: "Bold", 800: "ExtraBold", 900: "Black"}
ROLES = ("head", "head_b", "display", "body", "mono", "serif", "light", "arabic")

# Faces that every AI deck already uses: allowed, but never the automatic first choice for a headline.
OVERUSED = {"Montserrat", "Poppins", "Raleway", "Inter", "Roboto", "Open Sans", "Lato", "Playfair Display",
            "Bebas Neue", "Anton", "Inter Tight", "Oswald"}

FALLBACK = {"serif": "Instrument Serif", "display": "Anton", "sans-serif": "Inter Tight", "monospace": "Geist Mono",
            "handwriting": "Instrument Serif"}


# ------------------------------------------------------------------------------- catalog
_CAT = None


def catalog():
    global _CAT
    if _CAT is None:
        _CAT = {f["family"]: f for f in json.load(open(CATALOG_PATH, encoding="utf-8"))}
    return _CAT


def entry(family):
    c = catalog()
    if family in c:
        return c[family]
    low = {k.lower(): k for k in c}
    if family.lower() in low:
        return c[low[family.lower()]]
    return _discover(family)


_DISC = {}


def _discover(family):
    """A real Google Font that is not in the catalog: read its METADATA.pb from google/fonts."""
    if family in _DISC:
        return _DISC[family]
    slug = re.sub(r"[^a-z0-9]", "", family.lower())
    e = None
    for d in ("ofl", "apache", "ufl"):
        try:
            t = _get(RAW.format(dir=d, slug=slug, file="METADATA.pb"), timeout=15).decode()
        except Exception:
            continue
        name = re.search(r'^name: "(.*)"', t, re.M).group(1)
        files = re.findall(r'filename: "(.*?)"', t)
        ax = re.search(r'axes \{\s*tag: "wght"\s*min_value: ([\d.]+)\s*max_value: ([\d.]+)', t)
        weights = [int(float(ax.group(1))), int(float(ax.group(2)))] if ax else \
            sorted({int(w) for w in re.findall(r"weight: (\d+)", t)})
        e = dict(family=name, dir=d, slug=slug, category=re.search(r'^category: "(.*)"', t, re.M).group(1),
                 roles="HB", tags=[], weights=weights, variable=any("[" in f for f in files),
                 italic='style: "italic"' in t, subsets=re.findall(r'^subsets: "(.*?)"', t, re.M))
        break
    _DISC[family] = e
    return e


def search(*terms, role=None, script=None, exclude=()):
    terms = [t.lower() for t in terms if t]
    res = []
    for f in catalog().values():
        if f["family"] in exclude:
            continue
        if role and role not in f["roles"]:
            continue
        if script and script not in f["subsets"]:
            continue
        hay = set(f["tags"]) | {f["category"].lower()}
        score = sum(2 if t in hay else (1 if any(t in h for h in hay) else 0) for t in terms)
        if f["family"] in OVERUSED:
            score -= 1.5
        res.append((score, f["family"]))
    res.sort(key=lambda x: (-x[0], x[1]))
    return [f for s, f in res if s > 0] or [f for s, f in res[:10]]


# ------------------------------------------------------------------------------- naming / install
def family_name(base, weight, italic=False):
    """PowerPoint family name for one static instance."""
    if weight in (400, 700):
        return base
    return f"{base} {WNAME.get(weight, str(weight))}"


def _file_name(base, weight, italic):
    key = base.replace(" ", "")
    w = WNAME.get(weight, str(weight))
    if italic:
        return f"{key}-{'Italic' if weight == 400 else w + 'Italic'}.ttf"
    return f"{key}-{w}.ttf"


def _rename(font, base, weight, italic):
    """Set name/OS2/head tables to the convention used by fonts.py and PowerPoint."""
    ribbi = weight in (400, 700)
    wn = WNAME.get(weight, str(weight))
    fam = base if ribbi else f"{base} {wn}"
    if ribbi:
        sub = ("Bold " if weight == 700 else "") + ("Italic" if italic else ("" if weight == 700 else "Regular"))
        sub = sub.strip() or "Regular"
    else:
        sub = "Italic" if italic else "Regular"
    typo_sub = (wn if not italic else (wn + " Italic" if weight != 400 else "Italic"))
    full = f"{base} {typo_sub}" if typo_sub != "Regular" else base
    ps = re.sub(r"[^A-Za-z0-9-]", "", f"{base.replace(' ', '')}-{typo_sub.replace(' ', '')}")
    name = font["name"]
    for nid in (1, 2, 3, 4, 6, 16, 17, 21, 22, 25):
        name.removeNames(nameID=nid)
    for nid, val in ((1, fam), (2, sub), (3, f"{ps};slidereel"), (4, full), (6, ps), (16, base), (17, typo_sub)):
        name.setName(val, nid, 3, 1, 0x409)
        name.setName(val, nid, 1, 0, 0)
    os2 = font["OS/2"]
    os2.usWeightClass = weight
    sel = os2.fsSelection & ~0b1100001                     # clear italic(0), bold(5), regular(6)
    if italic:
        sel |= 1
    if weight == 700:
        sel |= 1 << 5
    if not italic and weight != 700:
        sel |= 1 << 6
    os2.fsSelection = sel
    font["head"].macStyle = (1 if weight == 700 else 0) | (2 if italic else 0)
    if "STAT" in font and not font.get("fvar"):
        del font["STAT"]


def _get(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": "slidereel"})
    return urllib.request.urlopen(req, timeout=timeout).read()


def _metadata_fonts(e):
    """[(filename, style, weight)] from the google/fonts METADATA.pb."""
    t = _get(RAW.format(dir=e["dir"], slug=e["slug"], file="METADATA.pb")).decode()
    out = []
    for blk in re.findall(r"fonts \{(.*?)\n\}", t, re.S):
        fn = re.search(r'filename: "(.*?)"', blk)
        st = re.search(r'style: "(.*?)"', blk)
        wt = re.search(r"weight: (\d+)", blk)
        if fn:
            out.append((fn.group(1), st.group(1) if st else "normal", int(wt.group(1)) if wt else 400))
    return out


def _from_github(e, weight, italic, opsz=None):
    from fontTools.ttLib import TTFont
    files = _metadata_fonts(e)
    want = "italic" if italic else "normal"
    cands = [f for f in files if f[1] == want] or [f for f in files if f[1] == "normal"]
    var = [f for f in cands if "[" in f[0]]
    if var:
        fn = var[0][0]
    else:
        fn = min(cands, key=lambda f: abs(f[2] - weight))[0]
    data = _get(RAW.format(dir=e["dir"], slug=e["slug"], file=urllib.parse.quote(fn)))
    font = TTFont(io.BytesIO(data))
    if "fvar" in font:
        from fontTools.varLib import instancer
        loc = {}
        for ax in font["fvar"].axes:
            if ax.axisTag == "wght":
                loc["wght"] = max(ax.minValue, min(ax.maxValue, weight))
            elif ax.axisTag == "opsz" and opsz:
                loc["opsz"] = ax.maxValue if opsz == "display" else ax.defaultValue
            elif ax.axisTag == "ital":
                loc["ital"] = 1 if italic else 0
            else:
                loc[ax.axisTag] = ax.defaultValue
        font = instancer.instantiateVariableFont(font, loc, updateFontNames=False)
    try:
        lic = _get(RAW.format(dir=e["dir"], slug=e["slug"], file="OFL.txt" if e["dir"] == "ofl" else "LICENSE.txt"))
    except Exception:
        lic = None
    return font, lic


def _from_npm(e, weight, italic):
    """Fallback: @fontsource package (latin subset woff2 -> ttf)."""
    from fontTools.ttLib import TTFont
    meta = json.loads(_get(NPM.format(slug=e["slug"].replace(" ", "-"))))
    tgz = _get(meta["dist"]["tarball"], timeout=120)
    tf = tarfile.open(fileobj=io.BytesIO(tgz))
    style = "italic" if italic else "normal"
    names = [m.name for m in tf.getmembers() if m.name.endswith(".woff2") and "-latin-" in m.name
             and m.name.endswith(f"-{style}.woff2")]
    if not names:
        raise RuntimeError("no woff2 in fontsource package")

    def w_of(n):
        m = re.search(r"-latin-(\d+)-", n)
        return int(m.group(1)) if m else 400
    best = min(names, key=lambda n: abs(w_of(n) - weight))
    font = TTFont(io.BytesIO(tf.extractfile(best).read()))
    font.flavor = None
    return font, None


def _installed(base, weight, italic):
    p = os.path.join(CACHE, _file_name(base, weight, italic))
    return p if os.path.exists(p) else None


def fetch_one(family, weight=400, italic=False, opsz=None, verbose=True):
    """Make sure one static instance exists locally. Returns (family name for pptx, path) or (None, reason)."""
    e = entry(family)
    if not e:
        return None, f"'{family}' is not in the catalog (python3 typeset.py search …)"
    base = e["family"]
    lo, hi = (e["weights"][0], e["weights"][-1]) if e["weights"] else (400, 400)
    if e["variable"]:
        weight = max(lo, min(hi, weight))
    elif e["weights"]:
        weight = min(e["weights"], key=lambda w: abs(w - weight))
    if italic and not e.get("italic"):
        italic = False
    hit = _installed(base, weight, italic)
    if hit:
        return family_name(base, weight, italic), hit
    os.makedirs(CACHE, exist_ok=True)
    font = lic = None
    errs = []
    for src in (_from_github, _from_npm):
        try:
            font, lic = src(e, weight, italic, opsz) if src is _from_github else src(e, weight, italic)
            break
        except Exception as ex:  # network blocked, file layout changed …
            errs.append(f"{src.__name__}: {ex}")
    if font is None:
        return None, "; ".join(errs)
    _rename(font, base, weight, italic)
    path = os.path.join(CACHE, _file_name(base, weight, italic))
    font.save(path)
    if lic:
        open(os.path.join(CACHE, f"OFL-{base.replace(' ', '')}.txt"), "wb").write(lic)
    _install_system(path)
    if verbose:
        print(f"  font  {family_name(base, weight, italic):<28} {'italic ' if italic else ''}← {os.path.basename(path)}")
    return family_name(base, weight, italic), path


def _install_system(path):
    """Make a fetched font visible to local previews (best effort, never fatal)."""
    try:
        import fonts
        fonts.install_file(path)
        fonts.refresh_cache()
    except Exception:
        pass
    try:
        import fonts
        fonts._index.cache_clear()
    except Exception:
        pass


def parse_spec(spec):
    """'Fraunces@600' -> ('Fraunces', [600], False);  'Manrope@400,700' ; 'Lora@400i'"""
    fam, _, w = spec.partition("@")
    italic = w.endswith("i")
    w = w.rstrip("i")
    weights = [int(x) for x in w.split(",") if x.strip()] if w else [400]
    return fam.strip(), weights, italic


def _bundled(family):
    try:
        import fonts
        return family in fonts.families()
    except Exception:
        return False


def resolve(role, spec, verbose=True):
    """One theme role -> PowerPoint family name (fetching as needed). Falls back to a bundled face."""
    if _bundled(spec):
        return spec, None
    fam, weights, italic = parse_spec(spec)
    first = None
    warn = None
    for w in weights:
        name, info = fetch_one(fam, w, italic, opsz="display" if role in ("head", "display") else "text",
                               verbose=verbose)
        if name is None:
            e = entry(fam)
            cat = e["category"].lower().replace("_", "-") if e else "sans-serif"
            fb = FALLBACK.get(cat, "Inter Tight")
            warn = f"WARN  could not fetch {spec} ({info}); using bundled '{fb}' for {role}"
            return fb, warn
        first = first or name
    return first, warn


def type_system(head=None, body=None, display=None, mono=None, serif=None, light=None, arabic=None, verbose=True,
                **style):
    """Resolve a designed type system into theme keys (head, head_b, display, body, mono, serif, light + style)."""
    out, warns = {}, []

    def go(role, spec):
        name, w = resolve(role, spec, verbose)
        if w:
            warns.append(w)
            print(w)
        out[role] = name
        return name

    if head:
        fam, ws, it = parse_spec(head)
        go("head", head)
        if ws and ws[0] == 700 and not _bundled(head):
            # 700 lives in the family's BOLD slot ("Fraunces" + b=1): headline runs must be bold,
            # otherwise PowerPoint/LibreOffice pick another face of the family (often the italic)
            out["head_bold"] = True
        hb = f"{fam}@700" if entry(fam) and not _bundled(head) else None
        out["head_b"] = go("head_b", hb) if hb else out["head"]
        if not display and _bundled(head) and not entry(fam):
            display = head            # "Bricolage Grotesque SemiBold": a bundled cut is its own poster face
        if not display:
            e = entry(fam)
            top = 900 if e and e["weights"] and e["weights"][-1] >= 900 else (e["weights"][-1] if e and e["weights"] else 700)
            display = f"{fam}@{top}"
    if display:
        go("display", display)
    if body:
        fam, ws, it = parse_spec(body)
        go("body", f"{fam}@400,700" if "@" not in body else body)
        if not light:
            e = entry(fam)
            if e and e["weights"] and e["weights"][0] <= 300:
                light = f"{fam}@300"
            else:
                out["light"] = out["body"]
    if light:
        go("light", light)
    if mono:
        go("mono", mono)
    if arabic:
        go("arabic", arabic)
    if serif:
        go("serif", serif)
    elif head:
        # italic accent face: the head family's italic if it has one, else keep the theme's serif
        fam, _, _ = parse_spec(head)
        e = entry(fam)
        if e and e.get("italic") and e["category"] == "SERIF":
            go("serif", f"{fam}@400i")
    out.update({k: v for k, v in style.items() if v is not None})
    for k in ("track", "leading"):
        if isinstance(out.get(k), str):
            out[k] = float(out[k])
    if out.get("case") == "none":
        out["case"] = None
    out["type"] = {"head": head, "body": body, "display": display, "mono": mono}
    return out, warns


# ------------------------------------------------------------------------------- pairing ideas
CONTRAST = {  # head category -> body categories that make a good pair (structure contrast, shared proportion)
    "SERIF": ["SANS_SERIF"], "SANS_SERIF": ["SANS_SERIF", "SERIF"], "DISPLAY": ["SANS_SERIF", "SERIF"],
    "HANDWRITING": ["SANS_SERIF"], "MONOSPACE": ["SANS_SERIF"],
}


SCRIPT_TAGS = {"arabic", "urdu", "nastaliq", "naskh", "kufi", "ruqaa", "sindhi"}


def suggest(mood, history=None, n=6, script=None):
    """Mood words -> n distinct pairings (head, body, mono). A starting point for the designer, not the answer.
    Fonts used in the user's recent decks are skipped. Arabic/Urdu faces are offered for the `arabic` role
    only (or as heads when --script arabic is asked)."""
    used = set((history or {}).get("fonts", [])[-12:])
    terms = [t.strip() for t in re.split(r"[, ]+", mood) if t.strip()]

    def latin(f):
        return script or not (set(entry(f)["tags"]) & SCRIPT_TAGS)
    heads = [f for f in search(*terms, role="H", script=script, exclude=used) if latin(f)] + \
            [f for f in search(*terms, role="D", script=script, exclude=used) if latin(f)]
    bodies = [f for f in search(*terms, role="B", exclude=used) if latin(f)] + \
             [f for f in search("clean", "readable", "humanist", role="B", exclude=used) if latin(f)]
    monos = [f for f in search(*terms, role="M", exclude=used)] + ["JetBrains Mono", "IBM Plex Mono", "DM Mono",
                                                                   "Space Mono", "Geist Mono"]
    seen, out, body_use = set(), [], {}
    for h in heads:
        if h in seen:
            continue
        eh = entry(h)
        okcats = CONTRAST.get(eh["category"], ["SANS_SERIF"])
        b = next((x for x in bodies if x != h and entry(x)["category"] in okcats and body_use.get(x, 0) < 2), None)
        if not b:
            continue
        body_use[b] = body_use.get(b, 0) + 1
        m = [x for x in dict.fromkeys(monos) if x not in (h, b)][len(out) % 3]
        out.append((h, b, m))
        seen.add(h)
        if len(out) >= n:
            break
    return out


def arabic_faces(mood):
    """Arabic/Urdu faces for Arabic-script lines (Bismillah, verses, Urdu titles), ranked by mood."""
    return [f for f in search(*re.split(r"[, ]+", mood), "arabic", "urdu") if set(entry(f)["tags"]) & SCRIPT_TAGS][:6]


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return
    cmd, rest = a[0], a[1:]
    if cmd == "search":
        role = None
        if "--role" in rest:
            i = rest.index("--role"); role = rest[i + 1]; rest = rest[:i] + rest[i + 2:]
        for f in search(*rest, role=role)[:25]:
            e = entry(f)
            print(f"{f:<26} {e['category']:<12} roles={e['roles']:<3} w={e['weights']}  {', '.join(e['tags'])}")
    elif cmd == "info":
        print(json.dumps({k: v for k, v in entry(" ".join(rest)).items() if k != "files"}, indent=1))
    elif cmd == "fetch":
        for spec in rest:
            fam, ws, it = parse_spec(spec)
            for w in ws:
                print(fetch_one(fam, w, it))
    elif cmd == "suggest":
        mood = rest[rest.index("--mood") + 1] if "--mood" in rest else " ".join(rest)
        hist = None
        if "--history" in rest:
            p = rest[rest.index("--history") + 1]
            hist = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None
        script = rest[rest.index("--script") + 1] if "--script" in rest else None
        for i, (h, b, m) in enumerate(suggest(mood, hist, script=script), 1):
            eh = entry(h)
            print(f"{i}. head={h:<24} body={b:<22} mono={m:<16} [{', '.join(eh['tags'][:4])}]")
        if any(t in mood for t in ("islam", "arab", "urdu", "quran", "sacred", "heritage", "pakistan")):
            print("arabic-script faces (theme key arabic=…):", ", ".join(arabic_faces(mood)))
        print("These are raw ideas ranked by mood tags. Choose like a designer (references/typography.md).")
    else:
        print(__doc__)


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(errors="replace")
    main()
