"""Replays every scenario drawn in the brief's appendices: python -m rectangles.demo"""

from .cli import describe, parse_rectangle, plot

# A few scenarios are shifted into negative coordinates. Shifting both rectangles
# by the same amount changes no answer, only where the drawing sits on the axes.
SCENARIOS = [
    ("Appendix 1: intersection", "-3,-1 3,2", "0,-3 2,0"),
    ("Appendix 1: no intersection", "0,0 3,2", "4,0 7,2"),
    ("Appendix 2: containment", "-6,-4 0,0", "-4,-2 -2,-1"),
    ("Appendix 2: no containment", "0,0 4,3", "5,1 7,2"),
    ("Appendix 2: intersection, no containment", "0,0 4,3", "3,1 5,2"),
    ("Appendix 3: adjacent (sub-line)", "0,0 4,4", "4,2 7,3"),
    ("Appendix 3: adjacent (proper)", "-4,-2 0,2", "0,-2 2,2"),
    ("Appendix 3: adjacent (partial)", "0,0 4,3", "4,2 6,5"),
    ("Appendix 3: adjacent (partial one corner)", "-4,-3 0,0", "0,0 2,2"),
    ("Appendix 3: not adjacent", "0,0 4,4", "5,1 7,2"),
    ("Appendix 4: Identical", "0,0 4,4", "0,0 4,4"),
]


def main() -> int:
    """Prints each scenario's answers and drawing."""
    for label, a_text, b_text in SCENARIOS:
        a, b = parse_rectangle(a_text), parse_rectangle(b_text)
        print(f"{label}\n{describe(a, b)}\n\n{plot(a, b)}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
