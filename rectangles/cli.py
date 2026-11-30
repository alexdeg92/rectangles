import argparse
import math
from fractions import Fraction

from .geometry import Adjacency, Point, Rectangle, RectangleFactory


def parse_rectangle(text: str) -> Rectangle:
    """Reads two opposite corners written as "x,y x,y", in any order."""
    try:
        (x1, y1), (x2, y2) = (corner.strip("()").split(",") for corner in text.split())
        corner, opposite = Point(Fraction(x1), Fraction(y1)), Point(Fraction(x2), Fraction(y2))
    except (ValueError, ZeroDivisionError):
        raise argparse.ArgumentTypeError(f"expected x,y x,y but got {text!r}") from None
    try:
        return RectangleFactory.create(corner, opposite)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"{text!r}: {error}") from None


def _point(p: Point) -> str:
    """Formats a point as (x, y), with fractions printed exactly."""
    return f"({p.x}, {p.y})"


def _rectangle(r: Rectangle) -> str:
    """Formats a rectangle as its bottom-left and top-right corners."""
    return f"{_point(r.bottom_left)} to {_point(r.top_right)}"


def describe(a: Rectangle, b: Rectangle) -> str:
    """The three answers for a pair of rectangles, one per line."""
    points = a.intersection(b)
    intersection = f"yes, at {', '.join(_point(p) for p in points)}" if points else "no"

    if a == b:
        containment = "A contains B and B contains A (identical)"
    elif a.contains(b):
        containment = "A contains B"
    elif b.contains(a):
        containment = "B contains A"
    else:
        containment = "no"

    kind = a.adjacency(b)
    adjacency = "no" if kind is Adjacency.NONE else kind.value
    return "\n".join(
        [
            f"A: {_rectangle(a)}",
            f"B: {_rectangle(b)}",
            f"  Intersection: {intersection}",
            f"  Containment:  {containment}",
            f"  Adjacency:    {adjacency}",
        ]
    )


def plot(a: Rectangle, b: Rectangle) -> str:
    """Draws one combined grid, with extra spacing between y-axis rows."""
    left, right = math.floor(min(a.left, b.left)) - 1, math.ceil(max(a.right, b.right)) + 1
    bottom, top = math.floor(min(a.bottom, b.bottom)) - 1, math.ceil(max(a.top, b.top)) + 1
    if right - left > 30 or top - bottom > 20:
        return "(too big to draw)"
    rows = []
    for y in range(top - 1, bottom - 1, -1):
        cells = ""
        for x in range(left, right):
            in_a, in_b = (r.left < x + 0.5 < r.right and r.bottom < y + 0.5 < r.top for r in (a, b))
            cells += "###" if in_a and in_b else "AAA" if in_a else "BBB" if in_b else " . "
        rows.append(f"{y:>4}   {cells}")
    rows.append("       " + "".join(f"{x:<3}" for x in range(left, right)))
    return "\n\n".join(rows)


def build_parser() -> argparse.ArgumentParser:
    """The command line: two rectangles and an optional --plot."""
    parser = argparse.ArgumentParser(
        prog="rectangles",
        description="Intersection, containment and adjacency of two axis-aligned rectangles.",
    )
    parser.add_argument("a", type=parse_rectangle, help='rectangle A as two corners, "x,y x,y"')
    parser.add_argument("b", type=parse_rectangle, help='rectangle B as two corners, "x,y x,y"')
    parser.add_argument("--plot", action="store_true", help="draw both rectangles on a grid")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Prints the three answers for two rectangles, and a drawing with --plot."""
    args = build_parser().parse_args(argv)
    print(describe(args.a, args.b))
    if args.plot:
        print(f"\n{plot(args.a, args.b)}")
    return 0
