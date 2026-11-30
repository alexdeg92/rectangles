import runpy
import sys

import pytest

from rectangles.cli import describe, parse_rectangle
from rectangles.demo import SCENARIOS, main


def test_demo_prints_every_scenario_with_a_drawing(capsys):
    assert main() == 0
    out = capsys.readouterr().out
    for label, _, _ in SCENARIOS:
        assert label in out
    x_axes = [line for line in out.splitlines() if line.startswith(" " * 7)]
    assert len(x_axes) == len(SCENARIOS)  # one x-axis per drawing


def test_demo_draws_below_zero_on_both_axes():
    rectangles = [parse_rectangle(text) for _, a, b in SCENARIOS for text in (a, b)]
    assert any(r.left < 0 for r in rectangles)
    assert any(r.bottom < 0 for r in rectangles)


@pytest.mark.parametrize(
    ("label", "line"),
    [
        ("Appendix 1: intersection", "Intersection: yes"),
        ("Appendix 1: no intersection", "Intersection: no"),
        ("Appendix 2: containment", "Containment:  A contains B"),
        ("Appendix 2: no containment", "Containment:  no"),
        ("Appendix 2: intersection, no containment", "Intersection: yes"),
        ("Appendix 2: intersection, no containment", "Containment:  no"),
        ("Appendix 3: adjacent (sub-line)", "Adjacency:    sub-line"),
        ("Appendix 3: adjacent (proper)", "Adjacency:    proper"),
        ("Appendix 3: adjacent (partial)", "Adjacency:    partial"),
        ("Appendix 3: adjacent (partial one corner)", "Adjacency:    partial"),
        ("Appendix 4: Identical", "Containment:  A contains B and B contains A (identical)"),
        ("Appendix 4: Identical", "Adjacency:    no"),
        ("Appendix 4: Identical", "Intersection: yes, at (0, 0), (0, 4), (4, 0), (4, 4)"),
        ("Appendix 3: not adjacent", "Adjacency:    no"),
    ],
)
def test_demo_scenarios_match_their_labels(label, line):
    a, b = next((a, b) for name, a, b in SCENARIOS if name == label)
    assert line in describe(parse_rectangle(a), parse_rectangle(b))


def test_runs_as_a_module(capsys, monkeypatch):
    monkeypatch.delitem(sys.modules, "rectangles.demo")  # runpy wants to import it fresh
    with pytest.raises(SystemExit) as exc:
        runpy.run_module("rectangles.demo", run_name="__main__")
    assert exc.value.code == 0
    assert "Appendix 3: not adjacent" in capsys.readouterr().out
