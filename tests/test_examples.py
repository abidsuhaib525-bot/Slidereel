import json
import os

import pytest

from helpers import PLANS, build, check


def test_showcase_plan_offline(workdir):
    plan = json.load(open(os.path.join(PLANS, "kit-showcase.json"), encoding="utf-8"))
    out = str(workdir / "s.pptx")
    build(plan, out)
    errors, warns, text = check(out)
    assert errors == 0, text


@pytest.mark.network
@pytest.mark.parametrize("name", ["coffee", "red-fox-3d"])
def test_example_plans(name, workdir):
    plan = json.load(open(os.path.join(PLANS, name + ".json"), encoding="utf-8"))
    out = str(workdir / "e.pptx")
    build(plan, out)
    errors, warns, text = check(out, expect=plan["expect"])
    assert errors == 0 and warns == 0, text


@pytest.mark.network
def test_any_google_font(workdir):
    import fonts
    import typeset
    name, path = typeset.fetch_one("Instrument Sans", 600)
    assert name == "Instrument Sans SemiBold" and os.path.exists(path)
    fonts._index.cache_clear()
    assert fonts.font_file("Instrument Sans SemiBold")
