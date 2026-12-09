# 기하 19 「이차곡선 그림 문제」 그림 — 공부방이 직접 그린 SVG (python3 scripts/geo_figs19.py → assets/geometry/g19-*.svg)
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgplot import Plot

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "geometry")


def save(P, n):
    os.makedirs(OUT, exist_ok=True)
    P.save(os.path.join(OUT, n))


def ellipse(P, a, b, cls="c1"):
    P.poly([(a * math.cos(2 * math.pi * i / 200), b * math.sin(2 * math.pi * i / 200)) for i in range(201)], cls)


def hyper(P, a, b, tmax=1.6, cls="c1"):
    for s in (1, -1):
        P.poly([(s * a * math.cosh(t), b * math.sinh(t)) for t in [-tmax + 2 * tmax * i / 120 for i in range(121)]], cls)


def lab(P, x, y, s, dx=6, dy=-6):
    P.dot(x, y); P.text(x, y, s, dx=dx, dy=dy, cls="lb b")


def draw():
    # 1 타원 x²/25+y²/9=1, 초점 (±4,0), 점 P
    P = Plot(-6.5, 6.5, -4.5, 4.5); ellipse(P, 5, 3)
    px, py = 2.5, 3 * math.sqrt(1 - 0.25)
    P.poly([(-4, 0), (px, py), (4, 0)], "c2")
    lab(P, 4, 0, "F", 4, 15); lab(P, -4, 0, "F'", -14, 15); lab(P, px, py, "P", 4, -6)
    save(P, "g19-1.svg")
    # 2 포물선 y²=8x, 준선 x=-2, PF=5 → P(3, √24)
    P = Plot(-3.5, 6, -6, 6)
    P.poly([(t * t / 8, t) for t in [-6.5 + 13 * i / 120 for i in range(121)]])
    P.poly([(-2, -5.8), (-2, 5.8)], "c2"); P.text(-2, 5.4, "x=−2", dx=-4, cls="lb r i")
    py = math.sqrt(24)
    P.poly([(-2, py), (3, py), (2, 0)], "c3")
    lab(P, 2, 0, "F", 4, 15); lab(P, 3, py, "P", 6, 4); P.dot(-2, py); P.text(-2, py, "H", dx=-14, dy=4, cls="lb b")
    save(P, "g19-2.svg")
    # 3 쌍곡선 x²/16−y²/9=1 + 점근선
    P = Plot(-9, 9, -6, 6); hyper(P, 4, 3, 1.7)
    P.poly([(-8.5, -8.5 * 0.75), (8.5, 8.5 * 0.75)], "c2"); P.poly([(-8.5, 8.5 * 0.75), (8.5, -8.5 * 0.75)], "c2")
    P.dot(4, 0); P.dot(-4, 0); P.text(4, 0, "4", dx=4, dy=15, cls="lb"); P.text(-4, 0, "−4", dx=-18, dy=15, cls="lb")
    save(P, "g19-3.svg")
    # 4 세로 타원 x²/9+y²/25=1, 초점 (0,±4)
    P = Plot(-4.5, 4.5, -6.2, 6.2, w=240, h=320); ellipse(P, 3, 5)
    lab(P, 0, 4, "F", 6, 4); lab(P, 0, -4, "F'", 6, 4)
    save(P, "g19-4.svg")
    # 5 타원 x²/25+y²/9=1 에서 ∠F'PF = 90°
    P = Plot(-6.5, 6.5, -4.5, 4.5); ellipse(P, 5, 3)
    px = math.sqrt(175) / 4; py = math.sqrt(16 - px * px)
    P.poly([(-4, 0), (px, py), (4, 0), (-4, 0)], "c2")
    lab(P, 4, 0, "F", 4, 15); lab(P, -4, 0, "F'", -14, 15); lab(P, px, py, "P", 4, -6)
    save(P, "g19-5.svg")
    # 6 쌍곡선 x²/9−y²/16=1, 오른쪽 가지 위의 P
    P = Plot(-9, 9, -7, 7); hyper(P, 3, 4, 1.6)
    # PF = ex − a = 4 (e = 5/3) → x = 4.2
    px = 4.2; py = 4 * math.sqrt(px * px / 9 - 1)
    P.poly([(-5, 0), (px, py), (5, 0)], "c2")
    lab(P, 5, 0, "F", 4, 15); lab(P, -5, 0, "F'", -14, 15); lab(P, px, py, "P", 6, 4)
    save(P, "g19-6.svg")
    # 7 포물선 y²=8x 의 초점을 지나고 축에 수직인 현
    P = Plot(-2, 7, -6, 6)
    P.poly([(t * t / 8, t) for t in [-6.5 + 13 * i / 120 for i in range(121)]])
    P.poly([(2, -4), (2, 4)], "c2"); lab(P, 2, 4, "A", 6, -4); lab(P, 2, -4, "B", 6, 12); lab(P, 2, 0, "F", 6, 15)
    save(P, "g19-7.svg")
    # 8 포물선 y²=4x 위의 P(1,2) 접선 → x축과 T(−1,0)
    P = Plot(-2.5, 5, -4, 4.5)
    P.poly([(t * t / 4, t) for t in [-4 + 8 * i / 120 for i in range(121)]])
    P.poly([(-2.3, -1.3), (3.2, 4.2)], "c2")
    P.poly([(-1, 0), (1, 2), (1, 0)], "c3")
    lab(P, 1, 2, "P", 6, 4); lab(P, 1, 0, "F", 6, 15); lab(P, -1, 0, "T", -12, 15)
    save(P, "g19-8.svg")


if __name__ == "__main__":
    draw(); print("ok")
