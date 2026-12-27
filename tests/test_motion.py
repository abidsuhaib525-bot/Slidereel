"""The deck must move: linked scenes, no stretched freeforms, no two texts under one name."""
import pytest

from helpers import build, check, showcase_scenes

SCENES = {s["kit"]: s for s in showcase_scenes()}
THEME = {"base": "custom", "bg": "#0E1210", "accent": "#D9B26A", "pair": "poster"}


def _deck(tmp_path, kits, **kw):
    out = str(tmp_path / "m.pptx")
    build(dict({"title": "t", "brand": "Test", "theme": THEME, "ambient": "none", "scenes": [SCENES[k] for k in kits]}, **kw), out)
    return out


def test_every_slide_after_the_first_is_a_morph(tmp_path):
    from motion import is_morph
    from pptx import Presentation
    p = Presentation(_deck(tmp_path, ["crowd-cover", "line-draw", "sticky-wall", "folder-tabs", "crowd-close"], motif="person"))
    assert all(is_morph(s) for s in list(p.slides)[1:])


@pytest.mark.parametrize("kit", sorted(SCENES))
def test_no_rubber_shapes(kit, tmp_path):
    from motion import frozen
    from pptx import Presentation
    assert frozen(Presentation(_deck(tmp_path, [kit]))) == []


def test_no_new_arrivals_without_a_partner(tmp_path):
    from motion import _hidden, is_morph, objects
    from pptx import Presentation
    p = Presentation(_deck(tmp_path, ["bento-grid", "tank-level", "numbered-steps"], motion="full"))
    s = list(p.slides)
    for a, b in zip(s, s[1:]):
        if is_morph(b):
            have = {o.name for o in objects(a)}
            assert not [o.name for o in objects(b) if o.on and not _hidden(o) and o.name not in have]


def test_calm_scene_changes_bring_cards_in(tmp_path):
    from motion import objects
    from pptx import Presentation
    kits = ["versus-paper", "bento-grid", "tank-level"]
    p = Presentation(_deck(tmp_path, kits))
    s = list(p.slides)
    moved = 0
    for a, b in zip(s, s[1:]):
        old = {o.name: o for o in objects(a)}
        for o in objects(b):
            q = old.get(o.name)
            if q is not None and o.on and not q.on:
                moved += 1
    assert moved >= 8


def test_same_name_means_same_words(tmp_path):
    from motion import _hidden, objects
    from pptx import Presentation
    p = Presentation(_deck(tmp_path, ["people-share", "crowd-grow", "versus-paper"], motion="full"))
    s = list(p.slides)
    for a, b in zip(s, s[1:]):
        old = {o.name: o for o in objects(a) if o.text and not _hidden(o)}
        for o in objects(b):
            if o.text and not _hidden(o) and o.name in old and len(o.text) > 3 and not o.name.endswith("pageno"):
                assert old[o.name].text == o.text, o.name


def test_preview_sheet(tmp_path):
    import shutil
    if not shutil.which("soffice"):
        pytest.skip("LibreOffice not installed")
    from motion import preview
    out = preview(_deck(tmp_path, ["tank-level"]), str(tmp_path / "m.png"), sheet=True)
    from PIL import Image
    assert Image.open(out).size[0] == 1920
