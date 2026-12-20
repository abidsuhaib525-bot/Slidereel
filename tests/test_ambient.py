import pytest

from morphkit import make_theme


@pytest.mark.parametrize("kind", ["orbs", "slashes", "orbit", "spotlight", "blocks", "lines", "rings"])
def test_scene_layer_really_moves(kind):
    from ambient import _moved, plan_layer
    T = make_theme("noir")
    modes = ["bold"] + ["quiet"] * 10 + ["bold"] + ["quiet"] * 4
    actors, layouts = plan_layer(kind, len(modes), modes, T, seed=3)
    need = min(3, len(actors))
    for a, b in zip(layouts, layouts[1:]):
        assert _moved(a, b) >= need
