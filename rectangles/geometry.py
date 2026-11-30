from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum
from fractions import Fraction

Coordinate = int | float | Fraction


@dataclass(frozen=True, order=True)
class Point:
    """A position on the plane; points sort by x, then y."""

    x: Coordinate
    y: Coordinate

    def __post_init__(self) -> None:
        """Checks both coordinates are finite, before anything compares them."""
        self._check_finite("x", self.x)
        self._check_finite("y", self.y)

    @staticmethod
    def _check_finite(name: str, value: Coordinate) -> None:
        """Rejects inf and nan, which the type hints can't rule out."""
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError(f"{name} must be finite, got {value}")


@dataclass(frozen=True)
class Segment:
    """A side of a rectangle; start is its left or bottom end."""

    start: Point
    end: Point


class Adjacency(Enum):
    """How two rectangles that touch from outside share a side."""

    NONE = "none"
    PROPER = "proper"
    SUB_LINE = "sub-line"
    PARTIAL = "partial"


@dataclass(frozen=True)
class Rectangle:
    """An axis-aligned rectangle, stored as its bottom-left and top-right corners."""

    bottom_left: Point
    top_right: Point

    def __post_init__(self) -> None:
        """Rejects a rectangle with zero or negative width or height."""
        if not self.left < self.right:
            raise ValueError(f"width must be positive (left={self.left}, right={self.right})")
        if not self.bottom < self.top:
            raise ValueError(f"height must be positive (bottom={self.bottom}, top={self.top})")

    @property
    def left(self) -> Coordinate:
        """The x of the left side."""
        return self.bottom_left.x

    @property
    def bottom(self) -> Coordinate:
        """The y of the bottom side."""
        return self.bottom_left.y

    @property
    def right(self) -> Coordinate:
        """The x of the right side."""
        return self.top_right.x

    @property
    def top(self) -> Coordinate:
        """The y of the top side."""
        return self.top_right.y

    @property
    def corners(self) -> tuple[Point, Point, Point, Point]:
        """The four corners, counter-clockwise from the bottom-left."""
        return (
            self.bottom_left,
            Point(self.right, self.bottom),
            self.top_right,
            Point(self.left, self.top),
        )

    @property
    def horizontal_sides(self) -> tuple[Segment, Segment]:
        """The bottom and top sides, each running left to right."""
        bottom_left, bottom_right, top_right, top_left = self.corners
        return (Segment(bottom_left, bottom_right), Segment(top_left, top_right))

    @property
    def vertical_sides(self) -> tuple[Segment, Segment]:
        """The left and right sides, each running bottom to top."""
        bottom_left, bottom_right, top_right, top_left = self.corners
        return (Segment(bottom_left, top_left), Segment(bottom_right, top_right))

    def overlaps(self, other: Rectangle) -> bool:
        """True when the rectangles share some area; touching sides or corners don't count."""
        return (
            self.left < other.right
            and other.left < self.right
            and self.bottom < other.top
            and other.bottom < self.top
        )

    def intersection(self, other: Rectangle) -> list[Point]:
        """The sorted points where the sides meet, or [] when the rectangles don't overlap."""
        if not self.overlaps(other):
            return []
        points: set[Point] = set()
        # Check A's horizontal sides against B's vertical sides, then the reverse.
        for first, second in ((self, other), (other, self)):
            for horizontal in first.horizontal_sides:
                for vertical in second.vertical_sides:
                    point = self._perpendicular_intersection(horizontal, vertical)
                    if point is not None:
                        points.add(point)
        return sorted(points)

    def contains(self, other: Rectangle) -> bool:
        """True when other lies inside this rectangle, including shared boundaries."""
        return (
            self.left <= other.left
            and other.right <= self.right
            and self.bottom <= other.bottom
            and other.top <= self.top
        )

    def adjacency(self, other: Rectangle) -> Adjacency:
        """Classifies outside contact; a shared corner counts as partial adjacency."""
        left, right = self.vertical_sides
        other_left, other_right = other.vertical_sides
        bottom, top = self.horizontal_sides
        other_bottom, other_top = other.horizontal_sides
        if self.right == other.left:
            return self._adjacent_classification(right, other_left)
        if other.right == self.left:
            return self._adjacent_classification(left, other_right)
        if self.top == other.bottom:
            return self._adjacent_classification(top, other_bottom)
        if other.top == self.bottom:
            return self._adjacent_classification(bottom, other_top)
        return Adjacency.NONE

    @staticmethod
    def _perpendicular_intersection(horizontal: Segment, vertical: Segment) -> Point | None:
        """For perpendicular sides, finds the point where they intersect."""
        x = vertical.start.x
        y = horizontal.start.y
        if horizontal.start.x <= x <= horizontal.end.x and vertical.start.y <= y <= vertical.end.y:
            return Point(x, y)
        return None

    @staticmethod
    def _adjacent_classification(side: Segment, other_side: Segment) -> Adjacency:
        """Compares two sides on one line; Points sort by x then y, so they compare along it."""
        if side == other_side:
            return Adjacency.PROPER
        overlap_start = max(side.start, other_side.start)
        overlap_end = min(side.end, other_side.end)
        if overlap_start > overlap_end:
            return Adjacency.NONE

        # The sides meet only at an endpoint.
        if overlap_start == overlap_end:
            return Adjacency.PARTIAL

        # This whole side fits inside the other side.
        side_inside = other_side.start <= side.start and side.end <= other_side.end
        if side_inside:
            return Adjacency.SUB_LINE

        # The other whole side fits inside this side.
        other_inside = side.start <= other_side.start and other_side.end <= side.end
        if other_inside:
            return Adjacency.SUB_LINE

        # Each side extends beyond the other.
        return Adjacency.PARTIAL


class RectangleFactory:
    """Builds rectangles from corners given in any order."""

    @classmethod
    def create(cls, corner: Point, opposite: Point) -> Rectangle:
        """Creates the rectangle from any two opposite corners, in any order."""
        left, right = sorted((corner.x, opposite.x))
        bottom, top = sorted((corner.y, opposite.y))
        return Rectangle(Point(left, bottom), Point(right, top))
