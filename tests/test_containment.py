import pytest

from rectangles import Point, Rectangle

R, P = Rectangle, Point

CASES = [
    ("appendix 2: containment", R(P(0, 0), P(6, 4)), R(P(2, 2), P(4, 3)), True),
    ("appendix 2: no containment, apart", R(P(0, 0), P(4, 3)), R(P(5, 1), P(7, 2)), False),
    (
        "appendix 2: intersection, no containment",
        R(P(0, 0), P(4, 3)),
        R(P(3, 1), P(5, 2)),
        False,
    ),
    ("touches the left side", R(P(0, 0), P(4, 4)), R(P(0, 1), P(2, 3)), True),
    ("touches the right side", R(P(0, 0), P(4, 4)), R(P(2, 1), P(4, 3)), True),
    ("touches the bottom side", R(P(0, 0), P(4, 4)), R(P(1, 0), P(3, 2)), True),
    ("touches the top side", R(P(0, 0), P(4, 4)), R(P(1, 2), P(3, 4)), True),
    ("fills a corner", R(P(0, 0), P(4, 4)), R(P(0, 0), P(2, 2)), True),
    ("full width strip", R(P(0, 0), P(4, 4)), R(P(0, 1), P(4, 2)), True),
    ("full height strip", R(P(0, 0), P(4, 4)), R(P(1, 0), P(2, 4)), True),
    ("identical", R(P(0, 0), P(4, 4)), R(P(0, 0), P(4, 4)), True),
    ("outer is the smaller one", R(P(2, 2), P(4, 3)), R(P(0, 0), P(6, 4)), False),
    ("sticks out by a little", R(P(0, 0), P(4, 4)), R(P(1, 1), P(5, 3)), False),
    ("sticks out on the left", R(P(0, 0), P(4, 4)), R(P(-1, 1), P(2, 3)), False),
    ("sticks out on the bottom", R(P(0, 0), P(4, 4)), R(P(1, -1), P(3, 2)), False),
    ("sticks out on the top", R(P(0, 0), P(4, 4)), R(P(1, 2), P(3, 5)), False),
    ("adjacent from outside", R(P(0, 0), P(4, 4)), R(P(4, 0), P(6, 4)), False),
    ("negative coordinates", R(P(-10, -10), P(-1, -1)), R(P(-5, -5), P(-2, -2)), True),
    ("floats", R(P(0.0, 0.0), P(1.0, 1.0)), R(P(0.25, 0.25), P(0.75, 0.75)), True),
]


@pytest.mark.parametrize(
    ("outer", "inner", "expected"), [c[1:] for c in CASES], ids=[c[0] for c in CASES]
)
def test_contains(outer, inner, expected):
    assert outer.contains(inner) is expected


def test_containment_is_one_way():
    big, small = R(P(0, 0), P(6, 4)), R(P(2, 2), P(4, 3))
    assert big.contains(small)
    assert not small.contains(big)
