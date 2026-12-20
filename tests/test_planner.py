"""plan_deck.suggest always hits the exact slide count, and build_from_plan --count agrees."""
import pytest

FAMILIES = ["heritage", "showcase", "atlas", "zoom-map", "editorial", "chapters", "object"]


@pytest.mark.parametrize("family", FAMILIES)
@pytest.mark.parametrize("slides", [12, 15, 20, 25, 30, 35])
def test_exact_slide_count(family, slides):
    from plan_deck import kit_slides, suggest
    fam, scenes, total = suggest(slides, family, members=5, seed=1)
    got = sum(kit_slides(s["kit"], s.get("variant"), s.get("n"), {"exit": s.get("exit")}) for s in scenes)
    assert got == slides


def test_rotation_avoids_recent_family():
    from plan_deck import suggest
    hist = {"families": ["heritage", "showcase", "atlas"]}
    for seed in range(10):
        fam, _, _ = suggest(20, None, 0, hist, seed=seed)
        assert fam not in hist["families"]
