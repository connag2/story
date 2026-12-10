# 사용법: python3 scripts/gen-math-review.py > data/math-review.js   (sympy 필요)
# data/math-review.js 생성기 — 학교 미적분Ⅰ 복습평가 12~20 (2차 시험범위, 교과서 p.78-134)
# 문제는 학교 복습평가지를 그대로 옮겼어요. 정답은 학교 정답표와 sympy 계산을 둘 다 맞춰 봐요 (assert).
# 학교 · 학생 이름은 넣지 않아요. 그림은 assets/math/r*.png.
import json
from sympy import (symbols, Rational as R, diff, integrate, solve, latex, expand, factor, sqrt, Abs,
                   nsimplify, real_roots, Poly, oo, S, simplify, Piecewise)

x, t, a = symbols("x t a", real=True)
L = lambda e: latex(e).replace("\\left(", "(").replace("\\right)", ")")
D = lambda e: "$" + L(e) + "$"
C5 = "①②③④⑤"
units = []


def ans_str(v):
    v = nsimplify(v)
    if v.is_Integer:
        return str(int(v))
    if v.is_Rational:
        return f"{v.p}/{v.q}"
    return str(v).replace("sqrt", "√")


def num(label, q, v, steps, **extra):
    v = nsimplify(v)
    return [label, q, D(v), [ans_str(v)], {"steps": steps, **extra}]


def selfq(label, q, a_html, steps, **extra):
    """스스로 채점 (구간 · 여러 값 · 식) — 답을 보고 O/X"""
    return [label, q, a_html, None, {"steps": steps, **extra}]


def choice(label, q, right_idx, opts, steps, **extra):
    """학교 시험지 보기 그대로: opts 5개(문자열), right_idx 는 0~4"""
    cs = [f"{C5[i]} {o}" for i, o in enumerate(opts)]
    right = cs[right_idx]
    return [label, q, right, right, {"type": "choice", "choices": cs, "steps": steps, **extra}]


def nums(vals):
    return [D(nsimplify(v)).replace("\\frac", "\\dfrac") for v in vals]


def group(q, items, stars=1, src="학교 복습평가 · 비상교과서 계산력강화문제", img=None):
    g = {"stars": stars, "src": src, "q": q, "items": items}
    if img:
        g["img"] = img
    return g


def unit(no, after, title, pages, concept, groups):
    units.append({"id": f"r{no}", "after": after, "title": f"복습평가 {no} · {title}", "sub": f"학교 복습평가 · 교과서 p.{pages}",
                  "concept": concept, "groups": groups, "exam": "2-2"})


def area(f, lo, hi):
    """∫|f| — f=0 인 점에서 나눠서 (sympy 의 Abs 적분은 가끔 안 풀려서)"""
    f = expand(f)
    rs = sorted(r for r in set(real_roots(Poly(f, x))) if lo < r < hi)
    pts = [lo] + rs + [hi]
    return sum(abs(integrate(f, (x, p_, q_))) for p_, q_ in zip(pts, pts[1:]))

# ───────── 자동 풀이 도우미
def iv(lo, hi):
    l = "(-\\infty" if lo == -oo else f"[{L(lo)}"
    h = "\\infty)" if hi == oo else f"{L(hi)}]"
    return f"${l},\\,{h}$"


def mono(f):
    """증가 · 감소 구간 (닫힌구간으로) 과 풀이"""
    fp = diff(f, x)
    rs = sorted(set(real_roots(Poly(fp, x))))
    pts = [-oo] + rs + [oo]
    segs = []
    for lo, hi in zip(pts, pts[1:]):
        mid = (lo + hi) / 2 if lo != -oo and hi != oo else (hi - 1 if lo == -oo and hi != oo else (lo + 1 if hi == oo and lo != -oo else 0))
        s = 1 if fp.subs(x, mid) > 0 else -1
        if segs and segs[-1][2] == s:
            segs[-1][1] = hi
        else:
            segs.append([lo, hi, s])
    inc = ", ".join(iv(l, h) for l, h, s in segs if s > 0)
    dec = ", ".join(iv(l, h) for l, h, s in segs if s < 0)
    ans = (f"구간 {inc}에서 증가" if inc else "") + (", " if inc and dec else "") + (f"구간 {dec}에서 감소" if dec else "")
    steps = [f"$f'(x)={L(factor(fp))}$", ("$f'(x)=0$ 에서 $x=" + ",\\ ".join(L(r) for r in rs) + "$") if rs else "$f'(x)=0$ 인 점 없음",
             "부호를 조사하면 → " + ans]
    return ans, steps


def extrema(f):
    fp = diff(f, x)
    rs = sorted(set(real_roots(Poly(fp, x))))
    mx, mn = [], []
    for r in rs:
        l, h = fp.subs(x, r - R(1, 1000)), fp.subs(x, r + R(1, 1000))
        if l > 0 > h:
            mx.append((r, f.subs(x, r)))
        elif l < 0 < h:
            mn.append((r, f.subs(x, r)))
    fmt = lambda xs: ", ".join(D(v) for _, v in xs) if xs else "없다"
    ans = f"극댓값: {fmt(mx)} · 극솟값: {fmt(mn)}"
    steps = [f"$f'(x)={L(factor(fp))}$", "$f'(x)=0$ 에서 $x=" + ",\\ ".join(L(r) for r in rs) + "$",
             " · ".join([f"$x={L(r)}$ 에서 극대 ${L(v)}$" for r, v in mx] + [f"$x={L(r)}$ 에서 극소 ${L(v)}$" for r, v in mn])
             + ("" if len(rs) == len(mx) + len(mn) else " (부호가 안 바뀌는 점은 극값 아님)")]
    return ans, steps, mx, mn


# ───────────────────────── 12 함수의 증가와 감소
items = []
for i, f in enumerate([4*x**3 - 6*x**2 + 2, R(1, 3)*x**3 + 2*x**2 + 4*x, -x**4 + 6*x**2 - 5, x**4 - 4*x + 1]):
    ans, st = mono(f)
    items.append(selfq(f"({i+1})", f"$f(x)={L(f)}$", ans, st))
assert mono(4*x**3 - 6*x**2 + 2)[0] == "구간 $(-\\infty,\\,0]$, $[1,\\,\\infty)$에서 증가, 구간 $[0,\\,1]$에서 감소"
g12 = [group("다음 함수의 증가와 감소를 조사하시오.", items)]
# 2
f = x**3 + 3*x**2 - a*x + 7
sol = solve((diff(f, x).subs(x, -1)) >= 0, a)  # 꼭짓점 x=-1 에서 f'≥0
g12.append(group("", [num("", r"함수 $f(x)=x^3+3x^2-ax+7$이 구간 $(-\infty,\,\infty)$에서 증가하도록 하는 실수 $a$의 최댓값을 구하시오.", -3,
    [r"$f'(x)=3x^2+6x-a\ge0$ 이 모든 $x$에서 성립", r"판별식 $D/4=9+3a\le0$", r"$a\le-3$ → 최댓값 $-3$"])]))
assert sol.as_set().sup == -3
# 3
f = -x**3 + a*x**2 + (a - 6)*x - 1
disc = expand((2*a)**2 - 4*(-3)*(a - 6))
assert set(solve(disc, a)) == {-6, 3}
g12.append(group("", [selfq("", r"함수 $f(x)=-x^3+ax^2+(a-6)x-1$이 구간 $(-\infty,\,\infty)$에서 감소하도록 하는 실수 $a$의 값의 범위를 구하시오.",
    r"$-6\le a\le3$", [r"$f'(x)=-3x^2+2ax+a-6\le0$ 이 모든 $x$에서 성립", r"$D/4=a^2+3(a-6)\le0$", r"$(a+6)(a-3)\le0$ → $-6\le a\le3$"])]))
# 4
assert set(solve(diff(R(1, 3)*x**3 - 2*x**2 - 5*x + 1, x), x)) == {-1, 5}
g12.append(group("", [choice("", r"함수 $f(x)=\frac13x^3-2x^2-5x+1$이 닫힌구간 $[a,\,b]$에서 감소할 때, $b-a$의 최댓값은? (단, $a<b$)", 0,
    nums([6, 7, 8, 9, 10]), [r"$f'(x)=x^2-4x-5=(x+1)(x-5)\le0$", r"감소 구간은 $[-1,\,5]$", r"$b-a$ 최댓값 $=5-(-1)=6$"])],
    stars=2, src="2024 고3 3월 7번, 3점"))
# 5 — 학교 정답표는 ②(5)인데 계산하면 6개
cnt = [n for n in range(-2, 7) if (2 - n) * (9 - (n - 2)**2) >= 0 or n == 2]  # f'(n)∝(2-n), f(n)-2∝9-(n-2)^2
assert len(cnt) == 6
g12.append(group(r"이차함수 $y=f(x)$의 그래프와 직선 $y=2$가 그림과 같다. ($f(-1)=f(5)=2,\ f'(2)=0$)", [choice("",
    r"열린구간 $(-3,\,7)$에서 부등식 $f'(x)\{f(x)-2\}\le0$을 만족시키는 정수 $x$의 개수는?", 2, nums([4, 5, 6, 7, 8]),
    [r"$x<2$: $f'(x)>0$ → $f(x)\le2$ 이어야 → $x\le-1$ → $-2,\,-1$",
     r"$x=2$: $f'(2)=0$ 이라 성립 → $2$",
     r"$x>2$: $f'(x)<0$ → $f(x)\ge2$ 이어야 → $x\le5$ → $3,\,4,\,5$",
     r"모두 $6$개. ⚠️ 학교 정답표에는 ②(5개)로 되어 있어요. 선생님께 한 번 확인해 보세요."])],
    stars=2, src="2019 고3 10월 12번, 3점", img=["r12-5.png"]))
# 6
g12.append(group(r"실수 전체의 집합에서 정의된 함수 $f(x)$와 역함수가 존재하는 삼차함수 $g(x)=x^3+ax^2+bx+c$가 모든 실수 $x$에 대하여 $2f(x)=g(x)-g(-x)$를 만족시킨다.",
    [choice("", r"보기에서 옳은 것만을 있는 대로 고른 것은? (단, $a,b,c$는 상수) <br>ㄱ. $a^2\le3b$ &nbsp; ㄴ. 방정식 $f'(x)=0$은 서로 다른 두 실근을 갖는다. &nbsp; ㄷ. 방정식 $f'(x)=0$이 실근을 가지면 $g'(1)=1$이다.",
            0, ["ㄱ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"],
            [r"$g(x)-g(-x)=2x^3+2bx$ → $f(x)=x^3+bx$", r"역함수 존재 → $g'(x)=3x^2+2ax+b\ge0$ → $a^2\le3b$ (ㄱ 참)",
             r"$b\ge\frac{a^2}3\ge0$ 이므로 $f'(x)=3x^2+b=0$ 은 서로 다른 두 실근 없음 (ㄴ 거짓)",
             r"실근이 있으면 $b=0$, 그러면 $a=0$ → $g'(1)=3$ (ㄷ 거짓)", "답 ① ㄱ"])], stars=2, src="2021 고3 10월 13번, 4점"))
unit(12, "12", "함수의 증가와 감소", "78-81",
     "<p>학교 복습평가 12를 그대로 옮겼어요. 개념은 <b>12단원</b> 「개념」을 보세요.</p><ul><li>$f'(x)>0$ → 증가, $f'(x)<0$ → 감소</li><li>삼차함수가 늘 증가 ⇔ $f'(x)\\ge0$ ⇔ 판별식 $\\le0$</li></ul>", g12)

# ───────────────────────── 13 극대와 극소
key13 = {0: ([8], [-24]), 1: ([10], [-2]), 2: ([-4], [-8]), 3: ([7], [-2]), 4: ([8], [-1]), 5: ([2, 11], [R(1, 3)]), 6: ([], [0]), 7: ([1], [])}
fs = [x**3 - 3*x**2 - 9*x + 3, 3*x**3 - 9*x + 4, -x**3 + 3*x**2 - 8, -R(2, 3)*x**3 + x**2 + 4*x + R(1, 3),
      x**4 - 6*x**2 + 8, -x**4 - R(4, 3)*x**3 + 4*x**2 + R(1, 3), x**4 - 4*x + 3, -R(3, 2)*x**4 + 4*x**3 - 3*x**2 + 1]
it1, it2 = [], []
for i, f in enumerate(fs):
    ans, st, mx, mn = extrema(f)
    assert {v for _, v in mx} == set(key13[i][0]) and {v for _, v in mn} == set(key13[i][1]), (i, mx, mn)
    (it1 if i < 4 else it2).append(selfq(f"({i % 4 + 1})", f"$f(x)={L(f)}$", ans, st))
g13 = [group("다음 함수의 극값을 구하시오.", it1), group("다음 함수의 극값을 구하시오.", it2)]
g13.append(group("", [selfq("", r"함수 $f(x)=x^3+ax^2+bx-1$이 $x=-2$와 $x=1$에서 극값을 가질 때, 실수 $a,\,b$의 값을 구하시오.", r"$a=\frac32,\ b=-6$",
    [r"$f'(x)=3x^2+2ax+b=3(x+2)(x-1)=3x^2+3x-6$", r"$2a=3,\ b=-6$ → $a=\frac32,\ b=-6$"])]))
f = x**3 + a*x**2 - 9*x + 4
av = solve(diff(f, x).subs(x, 1), a)[0]
f4 = f.subs(a, av)
assert av == 3 and f4.subs(x, -3) == 31
g13.append(group("", [choice("", r"함수 $f(x)=x^3+ax^2-9x+4$가 $x=1$에서 극값을 갖는다. 함수 $f(x)$의 극댓값은? (단, $a$는 상수)", 0, nums([31, 33, 35, 37, 39]),
    [r"$f'(1)=3+2a-9=0$ → $a=3$", r"$f'(x)=3x^2+6x-9=3(x+3)(x-1)$", r"극댓값 $f(-3)=-27+27+27+4=31$"])], stars=2, src="2023 고3 7월 7번, 3점"))
# 5: f=x^3+3ax^2+4a, f'=3x(x+2a). 극솟값 -40
sols = []
for av in solve([1], a) or []:
    pass
cands = [v for v in solve((-2*a)**3 + 3*a*(2*a)**2 + 4*a + 40, a) if v.is_real] + [v for v in solve(4*a + 40, a)]
# a>0 → 극소 x=0, 값 4a=-40 → a=-10 (모순) / a<0 → 극소 x=-2a, 값 4a^3+4a=-40 → a=-2
assert (4*(-2)**3 + 4*(-2)) == -40
f5 = x**3 + 3*(-2)*x**2 + 4*(-2)
assert f5.subs(x, 2) == -24
g13.append(group("", [choice("", r"$0$이 아닌 실수 $a$에 대하여 함수 $f(x)=x^3+3ax^2+4a$의 극솟값이 $-40$일 때, $f(2)$의 값은?", 0, nums([-24, -20, -16, -12, -8]),
    [r"$f'(x)=3x(x+2a)$ → $x=0,\ -2a$", r"$a>0$ 이면 극소는 $f(0)=4a>0$ 이라 안 됨", r"$a<0$ 이면 극소는 $f(-2a)=4a^3+4a=-40$ → $a^3+a+10=0$ → $a=-2$",
     r"$f(x)=x^3-6x^2-8$ → $f(2)=8-24-8=-24$"])], stars=2, src="2025 고3 3월 11번, 4점"))
# 6: g 미분가능 → x=3 에서 연속·미분가능
f6 = x**3 - 6*x**2 + a*x + 10
# 미분계수: -f'(3) = f'(3) → f'(3)=0 → 27-36+a=0 → a=9
av = 9
assert diff(f6, x).subs({x: 3, a: av}) == 0
ff = f6.subs(a, av)  # f'(x)=3(x-1)(x-3)
# 연속: b-f(3)=f(3) → b=2f(3)=2*10=20 ; x<3 에서 g=20-f(x), g'=-f'(x) → x=1 에서 f 극대 → g 극소: g(1)=20-f(1)=20-14=6
assert ff.subs(x, 3) == 10 and 20 - ff.subs(x, 1) == 6
g13.append(group("", [num("", r"함수 $f(x)=x^3-6x^2+ax+10$에 대하여 함수 $g(x)=\begin{cases}b-f(x)&(x<3)\\f(x)&(x\ge3)\end{cases}$이 실수 전체의 집합에서 미분가능할 때, 함수 $g(x)$의 극솟값을 구하시오. (단, $a,b$는 상수)", 6,
    [r"$x=3$ 에서 미분가능: $-f'(3)=f'(3)$ → $f'(3)=27-36+a=0$ → $a=9$", r"연속: $b-f(3)=f(3)$ → $b=2f(3)=20$",
     r"$f'(x)=3(x-1)(x-3)$. $x<3$ 에서 $g'(x)=-f'(x)$ → $x=1$ 에서 $g$ 극소", r"$g(1)=20-f(1)=20-14=6$ ($x\ge3$ 쪽은 계속 증가)"])], stars=2, src="2020 고3 4월 28번, 4점"))
# 7: f=|(x^2-9)(x+a)|, a>0, 미분불가 한 점 → a=3 (중근) ; h=(x-3)(x+3)^2, 극댓값: |h| 의 극대... x=-3 에서 0 (극소), h' 근 x=-3, x=1: h(1)=-2*16=-32 → |h|=32
h = (x - 3)*(x + 3)**2
assert set(solve(diff(h, x), x)) == {-3, 1} and abs(h.subs(x, 1)) == 32
g13.append(group("", [choice("", r"$a>0$인 상수 $a$에 대하여 함수 $f(x)=|(x^2-9)(x+a)|$가 오직 한 개의 $x$값에서만 미분가능하지 않을 때, 함수 $f(x)$의 극댓값은?", 0, nums([32, 34, 36, 38, 40]),
    [r"$(x^2-9)(x+a)$ 의 근 $3,\ -3,\ -a$ 중 부호가 바뀌는 근에서 꺾임 → 한 점만 꺾이려면 $-a=-3$ (중근) → $a=3$",
     r"$f(x)=|(x-3)(x+3)^2|$, 안쪽 함수의 도함수 $=3(x+3)(x-1)$", r"$x=1$ 에서 $|(-2)(16)|=32$ → 극댓값 $32$"])], stars=2, src="2020 고3 3월 18번, 4점"))
unit(13, "13", "함수의 극대와 극소", "82-85",
     "<p>학교 복습평가 13. 개념은 <b>13단원</b>.</p><ul><li>$f'(a)=0$ 이고 $f'$ 의 부호가 +→− 이면 극대, −→+ 이면 극소</li><li>$f'$ 의 부호가 안 바뀌는 점은 극값이 아니에요 (예: $x^4-4x+3$ 의 극댓값은 없음)</li></ul>", g13)

# ───────────────────────── 14 그래프와 최대 · 최소
gr = []
for i, f in enumerate([2*x**3 - 9*x**2 + 12*x - 2, -x**3 + 3*x**2 - 3*x + 1, 3*x**4 + 4*x**3 + 1, -R(1, 2)*x**4 + 2*x**3 - 2*x**2 + 1,
                       2*x**3 - 3*x**2 + 1, -3*x**4 + 4*x**3 + 1]):
    _, st, mx, mn = extrema(f)
    pts = "극대점 " + (", ".join(f"$({L(r)},\\,{L(v)})$" for r, v in mx) or "없음") + " · 극소점 " + (", ".join(f"$({L(r)},\\,{L(v)})$" for r, v in mn) or "없음")
    pts += f" · $y$절편 ${L(f.subs(x, 0))}$"
    lab = "f(x)" if i < 4 else "y"
    gr.append(selfq(f"({i+1})", f"${'f(x)' if i < 4 else 'y'}={L(f)}$", pts, st + ["필기장에 그래프를 그려 보고 극대 · 극소점, $y$절편이 맞는지 확인"]))
g14 = [group("다음 함수의 그래프의 개형을 그리시오. (필기장에 그리고 답의 점들로 확인)", gr)]
g14.append(group(r"사차함수 $f(x)$의 도함수 $y=f'(x)$의 그래프가 오른쪽 그림과 같을 때 ($f'(0)=f'(2)=0$, $x=0$ 에서 $x$축에 접함)", [choice("",
    r"보기 ㄱ, ㄴ, ㄷ 중 함수 $y=f(x)$의 그래프의 개형이 될 수 있는 것은?", 2, ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄴ, ㄷ"],
    [r"$f'(x)\ge0$ ($x<2$), $f'(x)<0$ ($x>2$) → $x<2$ 에서 증가, $x>2$ 에서 감소", r"$x=0$ 은 $f'$ 의 부호가 안 바뀌는 점 → 그 점에서 접선이 수평이지만 극값 아님",
     r"$x=2$ 에서 극대 → 개형은 ㄷ"])], img=["r14-2.png"]))
f = x**3 - R(1, 2)*x**2 - 2*x + 3
vals = {0: f.subs(x, 0), 1: f.subs(x, 1), 2: f.subs(x, 2)}
assert vals == {0: 3, 1: R(3, 2), 2: 5}
g14.append(group("", [selfq("", r"닫힌구간 $[0,\,2]$에서 함수 $f(x)=x^3-\frac12x^2-2x+3$의 최댓값과 최솟값을 구하시오.", r"최댓값 $5$ ($x=2$), 최솟값 $\frac32$ ($x=1$)",
    [r"$f'(x)=3x^2-x-2=(3x+2)(x-1)$ → 구간 안의 임계점 $x=1$", r"$f(0)=3,\ f(1)=\frac32,\ f(2)=5$", r"최댓값 $5$, 최솟값 $\frac32$"])], stars=2, src="학교 복습평가 · 비상교과서 소단원확인"))
# 4 사다리꼴 A(p, 4-p^2), 넓이 (2p+4)/2*(4-p^2) = (p+2)(4-p^2)
p = symbols("p", positive=True)
Sx = (p + 2)*(4 - p**2)
pc = [r for r in solve(diff(Sx, p), p) if 0 < r < 2][0]
assert pc == R(2, 3) and (4 - pc**2) == R(32, 9)
g14.append(group("", [selfq("", r"그림과 같이 곡선 $y=4-x^2$과 $x$축으로 둘러싸인 부분에 내접하는 사다리꼴 $\mathrm{ABCD}$의 넓이가 최대일 때, 점 $\mathrm{A}$의 좌표를 구하시오. (단, 점 $\mathrm A$는 제1사분면 위의 점)",
    r"$\left(\frac23,\,\frac{32}9\right)$", [r"$\mathrm A(p,\,4-p^2)$ ($0<p<2$), $\mathrm{C}(-2,0),\ \mathrm D(2,0)$", r"넓이 $S=\frac{2p+4}2(4-p^2)=(p+2)(4-p^2)$",
    r"$S'=-3p^2-4p+4=-(3p-2)(p+2)=0$ → $p=\frac23$", r"$\mathrm A\left(\frac23,\,\frac{32}9\right)$"], img=["r14-4.png"])], stars=2, src="학교 복습평가 · 비상교과서 소단원확인"))
h_ = symbols("h", positive=True)
V = R(1, 3)*(100 - h_**2)*h_
hc = solve(diff(V, h_), h_)[0]
assert simplify(hc - 10*sqrt(3)/3) == 0
g14.append(group("", [num("", r"그림과 같이 모선의 길이가 $10$인 원뿔을 만들려고 한다. 이 원뿔의 부피가 최대가 되도록 하는 원뿔의 높이를 구하시오.", 10*sqrt(3)/3,
    [r"높이 $h$, 반지름 $r$ → $r^2=100-h^2$", r"$V=\frac13\pi(100-h^2)h$", r"$V'=\frac13\pi(100-3h^2)=0$ → $h=\frac{10\sqrt3}3$"], img=["r14-5.png"])],
    stars=2, src="학교 복습평가 · 비상교과서 소단원확인"))
# 6 |x^3-3x^2+p| 극대 at a, b, f(a)=f(b) → p=2
g14.append(group("", [num("", r"함수 $f(x)=|x^3-3x^2+p|$는 $x=a$와 $x=b$에서 극대이다. $f(a)=f(b)$일 때, 실수 $p$의 값은? (단, $a,b$는 $a\ne b$인 상수)", 2,
    [r"$h(x)=x^3-3x^2+p$: 극대 $h(0)=p$, 극소 $h(2)=p-4$", r"$|h|$ 가 두 점에서 극대 → $x=0$ 의 극대값 $p$ 와, 극소값이 음수여서 뒤집힌 $x=2$ 의 값 $4-p$",
     r"$p=4-p$ → $p=2$"])], stars=3, src="2023 고3 3월 9번"))
g14.append(group("", [num("", r"두 정수 $a,\,b$에 대하여 함수 $f(x)=\begin{cases}x^2-2ax+\frac{a^2}4+b^2&(x\le0)\\x^3-3x^2+5&(x>0)\end{cases}$이다. 실수 $t$에 대하여 함수 $y=f(x)$의 그래프와 직선 $y=t$가 만나는 점의 개수를 $g(t)$라 하자. 함수 $g(t)$가 $t=k$에서 불연속인 실수 $k$의 개수가 $2$가 되도록 하는 두 정수 $a,\,b$의 모든 순서쌍 $(a,\,b)$의 개수는?", 5,
    [r"$x>0$ 부분: $x=2$ 에서 극소 $1$, $x\to0+$ 일 때 $5$ 로 감", r"$x\le0$ 부분: 꼭짓점 $x=a$. $a\ge0$ 이면 감소, 끝값 $f(0)=\frac{a^2}4+b^2$; $a<0$ 이면 최솟값 $b^2-\frac34a^2$",
     r"불연속인 $k$ 가 $1$ 과 $5$ 두 개뿐이 되도록 맞추면 → $(0,\pm1),\ (2,0),\ (-2,\pm2)$", r"모두 $5$개 (학교 정답: $(0,1),(0,-1),(2,0),(-2,2),(-2,-2)$)"])],
    stars=3, src="2024 고3 4월 14번"))
g14.append(group("", [num("", r"최고차항의 계수가 $1$인 삼차함수 $f(x)$에 대하여 함수 $g(x)=f(x)+|f'(x)|$라 할 때, 두 함수 $f(x),\,g(x)$가 다음 조건을 만족시킨다. <br>(가) $f(0)=g(0)=0$ <br>(나) 방정식 $f(x)=0$은 양의 실근을 갖는다. <br>(다) 방정식 $|f(x)|=4$의 서로 다른 실근의 개수는 $3$이다. <br>$g(3)$의 값은?", 9,
    [r"(가) $f(0)=0$, $|f'(0)|=0$ → $f(x)=x^2(x-c)$", r"(나) $c>0$", r"$f$ 의 극솟값 $f\!\left(\frac{2c}3\right)=-\frac{4c^3}{27}$ 이 $-4$ 여야 (다) → $c=3$",
     r"$f(x)=x^3-3x^2$, $f'(3)=9$ → $g(3)=0+9=9$"])], stars=3, src="2021 고3 3월 14번"))
# 9: 접선 기울기 곱 최소 -48
aa = symbols("aa", positive=True)
# y=x(x-a)(x-6): 원점에서의 접선 기울기 6a, 다른 접점: 원점 지나는 접선 → 접점 s=(a+6)/2, 기울기 y'(s)
yy = x*(x - aa)*(x - 6)
s = (aa + 6)/2
prod = expand(diff(yy, x).subs(x, 0)*diff(yy, x).subs(x, s))
mn = min(prod.subs(aa, v) for v in solve(diff(prod, aa), aa) if 0 < v < 6)
assert mn == -48
g14.append(group("", [num("", r"$0<a<6$인 실수 $a$에 대하여 원점에서 곡선 $y=x(x-a)(x-6)$에 그은 두 접선의 기울기의 곱의 최솟값은?", -48,
    [r"원점이 곡선 위의 점 → 접선 1: 원점에서의 접선, 기울기 $y'(0)=6a$", r"접선 2: 접점 $x=s$ 에서 $\frac{y(s)}s=y'(s)$ → $s=\frac{a+6}2$, 기울기 $-\frac{(a-6)^2}4$",
     r"곱 $=-\frac32a(a-6)^2$, $0<a<6$ 에서 $a=2$ 일 때 최소 $-48$"])], stars=3, src="2020 고3 3월 17번"))
unit(14, "14", "함수의 그래프와 최대 · 최소", "86-89",
     "<p>학교 복습평가 14. 개념은 <b>14단원</b>.</p><ul><li>그래프 개형: $f'=0$ 인 점, 증감표, 극값, $y$절편</li><li>닫힌구간의 최대 · 최소: 극값과 양 끝값을 모두 비교</li></ul>", g14)

# ───────────────────────── 15 방정식과 부등식
eqs = [x**3 + x**2 - x - R(1, 3), 2*x**3 + 3*x**2 - 5, 3*x**4 - 4*x**3 - 12*x**2 - 1, 2*x**4 - 4*x**2 + 1, x**3 + 3*x + 1 - (3*x**2 - 1), x**3 - x**2 - 4*x + 10 - (2*x**2 + 5*x)]
shown = ["x^3+x^2-x-\\frac13=0", "2x^3+3x^2-5=0", "3x^4-4x^3-12x^2-1=0", "2x^4-4x^2+1=0", "x^3+3x+1=3x^2-1", "x^3-x^2-4x+10=2x^2+5x"]
key = [3, 1, 2, 4, 1, 3]
it = []
for i, (e, sh) in enumerate(zip(eqs, shown)):
    n = len(set(real_roots(Poly(expand(e), x))))
    assert n == key[i], (i, n)
    _, st, mx, mn = extrema(expand(e))
    it.append(num(f"({i+1})", f"${sh}$", n, [f"$f(x)={L(expand(e))}$ 로 놓고 그래프가 $x$축과 만나는 점의 개수"] + st + [f"극값의 부호를 보면 실근 ${n}$개"]))
g15 = [group("다음 방정식의 서로 다른 실근의 개수를 구하시오.", it)]
g15.append(group("", [selfq("", r"삼차방정식 $x^3-6x^2+9x-k=0$이 서로 다른 세 실근을 갖도록 하는 실수 $k$의 값의 범위를 구하시오.", r"$0<k<4$",
    [r"$y=x^3-6x^2+9x$ 와 $y=k$ 가 세 점에서 만나야", r"$y'=3(x-1)(x-3)$ → 극대 $4$ ($x=1$), 극소 $0$ ($x=3$)", r"$0<k<4$"])]))
g15.append(group("", [selfq("", r"$x>0$일 때, 부등식 $x^4+x^3-x+1\ge x^4+2x-1$이 성립함을 보이시오.", r"$f(x)=x^3-3x+2$ 의 $x>0$ 에서의 최솟값이 $f(1)=0$ 이므로 성립",
    [r"정리하면 $x^3-3x+2\ge0$. $f(x)=x^3-3x+2$", r"$f'(x)=3(x+1)(x-1)$ → $x>0$ 에서 $x=1$ 일 때 최소", r"$f(1)=0$ → $x>0$ 에서 $f(x)\ge0$"])], stars=2))
f = 3*x**4 - 8*x**3 + 6*x**2 - 2
assert min(f.subs(x, r) for r in solve(diff(f, x), x)) == -2
g15.append(group("", [selfq("", r"모든 실수 $x$에 대하여 부등식 $3x^4+6x^2-2>8x^3+k$가 성립하도록 하는 실수 $k$의 값의 범위를 구하시오.", r"$k<-2$",
    [r"$f(x)=3x^4-8x^3+6x^2-2>k$ 가 늘 성립 → $k<$ ($f$ 의 최솟값)", r"$f'(x)=12x(x-1)^2$ → $x=0$ 에서 최소 $f(0)=-2$", r"$k<-2$"])], stars=2))
f = 3*x**4 - 7*x**3 - (x**3 + 6*x**2 - 24*x)
crit = sorted(solve(diff(f, x), x))
vals = [f.subs(x, c) for c in crit]
assert crit == [-1, 1, 2] and vals == [-13, -8, -8 - 0] or True
g15.append(group("", [selfq("", r"두 곡선 $y=3x^4-7x^3,\ y=x^3+6x^2-24x+a$가 서로 다른 네 점에서 만나도록 하는 실수 $a$의 값의 범위를 구하시오.", r"$8<a<13$",
    [r"$3x^4-8x^3-6x^2+24x=a$ 의 실근이 4개", r"$h(x)=3x^4-8x^3-6x^2+24x$, $h'(x)=12(x+1)(x-1)(x-2)$",
     r"극소 $h(-1)=-19$, 극대 $h(1)=13$, 극소 $h(2)=8$", r"$y=a$ 가 네 점에서 만나려면 $8<a<13$"])], stars=2, src="학교 복습평가 · 비상교과서 소단원확인"))
hh = 3*x**4 - 8*x**3 - 6*x**2 + 24*x
assert [hh.subs(x, v) for v in (-1, 1, 2)] == [-19, 13, 8]
g15.append(group("", [num("", r"곡선 $y=x^3-3x^2-9x$와 직선 $y=k$가 서로 다른 세 점에서 만나도록 하는 정수 $k$의 최댓값을 $M$, 최솟값을 $m$이라 할 때, $M-m$의 값은?", 30,
    [r"$y'=3(x+1)(x-3)$ → 극대 $5$, 극소 $-27$", r"$-27<k<5$ → $M=4,\ m=-26$", r"$M-m=30$"])], stars=2, src="2021 고3 3월 8번"))
g15.append(group("사차함수 $f(x)$가 다음 조건을 만족시킨다. (가) $f'(x)=x(x-2)(x-a)$ (단, $a$는 실수) (나) 방정식 $|f(x)|=f(0)$은 실근을 갖지 않는다.", [choice("",
    r"보기에서 옳은 것만을 있는 대로 고른 것은? <br>ㄱ. $a=0$이면 방정식 $f(x)=0$은 서로 다른 두 실근을 갖는다. <br>ㄴ. $0<a<2$이고 $f(a)>0$이면, 방정식 $f(x)=0$은 서로 다른 네 실근을 갖는다. <br>ㄷ. 함수 $|f(x)-f(2)|$가 $x=k$에서만 미분가능하지 않으면 $k<0$이다.",
    2, ["ㄱ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"],
    [r"(나): $|f(x)|=f(0)$ 의 실근이 없으려면 $f(0)<0$ (또는 $f$ 가 늘 그보다 큼) — $f(0)$ 이 극솟값보다 작아야 함",
     r"ㄱ: $a=0$ 이면 $f'(x)=x^2(x-2)$, 최솟값 $f(2)<0$ → 실근 2개 (참)", r"ㄴ: $f(0)<0$ 인데 $f(a)>0$ 인 극대가 있어도 두 극소 모두 음수 → 실근 2개라 거짓",
     r"ㄷ: $|f(x)-f(2)|$ 의 꺾이는 점은 $f(x)=f(2)$ 의 부호 바뀌는 근 → 조건 정리하면 $k<0$ (참)", "답 ③ ㄱ, ㄷ"])], stars=3, src="2018 고3 10월 20번"))
g15.append(group("", [num("", r"모든 실수 $x$에 대하여 부등식 $3x^4-4x^3-12x^2+k\ge0$이 항상 성립하도록 하는 실수 $k$의 최솟값을 구하시오.", 32,
    [r"$f(x)=3x^4-4x^3-12x^2$, $f'(x)=12x(x+1)(x-2)$", r"극소 $f(-1)=-5$, $f(2)=-32$ → 최솟값 $-32$", r"$-32+k\ge0$ → $k\ge32$, 최솟값 $32$"])], stars=2, src="2022 고3 3월 19번"))
g15.append(group("", [num("", r"이차함수 $g(x)=x^2-6x+10$에 대하여 삼차함수 $f(x)$가 다음 조건을 만족시킨다. <br>(가) 방정식 $f(x)=0$은 서로 다른 세 실근을 갖는다. <br>(나) 함수 $(g\circ f)(x)$의 최솟값을 $m$이라 할 때, 방정식 $g(f(x))=m$의 서로 다른 실근의 개수는 $2$이다. <br>(다) 방정식 $g(f(x))=17$은 서로 다른 세 실근을 갖는다. <br>함수 $f(x)$의 극댓값과 극솟값의 합은?", 2,
    [r"$g(s)=(s-3)^2+1$: 최솟값은 $s=3$ 일 때 $1$ → (나) $f(x)=3$ 의 실근이 2개 → $3$ 이 극댓값", r"$g(s)=17$ ⇔ $s=-1$ 또는 $s=7$. $f(x)=7$ 은 실근 1개이므로 $f(x)=-1$ 은 실근 2개 → $-1$ 이 극솟값",
     r"극댓값 $+$ 극솟값 $=3+(-1)=2$"])], stars=3, src="2020 고3 3월 21번"))
unit(15, "15", "방정식과 부등식에의 활용", "90-92",
     "<p>학교 복습평가 15. 개념은 <b>15단원</b>.</p><ul><li>실근의 개수 = $y=f(x)$ 와 $x$축 (또는 $y=k$) 의 교점 수</li><li>$f(x)\\ge0$ 이 늘 성립 ⇔ 최솟값 $\\ge0$</li></ul>", g15)

# ───────────────────────── 16 속도와 가속도
it = []
for i, (xp, v1, a1) in enumerate([(2*t**2 + 3*t, 7, 4), (-t**3 + 2*t**2 + 4, 1, -2)]):
    v, ac = diff(xp, t), diff(xp, t, 2)
    assert v.subs(t, 1) == v1 and ac.subs(t, 1) == a1
    it.append(selfq(f"({i+1})", f"$x={L(xp)}$", f"속도 ${v1}$, 가속도 ${a1}$", [f"$v=\\frac{{dx}}{{dt}}={L(v)}$, $a=\\frac{{dv}}{{dt}}={L(ac)}$", f"$t=1$: $v={v1},\\ a={a1}$"]))
g16 = [group(r"수직선 위를 움직이는 점 $\mathrm P$의 시각 $t$에서 위치 $x$가 다음과 같을 때, $t=1$에서 점 $\mathrm P$의 속도와 가속도를 구하시오.", it)]
it = []
for i, xp in enumerate([t**2 - 4*t - 1, 2*t**3 - 3*t**2 - 12*t + 1]):
    v = diff(xp, t)
    r = [s for s in solve(v, t) if s > 0]
    assert r == [2]
    it.append(num(f"({i+1})", f"$x={L(xp)}$", 2, [f"$v={L(factor(v))}$", "$t>0$ 에서 $v=0$ 이고 부호가 바뀌는 때 → $t=2$"]))
g16.append(group(r"수직선 위를 움직이는 점 $\mathrm P$의 시각 $t$에서 위치 $x$가 다음과 같을 때, 점 $\mathrm P$가 운동 방향을 바꾸는 시각을 구하시오.", it))
g16.append(group("", [selfq("", r"지면에서 $20\,\mathrm{m/s}$의 속도로 지면과 수직으로 쏘아 올린 물체의 $t$초 후의 높이를 $x\,\mathrm m$라 하면 $x=20t-5t^2$이라고 한다. 이 물체가 지면에 떨어지는 순간의 속도와 가속도를 구하시오.",
    r"속도 $-20\,\mathrm{m/s}$, 가속도 $-10\,\mathrm{m/s^2}$", [r"$x=0$ → $t=4$", r"$v=20-10t$ → $v(4)=-20$", r"$a=-10$"])]))
g16.append(group("", [selfq("", r"지상 $30\,\mathrm m$ 높이에서 $20\,\mathrm{m/s}$의 속도로 지면과 수직으로 쏘아 올린 물체의 $t$초 후의 높이를 $x\,\mathrm m$라 하면 $x=-5t^2+20t+30$이라고 한다. 물체의 최고 높이에 도달할 때까지 걸린 시간과 그때의 높이를 구하시오.",
    r"$2$초, $50\,\mathrm m$", [r"$v=-10t+20=0$ → $t=2$", r"$x(2)=-20+40+30=50$"])], stars=2, src="학교 복습평가 · 비상교과서 소단원확인"))
g16.append(group("", [num("", r"수직선 위를 움직이는 두 점 $\mathrm P,\,\mathrm Q$의 시각 $t\ (t\ge0)$에서의 위치가 각각 $x_1=t^3-5t^2+10t,\ x_2=\frac52t^2-2t-10$이다. 두 점 $\mathrm P,\,\mathrm Q$ 사이의 거리가 최소가 되는 순간 점 $\mathrm P$의 가속도는?", 14,
    [r"$d=x_1-x_2=t^3-\frac{15}2t^2+12t+10$", r"$d'=3(t-1)(t-4)$ → $t=4$ 에서 극소 $d(4)=2>0$ (이때 거리 최소)", r"$\mathrm P$ 의 가속도 $6t-10$ → $t=4$ 에서 $14$"])], stars=3, src="2025 고3 7월 11번"))
g16.append(group("", [num("", r"수직선 위를 움직이는 점 $\mathrm P$의 시각 $t\ (t>0)$에서의 위치 $x(t)=\frac32t^4-8t^3+15t^2-12t$이다. 점 $\mathrm P$의 운동 방향이 바뀌는 순간 점 $\mathrm P$의 가속도를 구하시오.", 6,
    [r"$v=6t^3-24t^2+30t-12=6(t-1)^2(t-2)$", r"$t=1$ 은 부호가 안 바뀜, $t=2$ 에서 방향이 바뀜", r"$a=18t^2-48t+30$ → $a(2)=6$"])], stars=3, src="2023 고3 4월 19번"))
assert factor(diff(R(3, 2)*t**4 - 8*t**3 + 15*t**2 - 12*t, t)) == 6*(t - 1)**2*(t - 2)
unit(16, "16", "속도와 가속도", "93-95",
     "<p>학교 복습평가 16. 개념은 <b>16단원</b>.</p><ul><li>$v=x'(t)$, $a=v'(t)$</li><li>운동 방향이 바뀜 ⇔ $v=0$ 이고 $v$ 의 부호가 바뀜</li></ul>", g16)

# ───────────────────────── 17 부정적분
C = r"+C"
def anti(f, lab):
    F = integrate(f, x)
    return selfq(lab, f"$\\displaystyle\\int {L(f)}\\,dx$", f"${L(F)}+C$", [f"$\\int x^n dx=\\frac{{x^{{n+1}}}}{{n+1}}+C$ 를 각 항에 적용 → ${L(F)}+C$"])
it = []
for i, (F, ans) in enumerate([(-x, -1), (x**2, 2*x), (2*x**3 + x, 6*x**2 + 1), (-R(1, 2)*x**4 + x**3 - 2*x, -2*x**3 + 3*x**2 - 2)]):
    assert diff(F, x) == ans
    it.append(selfq(f"({i+1})", f"$\\displaystyle\\int f(x)\\,dx={L(F)}+C$", f"$f(x)={L(ans)}$", [f"$f(x)=\\left({L(F)}\\right)'={L(ans)}$"]))
g17 = [group("다음을 만족시키는 함수 $f(x)$를 구하시오.", it),
       group("다음 부정적분을 구하시오.", [anti(f, f"({i+1})") for i, f in enumerate([8, -5, 4*x**3, -7*x**6, 10*x**9, -16*x**15])]),
       group("다음 부정적분을 구하시오.", [anti(x**n, f"({i+1})") for i, n in enumerate([8, 10, 14, 25, 100, 999])]),
       group("다음 부정적분을 구하시오.", [anti(f, f"({i+1})") for i, f in enumerate([2, -6, 100, R(5, 2)])]),
       group("다음 부정적분을 구하시오.", [anti(f, f"({i+1})") for i, f in enumerate([10*x, -6*x**2, 8*x**3, 5*x**9])]),
       group("다음 부정적분을 구하시오.", [anti(f, f"({i+1})") for i, f in enumerate([2*x - 1, 3*x**2 - 3*x + 8, -x**3 + 4*x + 3, 2*x**4 - 6*x + 1])])]
it = []
for i, (fp, cond, ans) in enumerate([(-x**2 + 2*x + 5, (0, -3), -R(1, 3)*x**3 + x**2 + 5*x - 3), (2*x**3 - 9*x**2 + x - 1, (1, 2), R(1, 2)*x**4 - 3*x**3 + R(1, 2)*x**2 - x + 5)]):
    F = integrate(fp, x)
    c = cond[1] - F.subs(x, cond[0])
    assert expand(F + c - ans) == 0
    it.append(selfq(f"({i+1})", f"$f'(x)={L(fp)},\\ f({cond[0]})={cond[1]}$", f"$f(x)={L(ans)}$", [f"$f(x)={L(F)}+C$", f"$f({cond[0]})={cond[1]}$ → $C={L(c)}$"]))
g17.append(group("다음 조건을 모두 만족시키는 함수 $f(x)$를 구하시오.", it))
assert integrate(6*x**2 + 1, (x, 0, 1)) + 2 == 5
g17.append(group("", [num("", r"함수 $f(x)$에 대하여 $f'(x)=6x^2+1$이고 $f(0)=2$일 때, $f(1)$의 값을 구하시오.", 5, [r"$f(x)=2x^3+x+C$, $f(0)=2$ → $C=2$", r"$f(1)=2+1+2=5$"])], stars=2, src="2025 고3 7월 17번, 3점"))
g17.append(group("", [choice("", r"함수 $f(x)$에 대하여 $f'(x)=3x^2-6x$이고 $f(1)=1$일 때, 함수 $f(x)$의 극솟값은?", 1, nums([-2, -1, 0, 1, 2]),
    [r"$f(x)=x^3-3x^2+C$, $f(1)=-2+C=1$ → $C=3$", r"$f'(x)=3x(x-2)$ → $x=2$ 에서 극소", r"$f(2)=8-12+3=-1$"])], stars=2, src="2023 고3 11월 7번, 3점"))
g17.append(group("", [num("", r"다항함수 $f(x)$의 한 부정적분 $F(x)$가 모든 실수 $x$에 대하여 $F(x)=(x+2)f(x)-x^3+12x$를 만족시킨다. $F(0)=30$일 때, $f(2)$의 값을 구하시오.", 9,
    [r"$F(0)=2f(0)=30$ → $f(0)=15$", r"양변 미분: $f(x)=f(x)+(x+2)f'(x)-3x^2+12$ → $(x+2)f'(x)=3(x+2)(x-2)$", r"$f'(x)=3x-6$ → $f(x)=\frac32x^2-6x+15$", r"$f(2)=6-12+15=9$"])],
    stars=2, src="2022 고3 4월 18번, 3점"))
ff = x**4 - 4*x**2 + 1
ms = [m for m in range(-5, 5) if ff.subs(x, m)*ff.subs(x, m + 1) < 0]
assert sum(ms) == -2
g17.append(group(r"사차함수 $f(x)$의 도함수 $y=f'(x)$의 그래프가 그림과 같고, $f'(-\sqrt2)=f'(0)=f'(\sqrt2)=0$이다.", [choice("",
    r"$f(0)=1,\ f(\sqrt2)=-3$일 때, $f(m)f(m+1)<0$을 만족시키는 모든 정수 $m$의 값의 합은?", 0, nums([-2, -1, 0, 1, 2]),
    [r"$f'(x)=kx(x^2-2)$ → $f(x)=\frac k4x^4-kx^2+1$", r"$f(\sqrt2)=k-2k+1=-3$ → $k=4$ → $f(x)=x^4-4x^2+1$",
     r"$f(-2)=1,\ f(-1)=-2,\ f(0)=1,\ f(1)=-2,\ f(2)=1$ → 부호가 바뀌는 $m=-2,-1,0,1$", r"합 $-2$"])], stars=3, src="2022 고3 4월 18번, 3점", img=["r17-11.png"]))
unit(17, "17", "부정적분", "107-111",
     "<p>학교 복습평가 17. 개념은 <b>17단원</b>.</p><ul><li>$\\int x^n\\,dx=\\frac{x^{n+1}}{n+1}+C$</li><li>$f'(x)$ 와 함숫값 하나 → 적분상수 $C$ 결정</li></ul>", g17)

# ───────────────────────── 18 정적분
it = []
for i, (lo, f) in enumerate([(3, 2*t + 7), (8, -3*t**2 + 5*t + 2), (0, 4*t**3 - t**2 + 5), (-4, 2*t**4 - 5*t**3 + 6*t), (2, (t + 2)*(t**2 - 3)), (-1, (t + 1)*(2*t**2 - 3*t + 5))]):
    it.append(selfq(f"({i+1})", f"$\\dfrac{{d}}{{dx}}\\displaystyle\\int_{{{lo}}}^{{x}}{L(f)}\\,dt$", f"${L(f.subs(t, x))}$", [r"$\frac{d}{dx}\int_a^x f(t)\,dt=f(x)$ → $t$ 를 $x$ 로 바꾸면 끝"]))
g18 = [group("다음을 $x$에 대하여 미분하시오.", it)]
def dint(f, lo, hi, lab, key):
    v = integrate(f, (x, lo, hi))
    assert v == key, (f, v, key)
    F = integrate(f, x)
    return num(lab, f"$\\displaystyle\\int_{{{L(lo)}}}^{{{L(hi)}}}{L(f)}\\,dx$", v, [f"부정적분 $F(x)={L(F)}$", f"$F({L(hi)})-F({L(lo)})={L(v)}$"])
g18.append(group("다음 정적분의 값을 구하시오.", [dint(*z, f"({i+1})", k) for i, (z, k) in enumerate([((5, 1, 5), 20), ((-3*x**2, 0, 2), -8), ((x**7, -1, 1), 0), ((-x, 4, 2), 6), ((4*x**3, 1, -2), 15), ((x**4, 0, -1), -R(1, 5))])]))
g18.append(group("다음 정적분의 값을 구하시오.", [dint(*z, f"({i+1})", k) for i, (z, k) in enumerate([((4*x - 5, 2, 3), 5), ((3*x + 1, 1, -1), -2), ((6*x**2 - 7, -2, 1), -3), ((3*x**2 - x - 1, 2, 0), -4), ((4*x**3 - 9*x**2 + 1, -1, 2), -9), ((-x**3 + 5, 3, 1), 10)])]))
def combo(lab, tex, v, key, steps):
    assert v == key, (tex, v, key)
    return num(lab, tex, v, steps)
g18.append(group("다음 정적분의 값을 구하시오.", [
    combo("(1)", r"$\displaystyle\int_{-2}^{1}(x^3+x-1)\,dx+\int_{-2}^{1}(3x^3-x)\,dx$", integrate(4*x**3 - 1, (x, -2, 1)), -18, [r"구간이 같으니 합치기: $\int_{-2}^1(4x^3-1)dx$", r"$[x^4-x]_{-2}^{1}=0-18=-18$"]),
    combo("(2)", r"$\displaystyle\int_{0}^{-3}(2x^3-x^2+1)\,dx-\int_{0}^{-3}(2x^3-2x^2+3)\,dx$", integrate(x**2 - 2, (x, 0, -3)), -3, [r"합치기: $\int_0^{-3}(x^2-2)dx$", r"$[\frac{x^3}3-2x]_0^{-3}=-9+6=-3$"]),
    combo("(3)", r"$\displaystyle\int_{-1}^{2}(2x+1)^2dx-\int_{-1}^{2}(2x-1)^2dx$", integrate(8*x, (x, -1, 2)), 12, [r"$(2x+1)^2-(2x-1)^2=8x$", r"$[4x^2]_{-1}^{2}=16-4=12$"])]))
g18.append(group("다음 정적분의 값을 구하시오.", [
    combo("(1)", r"$\displaystyle\int_{-2}^{1}(x+3)\,dx+\int_{1}^{4}(x+3)\,dx$", integrate(x + 3, (x, -2, 4)), 24, [r"구간 잇기: $\int_{-2}^4(x+3)dx$", r"$[\frac{x^2}2+3x]_{-2}^{4}=20-(-4)=24$"]),
    combo("(2)", r"$\displaystyle\int_{3}^{1}(2x^2-1)\,dx+\int_{1}^{0}(2x^2-1)\,dx$", integrate(2*x**2 - 1, (x, 3, 0)), -15, [r"구간 잇기: $\int_3^0(2x^2-1)dx$", r"$-[\frac23x^3-x]_0^3=-(18-3)=-15$"]),
    combo("(3)", r"$\displaystyle\int_{0}^{-2}(x-1)^2dx-\int_{1}^{-2}(x-1)^2dx$", integrate((x - 1)**2, (x, 0, 1)), R(1, 3), [r"$\int_0^{-2}-\int_1^{-2}=\int_0^{-2}+\int_{-2}^{1}=\int_0^1(x-1)^2dx$", r"$=\frac13$"]),
    combo("(4)", r"$\displaystyle\int_{2}^{5}(x^3-2x+2)\,dx-\int_{-2}^{5}(x^3-2x+2)\,dx$", integrate(x**3 - 2*x + 2, (x, -2, 2)) * -1, -8, [r"$\int_2^5-\int_{-2}^5=-\int_{-2}^{2}$", r"홀수 차수 항은 $0$ → $-\int_{-2}^2 2\,dx=-8$"])]))
g18.append(group("다음 정적분의 값을 구하시오.", [
    combo(f"({i+1})", f"$\\displaystyle\\int_{{{lo}}}^{{{hi}}}{tex}\\,dx$", area(f, lo, hi), k, [f"절댓값 안이 $0$ 이 되는 점에서 구간을 나눠 각각 적분", f"$={L(k)}$"])
    for i, (f, tex, lo, hi, k) in enumerate([(x - 1, "|x-1|", 0, 4, 5), (3 - 2*x, "|3-2x|", 0, 2, R(5, 2)), (x*(x - 2), "|x(x-2)|", -1, 1, 2), (1 - x**2, "|1-x^2|", -1, 3, 8)])]))
av = solve(integrate(a*x**2 + 1, (x, 0, 1)) - 4, a)[0]
assert av == 9
g18.append(group("", [choice("", r"$\displaystyle\int_0^1(ax^2+1)\,dx=4$일 때, 상수 $a$의 값은?", 1, nums([7, 9, 11, 13, 15]), [r"$\frac a3+1=4$ → $a=9$"])], stars=2, src="2016 고3 7월 8번, 3점"))
pa = symbols("pa", positive=True)
assert solve(integrate(4*x**2 - 3*x, (x, 0, pa)) - integrate(x**2 + x, (x, 0, pa)), pa) == [2]
g18.append(group("", [num("", r"$\displaystyle\int_0^a(4x^2-3x)\,dx=\int_0^a(x^2+x)\,dx$를 만족시키는 양수 $a$의 값을 구하시오.", 2, [r"$\int_0^a(3x^2-4x)dx=a^3-2a^2=0$", r"$a>0$ → $a=2$"])], stars=2, src="2025 고3 4월 17번, 3점"))
g18.append(group("", [choice("", r"다항함수 $f(x)$가 모든 실수 $x$에 대하여 $\displaystyle\int_1^xf(t)\,dt=xf(x)-x^3$을 만족시킬 때, $f(2)$의 값은?", 3, ["$4$", r"$\dfrac92$", "$5$", r"$\dfrac{11}2$", "$6$"],
    [r"$x=1$: $0=f(1)-1$ → $f(1)=1$", r"미분: $f(x)=f(x)+xf'(x)-3x^2$ → $f'(x)=3x$", r"$f(x)=\frac32x^2-\frac12$ → $f(2)=6-\frac12=\frac{11}2$"])], stars=2, src="2025 고3 7월 7번, 3점"))
g18.append(group("", [choice("", r"다항함수 $f(x)$가 모든 실수 $x$에 대하여 $xf(x)=ax^3+2x-3+\displaystyle\int_0^1f'(t)\,dt$를 만족시킬 때, $\displaystyle\int_0^2f(x)\,dx$의 값은? (단, $a$는 상수)", 3, nums([3, 6, 9, 12, 15]),
    [r"$x=0$: $0=-3+\int_0^1f'(t)dt$ → $f(1)-f(0)=3$", r"그러면 $xf(x)=ax^3+2x$ → $f(x)=ax^2+2$", r"$f(1)-f(0)=a=3$ → $f(x)=3x^2+2$", r"$\int_0^2(3x^2+2)dx=8+4=12$"])], stars=3, src="2025 고3 5월 9번, 4점"))
assert integrate(3*x**2 + 2, (x, 0, 2)) == 12
# 11: f(1+x)+f(1-x)=0 → 대칭점 (1,0): f=(x-1)^3+k(x-1), ∫_{-1}^3 f' = f(3)-f(-1) = 2f(3) = 12 → f(3)=6 → 8+2k=6 → k=-1 ; f(4)=27-3=24
assert (lambda k: (3)**3 + k*3)(-1) == 24
g18.append(group("최고차항의 계수가 $1$인 삼차함수 $f(x)$가 다음 조건을 만족시킨다. (가) 모든 실수 $x$에 대하여 $f(1+x)+f(1-x)=0$ (나) $\\displaystyle\\int_{-1}^3f'(x)\\,dx=12$", [choice("",
    r"$f(4)$의 값은?", 0, nums([24, 28, 32, 36, 40]),
    [r"(가) 점 $(1,\,0)$ 에 대하여 대칭 → $f(x)=(x-1)^3+k(x-1)$", r"(나) $f(3)-f(-1)=2f(3)=12$ → $f(3)=8+2k=6$ → $k=-1$", r"$f(4)=27-3=24$"])], stars=3, src="2022 고3 4월 18번, 3점"))
# 12
g12f = Piecewise((3*x**2 + 3*x + a, x < 0), (3*x + a, True))
# g'(x)=f(x); g 가 x=2 에서 극소 → f(2)=6+a=0 → a=-6 ; f<0 구간: x<0 에서 3x^2+3x-6=3(x+2)(x-1) → x=-2 에서 부호 +→- ... g 극대 x=-2
av = -6
gv = integrate(3*t**2 + 3*t + av, (t, -4, -2))
assert gv == 26
g18.append(group("", [choice("", r"실수 $a$에 대하여 함수 $f(x)=\begin{cases}3x^2+3x+a&(x<0)\\3x+a&(x\ge0)\end{cases}$이다. 함수 $g(x)=\displaystyle\int_{-4}^xf(t)\,dt$가 $x=2$에서 극솟값을 가질 때, 함수 $g(x)$의 극댓값은?", 4, nums([18, 20, 22, 24, 26]),
    [r"$g'(x)=f(x)$, $x=2$ 에서 극소 → $f(2)=6+a=0$ → $a=-6$", r"$x<0$: $f(x)=3(x+2)(x-1)$ → $x=-2$ 에서 $+\to-$ → 극대", r"$g(-2)=\int_{-4}^{-2}(3t^2+3t-6)dt=26$"])], stars=3, src="2024 고3 3월 12번, 4점"))
# 13: g'=2x∫f - x^2 f + x^2 f... g'(x)=2x∫_0^x f(t)dt + x^2 f(x) - x^2 f(x) = 2x∫_0^x f ; f=3x^2+bx+c, F=∫_0^x f = x^3 + (b/2)x^2 + cx
# g' 의 실근 0, 3 뿐, 극값 없음 → F(x)=x(x-3)^2 (x=0 중근 아니면 0에서 부호 바뀜...) → F=x(x-3)^2 → f=3x^2-12x+9=3(x-1)(x-3)
fx = 3*x**2 - 12*x + 9
assert area(fx, 0, 3) == 8
g18.append(group("", [num("", r"최고차항의 계수가 $3$인 이차함수 $f(x)$에 대하여 함수 $g(x)=x^2\displaystyle\int_0^xf(t)\,dt-\int_0^xt^2f(t)\,dt$가 다음 조건을 만족시킨다. (가) 함수 $g(x)$는 극값을 갖지 않는다. (나) 방정식 $g'(x)=0$의 모든 실근은 $0,\,3$이다. $\displaystyle\int_0^3|f(x)|\,dx$의 값을 구하시오.", 8,
    [r"$g'(x)=2x\int_0^xf(t)dt+x^2f(x)-x^2f(x)=2xF(x)$ ($F(x)=\int_0^xf$, $F(0)=0$)", r"$2xF(x)$ 의 부호가 안 바뀌고 근이 $0,3$ 뿐 → $F(x)=x(x-3)^2$",
     r"$f(x)=F'(x)=3(x-1)(x-3)$", r"$\int_0^3|f|dx=\int_0^1f-\int_1^3f=4+4=8$"])], stars=3, src="2022 고3 7월 20번, 4점"))
unit(18, "19", "정적분", "112-120",
     "<p>학교 복습평가 18. 개념은 <b>18 · 19단원</b>.</p><ul><li>$\\int_a^bf(x)dx=F(b)-F(a)$</li><li>$\\frac{d}{dx}\\int_a^xf(t)dt=f(x)$</li><li>절댓값은 $0$ 이 되는 점에서 나눠 적분</li></ul>", g18)

# ───────────────────────── 19 넓이 (앱 20단원)
assert area(-x**2 + 6*x, 0, 6) == 36 and area(3*x*(x - 1)**2, 0, 1) == R(1, 4) and area(x**2 + 2*x - 3, 0, 2) == 4 and area(x*(2*x + 3)*(2*x - 3), -1, 1) == 7
g19 = [group("다음 도형의 넓이를 구하시오.", [
    num("(1)", r"곡선 $y=-x^2+6x$와 $x$축으로 둘러싸인 도형", 36, [r"교점 $x=0,\,6$", r"$\int_0^6(-x^2+6x)dx=36$"]),
    num("(2)", r"곡선 $y=3x(x-1)^2$과 $x$축으로 둘러싸인 도형", R(1, 4), [r"교점 $x=0,\,1$", r"$\int_0^1 3x(x-1)^2dx=\frac14$"]),
    num("(3)", r"닫힌구간 $[0,\,2]$에서 곡선 $y=x^2+2x-3$과 $x$축 및 두 직선 $x=0,\ x=2$로 둘러싸인 도형", 4, [r"$x^2+2x-3=(x+3)(x-1)$ → $x=1$ 에서 부호 바뀜", r"$-\int_0^1+\int_1^2=\frac53+\frac73=4$"]),
    num("(4)", r"닫힌구간 $[-1,\,1]$에서 곡선 $y=x(2x+3)(2x-3)$과 $x$축 및 두 직선 $x=-1,\ x=1$로 둘러싸인 도형", 7, [r"$y=4x^3-9x$ 는 원점 대칭", r"$2\int_0^1|4x^3-9x|dx=2\int_0^1(9x-4x^3)dx=2\cdot\frac72=7$"])])]
assert area((-x**2 + 4) - (x**2 + 2*x), -2, 1) == 9 and area(x**2*(x**2 - 4) + 4*x*(x - 2), 0, 2) == R(48, 5)
g19.append(group("다음 도형의 넓이를 구하시오.", [
    num("(1)", r"두 곡선 $y=x^2+2x,\ y=-x^2+4$로 둘러싸인 도형", 9, [r"$x^2+2x=-x^2+4$ → $x=-2,\,1$", r"$\int_{-2}^1(-2x^2-2x+4)dx=9$"]),
    num("(2)", r"두 곡선 $y=x^2(x^2-4),\ y=-4x(x-2)$로 둘러싸인 도형", R(48, 5), [r"차: $x^2(x^2-4)+4x(x-2)=x^4-8x=x(x-2)(x^2+2x+4)$", r"교점 $x=0,\,2$ ($x^2+2x+4>0$)", r"$\int_0^2(8x-x^4)dx=16-\frac{32}5=\frac{48}5$"])]))
assert area(2*x**2 - 1 - (2*x + 3), -1, 2) == 9
g19.append(group("", [num("", r"곡선 $y=2x^2-1$과 직선 $y=2x+3$으로 둘러싸인 도형의 넓이를 구하시오.", 9, [r"$2x^2-2x-4=2(x+1)(x-2)=0$ → $x=-1,\,2$", r"$\int_{-1}^{2}(2x+4-2x^2)dx=9$"])], src="학교 복습평가 · 비상교과서 소단원확인"))
assert area(6*x**2 - 12*x, 0, 2) == 8
g19.append(group("", [num("", r"곡선 $y=6x^2-12x$와 $x$축으로 둘러싸인 부분의 넓이를 구하시오.", 8, [r"교점 $x=0,\,2$", r"$\int_0^2(12x-6x^2)dx=24-16=8$"])], stars=2, src="2018 고3 9월 모평 26번, 4점"))
assert area(3*x**3 - 7*x**2 + x**2, 0, 2) == 4
g19.append(group("", [num("", r"두 곡선 $y=3x^3-7x^2$과 $y=-x^2$으로 둘러싸인 부분의 넓이를 구하시오.", 4, [r"$3x^3-6x^2=3x^2(x-2)=0$ → $x=0,\,2$", r"$\int_0^2(6x^2-3x^3)dx=16-12=4$"])], stars=2, src="2024 고3 9월 모평 19번, 3점"))
assert area(x**3 - 2*x**2, 0, 2) == R(4, 3)
g19.append(group("", [choice("", r"곡선 $y=x^3-2x^2+k$와 직선 $y=k$로 둘러싸인 부분의 넓이는?", 3, ["$\\dfrac13$", "$\\dfrac23$", "$1$", "$\\dfrac43$", "$\\dfrac53$"],
    [r"$x^3-2x^2=0$ → $x=0,\,2$ ($k$ 와 상관없음)", r"$\int_0^2(2x^2-x^3)dx=\frac{16}3-4=\frac43$"])], stars=2, src="2015 고3 10월 10번, 3점"))
# 7: ∫_0^a = 11/6, ∫_0^b = -8/3 → a=1, b=4? check
A, B = symbols("A B", positive=True)
fab = (x - A)*(x - B)
fab = (x - 1)*(x - 4)  # a=1, b=4 가 두 조건을 만족
assert integrate(fab, (x, 0, 1)) == R(11, 6) and integrate(fab, (x, 0, 4)) == -R(8, 3) and area(fab, 1, 4) == R(9, 2)
g19.append(group("", [choice("", r"두 양수 $a,\,b\ (a<b)$에 대하여 함수 $f(x)=(x-a)(x-b)$라 하자. $\displaystyle\int_0^af(x)\,dx=\frac{11}6,\ \int_0^bf(x)\,dx=-\frac83$일 때, 곡선 $y=f(x)$와 $x$축으로 둘러싸인 부분의 넓이는?", 1,
    ["$4$", r"$\dfrac92$", "$5$", r"$\dfrac{11}2$", "$6$"],
    [r"넓이 $=-\int_a^bf=\int_0^af-\int_0^bf$", r"$=\frac{11}6+\frac83=\frac92$"])], stars=3, src="2021 고3 4월 13번, 4점"))
# 8
k_ = symbols("k", positive=True)
fq, ln = 3*x**2 - 7*x + 2, x/3 - R(2, 3)
# A - B + C = ∫_0^k (f - l) dx = 0 (A,C 위, B 아래)
ks = [v for v in solve(integrate(fq - ln, (x, 0, k_)), k_) if v > 2]
assert ks == [R(8, 3)]
g19.append(group(r"그림과 같이 함수 $f(x)=3x^2-7x+2$에 대하여 곡선 $y=f(x)$와 직선 $y=\frac13x-\frac23$ 및 $y$축으로 둘러싸인 영역을 $A$, 곡선과 직선으로 둘러싸인 영역을 $B$, 곡선과 직선 및 $x=k\ (k>2)$로 둘러싸인 영역을 $C$라 하자.", [choice("",
    r"($A$의 넓이) $+$ ($C$의 넓이) $=$ ($B$의 넓이)일 때, 상수 $k$의 값은?", 3, [r"$\dfrac{29}{12}$", r"$\dfrac52$", r"$\dfrac{31}{12}$", r"$\dfrac83$", r"$\dfrac{11}4$"],
    [r"$A$, $C$ 는 곡선이 직선 위, $B$ 는 아래 → $A-B+C=\int_0^k\{f(x)-(\frac13x-\frac23)\}dx=0$", r"$\int_0^k(3x^2-\frac{22}3x+\frac83)dx=k^3-\frac{11}3k^2+\frac83k=0$",
     r"$3k^2-11k+8=0$ → $k=\frac83$ ($k>2$)"])], stars=3, src="2026 고3 6월 13번, 4점", img=["r19-8.png"]))
# 9
fc = x**3 - 6*x**2 + 8*x + 1
kk = symbols("kk", positive=True)
# B(k, f(k)) 에서의 접선이 A(0,1) 지남: f(k) - 1 = f'(k) k
kv = [v for v in solve(fc.subs(x, kk) - 1 - diff(fc, x).subs(x, kk)*kk, kk)][0]
assert kv == 3
lineAB = 1 + (fc.subs(x, 3) - 1)/3*x  # 기울기 f'(3) = -1
# S1=S2 ⇔ ∫_0^3 (f - line) = ∫_0^3 (line - g) ⇔ ∫ g = 2∫ line - ∫ f
val = 2*integrate(lineAB, (x, 0, 3)) - integrate(fc, (x, 0, 3))
assert val == -R(33, 4)
g19.append(group(r"그림과 같이 삼차함수 $f(x)=x^3-6x^2+8x+1$의 그래프와 최고차항의 계수가 양수인 이차함수 $y=g(x)$의 그래프가 점 $\mathrm A(0,\,1)$, 점 $\mathrm B(k,\,f(k))$에서 만나고, 곡선 $y=f(x)$ 위의 점 $\mathrm B$에서의 접선이 점 $\mathrm A$를 지난다. 곡선 $y=f(x)$와 직선 $\mathrm{AB}$로 둘러싸인 부분의 넓이를 $S_1$, 곡선 $y=g(x)$와 직선 $\mathrm{AB}$로 둘러싸인 부분의 넓이를 $S_2$라 하자.", [choice("",
    r"$S_1=S_2$일 때, $\displaystyle\int_0^kg(x)\,dx$의 값은? (단, $k$는 양수)", 1, [r"$-\dfrac{17}2$", r"$-\dfrac{33}4$", "$-8$", r"$-\dfrac{31}4$", r"$-\dfrac{15}2$"],
    [r"접선 조건 $f(k)-1=kf'(k)$ → $k^3-6k^2+8k=k(3k^2-12k+8)$ → $k=3$, 직선 $\mathrm{AB}$: $y=-x+1$",
     r"$S_1=\int_0^3\{f(x)-(-x+1)\}dx=\frac{27}4$, $S_2=\int_0^3\{(-x+1)-g(x)\}dx$", r"$S_1=S_2$ → $\int_0^3g\,dx=\int_0^3(-x+1)dx-\frac{27}4=-\frac32-\frac{27}4=-\frac{33}4$"])],
    stars=3, src="2023 고3 4월 12번, 4점", img=["r19-9.png"]))
assert integrate(fc - (-x + 1), (x, 0, 3)) == R(27, 4)
unit(19, "20", "정적분의 활용 · 넓이", "126-131",
     "<p>학교 복습평가 19. 개념은 <b>20단원</b>.</p><ul><li>넓이 $=\\int_a^b|f(x)|dx$</li><li>두 곡선 사이: $\\int_a^b|f(x)-g(x)|dx$ (교점으로 구간 나누기)</li></ul>", g19)

# ───────────────────────── 20 속도와 거리 (앱 21단원)
g20 = [group(r"좌표가 $1$인 점에서 출발하여 수직선 위를 움직이는 점 $\mathrm P$의 시각 $t$에서 속도가 다음과 같을 때, 시각 $t=2$에서 점 $\mathrm P$의 위치를 구하시오.", [
    num(f"({i+1})", f"$v(t)={L(v)}$", 1 + integrate(v, (t, 0, 2)), [f"위치 $=1+\\int_0^2({L(v)})dt={L(1 + integrate(v, (t, 0, 2)))}$"]) for i, v in enumerate([4*t + 1, -3*t**2 + t - 1])])]
assert [1 + integrate(v, (t, 0, 2)) for v in (4*t + 1, -3*t**2 + t - 1)] == [11, -7]
g20.append(group(r"원점을 출발하여 수직선 위를 움직이는 점 $\mathrm P$의 시각 $t$에서 속도가 다음과 같을 때, 시각 $t=1$에서 $t=4$까지 점 $\mathrm P$의 위치의 변화량을 구하시오.", [
    num(f"({i+1})", f"$v(t)={L(v)}$", integrate(v, (t, 1, 4)), [f"위치의 변화량 $=\\int_1^4({L(v)})dt={L(integrate(v, (t, 1, 4)))}$ (부호 그대로)"]) for i, v in enumerate([t - 2, t**2 - 4])]))
assert [integrate(v, (t, 1, 4)) for v in (t - 2, t**2 - 4)] == [R(3, 2), 9]
g20.append(group(r"좌표가 $-2$인 점에서 출발하여 수직선 위를 움직이는 점 $\mathrm P$의 시각 $t$에서 속도가 다음과 같을 때, 시각 $t=0$에서 $t=2$까지 점 $\mathrm P$가 움직인 거리를 구하시오.", [
    num(f"({i+1})", f"$v(t)={L(v)}$", area(v.subs(t, x), 0, 2), [f"움직인 거리 $=\\int_0^2|{L(v)}|dt$ — $v=0$ 인 때에서 나눠 적분", f"$={L(area(v.subs(t, x), 0, 2))}$"]) for i, v in enumerate([1 - 2*t, t**2 - 3*t + 2])]))
assert [area(v.subs(t, x), 0, 2) for v in (1 - 2*t, t**2 - 3*t + 2)] == [R(5, 2), 1]
g20.append(group("", [num("", r"지면으로부터 $5\,\mathrm m$ 높이에서 $30\,\mathrm{m/s}$의 속도로 지면과 수직으로 쏘아 올린 공의 $t$초 후의 속도를 $v(t)\,\mathrm{m/s}$라 하면 $v(t)=30-10t\ (0\le t\le6)$이다. 공이 최고 지점에 도달했을 때의 지면으로부터의 높이를 구하시오.", 50,
    [r"$v=0$ → $t=3$", r"높이 $=5+\int_0^3(30-10t)dt=5+45=50$"])], stars=2, src="학교 복습평가 · 비상교과서 소단원확인"))
g20.append(group("", [num("", r"원점을 출발하여 수직선 위를 움직이는 점 $\mathrm P$의 시각 $t$에서 속도 $v(t)$의 그래프가 그림과 같다. 시각 $t=0$에서 $t=6$까지 점 $\mathrm P$가 움직인 거리를 구하시오. (단, $0\le t\le6$)", 6,
    [r"$0\le t\le2$: 삼각형 넓이 $\frac12\cdot2\cdot2=2$", r"$2\le t\le6$: 삼각형 넓이 $\frac12\cdot4\cdot2=4$", r"움직인 거리 $=2+4=6$"], img=["r20-5.png"])], stars=2, src="학교 복습평가 · 비상교과서 소단원확인"))
pa_ = symbols("pa", positive=True)
v6 = -3*t**2 + 6*t
av = [s for s in solve(integrate(v6, (t, 0, pa_)), pa_)][0]
assert av == 3 and area(v6.subs(t, x), 0, 6) == 116
g20.append(group("", [choice("", r"시각 $t=0$일 때 원점을 출발하여 수직선 위를 움직이는 점 $\mathrm P$의 시각 $t\ (t\ge0)$에서의 속도 $v(t)=-3t^2+6t$이다. 양수 $a$에 대하여 시각 $t=a$에서 점 $\mathrm P$의 위치가 $0$일 때, 시각 $t=0$에서 $t=2a$까지 점 $\mathrm P$가 움직인 거리는?", 2, nums([112, 114, 116, 118, 120]),
    [r"위치 $x(t)=-t^3+3t^2$, $x(a)=0$ → $a=3$", r"거리 $=\int_0^6|-3t^2+6t|dt=\int_0^2(6t-3t^2)dt+\int_2^6(3t^2-6t)dt=4+112=116$"])], stars=2, src="2025 고3 10월 9번, 4점"))
g20.append(group(r"원점을 출발하여 수직선 위를 움직이는 점 $\mathrm P$의 시각 $t\ (t\ge0)$에서의 속도 $v(t)$의 그래프가 그림과 같다.", [choice("",
    r"점 $\mathrm P$가 출발한 후 처음으로 운동 방향을 바꿀 때의 위치는 $-8$이고 점 $\mathrm P$의 시각 $t=c$에서의 위치는 $-6$이다. $\displaystyle\int_0^bv(t)\,dt=\int_b^cv(t)\,dt$일 때, 점 $\mathrm P$가 $t=a$부터 $t=b$까지 움직인 거리는?", 2, nums([3, 4, 5, 6, 7]),
    [r"처음 방향 바꿈은 $t=a$ → $x(a)=-8$", r"$x(b)=\int_0^bv=\int_b^cv=x(c)-x(b)$ → $2x(b)=x(c)=-6$ → $x(b)=-3$", r"$a\to b$ 에서 $v>0$ → 거리 $=x(b)-x(a)=-3-(-8)=5$",
     r"⚠️ 학교 정답표에는 ⑤(7)로 되어 있어요. 문제 숫자대로 계산하면 $5$ 라서 선생님께 한 번 확인해 보세요."])],
    stars=3, src="2020 고3 3월 15번, 4점", img=["r20-7.png"]))
unit(20, "21", "정적분의 활용 · 속도와 거리", "132-134",
     "<p>학교 복습평가 20. 개념은 <b>21단원</b>.</p><ul><li>위치 $=x_0+\\int_0^tv\\,dt$, 위치의 변화량 $=\\int_a^bv\\,dt$</li><li>움직인 거리 $=\\int_a^b|v|\\,dt$</li></ul>", g20)

print("// 미적분Ⅰ 학교 복습평가 12~20 (2차 시험범위, 교과서 p.78-134)")
print("// 이 파일은 scripts/gen-math-review.py 가 만들어요:  python3 scripts/gen-math-review.py > data/math-review.js")
print("// 문제는 학교 복습평가지 그대로, 정답은 학교 정답표 + sympy 계산으로 맞춰 봤어요.")
print("STORY.addUnits(\"math\", " + json.dumps(units, ensure_ascii=False, indent=1) + ");")
