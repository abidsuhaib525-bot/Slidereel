"""Content kits for dense lecture/report material (tables, formulas, definitions, exam answers)."""
import math

from icons import add_icon, find_icons
from morphkit import add_shape, add_text, body, headline, label, mix, scene
from kits import kit

W, H = 1920, 1080
NC = 7                      # shared cards
X0, X1 = 112, 1808          # content box
Y0, Y1 = 352, 986
HY = 166                    # title top: clear air under the kicker (it used to touch it)


def _icon_name(q):
    hits = find_icons(q, 1)
    return hits[0] if hits else "circle"


def _fit_h(text, family, size, w, max_h, leading=1.2, min_pt=10):
    """(size, height_px): largest size <= `size` whose wrapped text fits w × max_h, measured with the real font."""
    import fonts as _fonts
    try:
        sz = _fonts.fit_size(text, family, size, w, max_h, leading=leading, min_pt=min_pt)
        return sz, _fonts.text_block(text, family, sz, w, leading=leading)[1]
    except Exception:
        return size, max_h


def _header(slide, T):
    """Measured header stack: (title size, title h, sub y, sub size, sub h, content top)."""
    title = slide.get("title", " ").replace("*", "")
    tsz, th = _fit_h(title, T["head"], 44, 1660, 112, 1.0, min_pt=28)
    sub = slide.get("sub", "")
    sy = HY + th + 12
    ssz, sh = _fit_h(sub, T["body"], 19, 1690, 54, 1.25, min_pt=14) if sub else (18, 0)
    top = max(300, (sy + sh + 24) if sub else (HY + th + 32))
    return tsz, th, sy, ssz, sh, top


def _geo(slide, top0=None):
    """Card rectangles + roles for one content slide."""
    lay = slide["layout"]
    items = slide.get("items", [])
    top = (top0 or Y0) + (132 if slide.get("banner") else 0)
    out = []
    if lay == "cards":
        n = len(items)
        cols = 3 if n in (3, 5, 6) else (2 if n in (2, 4) else n)
        rows = math.ceil(n / cols)
        g = 34 if n <= 4 else 26
        cw = (X1 - X0 - g * (cols - 1)) / cols
        ch = (Y1 - top - g * (rows - 1)) / rows
        for i in range(n):
            r, c = divmod(i, cols)
            out.append((X0 + c * (cw + g), top + r * (ch + g), cw, ch))
    elif lay == "table":
        rows = [slide["head"]] + slide["rows"]
        rh = min(108, (Y1 - top) / len(rows))
        for i in range(len(rows)):
            out.append((X0, top + i * rh, X1 - X0, rh - 8))
    elif lay == "cols":
        g = 30
        cw = (X1 - X0 - g) / 2
        out = [(X0, top, cw, Y1 - top), (X0 + cw + g, top, cw, Y1 - top)]
    elif lay == "stat":
        out = [(X0, top, 700, Y1 - top), (X0 + 730, top, X1 - X0 - 730, Y1 - top)]
    elif lay == "steps":
        n = len(items)
        g = 22
        cw = (X1 - X0 - g * (n - 1)) / n
        for i in range(n):
            dy = 0 if i % 2 == 0 else 40
            out.append((X0 + i * (cw + g), top + dy, cw, Y1 - top - 40))
    return out


@kit("morph-cards", "content", "n slides (+1 with divider)",
     data="slides: [{kicker?, title, sub?, layout: cards|table|cols|stat|steps, banner?, banner_mono?, "
          "items (cards/steps: [{title, body, tag?, icon?, stat?, mono?}] 2-6) | head+rows+widths?+mono_cols? (table, <=6 rows, <=4 cols) | "
          "cols: [{title, lines:[str], icon?, size?, mono?}] x2 | stat+stat_text+source?+side:{title, body, icon?}}], "
          "divider?: {num, by, title, sub}",
     variants=("A",), source="SEO course deck (Group 4) — dense lecture content",
     summary="Dense-content system: seven shared index cards re-tile on every slide — a stacked pile on "
             "the divider, then a card grid, table rows, two columns, a big stat block or a step row — so "
             "tables, definitions, formulas and exam answers still Morph instead of cutting.")
def morph_cards(ctx, d, variant="A"):
    ctx.section = None          # its own header sits where the section pill would go
    T, M = ctx.T, ctx.M
    slides = d["slides"]
    div = d.get("divider")
    keys = ([None] if div else []) + slides
    n = len(keys)
    line = mix(T["text"], T["bg"], 0.84)
    soft = mix(T["accent"], T["bg"], 0.90)

    def draw(s, k):
        sl = keys[k]
        is_div = sl is None
        # ---- big part number + glow
        add_shape(s, "!!glow", "circle", (900 if is_div else 1500), (80 if is_div else -300), 1100, 1100,
                  fill={"radial": True, "stops": [(0, T["accent"], .13 if is_div else .07), (1, T["accent"], 0)]})
        if div:
            add_text(s, "!!pn", div["num"], (M - 10) if is_div else 1590, 150 if is_div else -460, 560, 400,
                     size=200, font=T["head"], color=T["accent"] if is_div else mix(T["accent"], T["bg"], 0.82),
                     line_spacing=0.9, fit=False, wrap=False)
            label(s, "!!dby", div["by"], M, 590 if is_div else 1240, T, w=1000, color=T["accent"])
            headline(s, "!!dt", div["title"], M, 640 if is_div else 1290, 1000, 190, T, size=58)
            body(s, "!!ds", div["sub"], M, 850 if is_div else 1500, 920, 110, T, size=20, color=T["muted"])
        # ---- header
        hk = "" if is_div else sl.get("kicker", "")
        label(s, "!!hk", hk or " ", M, 122, T, w=1600, color=T["accent"], alpha=0 if is_div else 1)
        if is_div:
            tsz, th, sy, ssz, sh, top0 = 38, 60, 230, 18, 30, Y0
        else:
            tsz, th, sy, ssz, sh, top0 = _header(sl, T)
        headline(s, "!!ht", (sl or {}).get("title", " "), M, HY, 1680, th + 8, T, size=tsz, line_spacing=1.0,
                 alpha=0 if is_div else 1, fit=False)
        body(s, "!!hs", (sl or {}).get("sub", " ") or " ", M, sy, 1600, max(sh, 30) + 6, T, size=ssz,
             color=T["muted"], alpha=0 if is_div or not (sl or {}).get("sub") else 1)
        # ---- banner
        bn = None if is_div else sl.get("banner")
        add_shape(s, "!!bn", "round", X0, top0 if bn else top0 - 40, X1 - X0, 108, radius=16,
                  fill=(T["accent"], 1 if bn else 0))
        add_text(s, "!!bnt", bn or " ", X0 + 34, top0 + 14, X1 - X0 - 68, 80, size=19,
                 font=T["mono"] if (sl or {}).get("banner_mono") else T["body"], color=T["on_accent"],
                 line_spacing=1.2, anchor="middle", alpha=1 if bn else 0, fit=True)
        # ---- shared cards
        geo = [] if is_div else _geo(sl, top0)
        lay = None if is_div else sl["layout"]
        jobs = []
        for i in range(NC):
            if is_div:
                g = (1200 + i * 22, 250 + i * 86, 560, 62)
                fill, a = (mix(T["accent"], T["bg"], 0.25 + i * 0.1), 1), 1
            elif i < len(geo):
                g = geo[i]
                fill, a = (T["surface"], 1), 1
                if lay == "table":
                    fill = (T["accent"], 1) if i == 0 else ((soft, 1) if i % 2 else (T["surface"], 1))
                if lay == "stat" and i == 0:
                    fill = (T["accent"], 1)
            else:
                g = (2050, 300 + i * 90, 400, 70)
                fill, a = (T["surface"], 1), 1
            x, y, w, h = g
            add_shape(s, f"!!cd{i}", "round", x, y, w, h, radius=14 if lay != "table" else 8, fill=fill,
                      line=(line, 1, 1) if not (is_div or (lay == "table" and i == 0)) else None)
            # four text cells per card
            cells = [" "] * 4
            vis = [0, 0, 0, 0]
            boxes = [(x + 30, y + 30, w - 60, 60)] * 4
            sizes = [24, 17, 13, 15]
            cols = [T["text"], T["muted"], T["accent"], T["text"]]
            fonts = [None, None, None, None]
            ico = None
            if not is_div and i < len(geo):
                if lay == "cards":
                    it = sl["items"][i]
                    stat = it.get("stat")
                    tag = it.get("tag", "")
                    yy = y + 26
                    few = len(sl["items"]) <= 4
                    side_stat = stat and h < 300 and w > 700      # short wide card: number left, words right
                    if side_stat:
                        sw = w * 0.30
                        cells[3], vis[3] = stat, 1
                        boxes[3] = (x + 32, y + h / 2 - 52, sw - 20, 104)
                        sizes[3], cols[3] = 44, T["accent"]
                        cells[0], vis[0] = it["title"], 1
                        boxes[0] = (x + 32 + sw, y + 26, w - sw - 64, 60)
                        cells[1], vis[1] = it.get("body", ""), 1
                        boxes[1] = (x + 32 + sw, y + 90, w - sw - 64, h - 112)
                        sizes[0], sizes[1] = 25, 19
                        if it.get("mono"):
                            fonts[1] = T["mono"]
                    elif stat:
                        cells[3], vis[3] = stat, 1
                        boxes[3] = (x + 28, yy, w - 56, 84)
                        sizes[3], cols[3] = 46, T["accent"]
                        yy += 92
                    elif tag:
                        cells[2], vis[2] = tag, 1
                        boxes[2] = (x + 28, yy, w - 140, 36)
                        yy += 40
                    pad = 40 if few else 28
                    cells[0], vis[0] = it["title"], 1
                    if not side_stat:
                        boxes[0] = (x + pad, yy + (10 if few else 0), w - (150 if not stat else 2 * pad), 70)
                        sizes[0] = 30 if few else 25
                        cells[1], vis[1] = it.get("body", ""), 1
                        boxes[1] = (x + pad, yy + 86, w - 2 * pad, h - (yy - y) - 108)
                        sizes[1] = 23 if few else 19
                        if it.get("mono"):
                            fonts[1] = T["mono"]
                    if not stat:
                        ico = (it.get("icon") or it["title"], x + w - 84, y + 24)
                elif lay == "table":
                    row = ([sl["head"]] + sl["rows"])[i]
                    wts = sl.get("widths") or [1] * len(row)
                    tot = sum(wts)
                    cx = x + 24
                    for c, txt in enumerate(row[:4]):
                        cw = (w - 48) * wts[c] / tot
                        cells[c], vis[c] = txt, 1
                        boxes[c] = (cx, y + 4, cw - 18, h - 8)
                        sizes[c] = 16 if i == 0 else 21
                        cols[c] = T["on_accent"] if i == 0 else (T["text"] if c == 0 else mix(T["muted"], T["text"], 0.45))
                        fonts[c] = T["mono"] if (i == 0 or c in sl.get("mono_cols", [])) else T["body"]
                        cx += cw
                elif lay == "cols":
                    col = sl["cols"][i]
                    cells[0], vis[0] = col["title"], 1
                    boxes[0] = (x + 34, y + 30, w - 120, 70)
                    sizes[0] = 28
                    cells[1], vis[1] = "\n".join(col["lines"]), 1
                    boxes[1] = (x + 34, y + 116, w - 68, h - 140)
                    sizes[1] = col.get("size", 22)
                    cols[1] = T["text"]
                    if col.get("mono"):
                        fonts[1] = T["mono"]
                    ico = (col.get("icon") or col["title"], x + w - 90, y + 30)
                elif lay == "stat":
                    if i == 0:
                        cells[3], vis[3] = sl["stat"], 1
                        boxes[3] = (x + 40, y + 60, w - 80, 230)
                        sizes[3], cols[3] = 150, T["on_accent"]
                        cells[1], vis[1] = sl["stat_text"], 1
                        boxes[1] = (x + 40, y + 310, w - 80, 220)
                        sizes[1], cols[1] = 23, T["on_accent"]
                        cells[2], vis[2] = sl.get("source", ""), 1
                        boxes[2] = (x + 40, y + h - 70, w - 80, 40)
                        cols[2] = T["on_accent"]
                    else:
                        side = sl["side"]
                        cells[0], vis[0] = side["title"], 1
                        boxes[0] = (x + 40, y + 50, w - 160, 70)
                        sizes[0] = 30
                        cells[1], vis[1] = side["body"], 1
                        boxes[1] = (x + 40, y + 140, w - 80, h - 180)
                        sizes[1], cols[1] = 25, T["text"]
                        ico = (side.get("icon") or side["title"], x + w - 100, y + 46)
                elif lay == "steps":
                    it = sl["items"][i]
                    cells[3], vis[3] = it.get("num", f"{i + 1:02d}"), 1
                    boxes[3] = (x + 26, y + 26, w - 52, 80)
                    sizes[3], cols[3] = 48, T["accent"]
                    cells[0], vis[0] = it["title"], 1
                    boxes[0] = (x + 26, y + 120, w - 52, 100)
                    sizes[0] = 24
                    cells[1], vis[1] = it.get("body", ""), 1
                    boxes[1] = (x + 26, y + 230, w - 52, h - 260)
                    sizes[1] = 20
            if any(vis):
                jobs.append((i, cells, vis, boxes, sizes, cols, fonts))
            # icon (parked off-canvas when unused)
            if ico:
                add_icon(s, f"!!ic{i}", _icon_name(ico[0]), ico[1], ico[2], 52, color=T["accent"], stroke=1.6)
            else:
                add_icon(s, f"!!ic{i}", "circle", 2300, 200 + i * 60, 52, color=T["accent"], stroke=1.6)
        # ---- words: siblings share one title size and one body size; every body starts under its MEASURED heading
        if jobs and lay not in ("table", "stat"):
            one = all(j[1][3] != " " and j[3][3][1] > j[3][0][1] - 60 and lay == "cards" for j in jobs) and \
                all(j[3][0][3] == 60 for j in jobs)              # number-left cards: keep headings on one line
            hs_ = min(_fit_h(j[1][0], T["head"], j[4][0], j[3][0][2], j[4][0] * 2.4 * (1.01 if one else 2), 1.2,
                             min_pt=15)[0] for j in jobs)
            for j in jobs:
                j[4][0] = hs_
        for i, cells, vis, boxes, sizes, cols, fonts in jobs:
            if lay != "table" and vis[0] and vis[1] and boxes[1][1] > boxes[0][1]:
                tx, ty, tw, _ = boxes[0]
                bx, by, bw, bh = boxes[1]
                sizes[0], th = _fit_h(cells[0], T["head"], sizes[0], tw, sizes[0] * 4.8, 1.2, min_pt=15)
                boxes[0] = (tx, ty, tw, th + 6)
                boxes[1] = (bx, ty + th + 14, bw, max(30, by + bh - (ty + th + 14)))
        if jobs and lay != "table":
            fit_ = [_fit_h(j[1][1], j[6][1] or T["body"], j[4][1], j[3][1][2], j[3][1][3], 1.44, min_pt=10)[0]
                    for j in jobs if j[2][1]]
            for j in jobs:
                if lay != "stat":
                    j[4][1] = min(fit_ or [18])
        for i, cells, vis, boxes, sizes, cols, fonts in jobs:
            for c in range(4):
                if not vis[c]:
                    continue
                bx, by, bw, bh = boxes[c]
                txt = cells[c].upper() if c == 2 and lay != "table" else cells[c]
                fnt = fonts[c] or (T["head"] if c in (0, 3) else (T["mono"] if c == 2 else T["body"]))
                add_text(s, f"!!t{i}_{c}{lay[:2]}{k}", txt, bx, by, bw, bh, size=sizes[c], font=fnt, color=cols[c],
                         anchor="middle" if lay == "table" else "top",
                         line_spacing=1.0 if c == 3 else (1.0 if c == 0 else 1.2), spacing=1 if c == 2 else 0,
                         fit=True)
        # ---- progress rail for this part
        for j in range(n):
            on = j == k
            add_shape(s, f"!!rl{j}", "pill", M + j * 46, 1018, 36 if on else 22, 8,
                      fill=(T["accent"] if on else mix(T["text"], T["bg"], 0.78), 1))
        ctx.furniture(s)

    return scene(ctx.prs, n, draw, durations=[d.get("dur", 1.3)] * n, bg=T["bg"] if d.get("tex", "none") == "none" else ctx.tex(d["tex"]), auto=[], tag=d.get("tag", "morph-cards"))
