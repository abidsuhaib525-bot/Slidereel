"""Regressions users saw: covered quiz options, tiny text, lost sentences, odd icons."""
from helpers import build, check


def test_icons_use_whole_words():
    from icons import find_icons
    assert not any("gender" in n or n in ("mars", "venus") for n in find_icons("Content, media and internal links"))
    assert find_icons("heart")[0] == "heart"


def test_notes_keep_every_sentence():
    from build_from_plan import speaker_notes
    pts = [{"title": "A", "body": "First full sentence."}, {"title": "B", "body": "Second full sentence."}]
    out = speaker_notes({"kit": "path-journey", "data": {"title": "T", "points": pts}, "notes": ["Ali"]}, 2)
    assert "First full sentence." in out[0] and out[0].startswith("Ali") and "Second full sentence." in out[1]


def test_small_text_and_covered_text_fail(tmp_path):
    from morphkit import add_shape, add_text, blank_slide, make_theme, new_deck
    prs = new_deck(make_theme("noir"))
    s = blank_slide(prs)
    add_text(s, "!!tiny", "This whole sentence is far too small to be read by anybody.", 200, 200, 900, 60, size=9)
    add_text(s, "!!under", "Covered words", 200, 500, 600, 80, size=30)
    add_shape(s, "!!lid", "rect", 180, 480, 700, 120, fill="#FF0000")
    p = tmp_path / "d.pptx"
    prs.save(str(p))
    out = check(str(p))[2]
    assert "ERROR text too small" in out and "covers text '!!under'" in out


def test_quiz_answers_never_overlap(tmp_path):
    for ans in range(4):
        plan = {"theme": {"base": "noir"}, "scenes": [{"kit": "quiz-round", "data": {
            "question": "Which one?", "answer": ans, "options": [{"text": t} for t in ("One", "Two", "Three", "Four")]}}]}
        out = str(tmp_path / f"q{ans}.pptx")
        build(plan, out)
        errors, _, text = check(out)
        assert errors == 0 and "covers text" not in text, text
