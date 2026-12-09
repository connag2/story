# 역학 15 「그래프 해석」 그림 — 공부방이 직접 그린 SVG (python3 scripts/physics_figs.py)
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgplot import Plot

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "physics")
os.makedirs(OUT, exist_ok=True)


def save(P, name):
    P.save(os.path.join(OUT, name))


# F1 직사각형 순환 A(V0,2P0) → B(3V0,2P0) → C(3V0,P0) → D(V0,P0)
P = Plot(0, 4, 0, 3, ticks_x=[(1, "V₀"), (3, "3V₀")], ticks_y=[(1, "P₀"), (2, "2P₀")], xlab="V", ylab="P")
P.poly([(1, 2), (3, 2), (3, 1), (1, 1), (1, 2)])
for (vx, vy, s, dx, dy) in [(1, 2, "A", -14, -6), (3, 2, "B", 6, -6), (3, 1, "C", 6, 14), (1, 1, "D", -14, 14)]:
    P.dot(vx, vy); P.text(vx, vy, s, dx=dx, dy=dy, cls="lb b")
P.dash(0, 2, 1, 2); P.dash(0, 1, 1, 1); P.dash(1, 0, 1, 1); P.dash(3, 0, 3, 1)
save(P, "g15_cycle1.svg")

# F2 A(V0,4P0) 등온 → B(4V0,P0) 등압 → C(V0,P0) 등적 → A
P = Plot(0, 5, 0, 5, ticks_x=[(1, "V₀"), (4, "4V₀")], ticks_y=[(1, "P₀"), (4, "4P₀")], xlab="V", ylab="P")
P.curve(lambda v: 4 / v, 1, 4)
P.poly([(4, 1), (1, 1), (1, 4)])
for (vx, vy, s, dx, dy) in [(1, 4, "A", -14, -4), (4, 1, "B", 6, -6), (1, 1, "C", -14, 14)]:
    P.dot(vx, vy); P.text(vx, vy, s, dx=dx, dy=dy, cls="lb b")
P.dash(0, 4, 1, 4); P.dash(4, 0, 4, 1)
save(P, "g15_cycle2.svg")

# F3 어느 순간의 파동 y = 2 sin(2πx/4), x: 0~8 m
P = Plot(0, 8.6, -3, 3, ticks_x=[(2, "2"), (4, "4"), (6, "6"), (8, "8")], ticks_y=[(2, "2"), (-2, "−2")], xlab="x", ylab="y")
P.curve(lambda v: 2 * math.sin(2 * math.pi * v / 4), 0, 8)
P.text(7.2, 2.6, "진행 방향 →", cls="lb c")
save(P, "g15_wave.svg")

# F4 단진동 변위-시간 x = 0.1 cos(πt)
P = Plot(0, 4.4, -0.15, 0.15, ticks_x=[(0.5, "0.5"), (1, "1"), (2, "2"), (3, "3"), (4, "4")], ticks_y=[(0.1, "0.1")], xlab="t", ylab="x")
P.curve(lambda t: 0.1 * math.cos(math.pi * t), 0, 4)
save(P, "g15_shm.svg")

# F5 양 끝 고정 줄의 정상파 (배 3개), 길이 1.2 m
P = Plot(0, 1.32, -1.5, 1.5, ticks_x=[(0.4, "0.4"), (0.8, "0.8"), (1.2, "1.2")], ticks_y=[], xlab="x", ylab="y")
P.curve(lambda v: math.sin(3 * math.pi * v / 1.2), 0, 1.2)
P.curve(lambda v: -math.sin(3 * math.pi * v / 1.2), 0, 1.2, cls="c2")
P.dot(0, 0); P.dot(1.2, 0)
save(P, "g15_standing.svg")

# F6 온도-시간: A 80→40, B 20→40
P = Plot(0, 10, 0, 90, ticks_x=[(6, "t₀")], ticks_y=[(20, "20"), (40, "40"), (80, "80")], xlab="t", ylab="온도(°C)")
P.curve(lambda t: 40 + 40 * math.exp(-t / 1.6) if t < 6 else 40 + 40 * math.exp(-6 / 1.6), 0, 10, label="A", at=1.2)
P.curve(lambda t: 40 - 20 * math.exp(-t / 1.6) if t < 6 else 40 - 20 * math.exp(-6 / 1.6), 0, 10, cls="c2", label="B", at=1.2)
P.dash(0, 40, 10, 40)
save(P, "g15_heat.svg")

# F7 관찰자가 들은 진동수-시간 (t0 에 음원이 지나감)
P = Plot(0, 10, 0, 6, ticks_x=[(5, "t₀")], ticks_y=[(2, "f₂"), (4.2, "f₁")], xlab="t", ylab="진동수")
P.poly([(0.3, 4.2), (4.6, 4.2)]); P.poly([(5.4, 2), (9.6, 2)])
P.curve(lambda t: 3.1 - 1.1 * math.tanh((t - 5) * 4), 4.6, 5.4)
P.dash(5, 0, 5, 3.1)
save(P, "g15_doppler.svg")
print("ok")
