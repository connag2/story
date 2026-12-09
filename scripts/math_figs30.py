# 미적분 30 「그래프 보고 풀기」 그림 — 공부방이 직접 그린 SVG (python3 scripts/math_figs30.py → assets/math/g30-*.svg)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgplot import Plot

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "math")


def save(P, n):
    os.makedirs(OUT, exist_ok=True)
    P.save(os.path.join(OUT, n))


fA = lambda x: (x + 2) * (x - 1) * (x - 3) / 2
fB = lambda x: (x + 1) * (x - 2) ** 2
vC = [(0, 0), (2, 4), (5, 4), (9, -4)]
fD = lambda x: x * x - 4 * x + 3
fF = lambda x: x ** 3 - 3 * x
fG = [(0, 2), (2, 0), (4, -2), (5, -2)]
fJ = lambda x: -x ** 3 + 3 * x ** 2


def draw():
    P = Plot(-3, 4.3, -4, 6, ticks_x=[(-2, "−2"), (1, "1"), (3, "3")])
    P.curve(fA, -2.6, 3.9, label="y=f'(x)", at=3.6)
    for r in (-2, 1, 3): P.dot(r, 0)
    save(P, "g30-a.svg")

    P = Plot(-2, 3.6, -3, 5, ticks_x=[(-1, "−1"), (2, "2")])
    P.curve(fB, -1.7, 3.2, label="y=f'(x)", at=2.95)
    P.dot(-1, 0); P.dot(2, 0)
    save(P, "g30-b.svg")

    P = Plot(0, 10, -5, 5.5, ticks_x=[(2, "2"), (5, "5"), (7, "7"), (9, "9")], ticks_y=[(4, "4"), (-4, "−4 ")], xlab="t", ylab="v")
    P.poly(vC)
    P.dash(2, 0, 2, 4); P.dash(5, 0, 5, 4); P.dash(0, 4, 2, 4); P.dash(9, 0, 9, -4)
    P.text(8.6, -3, "v(t)", cls="lb i c1t")
    save(P, "g30-c.svg")

    P = Plot(-0.8, 4.2, -1.6, 3.6, ticks_x=[(1, "1"), (3, "3")], ticks_y=[(3, "3")])
    P.fill(fD, lambda x: 0, 0, 1, cls="f1"); P.fill(lambda x: 0, fD, 1, 3, cls="f2")
    P.curve(fD, -0.4, 4, label="y=x²−4x+3", at=3.7)
    save(P, "g30-d.svg")

    P = Plot(-2, 3, -1, 5, ticks_x=[(-1, "−1"), (2, "2")], ticks_y=[(4, "4")])
    P.fill(lambda x: x + 2, lambda x: x * x, -1, 2, cls="f2")
    P.curve(lambda x: x * x, -1.9, 2.15, label="y=x²", at=-1.7)
    P.curve(lambda x: x + 2, -2, 2.8, cls="c2", label="y=x+2", at=2.6)
    P.dot(-1, 1); P.dot(2, 4)
    save(P, "g30-e.svg")

    P = Plot(-2.6, 2.8, -3.2, 3.2, ticks_x=[(-1, "−1"), (1, "1")], ticks_y=[(2, "2"), (-2, "−2 ")])
    P.curve(fF, -2.3, 2.3, label="y=x³−3x", at=2.05)
    P.dash(-2.6, 2, -1, 2); P.dash(1, -2, 2.8, -2); P.dash(-1, 0, -1, 2); P.dash(1, 0, 1, -2)
    P.curve(lambda x: 0.8, -2.6, 2.8, cls="c2", label="y=k", at=2.5)
    save(P, "g30-f.svg")

    P = Plot(0, 6, -3, 3, ticks_x=[(2, "2"), (4, "4"), (5, "5")], ticks_y=[(2, "2"), (-2, "−2 ")], xlab="t", ylab="y")
    P.poly(fG)
    P.dash(4, 0, 4, -2); P.dash(5, 0, 5, -2)
    P.text(5.3, -2, "y=f(t)", dy=-8, cls="lb i c1t r")
    save(P, "g30-g.svg")

    P = Plot(-1.2, 3.6, -3, 5, ticks_x=[(1, "1"), (3, "3")], ticks_y=[(2, "2")])
    P.curve(fJ, -1, 3.3, label="y=f(x)", at=3.15)
    P.curve(lambda x: 3 * (x - 1) + 2, -0.5, 2.6, cls="c2")
    P.dot(1, 2)
    save(P, "g30-j.svg")


if __name__ == "__main__":
    draw(); print("ok")
