import io
import json
import os
import re
from contextlib import redirect_stdout

from conftest import SKILL

PLANS = os.path.join(SKILL, "examples", "plans")


def check(path, expect=None):
    """Run check_deck and return (errors, warnings, text)."""
    import check_deck
    buf = io.StringIO()
    with redirect_stdout(buf):
        check_deck.main(path, expect=expect)
    out = buf.getvalue()
    m = re.search(r"(\d+) errors, (\d+) warnings", out)
    return int(m.group(1)), int(m.group(2)), out


def build(plan, out):
    import build_from_plan
    plan = dict(plan)
    plan["out"] = out
    buf = io.StringIO()
    with redirect_stdout(buf):
        build_from_plan.build(plan)
    return buf.getvalue()


def showcase_scenes():
    return json.load(open(os.path.join(PLANS, "kit-showcase.json"), encoding="utf-8"))["scenes"]
