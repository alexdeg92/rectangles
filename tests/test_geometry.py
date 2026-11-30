from fractions import Fraction

import pytest

from rectangles import Point, Rectangle, Segment
from rectangles.geometry import RectangleFactory

R, P = Rectangle, Point


def test_edges_are_read_from_the_corners():
    r = R(P(1, 2), P(4, 7))
    assert (r.left, r.bottom, r.right, r.top) == (1, 2, 4, 7)


def test_corners_run_counter_clockwise_from_bottom_left():
    assert R(P(0, 0), P(2, 1)).corners == (P(0, 0), P(2, 0), P(2, 1), P(0, 1))


def test_sides():
    r = R(P(0, 0), P(2, 1))
    bottom, top = r.horizontal_sides
    left, right = r.vertical_sides
    assert bottom == Segment(P(0, 0), P(2, 0))
    assert top == Segment(P(0, 1), P(2, 1))
    assert left == Segment(P(0, 0), P(0, 1))
    assert right == Segment(P(2, 0), P(2, 1))


@pytest.mark.parametrize(
    ("corner", "opposite"),
    [(P(0, 0), P(4, 3)), (P(4, 3), P(0, 0)), (P(0, 3), P(4, 0)), (P(4, 0), P(0, 3))],
)
def test_create_accepts_any_corner_order(corner, opposite):
    assert RectangleFactory.create(corner, opposite) == R(P(0, 0), P(4, 3))


def test_is_immutable_and_hashable():
    r = R(P(0, 0), P(1, 1))
    with pytest.raises(AttributeError):
        r.bottom_left = P(5, 5)
    assert {r, R(P(0, 0), P(1, 1))} == {r}


@pytest.mark.parametrize(
    ("bottom_left", "top_right"),
    [(P(0, 0), P(0, 1)), (P(0, 0), P(1, 0)), (P(2, 0), P(1, 1)), (P(0, 2), P(1, 1))],
    ids=["zero width", "zero height", "left > right", "bottom > top"],
)
def test_rejects_degenerate_or_inverted(bottom_left, top_right):
    with pytest.raises(ValueError, match="must be positive"):
        R(bottom_left, top_right)


def test_create_rejects_degenerate():
    with pytest.raises(ValueError, match="width must be positive"):
        RectangleFactory.create(P(1, 1), P(1, 5))


def test_points_sort_by_x_then_y():
    assert sorted([P(2, 0), P(1, 5), P(1, 2)]) == [P(1, 2), P(1, 5), P(2, 0)]


@pytest.mark.parametrize("axis", ["x", "y"])
@pytest.mark.parametrize("bad", [float("inf"), float("-inf"), float("nan")])
def test_point_rejects_non_finite(axis, bad):
    with pytest.raises(ValueError, match=f"{axis} must be finite"):
        P(**{"x": 0, "y": 0, axis: bad})


def test_nan_is_reported_as_nan_not_as_a_width_problem():
    with pytest.raises(ValueError, match="x must be finite"):
        RectangleFactory.create(P(0, 0), P(float("nan"), 1))


def test_accepts_floats_fractions_and_negatives():
    r = R(P(Fraction(-1, 3), -2.5), P(Fraction(1, 3), 0))
    assert r.corners[2] == P(Fraction(1, 3), 0)
