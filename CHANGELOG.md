# Changelog

## 1.0.1 (2026-12-20)

- **Fix:** Python 3.10/3.11 SyntaxError (backslash inside an f-string in `portrait-circles`).
- **Fix:** Windows reads every text/JSON file as UTF-8 (Arabic text, em dashes) and log output never crashes on cp1252 consoles.

## 1.0.0 (2026-12-20): first public release

- **Scene Library:** 19 parametrised kits. 17 were rebuilt from the author's original decks; 2 adapted
  from OfficeCLI: `model-orbit` (3D) and `block-reflow`.
- **Plan → deck:** `plan_deck.py suggest` sizes a JSON plan to the exact slide count;
  `build_from_plan.py` builds it in one command. Speaker notes and clickable hub anchors are supported.
- **Style families:** heritage, showcase, atlas, zoom-map, editorial, chapters and object, rotated
  between decks.
- **Ambient scene layer:** orbs, slashes, orbit, spotlight, blocks, lines and rings, recomposed on every slide.
- **Designed typography:** any Google Font fetched on demand (`typeset.py`), static instances from
  variable fonts, PowerPoint-correct names, Arabic/Urdu faces, and a 214-family mood catalog.
- **Real 3D models:** `.glb` morphs (orbit/tilt/zoom) via `model3d.py`, with mesh-rendered fallbacks.
- **QA (`check_deck.py`):** overflow, overlap, mid-word breaks, weak motion, sparse slides, slide count,
  3D camera rules, parked-object bloat, speaker notes.
- **Topic-designed themes, image pipeline and icons:** carried over from the pre-release versions
  (v1–v4).
- **Installers** (`npx skills`, `install.sh`, `install.ps1`), release `.skill` archive, and CI on
  Windows, macOS and Linux.
