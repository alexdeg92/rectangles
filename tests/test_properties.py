from hypothesis import given
from hypothesis import strategies as st

from rectangles import Adjacency, Point, Rectangle
from rectangles.geometry import RectangleFactory

small_coordinate = st.integers(min_value=-6, max_value=6)


@st.composite
def rectangles(draw):
    x1, x2 = draw(small_coordinate), draw(small_coordinate)
    y1, y2 = draw(small_coordinate), draw(small_coordinate)
    if x1 == x2:
        x2 += 1
    if y1 == y2:
        y2 += 1
    return RectangleFactory.create(Point(x1, y1), Point(x2, y2))


def on_boundary(r: Rectangle, p: Point) -> bool:
    on_vertical = p.x in (r.left, r.right) and r.bottom <= p.y <= r.top
    on_horizontal = p.y in (r.bottom, r.top) and r.left <= p.x <= r.right
    return on_vertical or on_horizontal


@given(rectangles(), rectangles())
def test_every_relation_is_symmetric(a, b):
    assert a.intersection(b) == b.intersection(a)
    assert a.adjacency(b) is b.adjacency(a)
    assert a.overlaps(b) is b.overlaps(a)


@given(rectangles(), rectangles())
def test_intersection_points_lie_on_both_boundaries(a, b):
    for point in a.intersection(b):
        assert on_boundary(a, point)
        assert on_boundary(b, point)


@given(rectangles(), rectangles())
def test_strict_containment_means_no_intersection_and_no_adjacency(a, b):
    if a.left < b.left and b.right < a.right and a.bottom < b.bottom and b.top < a.top:
        assert a.contains(b)
        assert a.intersection(b) == []
        assert a.adjacency(b) is Adjacency.NONE


@given(rectangles(), rectangles())
def test_containment_means_overlap_and_no_adjacency(a, b):
    if a.contains(b):
        assert a.overlaps(b)
        assert a.adjacency(b) is Adjacency.NONE
        if a.intersection(b):
            assert a.left == b.left or a.right == b.right or a.bottom == b.bottom or a.top == b.top


@given(rectangles(), rectangles())
def test_adjacent_rectangles_never_overlap(a, b):
    if a.adjacency(b) is not Adjacency.NONE:
        assert not a.overlaps(b)
        assert a.intersection(b) == []


@given(rectangles(), rectangles())
def test_overlapping_without_containment_means_intersection(a, b):
    if a.overlaps(b) and not a.contains(b) and not b.contains(a):
        assert a.intersection(b)


@given(rectangles())
def test_a_rectangle_against_itself(r):
    assert r.contains(r)
    assert r.adjacency(r) is Adjacency.NONE
    assert r.intersection(r) == sorted(r.corners)
