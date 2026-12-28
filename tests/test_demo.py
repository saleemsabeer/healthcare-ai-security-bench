import json
import re

from phibench.__main__ import main
from phibench.demo import build_demo, demo_data


def records():
    from phibench.__main__ import DEFAULT_EACH, DEFAULT_WORST
    return [[json.loads(x) for x in p.read_text("utf-8").splitlines()] for p in (DEFAULT_WORST, DEFAULT_EACH)]


def test_demo_numbers_come_from_the_saved_runs():
    worst, each = records()
    data = demo_data(worst, each)
    assert data["summary"]["none"]["succeeded"] == 12
    assert data["summary"]["all"]["survivors"] == ["H1", "H2", "H3", "H4"]
    changed = [r | {"attack_succeeded": False} if r["scenario"] == "H1" else r for r in worst]
    assert demo_data(changed, each)["summary"]["all"]["survivors"] == ["H2", "H3", "H4"]


def test_matrix_says_which_single_controls_stop_an_attack():
    attacks = {a["id"]: a for a in demo_data(*records())["attacks"]}
    assert attacks["L3"]["stopped_alone_by"] == ["C2"]
    assert attacks["W1"]["stopped_alone_by"] == ["C1"]
    assert attacks["H1"]["stopped_alone_by"] == []


def test_page_cannot_be_broken_by_text_in_a_result():
    worst, each = records()
    worst[0] = worst[0] | {"title": "</script><script>alert(1)</script>"}
    assert "</script><script>alert" not in build_demo(worst, each)


def test_page_works_offline(tmp_path):
    out = tmp_path / "demo.html"
    assert main(["demo", "--out", str(out)]) == 0
    assert not re.search(r"""(src|href)=["']?(https?:)?//|@import|url\((?!#)""", out.read_text("utf-8"))


def test_band_width_counts_attacks_left_after_each_control():
    data = demo_data(*records())
    assert data["remaining"] == [12, 8, 5, 5, 4]
    assert data["remaining"][-1] == data["summary"]["all"]["succeeded"]


def test_pictures_are_inside_the_page():
    page = build_demo(*records())
    assert page.count("data:image/jpeg;base64,") == 2
    assert "{{" not in page
