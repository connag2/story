# 미적분 교과서 문제 그림 — 공부방이 직접 다시 그린 SVG (assets/math/tb-*.svg)
# 사용법: python3 scripts/math_figs.py   (gen-math-2.py 가 부를 때도 자동으로 다시 그려요)
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgplot import Plot

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "math")


def F(name):
    return os.path.join(OUT, name)


# Ⅱ 대단원 05 — 평균값 정리 c 개수 (교과서 그림 모양을 따라 만든 함수)
def mvt_f(x):
    return 0.35 * x + 1.5 * math.exp(-(x - 1.1)**2 / 0.35) + 0.45 * math.exp(-(x + 0.5)**2 / 0.1) - 1.5 * math.exp(-(x - 2.9)**2 / 0.35)


MVT_A, MVT_B = -1.4, 4.2


def mvt_count():
    m = (mvt_f(MVT_B) - mvt_f(MVT_A)) / (MVT_B - MVT_A)
    h = 1e-5
    d = lambda x: (mvt_f(x + h) - mvt_f(x - h)) / 2 / h - m
    N = 20000
    xs = [MVT_A + (MVT_B - MVT_A) * i / N for i in range(N + 1)]
    return sum(1 for i in range(N) if d(xs[i]) * d(xs[i + 1]) < 0)


def draw_all():
    os.makedirs(OUT, exist_ok=True)
    # TB2-05
    P = Plot(-1.8, 4.8, -1.2, 2.4)
    P.curve(mvt_f, MVT_A - 0.15, MVT_B + 0.15, label="y=f(x)", at=4.0)
    P.dot(MVT_A, mvt_f(MVT_A)); P.dot(MVT_B, mvt_f(MVT_B))
    P.dash(MVT_A, mvt_f(MVT_A), MVT_B, mvt_f(MVT_B))
    P.dash(MVT_A, 0, MVT_A, mvt_f(MVT_A)); P.dash(MVT_B, 0, MVT_B, mvt_f(MVT_B))
    P.text(MVT_A, 0, "a", dy=-6, cls="lb c i"); P.text(MVT_B, 0, "b", dy=15, cls="lb c i")
    P.save(F("tb2-05.svg"))
    # TB2-06  f'(x) = -(x+1)(x-4)^2 / 10
    P = Plot(-2.2, 5.6, -3.4, 2.6, ticks_x=[(-1, "−1"), 4])
    P.curve(lambda x: -(x + 1) * (x - 4)**2 / 10, -2.0, 5.4, label="y=f′(x)", at=5.2)
    P.save(F("tb2-06.svg"))
    # TB1-07  f'(x) = -3x(x-2)
    P = Plot(-0.9, 3.0, -3.5, 4.0, ticks_x=[2])
    P.curve(lambda x: -3 * x * (x - 2), -0.6, 2.6, label="y=f′(x)", at=1.0)
    P.save(F("tb1-07.svg"))
    # TB6-06  y=x^2, y=ax^2 (a=4), y=1
    P = Plot(-0.3, 1.5, -0.25, 1.6, ticks_y=[1])
    P.fill(lambda x: 1, lambda x: min(1, 4 * x * x), 0, 0.5, "f3")
    P.fill(lambda x: min(1, 4 * x * x), lambda x: x * x, 0, 1, "f2")
    P.curve(lambda x: x * x, 0, 1.25, label="y=x²", at=1.2)
    P.curve(lambda x: 4 * x * x, 0, 0.62, cls="c2", label="y=ax²", at=0.6)
    P.curve(lambda x: 1, 0, 1.45, cls="c3"); P.text(1.38, 1, "y=1", dy=-6, cls="lb i c3t")
    P.save(F("tb6-06.svg"))
    # TB6-08  v(t) 꺾은선, k 는 문제에서 구함 (그림엔 k 로 표시)
    k = -3
    P = Plot(-0.5, 6.0, -3.6, 2.6, ticks_x=[1, 2, 3, 4, 5], ticks_y=[2, (-1, "−1"), (-2, "−2")], xlab="t", ylab="v(t)")
    P.poly([(0, 0), (1, 2), (2, 0), (3, -2), (4, -1), (5, k)])
    P.dash(0, k, 5, k); P.text(0, k, "k", dx=-8, dy=4, cls="lb r i")
    P.dash(3, -2, 0, -2); P.dash(4, -1, 0, -1); P.dash(5, 0, 5, k); P.dash(1, 0, 1, 2); P.dash(0, 2, 1, 2)
    P.save(F("tb6-08.svg"))
    # TB5-06  y=x^2-2x, y=ax  ((a+2)^3=16)
    a6 = 16 ** (1 / 3) - 2
    r = a6 + 2
    P = Plot(-0.8, 3.2, -1.4, 2.4, ticks_x=[2])
    P.fill(lambda x: a6 * x, lambda x: x * x - 2 * x, 0, r, "f1")
    P.curve(lambda x: x * x - 2 * x, -0.6, 3.1, label="y=x²−2x", at=2.75)
    P.curve(lambda x: a6 * x, -0.7, 3.1, cls="c2", label="y=ax", at=3.0)
    P.save(F("tb5-06.svg"))
    # TB5-07  y=x^2-4x+2, y=|x-2|
    P = Plot(-1.0, 5.2, -2.6, 4.4, ticks_x=[2, 4], ticks_y=[2, (-2, "−2")])
    P.fill(lambda x: abs(x - 2), lambda x: x * x - 4 * x + 2, 0, 4, "f2")
    P.curve(lambda x: x * x - 4 * x + 2, -0.4, 4.4, label="y=x²−4x+2", at=4.3)
    P.curve(lambda x: abs(x - 2), -0.9, 5.1, cls="c2", label="y=|x−2|", at=0.1)
    P.dash(0, 2, 4, 2); P.dash(4, 0, 4, 2)
    P.save(F("tb5-07.svg"))
    # TB5-08  두 곡선이 x=0,4,7,9 에서 만남 (A: f 위, B: g 위, C: f 위) — 모양만 나타낸 그림
    base = lambda x: 1.3 + 0.12 * x

    def dlt(x):
        if x < 0:
            return -0.8 * math.sin(math.pi * -x / 4)
        if x <= 4:
            return 1.5 * math.sin(math.pi * x / 4)
        if x <= 7:
            return -1.1 * math.sin(math.pi * (x - 4) / 3)
        if x <= 9:
            return 0.8 * math.sin(math.pi * (x - 7) / 2)
        return -0.9 * (x - 9)
    f = lambda x: base(x) + dlt(x) / 2
    g = lambda x: base(x) - dlt(x) / 2
    P = Plot(-0.6, 10.2, -0.4, 4.2, ticks_x=[4, 7, 9])
    P.fill(f, g, 0, 4, "f1", "A"); P.fill(g, f, 4, 7, "f2", "B"); P.fill(f, g, 7, 9, "f1", "C")
    P.curve(f, -0.3, 10.0, label="y=f(x)", at=9.95)
    P.curve(g, -0.3, 10.0, cls="c2", label="y=g(x)", at=-0.2)
    P.save(F("tb5-08.svg"))
    # TB5-09  f=(x-2)^2 (x>=2), g=2+√x
    P = Plot(-0.6, 5.4, -0.6, 5.2, ticks_x=[2, 4], ticks_y=[2, 4])
    P.fill(lambda x: 2 + math.sqrt(max(x, 0)), lambda x: (x - 2)**2 if x >= 2 else 0, 0, 4, "f1")
    P.curve(lambda x: (x - 2)**2, 2, 4.3, label="y=f(x)", at=4.2)
    P.curve(lambda x: 2 + math.sqrt(max(x, 0)), 0, 5.3, cls="c3", label="y=g(x)", at=5.0)
    P.curve(lambda x: x, 0, 4.9, cls="ds")
    P.save(F("tb5-09.svg"))
    # TB5-12  y = x^2-6x+k (k=6) — A, B
    k = 6
    al, be = 3 - math.sqrt(3), 3 + math.sqrt(3)
    P = Plot(-0.8, 6.6, -3.8, 7.4, ticks_y=[(6, "k")])
    P.fill(lambda x: x * x - 6 * x + k, lambda x: 0, 0, al, "f2", None)
    P.fill(lambda x: 0, lambda x: x * x - 6 * x + k, al, be, "f3", None)
    P.text(0.45, 1.0, "A", cls="lb c b"); P.text(3, -1.6, "B", cls="lb c b")
    P.curve(lambda x: x * x - 6 * x + k, -0.4, 6.4, label="y=x²−6x+k", at=5.6)
    P.save(F("tb5-12.svg"))
    # TB8-05  y=-x^2+4x, y=ax (a=2)
    P = Plot(-0.8, 5.0, -2.0, 5.0, ticks_x=[4])
    P.fill(lambda x: -x * x + 4 * x, lambda x: 2 * x, 0, 2, "f3")
    P.curve(lambda x: -x * x + 4 * x, -0.4, 4.5, label="y=−x²+4x", at=4.3)
    P.curve(lambda x: 2 * x, -0.7, 2.45, cls="c2", label="y=ax", at=2.35)
    P.save(F("tb8-05.svg"))
    # TB8-07  두 곡선이 x=-2, 0, 1 에서 만남 (-2~0 f 위, 0~1 g 위) — 모양만 나타낸 그림
    base = lambda x: 1.0 + 0.1 * x
    dlt = lambda x: 1.2 * x * (x + 2) * (x - 1)
    f = lambda x: base(x) + dlt(x) / 2
    g = lambda x: base(x) - dlt(x) / 2
    P = Plot(-3.0, 2.2, -1.0, 3.2, ticks_x=[(-2, "−2"), 1])
    P.fill(f, g, -2, 0, "f2"); P.fill(g, f, 0, 1, "f2")
    P.curve(f, -2.7, 1.6, label="y=f(x)", at=1.45)
    P.curve(g, -2.7, 1.6, cls="c2", label="y=g(x)", at=-2.25)
    P.dash(-2, 0, -2, f(-2)); P.dash(1, 0, 1, f(1))
    P.save(F("tb8-07.svg"))
    # TB3-12 가로등과 그림자 (도형 그림)
    P = Plot(-0.5, 6.5, -0.4, 3.6, axes=False)
    P.poly([(-0.2, 0), (6.3, 0)], "ax")
    P.poly([(0, 0), (0, 3)], "c3"); P.dot(0, 3); P.text(0, 1.5, "3 m", dx=-8, cls="lb r")
    P.poly([(2.5, 0), (2.5, 1.6)], "c2"); P.text(2.5, 0.8, "1.6 m", dx=6)
    P.poly([(0, 3), (2.5 * 3 / 1.4, 0)], "ds")
    P.poly([(2.5, 0), (2.5 * 3 / 1.4, 0)], "c1"); P.text(2.5 + (2.5 * 3 / 1.4 - 2.5) / 2, 0, "그림자", dy=16, cls="lb c")
    P.text(1.25, 0, "1.4 m/s →", dy=16, cls="lb c")
    P.save(F("tb3-12.svg"))
    # TB2-14 반구 그릇
    P = Plot(-12, 12, -11.5, 3.0, axes=False)
    P.curve(lambda x: -math.sqrt(max(0, 100 - x * x)), -10, 10, cls="c2")
    P.poly([(-10, 0), (10, 0)], "ds")
    w = math.sqrt(100 - 25)
    P.fill(lambda x: -5, lambda x: -math.sqrt(max(0, 100 - x * x)), -w, w, "f2")
    P.poly([(0, 0), (w, -5)], "c1"); P.text(w / 2, -2.5, "10", dx=6, cls="lb")
    P.poly([(-w, -5), (w, -5)], "c2"); P.text(-w, -5, "수면", dx=-4, dy=-4, cls="lb r")
    P.save(F("tb2-14.svg"))


if __name__ == "__main__":
    draw_all()
    print("그림", mvt_count())
