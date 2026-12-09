# 기하 20 「공간도형 그림 문제」 그림 — 공부방이 직접 그린 SVG (python3 scripts/geo_figs20.py → assets/geometry/g20-*.svg)
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgplot import Plot

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "geometry")
pr = lambda p: (p[0] + 0.55 * p[1], p[2] + 0.38 * p[1])


def save(P, n):
    os.makedirs(OUT, exist_ok=True)
    P.save(os.path.join(OUT, n))


def box(P, V, hidden, labels, offs):
    E = [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("E", "F"), ("F", "G"), ("G", "H"), ("H", "E"), ("A", "E"), ("B", "F"), ("C", "G"), ("D", "H")]
    for a, b in E:
        (x0, y0), (x1, y1) = pr(V[a]), pr(V[b])
        if hidden in (a, b):
            P.dash(x0, y0, x1, y1)
        else:
            P.poly([(x0, y0), (x1, y1)], "ax")
    for k in labels:
        x, y = pr(V[k]); dx, dy = offs[k]
        P.text(x, y, k, dx=dx, dy=dy, cls="lb b")


def cube(s=2):
    return {"A": (0, 0, 0), "B": (s, 0, 0), "C": (s, s, 0), "D": (0, s, 0), "E": (0, 0, s), "F": (s, 0, s), "G": (s, s, s), "H": (0, s, s)}


OFF = {"A": (-12, 12), "B": (4, 12), "C": (6, 4), "D": (-14, -4), "E": (-12, 0), "F": (4, 12), "G": (6, -2), "H": (-6, -6)}


def seg(P, V, a, b, cls="c1"):
    P.poly([pr(V[a]), pr(V[b])], cls)


def draw():
    V = cube()
    # 1 대각선 AG
    P = Plot(-0.6, 3.6, -0.6, 3.2, w=300, h=260, axes=False); box(P, V, "D", V.keys(), OFF); seg(P, V, "A", "G")
    save(P, "g20-1.svg")
    # 2 정삼각형 AFH
    P = Plot(-0.6, 3.6, -0.6, 3.2, w=300, h=260, axes=False); box(P, V, "D", V.keys(), OFF)
    seg(P, V, "A", "F"); seg(P, V, "F", "H"); seg(P, V, "H", "A")
    save(P, "g20-2.svg")
    # 3 삼각형 BDG 와 BD 중점 M (삼수선: GC ⊥ 밑면, CM ⊥ BD)
    P = Plot(-0.6, 3.6, -0.6, 3.2, w=300, h=260, axes=False); box(P, V, "D", V.keys(), OFF)
    M = (1, 1, 0); V2 = dict(V, M=M)
    (x0, y0), (x1, y1) = pr(V["B"]), pr(V["D"]); P.dash(x0, y0, x1, y1)
    seg(P, V, "G", "B", "c2"); seg(P, V, "G", "D", "c2")
    seg(P, V2, "G", "M"); seg(P, V2, "C", "M", "c3")
    x, y = pr(M); P.dot(x, y); P.text(x, y, "M", dx=-4, dy=14, cls="lb b")
    save(P, "g20-3.svg")
    # 4 직육면체 3×4×12
    W = {"A": (0, 0, 0), "B": (3, 0, 0), "C": (3, 4, 0), "D": (0, 4, 0), "E": (0, 0, 12), "F": (3, 0, 12), "G": (3, 4, 12), "H": (0, 4, 12)}
    P = Plot(-1.5, 6.5, -1, 14.5, w=220, h=330, axes=False); box(P, W, "D", W.keys(), OFF); seg(P, W, "A", "G")
    for (a, b, t, dx, dy) in [("A", "B", "3", 0, 14), ("B", "C", "4", 10, 6), ("B", "F", "12", 8, 0)]:
        (x0, y0), (x1, y1) = pr(W[a]), pr(W[b]); P.text((x0 + x1) / 2, (y0 + y1) / 2, t, dx=dx, dy=dy, cls="lb c")
    save(P, "g20-4.svg")
    # 5 정사면체 OABC (한 모서리 6), 밑면 무게중심 G
    T = {"A": (0, 0, 0), "B": (6, 0, 0), "C": (3, 3 * math.sqrt(3), 0)}
    Gc = (3, math.sqrt(3), 0); O = (3, math.sqrt(3), 2 * math.sqrt(6))
    T["O"] = O
    P = Plot(-1, 9, -1, 7.2, w=300, h=260, axes=False)
    for a, b in [("A", "B"), ("O", "A"), ("O", "B"), ("O", "C"), ("B", "C")]:
        P.poly([pr(T[a]), pr(T[b])], "ax")
    (x0, y0), (x1, y1) = pr(T["A"]), pr(T["C"]); P.dash(x0, y0, x1, y1)
    (x0, y0), (x1, y1) = pr(O), pr(Gc); P.dash(x0, y0, x1, y1)
    for k, (dx, dy) in {"A": (-12, 12), "B": (4, 12), "C": (6, 0), "O": (-4, -8)}.items():
        x, y = pr(T[k]); P.text(x, y, k, dx=dx, dy=dy, cls="lb b")
    x, y = pr(Gc); P.dot(x, y); P.text(x, y, "G", dx=4, dy=14, cls="lb b")
    save(P, "g20-5.svg")


if __name__ == "__main__":
    draw(); print("ok")
