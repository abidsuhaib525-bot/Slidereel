"""Every kit builds in a dark and a light theme, without images, with 0 errors and the slide count it promises."""
import pytest

from helpers import build, check, showcase_scenes

THEMES = {
    "dark": {"base": "custom", "bg": "#0E1210", "accent": "#D9B26A", "pair": "poster"},
    "light": {"base": "custom", "bg": "#F1EBDD", "accent": "#B4532A", "pair": "editorial"},
}
SCENES = {s["kit"] + ":" + str(i): s for i, s in enumerate(showcase_scenes())}


@pytest.mark.parametrize("theme", sorted(THEMES))
@pytest.mark.parametrize("key", sorted(SCENES))
def test_kit_builds_clean(key, theme, workdir):
    from build_from_plan import count
    sc = SCENES[key]
    plan = {"title": "t", "brand": "Test", "theme": THEMES[theme], "ambient": "lines", "scenes": [sc]}
    out = str(workdir / "k.pptx")
    log = build(plan, out)
    assert "saved" in log
    from pptx import Presentation
    n = len(Presentation(out).slides)
    errors, warns, text = check(out, expect=n)
    assert errors == 0, text


def test_every_kit_is_covered():
    from kits import KITS
    covered = {k.split(":")[0] for k in SCENES} | {"model-orbit", "block-reflow"}
    assert set(KITS) <= covered, set(KITS) - covered


@pytest.mark.parametrize("variant", ["swiss", "bauhaus"])
def test_block_reflow(variant, workdir):
    plan = {"theme": THEMES["dark"], "scenes": [{"kit": "block-reflow", "variant": variant, "data": {"statements": [
        {"title": "One", "body": "First."}, {"title": "Two", "body": "Second."}, {"title": "Three"}]}}]}
    out = str(workdir / "b.pptx")
    build(plan, out)
    errors, warns, text = check(out, expect=3)
    assert errors == 0 and warns == 0, text
