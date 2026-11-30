from fractions import Fraction

import pytest

from rectangles import Adjacency, Point, Rectangle, Segment

R, P = Rectangle, Point
PROPER, SUB_LINE, PARTIAL, NONE = (
    Adjacency.PROPER,
    Adjacency.SUB_LINE,
    Adjacency.PARTIAL,
    Adjacency.NONE,
)

CASES = [
    ("appendix 3: sub-line", R(P(0, 0), P(4, 4)), R(P(4, 2), P(7, 3)), SUB_LINE),
    ("appendix 3: proper", R(P(0, 0), P(4, 4)), R(P(4, 0), P(6, 4)), PROPER),
    ("appendix 3: partial", R(P(0, 0), P(4, 3)), R(P(4, 2), P(6, 5)), PARTIAL),
    ("appendix 3: partial one corner", R(P(0, 0), P(4, 3)), R(P(4, 3), P(6, 5)), PARTIAL),
    ("corner to corner, top left", R(P(0, 0), P(2, 2)), R(P(-2, 2), P(0, 4)), PARTIAL),
    ("corner to corner, bottom left", R(P(0, 0), P(2, 2)), R(P(-2, -2), P(0, 0)), PARTIAL),
    ("appendix 3: not adjacent", R(P(0, 0), P(4, 4)), R(P(5, 1), P(7, 2)), NONE),
    ("proper on A's left", R(P(0, 0), P(4, 4)), R(P(-2, 0), P(0, 4)), PROPER),
    ("proper on A's top", R(P(0, 0), P(4, 4)), R(P(0, 4), P(4, 9)), PROPER),
    ("proper on A's bottom", R(P(0, 0), P(4, 4)), R(P(0, -1), P(4, 0)), PROPER),
    ("partial on A's top", R(P(0, 0), P(4, 4)), R(P(3, 4), P(6, 5)), PARTIAL),
    ("partial on A's bottom", R(P(0, 0), P(4, 4)), R(P(-1, -1), P(1, 0)), PARTIAL),
    ("sub-line flush with the bottom corner", R(P(0, 0), P(4, 4)), R(P(4, 0), P(6, 2)), SUB_LINE),
    ("sub-line flush with the top corner", R(P(0, 0), P(4, 4)), R(P(4, 2), P(6, 4)), SUB_LINE),
    (
        "big side contains small side (other way round)",
        R(P(4, 2), P(7, 3)),
        R(P(0, 0), P(4, 4)),
        SUB_LINE,
    ),
    ("sub-line on a horizontal side", R(P(0, 0), P(10, 1)), R(P(3, 1), P(5, 2)), SUB_LINE),
    ("corner to corner, top right", R(P(0, 0), P(2, 2)), R(P(2, 2), P(4, 4)), PARTIAL),
    ("corner to corner, bottom right", R(P(0, 0), P(2, 2)), R(P(2, -2), P(4, 0)), PARTIAL),
    ("on the same line but past the end", R(P(0, 0), P(2, 2)), R(P(2, 3), P(4, 5)), NONE),
    ("overlapping", R(P(0, 0), P(4, 4)), R(P(2, 2), P(6, 6)), NONE),
    ("inside, sharing a side from within", R(P(0, 0), P(4, 4)), R(P(0, 1), P(2, 3)), NONE),
    ("identical", R(P(0, 0), P(4, 4)), R(P(0, 0), P(4, 4)), NONE),
    ("strictly contained", R(P(0, 0), P(6, 4)), R(P(2, 2), P(4, 3)), NONE),
    ("negative coordinates", R(P(-5, -5), P(-3, -3)), R(P(-3, -4), P(-1, -2)), PARTIAL),
    ("floats", R(P(0, 0), P(1.5, 1)), R(P(1.5, 0), P(3, 1)), PROPER),
    (
        "fractions",
        R(P(0, 0), P(Fraction(1, 3), 1)),
        R(P(Fraction(1, 3), Fraction(1, 4)), P(1, Fraction(3, 4))),
        SUB_LINE,
    ),
]


@pytest.mark.parametrize(("a", "b", "expected"), [c[1:] for c in CASES], ids=[c[0] for c in CASES])
def test_adjacency(a, b, expected):
    assert a.adjacency(b) is expected


@pytest.mark.parametrize(("a", "b", "expected"), [c[1:] for c in CASES], ids=[c[0] for c in CASES])
def test_adjacency_is_symmetric(a, b, expected):
    assert b.adjacency(a) is expected


def test_enum_values_are_readable():
    assert [kind.value for kind in Adjacency] == ["none", "proper", "sub-line", "partial"]


SIDE_CASES = [
    ("same side", (0, 4), (0, 4), PROPER),
    ("b inside a", (0, 4), (1, 3), SUB_LINE),
    ("a inside b", (1, 3), (0, 4), SUB_LINE),
    ("b flush with one end of a", (0, 4), (0, 2), SUB_LINE),
    ("each sticks out past the other", (0, 3), (2, 5), PARTIAL),
    ("meet at a single point", (0, 2), (2, 4), PARTIAL),
    ("apart", (0, 1), (2, 3), NONE),
]


def vertical(start, end):
    """A side on the line x = 5, from y = start to y = end."""
    return Segment(P(5, start), P(5, end))


def horizontal(start, end):
    """A side on the line y = 5, from x = start to x = end."""
    return Segment(P(start, 5), P(end, 5))


@pytest.mark.parametrize("side", [vertical, horizontal])
@pytest.mark.parametrize(
    ("a", "b", "expected"), [c[1:] for c in SIDE_CASES], ids=[c[0] for c in SIDE_CASES]
)
def test_adjacent_classification(side, a, b, expected):
    assert Rectangle._adjacent_classification(side(*a), side(*b)) is expected
