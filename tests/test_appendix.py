from rectangles import Adjacency, Point, Rectangle

R, P = Rectangle, Point


def test_appendix1_intersection():
    a, b = R(P(0, 2), P(6, 5)), R(P(3, 0), P(5, 3))
    assert a.intersection(b) == [Point(3, 2), Point(5, 2)]


def test_appendix1_no_intersection():
    a, b = R(P(0, 0), P(3, 2)), R(P(4, 0), P(7, 2))
    assert a.intersection(b) == []


def test_appendix2_containment():
    big, small = R(P(0, 0), P(6, 4)), R(P(2, 2), P(4, 3))
    assert big.contains(small)
    assert big.intersection(small) == []


def test_appendix2_no_containment():
    big, small = R(P(0, 0), P(4, 3)), R(P(5, 1), P(7, 2))
    assert not big.contains(small)
    assert not small.contains(big)
    assert big.intersection(small) == []


def test_appendix2_intersection_no_containment():
    big, small = R(P(0, 0), P(4, 3)), R(P(3, 1), P(5, 2))
    assert big.intersection(small) == [Point(4, 1), Point(4, 2)]
    assert not big.contains(small)
    assert not small.contains(big)


def test_appendix3_subline():
    assert R(P(0, 0), P(4, 4)).adjacency(R(P(4, 2), P(7, 3))) is Adjacency.SUB_LINE


def test_appendix3_proper():
    assert R(P(0, 0), P(4, 4)).adjacency(R(P(4, 0), P(6, 4))) is Adjacency.PROPER


def test_appendix3_partial():
    assert R(P(0, 0), P(4, 3)).adjacency(R(P(4, 2), P(6, 5))) is Adjacency.PARTIAL


def test_appendix3_not_adjacent():
    assert R(P(0, 0), P(4, 4)).adjacency(R(P(5, 1), P(7, 2))) is Adjacency.NONE
