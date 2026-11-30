from fractions import Fraction

import pytest

from rectangles import Point, Rectangle, Segment

R, P, S = Rectangle, Point, Segment

CASES = [
    (
        "appendix 1: B hangs off the bottom of A",
        R(P(0, 2), P(6, 5)),
        R(P(3, 0), P(5, 3)),
        [(3, 2), (5, 2)],
    ),
    ("appendix 1: side by side, apart", R(P(0, 0), P(3, 2)), R(P(4, 0), P(7, 2)), []),
    (
        "appendix 2: B pokes out of A's right side",
        R(P(0, 0), P(4, 3)),
        R(P(3, 1), P(5, 2)),
        [(4, 1), (4, 2)],
    ),
    ("corner over corner", R(P(0, 0), P(4, 4)), R(P(2, 2), P(6, 6)), [(2, 4), (4, 2)]),
    (
        "plus sign: four crossings",
        R(P(0, 1), P(4, 3)),
        R(P(1, 0), P(3, 4)),
        [(1, 1), (1, 3), (3, 1), (3, 3)],
    ),
    (
        "B cuts straight through A",
        R(P(0, 0), P(4, 4)),
        R(P(1, -1), P(3, 5)),
        [(1, 0), (1, 4), (3, 0), (3, 4)],
    ),
    (
        "same height, shifted right",
        R(P(0, 0), P(4, 4)),
        R(P(2, 0), P(6, 4)),
        [(2, 0), (2, 4), (4, 0), (4, 4)],
    ),
    (
        "identical rectangles meet at the corners",
        R(P(0, 0), P(2, 2)),
        R(P(0, 0), P(2, 2)),
        [(0, 0), (0, 2), (2, 0), (2, 2)],
    ),
    ("inside, touching A's left side", R(P(0, 0), P(4, 4)), R(P(0, 1), P(2, 3)), [(0, 1), (0, 3)]),
    (
        "inside, sharing A's bottom-left corner",
        R(P(0, 0), P(4, 4)),
        R(P(0, 0), P(2, 2)),
        [(0, 0), (0, 2), (2, 0)],
    ),
    ("strictly contained", R(P(0, 0), P(6, 4)), R(P(2, 2), P(4, 3)), []),
    ("far apart", R(P(0, 0), P(1, 1)), R(P(10, 10), P(11, 11)), []),
    ("touching at a corner", R(P(0, 0), P(2, 2)), R(P(2, 2), P(4, 4)), []),
    ("sharing a whole side", R(P(0, 0), P(2, 2)), R(P(2, 0), P(4, 2)), []),
    ("sharing part of a side", R(P(0, 0), P(2, 2)), R(P(2, 1), P(4, 3)), []),
    ("negative coordinates", R(P(-4, -4), P(-1, -1)), R(P(-2, -2), P(1, 1)), [(-2, -1), (-1, -2)]),
    ("floats", R(P(0.5, 0.5), P(2.5, 2.5)), R(P(1.5, 1.5), P(3.5, 3.5)), [(1.5, 2.5), (2.5, 1.5)]),
    (
        "fractions",
        R(P(0, 0), P(Fraction(1, 3), Fraction(1, 3))),
        R(P(Fraction(1, 6), Fraction(1, 6)), P(1, 1)),
        [(Fraction(1, 6), Fraction(1, 3)), (Fraction(1, 3), Fraction(1, 6))],
    ),
]


@pytest.mark.parametrize(("a", "b", "expected"), [c[1:] for c in CASES], ids=[c[0] for c in CASES])
def test_intersection(a, b, expected):
    assert a.intersection(b) == [Point(*p) for p in expected]


@pytest.mark.parametrize(("a", "b"), [c[1:3] for c in CASES], ids=[c[0] for c in CASES])
def test_intersection_is_symmetric(a, b):
    assert b.intersection(a) == a.intersection(b)


def test_corners_found_from_both_rectangles_are_reported_once():
    points = R(P(0, 0), P(2, 2)).intersection(R(P(0, 0), P(2, 2)))
    assert points == sorted(set(points))
    assert len(points) == 4


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (R(P(0, 0), P(2, 2)), R(P(1, 1), P(3, 3)), True),
        (R(P(0, 0), P(2, 2)), R(P(2, 0), P(4, 2)), False),
        (R(P(0, 0), P(2, 2)), R(P(2, 2), P(4, 4)), False),
        (R(P(0, 0), P(2, 2)), R(P(3, 3), P(4, 4)), False),
        (R(P(0, 0), P(4, 4)), R(P(1, 1), P(2, 2)), True),
    ],
    ids=["crossing", "shared side", "shared corner", "apart", "contained"],
)
def test_overlaps(a, b, expected):
    assert a.overlaps(b) is expected
    assert b.overlaps(a) is expected


def test_float_rounding_is_not_hidden():
    assert R(P(0, 0), P(0.1 + 0.2, 1)).overlaps(R(P(0.3, 0), P(1, 1)))


def test_exact_fractions_touch_without_overlapping():
    assert not R(P(0, 0), P(Fraction("0.3"), 1)).overlaps(R(P(Fraction("0.3"), 0), P(1, 1)))


HORIZONTAL = S(P(0, 1), P(4, 1))


@pytest.mark.parametrize(
    ("vertical", "expected"),
    [
        (S(P(2, 0), P(2, 3)), P(2, 1)),
        (S(P(4, 0), P(4, 3)), P(4, 1)),
        (S(P(2, 1), P(2, 3)), P(2, 1)),
        (S(P(5, 0), P(5, 3)), None),
        (S(P(2, 2), P(2, 3)), None),
    ],
    ids=[
        "crossing",
        "at the end of the horizontal side",
        "at the end of the vertical side",
        "vertical side too far right",
        "vertical side too high",
    ],
)
def test_perpendicular_intersection(vertical, expected):
    assert Rectangle._perpendicular_intersection(HORIZONTAL, vertical) == expected
