import argparse
import runpy
import sys
from fractions import Fraction

import pytest

from rectangles import Point, Rectangle
from rectangles.cli import main, parse_rectangle, plot

P = Point


def test_parse_rectangle_accepts_ints_decimals_fractions_and_any_corner_order():
    assert parse_rectangle("4,3 0,0") == Rectangle(P(0, 0), P(4, 3))
    assert parse_rectangle("0,0 1.5,3/2") == Rectangle(P(0, 0), P(Fraction(3, 2), Fraction(3, 2)))


def test_parse_rectangle_accepts_brackets_and_extra_spaces():
    assert parse_rectangle("  (0,0)   (4,3) ") == Rectangle(P(0, 0), P(4, 3))


def test_decimals_are_parsed_exactly_not_as_floats():
    assert parse_rectangle("0,0 0.1,1").right == Fraction(1, 10)


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("0,0,4,4", "expected x,y x,y"),
        ("0,0 4,4 5,5", "expected x,y x,y"),
        ("0,0 4", "expected x,y x,y"),
        ("a,b 1,1", "expected x,y x,y"),
        ("0,0 1/0,1", "expected x,y x,y"),
        ("0,0 0,5", "width must be positive"),
    ],
)
def test_parse_rectangle_rejects_bad_input(text, message):
    with pytest.raises(argparse.ArgumentTypeError, match=message):
        parse_rectangle(text)


def test_analyze(capsys):
    assert main(["0,0 4,4", "2,2 6,6"]) == 0
    assert capsys.readouterr().out == (
        "A: (0, 0) to (4, 4)\n"
        "B: (2, 2) to (6, 6)\n"
        "  Intersection: yes, at (2, 4), (4, 2)\n"
        "  Containment:  no\n"
        "  Adjacency:    no\n"
    )


@pytest.mark.parametrize(
    ("a", "b", "line"),
    [
        ("0,0 6,4", "2,2 4,3", "Containment:  A contains B"),
        ("2,2 4,3", "0,0 6,4", "Containment:  B contains A"),
        ("0,0 4,4", "4,0 6,4", "Adjacency:    proper"),
        ("0,0 4,3", "4,3 6,5", "Adjacency:    partial"),
        ("0,0 4,4", "0,0 4,4", "Containment:  A contains B and B contains A (identical)"),
        ("0,0 4,4", "0,1 2,3", "Containment:  A contains B"),
    ],
)
def test_analyze_lines(capsys, a, b, line):
    main([a, b])
    assert line in capsys.readouterr().out


def test_numbers_are_printed_exactly(capsys):
    main(["0,0 1.5,1", "3/2,0 3,1"])
    out = capsys.readouterr().out
    assert "A: (0, 0) to (3/2, 1)" in out
    assert "Adjacency:    proper" in out


def test_points_a_hair_apart_stay_apart(capsys):
    near_one = "100000000000000000001/100000000000000000000"
    main(["0,0 3,2", f"1,1 {near_one},3"])
    assert f"Intersection: yes, at (1, 2), ({near_one}, 2)" in capsys.readouterr().out


def test_numbers_too_big_for_a_float_do_not_crash(capsys):
    huge = f"{2 * 10**400 + 1}/2"
    assert main([f"0,0 {huge},1", "1,0 2,1"]) == 0
    assert huge in capsys.readouterr().out


def test_negative_coordinates_need_no_double_dash(capsys):
    main(["-4,-4 -1,-1", "-2,-2 1,1"])
    assert "Intersection: yes, at (-2, -1), (-1, -2)" in capsys.readouterr().out


def test_bad_rectangle_exits_with_usage_error(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["0,0 0,5", "1,1 2,2"])
    assert exc.value.code == 2
    assert "width must be positive" in capsys.readouterr().err


def test_plot_is_printed_only_when_asked(capsys):
    main(["0,0 4,4", "2,2 6,6"])
    assert "AAA" not in capsys.readouterr().out
    main(["0,0 4,4", "2,2 6,6", "--plot"])
    answers, drawing = capsys.readouterr().out.split("\n\n", 1)
    assert answers.endswith("Adjacency:    no")
    assert "###" in drawing


def test_plot():
    assert plot(parse_rectangle("0,0 2,2"), parse_rectangle("1,1 3,2")) == "\n\n".join(
        [
            "   2    .  .  .  .  . ",
            "   1    . AAA###BBB . ",
            "   0    . AAAAAA .  . ",
            "  -1    .  .  .  .  . ",
            "       -1 0  1  2  3  ",
        ]
    )


def test_plot_refuses_a_huge_grid():
    assert plot(parse_rectangle("0,0 100,1"), parse_rectangle("0,0 1,1")) == "(too big to draw)"


def test_identical_rectangles_share_one_plot():
    rectangle = parse_rectangle("0,0 2,2")
    drawing = plot(rectangle, rectangle)
    assert "######" in drawing
    assert "AAA" not in drawing
    assert "BBB" not in drawing


def test_runs_as_a_module(capsys, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["rectangles", "0,0 4,4", "4,0 6,4"])
    with pytest.raises(SystemExit) as exc:
        runpy.run_module("rectangles", run_name="__main__")
    assert exc.value.code == 0
    assert "Adjacency:    proper" in capsys.readouterr().out
