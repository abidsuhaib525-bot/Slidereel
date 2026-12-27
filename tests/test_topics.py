"""Topic themes: every field readable and varied, drafts fit common student topics, history is respected."""
import pytest

TOPICS = {"Photosynthesis in plants": "biology", "Tkinter widgets": "computer science", "Sales funnel": "marketing",
          "World War 2": "history and archaeology", "Anxiety in students": "psychology and sociology", "Ramadan": "islamic studies",
          "Black holes": "space and astronomy", "Dengue virus": "medicine and health", "Cricket world cup": "sports and fitness",
          "Bitcoin": "finance and economics", "OSI model": "networks and telecom", "Biryani recipe": "food and hospitality"}


def test_audit_is_clean():
    from topic_themes import audit
    assert audit() == []


@pytest.mark.parametrize("topic", sorted(TOPICS))
def test_topic_finds_its_field(topic):
    from topic_themes import match
    assert match(topic)[0] == TOPICS[topic]


def test_drafts_differ_and_respect_history():
    from morphkit import _contrast
    from topic_themes import suggest
    for topic in list(TOPICS) + ["zzz unknown subject"]:
        ds, _ = suggest(topic, "My deck")
        assert len(ds) == 4 and len({d["voice"] for d in ds}) >= 3
        assert len({_contrast(d["bg"], "#FFFFFF") > 4.5 for d in ds}) == 2, topic
        assert all(_contrast(d["accent"], d["bg"]) >= 4.4 for d in ds)
    first, _ = suggest("marketing", "A")
    second, _ = suggest("marketing", "A", {"accents": [d["accent"] for d in first], "canvases": [d["bg"] for d in first]})
    assert not {d["accent"] for d in first} & {d["accent"] for d in second}


def test_subject_kits_exist():
    from kits import KITS
    from topic_themes import F
    assert not {k for v in F.values() for k in v[1].split()} - set(KITS)


def test_planner_uses_subject_props_and_exact_count():
    from plan_deck import suggest as plan
    from topic_themes import kits_for
    for topic in ("Tkinter python", "Contract law", "Photosynthesis", "Biryani recipe"):
        for seed in range(6):
            fam, scenes, total = plan(22, members=4, topic=topic, title=topic, seed=seed)
            assert total == 22 and fam != "object"
            assert {s["kit"] for s in scenes} & set(kits_for(topic)), (topic, fam)
