# Rectangles

A small Python library and command-line tool that answers three questions
about a pair of rectangles:

1. **Intersection**: do their sides cross, and at which points?
2. **Containment**: is one rectangle wholly inside the other?
3. **Adjacency**: do they share a side, and if so, is the sharing *proper*,
   *sub-line* or *partial*?

The runtime uses only the Python standard library.

## Quick start (Linux)

Requires Python 3.10 or newer and `make`. The Makefile uses the first Python
3.10+ it finds (`python3`, then `python3.14` down to `python3.10`), so it also
works on a Mac whose built-in `python3` is 3.9. To choose one yourself:
`make e2e PYTHON=/path/to/python3`.

```sh
make e2e        # creates .venv, installs dev tools, runs the tests
make demo        # runs every scenario drawn in the brief's appendices
make run A="0,0 4,4" B="2,2 6,6"   # answers plus a drawing
```

Or without `make`:

```sh
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
.venv/bin/python -m rectangles "0,0 4,4" "2,2 6,6"
```

The CLI also runs straight from a checkout with no install at all, because it
has no dependencies: `python3 -m rectangles.demo`.

Other targets: `make lint` (ruff, `black --check`, then `mypy`), `make format`
(`ruff format`, then black, rewrites the files), `make clean`.

## Using it

### Command line

A rectangle is two opposite corners `"x,y x,y"`, in any order. Brackets are
optional: `"(0,0) (4,4)"`.

```
$ python -m rectangles "0,0 4,4" "2,2 6,6"
A: (0, 0) to (4, 4)
B: (2, 2) to (6, 6)
  Intersection: yes, at (2, 4), (4, 2)
  Containment:  no
  Adjacency:    no

$ python -m rectangles "0,0 4,4" "4,0 6,4" --plot
A: (0, 0) to (4, 4)
B: (4, 0) to (6, 4)
  Intersection: no
  Containment:  no
  Adjacency:    proper

   4    .  .  .  .  .  .  .  .

   3    . AAAAAAAAAAAABBBBBB .

   2    . AAAAAAAAAAAABBBBBB .

   1    . AAAAAAAAAAAABBBBBB .

   0    . AAAAAAAAAAAABBBBBB .

  -1    .  .  .  .  .  .  .  .

       -1 0  1  2  3  4  5  6
```

`--plot` draws both rectangles on one grid, with a blank line between rows.
Each cell is a unit square, three characters wide, labelled by its bottom-left
corner: `AAA` or `BBB` when the square's centre is inside that rectangle,
`###` when it is inside both, ` . ` when it is inside neither. It is a sketch: a rectangle thinner than half a unit can miss
every centre, and grids over 30 by 20 units are not drawn.

Numbers can be integers, decimals (`1.5`) or fractions (`3/2`). They are
parsed exactly as `Fraction`, so `0.1` really means one tenth, and printed
exactly, so `1.5` comes back as `3/2`. Negative numbers need nothing special:
`python -m rectangles "-4,-4 -1,-1" "-2,-2 1,1"`.

`python -m rectangles.demo` runs the appendix scenarios plus corner-contact and identical cases, with
their drawings. A few are shifted below zero so the drawings show negative axes too.

### Library

```python
from rectangles import Point, RectangleFactory

a = RectangleFactory.create(Point(0, 0), Point(4, 4))
b = RectangleFactory.create(Point(7, 2), Point(4, 3))    # corners in any order

a.intersection(b)                                     # []
a.contains(b)                                         # False
a.adjacency(b)                                        # Adjacency.SUB_LINE
```

## Assumptions

- **Axis-aligned rectangles.** Every side is horizontal or vertical. This is
  what the brief's diagrams show, and it keeps every algorithm down to a few
  comparisons.
- **Positive size.** Width and height must be greater than zero. A
  rectangle with zero width is a line, and the questions stop making sense.
  `Rectangle` raises `ValueError` if this is broken.
- **Finite numbers.** Coordinates are typed `int | float | Fraction`, and
  `mypy --strict` checks that statically in `make lint`. The type hints can't
  rule out `inf` or `nan`, so `Point` checks that at runtime and raises
  `ValueError`.
  Types are not checked again at runtime. Python doesn't enforce type hints,
  so `Point("A", 0)` is accepted when the code runs, and `make lint` reports it
  instead: `Argument 1 to "Point" has incompatible type "str"`. The CLI can't
  hit this, because it parses every number with `Fraction`. A `bool` passes
  both checks, since `True` is the integer `1`.
- **The y axis points up.** "Bottom" is the smaller y. Nothing depends on
  this except the names.
- **Exact comparisons, no tolerance.** See "Numbers" below.

## Definitions

The brief leaves some edge cases open. These are the rules this code uses.
Each one is covered by tests.

In the sketches, `A` and `B` mark each rectangle's sides and `*` marks a
point that is reported.

### Intersection

Two rectangles intersect when they **overlap** (share some area) **and their
sides meet**. `a.intersection(b)` returns the sorted list of points where the
sides meet.

```
  +-------A-------+
  |               |
  |      +--------*-----+
  |      |        |     |
  +------*--------+     B
         |              |
         +--------------+
```

- **Strictly contained**: one rectangle floats inside the other and no sides
  touch. That is containment, not intersection: the result is empty.
- **Touching from the outside** (a shared side, or a single shared corner):
  the rectangles don't overlap, so this is not an intersection. Shared sides
  are reported by adjacency instead.
- **Sides lying on top of each other** while the rectangles overlap (for
  example, same height, shifted sideways): the shared part is a segment, not
  a point. We report its two ends, which is where the other rectangle's
  perpendicular sides land on it.
- **Inner rectangle touching the outer one from inside**: the rectangles
  overlap and the sides meet, so the touching points are reported.
- **Identical rectangles**: the four corners.

Why only horizontal-against-vertical pairs? With axis-aligned sides, two
parallel sides either miss each other, run along each other (a segment), or
meet end to end at a corner, and that corner is also on a perpendicular side.
So checking each horizontal side of one rectangle against each vertical side
of the other finds every single meeting point. That is 8 checks.

### Containment

`outer.contains(inner)` includes shared boundaries: every part of `inner`
must be inside or on the sides of `outer`. Touching a side or filling a
corner counts as containment; extending beyond any side does not.

A rectangle contains itself. For identical rectangles, the command line
reports both A contains B and B contains A. Containment and boundary
intersection can both be true when boundaries touch.

### Adjacency

Two rectangles are adjacent when they sit on **opposite sides of a common
line** and **share a segment or an endpoint**. Then the shared
sides are compared:

```
  PROPER              SUB_LINE              PARTIAL
  +----+----+         +----+                +----+----+
  |    |    |         |    +----+           |    |    |
  | A  | B  |         | A  | B  |           | A  | B  |
  |    |    |         |    +----+           +----+    |
  +----+----+         +----+                     +----+
  same side           one side inside       they overlap, but each
                      the other             sticks out past the other
```

`a.adjacency(b)` returns `Adjacency.PROPER`, `SUB_LINE`, `PARTIAL` or `NONE`.

- **Touching at a corner only** is `PARTIAL`, including a shared endpoint
  with no positive-length shared segment.
- **Overlapping rectangles** are never adjacent, even if a side of one lies
  on a side of the other (for example an inner rectangle resting against the
  outer one's wall). Adjacency is about rectangles that are next to each
  other, not on top of each other.
- **Sub-line works in both directions.** The brief says "a side of A ...
  contained on a side of B". We return `SUB_LINE` whether A's side is inside
  B's or the other way round, so the answer does not depend on argument
  order. A short side flush with one end of the long side is still
  `SUB_LINE`.
- **The most specific label wins.** Every proper share also fits the wording
  of sub-line and partial, and every sub-line share fits partial. We report
  `PROPER` first, then `SUB_LINE`, then `PARTIAL`.
- Rectangles that touch from the outside share at most one side: once A's
  right side lies on B's left side, their tops and bottoms can only meet at
  a corner. So there is always a single answer. (Rectangles that overlap can
  have several sides on top of each other, but they are never adjacent.)

### How the three relate

For any two rectangles, exactly one of these holds:

| situation                              | intersection | contains | adjacency   |
|----------------------------------------|--------------|----------|-------------|
| apart                                  | no           | no       | `NONE`      |
| touching at one corner                 | no           | no       | `PARTIAL`   |
| sharing a side from outside            | no           | no       | type        |
| one strictly inside the other          | no           | yes      | `NONE`      |
| contained with shared boundaries       | yes          | yes      | `NONE`      |
| identical                              | four corners | both ways| `NONE`      |
| overlapping, neither contains the other | yes          | no       | `NONE`      |

The property tests in `tests/test_properties.py` check this table on
thousands of random pairs.

## Numbers

Coordinates can be `int`, `float` or `fractions.Fraction`, mixed freely.

None of the algorithms compute new coordinates. They only compare the ones
you gave them, and every reported point is built from input coordinates. So
the answers are exact for the inputs: no epsilon and no rounding inside the
library.

The catch is floats that were rounded *before* they got here. `0.1 + 0.2` is
not `0.3` in binary floating point, so a rectangle whose right side is at
`0.1 + 0.2` and one whose left side is at `0.3` overlap by a sliver instead of
being adjacent. This
is deliberate: a hidden tolerance would make results depend on scale and
would quietly break transitivity. If your data has rounding noise, pass
`Fraction`s or round to a grid first. The CLI parses everything as
`Fraction` for this reason. A test documents the behaviour.

## Design

```
rectangles/
  geometry.py    Point, Segment, Adjacency, Rectangle and its relations
  cli.py         argparse front end: parse, call the relations, print, draw
  demo.py        the appendix scenarios: `python -m rectangles.demo`
  __main__.py    makes `python -m rectangles` work
tests/           pytest, one file per relation, plus CLI and property tests
```

- `Rectangle` is a frozen dataclass storing two `Point`s, `bottom_left` and
  `top_right`. `left`, `bottom`, `right` and `top` read the edges off them,
  so the relations compare edges. Build rectangles with
  `RectangleFactory.create`: it takes any two opposite corners, in any order,
  and normalises them. `Rectangle(...)` itself expects the bottom-left and
  top-right corners and rejects anything else.
- Types are checked statically by mypy; at runtime each class only checks what
  types can't express, in `__post_init__`: `Point` checks that both
  coordinates are finite, and `Rectangle` checks that its width
  and height are positive. The dataclass builds the object and `__post_init__`
  validates it straight away, so a bad value is caught before anything
  compares it, and the relations never see a bad rectangle.
- The relations are methods: `a.intersection(b)`, `a.contains(b)`,
  `a.adjacency(b)`, plus `a.overlaps(b)`, which intersection uses as its
  first step. They return new values and never change either rectangle.
- `Point` and `Segment` are frozen dataclasses too. Points sort by x then y
  (`order=True`), which gives intersection results a stable order for free.
- `Adjacency` is an `Enum`, so callers compare against named values rather
  than strings.
- The CLI holds no geometry. It parses text into rectangles, calls the
  methods and formats the answers.

### Complexity

Every operation is **O(1)**: a rectangle always has four sides, so each one
does a fixed number of coordinate comparisons.

- `overlaps`: 4 comparisons.
- `intersection`: an overlap check, then 8 horizontal-vs-vertical checks of
  4 comparisons each. The result never has more than 4 points, so sorting it
  is constant work too.
- `contains`: 4 comparisons.
- `adjacency`: at most 4 equality checks to find a shared line, then a few
  comparisons of two intervals.

## Tests

```sh
make e2e                      # runs the pytest suite
.venv/bin/pytest --cov        # 100% line and branch coverage
```

- `test_appendix.py` has one named test per appendix diagram
  (`test_appendix2_intersection_no_containment`, `test_appendix3_subline`, ...).
- Each relation also has a table of named cases, starting with every scenario
  from the appendices, then edge cases: identical rectangles, corner
  touches, collinear sides, inner rectangles touching the outer wall,
  negative coordinates, floats and fractions.
- Every case is also run with A and B swapped, to check symmetry.
- `test_geometry.py` covers construction: corner order, immutability, zero
  or negative size, and every bad value (wrong type, `inf`, `nan`) in both
  coordinates of a `Point`.
- The two helpers behind the relations, `_perpendicular_intersection` (where
  two sides cross) and `_adjacent_classification` (how two shared sides
  compare), have their own tables too.
- `test_properties.py` uses Hypothesis to check invariants on random small
  integer rectangles (where touching and shared sides happen often).
- `test_cli.py` covers parsing, exact output, errors and the drawing;
  `test_demo.py` covers the demo.

## Dependencies

- Runtime: Python 3.10+, standard library only.
- Development: `pytest`, `pytest-cov`, `hypothesis`, `ruff`, `black`, `mypy`.
  Installed into `.venv` by `make install` from `pyproject.toml`.

GitHub Actions runs `make e2e lint`, the demo and a negative-coordinate
`make run` on Ubuntu with Python 3.10, 3.11, 3.12, 3.13 and 3.14, on every
pull request and every push to `main`.

## Expansions beyond the brief

- Command-line tool with a `--plot` sketch, and a demo module that replays
  the appendix diagrams.
- Exact arithmetic with `Fraction` support and a documented stance on floats.
- `overlaps()` as a public method.
- Property-based tests for symmetry and the relationship table.

## Given more time

- **Report the shared segment** for adjacency, not just its type.
- **Many rectangles**: comparing every pair is O(n²); a sweep line would
  find the interesting pairs faster.
- **Rotated rectangles** would need general segment intersection, and a
  tolerance, since rotation brings in irrational coordinates.
