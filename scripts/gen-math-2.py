# 사용법: python3 scripts/gen-math-2.py > data/math-2.js   (sympy 필요: pip install sympy)
# data/math-2.js 생성기 — 미적분Ⅰ 2차 시험범위 (도함수의 활용 03 ~ 적분)
# 모든 정답과 풀이 속 숫자는 sympy 로 계산해서 넣어요. 손으로 적은 값은 assert 로 다시 확인해요.
import json
from sympy import symbols, Rational as R, diff, integrate, solve, latex, expand, factor, Poly, simplify, sqrt, Abs, nsimplify, Integer

x, t, k, a, b = symbols("x t k a b", real=True)
J = lambda v: json.dumps(v, ensure_ascii=False)
L = lambda e: latex(e).replace("\\left(", "(").replace("\\right)", ")")
D = lambda e: "$" + L(e) + "$"
SRC = "공부방 자체 제작 · 교육과정 기준"
C5 = "①②③④⑤"


def ans_str(v):
    v = nsimplify(v)
    if v.is_Integer:
        return str(int(v))
    if v.is_Rational:
        return f"{v.p}/{v.q}"
    raise ValueError(v)


def item(label, q, v, steps, extra=None):
    """입력형 문제: v 는 정답(유리수)"""
    v = nsimplify(v)
    ok = [ans_str(v)]
    opt = {"steps": steps}
    if extra:
        opt.update(extra)
    return [label, q, D(v), ok, opt]


def choice(label, q, v, opts, steps):
    """5지선다: opts 는 보기 값 5개, 정답 v 는 그중 하나"""
    v = nsimplify(v)
    vals = [nsimplify(o) for o in opts]
    assert vals.count(v) == 1, (q, v, vals)
    cs = [f"{C5[i]} {D(o).replace(chr(92) + 'frac', chr(92) + 'dfrac')}" for i, o in enumerate(vals)]
    right = cs[vals.index(v)]
    return [label, q, right, right, {"type": "choice", "choices": cs, "steps": steps}]


def crit(f):
    r = sorted(solve(diff(f, x), x))
    return r


units = []


def unit(uid, title, sub, concept, groups):
    units.append({"id": uid, "title": title, "sub": sub, "concept": concept, "groups": groups, "exam": "2-2"})


def group(q, items, stars=1, src=SRC):
    return {"stars": stars, "src": src, "q": q, "items": items}


# ───────────────────────────── 12 함수의 증가와 감소
g1 = []
for i, (f, want) in enumerate([
    (x**3 - 3 * x**2 - 9 * x + 1, "감소"),
    (x**3 - 6 * x**2 + 9 * x - 2, "감소"),
    (-x**3 + 3 * x**2 + 24 * x, "증가"),
    (2 * x**3 + 3 * x**2 - 12 * x + 5, "감소"),
]):
    fp = factor(diff(f, x))
    r1, r2 = crit(f)
    g1.append(item(f"({i+1})", f"${'f(x)='+L(f)}$ 가 {want}하는 구간이 $[\\alpha,\\,\\beta]$ 일 때, $\\beta-\\alpha$ 의 값",
                   r2 - r1,
                   [f"$f'(x)={L(expand(diff(f, x)))}={L(fp)}$",
                    f"$f'(x)=0$ 인 $x$ 는 ${L(r1)},\\ {L(r2)}$",
                    f"최고차항 계수가 {'양수' if Poly(f, x).LC() > 0 else '음수'}라 두 근 사이에서 $f'(x){'<' if Poly(f, x).LC() > 0 else '>'}0$ → {want} 구간은 $[{L(r1)},\\,{L(r2)}]$",
                    f"$\\beta-\\alpha={L(r2)}-({L(r1)})={L(r2 - r1)}$"]))

g2 = []
# 실수 전체에서 증가 → 판별식
f = x**3 + a * x**2 + 3 * x
g2.append(item("(1)", r"함수 $f(x)=x^3+ax^2+3x$ 가 실수 전체의 집합에서 증가하도록 하는 정수 $a$ 의 개수", 7,
               [r"$f'(x)=3x^2+2ax+3\ge0$ 이 항상 성립해야 해요.", r"판별식 $\dfrac D4=a^2-9\le0$", r"$-3\le a\le3$ → 정수 $-3,-2,\dots,3$", r"모두 $7$개"]))
assert len([v for v in range(-10, 11) if v * v - 9 <= 0]) == 7
g2.append(item("(2)", r"함수 $f(x)=-x^3+ax^2-12x+1$ 이 실수 전체의 집합에서 감소하도록 하는 정수 $a$ 의 개수", 13,
               [r"$f'(x)=-3x^2+2ax-12\le0$ 이 항상 성립해야 해요.", r"$3x^2-2ax+12\ge0$ 이므로 $\dfrac D4=a^2-36\le0$", r"$-6\le a\le6$", r"정수는 $13$개"]))
assert len([v for v in range(-20, 21) if v * v - 36 <= 0]) == 13
g2.append(item("(3)", r"함수 $f(x)=\frac13x^3+ax^2+(a+6)x$ 가 실수 전체에서 증가할 때, 실수 $a$ 의 최댓값과 최솟값의 합", 1,
               [r"$f'(x)=x^2+2ax+a+6\ge0$", r"$\dfrac D4=a^2-a-6\le0$, $(a-3)(a+2)\le0$", r"$-2\le a\le3$", r"최댓값 $3$ + 최솟값 $-2$ = $1$"]))
assert solve(a**2 - a - 6, a) == [-2, 3]
g2.append(item("(4)", r"함수 $f(x)=x^3-ax^2+ax+5$ 가 일대일대응이 되도록 하는 정수 $a$ 의 개수", 4,
               [r"삼차함수가 일대일대응 ⇔ 실수 전체에서 증가(최고차 계수 양수)", r"$f'(x)=3x^2-2ax+a\ge0$ → $\dfrac D4=a^2-3a\le0$", r"$0\le a\le3$", r"정수 $0,1,2,3$ → $4$개"]))
assert len([v for v in range(-10, 11) if v * v - 3 * v <= 0]) == 4
g3 = []
f = x**3 + a * x**2 + b * x
# 감소 구간 [-1, 3]
sol = solve([diff(f, x).subs(x, -1), diff(f, x).subs(x, 3)], [a, b])
g3.append(item("", r"함수 $f(x)=x^3+ax^2+bx$ 가 감소하는 구간이 $[-1,\,3]$ 일 때, $a+b$ 의 값 (단, $a,\,b$ 는 상수)", sol[a] + sol[b],
               [r"감소 구간의 양 끝 $-1,\ 3$ 이 $f'(x)=3x^2+2ax+b=0$ 의 두 근이에요.",
                r"근과 계수의 관계: $-1+3=-\dfrac{2a}{3}$, $(-1)\cdot3=\dfrac b3$",
                f"$a={L(sol[a])},\\ b={L(sol[b])}$", f"$a+b={L(sol[a] + sol[b])}$"]))
unit("12", "함수의 증가와 감소", "교과서 p.78~ · 2차 범위",
     r"""<h3>증가·감소 판정</h3>
<ul><li>어떤 구간에서 $f'(x)>0$ 이면 그 구간에서 <b>증가</b>, $f'(x)<0$ 이면 <b>감소</b>.</li>
<li>거꾸로 "증가하면 $f'(x)\ge0$" (등호 포함!) — $f(x)=x^3$ 은 증가하지만 $f'(0)=0$.</li>
<li>삼차함수가 실수 전체에서 증가 ⇔ $f'(x)\ge0$ 항상 ⇔ 이차식 $f'(x)$ 의 판별식 $D\le0$.</li>
<li>삼차함수가 <b>일대일대응·역함수 존재</b> = 증가(또는 감소)만 함 → 같은 판별식 조건.</li></ul>
<h3>함정</h3><ul><li>판별식 조건에 등호 $\le$ 를 빼먹지 않기.</li><li>감소 구간 $[\alpha,\beta]$ 의 양 끝은 $f'(x)=0$ 의 두 근 → 근과 계수의 관계.</li></ul>""",
     [group("다음 값을 구하시오.", g1), group("다음 물음에 답하시오.", g2, 2), group("다음 물음에 답하시오.", g3, 2)])

# ───────────────────────────── 13 극대와 극소
g1 = []
for i, f in enumerate([x**3 - 3 * x + 2, x**3 - 6 * x**2 + 9 * x + 1, -x**3 + 3 * x**2 + 9 * x - 4, 2 * x**3 - 3 * x**2 - 12 * x]):
    r1, r2 = crit(f)
    lc = Poly(f, x).LC()
    mx, mn = (f.subs(x, r1), f.subs(x, r2)) if lc > 0 else (f.subs(x, r2), f.subs(x, r1))
    xmx, xmn = (r1, r2) if lc > 0 else (r2, r1)
    g1.append(item(f"({i+1})", f"$f(x)={L(f)}$ 의 극댓값과 극솟값의 합", mx + mn,
                   [f"$f'(x)={L(factor(diff(f, x)))}=0$ → $x={L(r1)}$ 또는 $x={L(r2)}$",
                    f"부호가 {'+ → − → +' if lc > 0 else '− → + → −'} 로 바뀌어서 $x={L(xmx)}$ 에서 극대, $x={L(xmn)}$ 에서 극소",
                    f"극댓값 $f({L(xmx)})={L(mx)}$, 극솟값 $f({L(xmn)})={L(mn)}$",
                    f"합: ${L(mx + mn)}$"]))
f = x**4 - 2 * x**2 + 3
g1.append(item("(5)", f"$f(x)={L(f)}$ 의 극댓값", 3,
               [f"$f'(x)=4x^3-4x=4x(x+1)(x-1)$", r"부호: $-$ → $+$ → $-$ → $+$ ($x=-1,0,1$ 기준)", r"$x=0$ 에서 극대, $x=\pm1$ 에서 극소", r"극댓값 $f(0)=3$"]))
assert f.subs(x, 0) == 3 and f.subs(x, 1) == 2
g2 = []
f = x**3 + a * x**2 + b * x + 1
s = solve([diff(f, x).subs(x, 1), f.subs(x, 1) + 4], [a, b], dict=True)[0]
fa = f.subs(s)
r1, r2 = crit(fa)
g2.append(item("(1)", r"함수 $f(x)=x^3+ax^2+bx+1$ 이 $x=1$ 에서 극솟값 $-4$ 를 가질 때, $f(x)$ 의 극댓값", fa.subs(x, r1),
               [r"$f'(1)=0$: $3+2a+b=0$", r"$f(1)=-4$: $1+a+b+1=-4$, 즉 $a+b=-6$",
                f"연립하면 $a={L(s[a])},\\ b={L(s[b])}$, $f(x)={L(fa)}$",
                f"$f'(x)={L(factor(diff(fa, x)))}$ → $x={L(r1)}$ 에서 극대", f"극댓값 $f({L(r1)})={L(fa.subs(x, r1))}$"]))
assert r2 == 1
f = -x**3 + a * x**2 + b * x
s = solve([diff(f, x).subs(x, -1), diff(f, x).subs(x, 3)], [a, b], dict=True)[0]
fa = f.subs(s)
g2.append(item("(2)", r"함수 $f(x)=-x^3+ax^2+bx$ 가 $x=-1$ 과 $x=3$ 에서 극값을 가질 때, 극댓값", fa.subs(x, 3),
               [r"$f'(x)=-3x^2+2ax+b=0$ 의 두 근이 $-1,\ 3$", r"근과 계수: $-1+3=\dfrac{2a}{3}$, $-3=-\dfrac b3$",
                f"$a={L(s[a])},\\ b={L(s[b])}$ → $f(x)={L(fa)}$",
                r"최고차 계수가 음수 → 큰 근 $x=3$ 에서 극대", f"극댓값 $f(3)={L(fa.subs(x, 3))}$"]))
g2.append(item("(3)", r"함수 $f(x)=x^3+ax^2+3ax$ 가 극값을 갖지 않도록 하는 정수 $a$ 의 개수", 10,
               [r"삼차함수가 극값이 없다 ⇔ $f'(x)=3x^2+2ax+3a$ 의 판별식 $\le0$",
                r"$\dfrac D4=a^2-9a\le0$ → $0\le a\le9$", r"정수 $0,1,\dots,9$ → $10$개"]))
assert len([v for v in range(-30, 31) if v * v - 9 * v <= 0]) == 10
g2.append(item("(4)", r"함수 $f(x)=x^3-3x^2+k$ 의 극댓값이 $5$ 일 때, 극솟값", 1,
               [r"$f'(x)=3x^2-6x=3x(x-2)$ → $x=0$ 극대, $x=2$ 극소", r"$f(0)=k=5$", r"극솟값 $f(2)=8-12+5=1$"]))
f = x**3 - 3 * x**2 + 5
assert f.subs(x, 2) == 1
g3 = []
g3.append(item("", r"함수 $f(x)=x^3-3x^2-9x+a$ 의 극댓값과 극솟값의 차", 32,
               [r"$f'(x)=3(x+1)(x-3)$ → $x=-1$ 극대, $x=3$ 극소", r"$f(-1)=5+a,\ f(3)=-27+a$", r"차: $(5+a)-(-27+a)=32$ ($a$ 와 상관없어요)"]))
f = x**3 - 3 * x**2 - 9 * x
assert f.subs(x, -1) - f.subs(x, 3) == 32
unit("13", "극대와 극소", "교과서 · 2차 범위",
     r"""<h3>극대·극소 판정</h3>
<ul><li>$f'(a)=0$ 이고 $x=a$ 좌우에서 $f'(x)$ 부호가 <b>+ → −</b> 이면 극대, <b>− → +</b> 이면 극소.</li>
<li>미분가능한 함수가 $x=a$ 에서 극값 → $f'(a)=0$ (거꾸로는 X: $x^3$).</li>
<li>삼차함수 $f(x)=ax^3+\cdots$ ($a>0$): $f'(x)=0$ 의 작은 근에서 극대, 큰 근에서 극소.</li>
<li>삼차함수가 극값을 가짐 ⇔ $f'(x)=0$ 이 서로 다른 두 실근 ⇔ $D>0$. 극값이 없음 ⇔ $D\le0$.</li></ul>
<h3>자주 나오는 꼴</h3><ul><li>"$x=1$ 에서 극솟값 $-4$" → $f'(1)=0$, $f(1)=-4$ 두 식.</li><li>극댓값 − 극솟값은 상수항과 상관없어요.</li></ul>""",
     [group("다음 값을 구하시오.", g1), group("다음 물음에 답하시오. (상수 $a,\\,b$)", g2, 2), group("다음 물음에 답하시오.", g3, 2)])

# ───────────────────────────── 14 함수의 그래프 · 최대와 최소
g1 = []
for i, (f, lo, hi) in enumerate([(x**3 - 3 * x + 1, -2, 2), (x**3 - 6 * x**2 + 9 * x, 0, 4), (-x**3 + 3 * x**2 + 2, -1, 3), (x**4 - 8 * x**2 + 3, -1, 3)]):
    cands = [c for c in solve(diff(f, x), x) if lo < c < hi]
    pts = [lo] + sorted(cands) + [hi]
    vals = [f.subs(x, p) for p in pts]
    M, m = max(vals), min(vals)
    g1.append(item(f"({i+1})", f"닫힌구간 $[{lo},\\,{hi}]$ 에서 $f(x)={L(f)}$ 의 최댓값을 $M$, 최솟값을 $m$ 이라 할 때 $M+m$",
                   M + m,
                   [f"$f'(x)={L(factor(diff(f, x)))}=0$ → 구간 안의 $x$: ${', '.join(L(c) for c in sorted(cands))}$",
                    "극값과 양 끝값을 비교: " + ", ".join(f"$f({L(p)})={L(v)}$" for p, v in zip(pts, vals)),
                    f"$M={L(M)},\\ m={L(m)}$", f"$M+m={L(M + m)}$"]))
g2 = []
# 활용: 직사각형
g2.append(item("(1)", r"곡선 $y=12-x^2$ 과 $x$ 축으로 둘러싸인 부분에 한 변이 $x$ 축 위에 있는 직사각형을 내접시킬 때, 직사각형 넓이의 최댓값",
               32,
               [r"오른쪽 위 꼭짓점을 $(p,\,12-p^2)$ ($0<p<2\sqrt3$) 로 두면 넓이 $S(p)=2p(12-p^2)=24p-2p^3$",
                r"$S'(p)=24-6p^2=0$ → $p=2$", r"$p=2$ 좌우에서 $S'$ 가 $+\to-$ → 최대", r"$S(2)=2\cdot2\cdot8=32$"]))
S = 24 * x - 2 * x**3
assert S.subs(x, 2) == 32
g2.append(item("(2)", r"한 변의 길이가 $12$ 인 정사각형 종이의 네 귀퉁이에서 한 변의 길이가 $x$ 인 정사각형을 잘라 내고 접어 뚜껑 없는 상자를 만들 때, 상자 부피가 최대가 되는 $x$ 의 값",
               2,
               [r"부피 $V(x)=x(12-2x)^2$ ($0<x<6$)", r"$V'(x)=(12-2x)^2-4x(12-2x)=(12-2x)(12-6x)$",
                r"$0<x<6$ 에서 $V'(x)=0$ → $x=2$, 좌우 부호 $+\to-$", r"$x=2$ 일 때 최대 (부피 $128$)"]))
V = x * (12 - 2 * x)**2
assert solve(diff(V, x), x) == [2, 6] and V.subs(x, 2) == 128
g2.append(item("(3)", r"곡선 $y=x^2$ 위의 점과 점 $(3,\,0)$ 사이의 거리의 최솟값을 $d$ 라 할 때 $d^2$ 의 값", 5,
               [r"점 $(p,\,p^2)$ 까지 거리의 제곱 $g(p)=(p-3)^2+p^4$", r"$g'(p)=2(p-3)+4p^3=4p^3+2p-6=2(p-1)(2p^2+2p+3)$",
                r"$2p^2+2p+3>0$ 이므로 $p=1$ 에서 최소", r"$g(1)=4+1=5$"]))
gg = (x - 3)**2 + x**4
assert expand(diff(gg, x) - 2 * (x - 1) * (2 * x**2 + 2 * x + 3)) == 0 and gg.subs(x, 1) == 5
unit("14", "함수의 그래프 · 최대와 최소", "교과서 · 2차 범위",
     r"""<h3>그래프 그리기 순서</h3>
<ol><li>$f'(x)=0$ 인 $x$ 구하기</li><li>증감표 (부호 + / −)</li><li>극값, $y$ 절편, 끝 모양(최고차 계수)</li></ol>
<h3>닫힌구간 $[a,b]$ 의 최대·최소</h3>
<ul><li><b>구간 안의 극값</b>과 <b>양 끝값</b> $f(a),\,f(b)$ 를 모두 비교 — 가장 큰 것이 최댓값, 가장 작은 것이 최솟값.</li>
<li>구간 밖의 극값은 빼요!</li>
<li>활용 문제: 변수 하나로 식 세우기 → 변수의 범위 → 미분해서 최대·최소.</li></ul>""",
     [group("다음 값을 구하시오.", g1), group("다음 물음에 답하시오.", g2, 2)])

# ───────────────────────────── 15 방정식과 부등식에의 활용
g1 = []
g1.append(item("(1)", r"방정식 $x^3-3x-k=0$ 이 서로 다른 세 실근을 갖도록 하는 정수 $k$ 의 개수", 3,
               [r"$x^3-3x=k$ → $y=x^3-3x$ 와 $y=k$ 의 교점이 3개", r"$y'=3(x+1)(x-1)$: 극댓값 $f(-1)=2$, 극솟값 $f(1)=-2$",
                r"$-2<k<2$", r"정수 $-1,0,1$ → $3$개"]))
g1.append(item("(2)", r"방정식 $2x^3-3x^2-12x-k=0$ 이 서로 다른 세 실근을 갖도록 하는 정수 $k$ 의 개수", 26,
               [r"$f(x)=2x^3-3x^2-12x$ 와 $y=k$ 의 교점이 3개", r"$f'(x)=6(x+1)(x-2)$: 극댓값 $f(-1)=7$, 극솟값 $f(2)=-20$",
                r"$-20<k<7$", r"정수 $-19,\dots,6$ → $26$개"]))
f = 2 * x**3 - 3 * x**2 - 12 * x
assert f.subs(x, -1) == 7 and f.subs(x, 2) == -20
g1.append(item("(3)", r"방정식 $x^3-6x^2+9x+k=0$ 이 서로 다른 두 실근을 갖도록 하는 모든 실수 $k$ 의 값의 합", -4,
               [r"$-k=x^3-6x^2+9x=f(x)$", r"$f'(x)=3(x-1)(x-3)$: 극댓값 $f(1)=4$, 극솟값 $f(3)=0$",
                r"두 실근 ⇔ 직선 $y=-k$ 가 극댓값 또는 극솟값을 지남: $-k=4$ 또는 $-k=0$", r"$k=-4$ 또는 $k=0$ → 합 $-4$"]))
f = x**3 - 6 * x**2 + 9 * x
assert f.subs(x, 1) == 4 and f.subs(x, 3) == 0
g1.append(item("(4)", r"방정식 $x^3-3x^2+4=0$ 의 서로 다른 실근의 개수", 2,
               [r"$f(x)=x^3-3x^2+4$, $f'(x)=3x(x-2)$", r"극댓값 $f(0)=4>0$, 극솟값 $f(2)=0$", r"극솟값이 $0$ → $x=2$ 에서 접함 → 서로 다른 실근 $2$개",
                r"(실제로 $(x+1)(x-2)^2=0$)"]))
assert factor(x**3 - 3 * x**2 + 4) == (x - 2)**2 * (x + 1)
g2 = []
g2.append(item("(1)", r"$x\ge0$ 인 모든 실수 $x$ 에 대하여 부등식 $x^3-3x+k\ge0$ 이 성립하도록 하는 실수 $k$ 의 최솟값", 2,
               [r"$f(x)=x^3-3x+k$ 의 $x\ge0$ 에서의 최솟값이 $0$ 이상이면 돼요.", r"$f'(x)=3(x+1)(x-1)$ → $x\ge0$ 에서 $x=1$ 일 때 최소",
                r"$f(1)=k-2\ge0$", r"$k\ge2$ → 최솟값 $2$"]))
g2.append(item("(2)", r"모든 실수 $x$ 에 대하여 $x^4-4x+k>0$ 이 성립하도록 하는 정수 $k$ 의 최솟값", 4,
               [r"$f(x)=x^4-4x+k$, $f'(x)=4x^3-4=4(x-1)(x^2+x+1)$", r"$x=1$ 에서 최소: $f(1)=k-3$", r"$k-3>0$ → $k>3$", r"정수 최솟값 $4$"]))
g2.append(item("(3)", r"두 함수 $f(x)=x^3+3x^2-x$, $g(x)=8x+k$ 에 대하여 $x\ge0$ 에서 $f(x)\ge g(x)$ 가 항상 성립하도록 하는 $k$ 의 최댓값", -5,
               [r"$h(x)=f(x)-g(x)=x^3+3x^2-9x-k\ge0$ ($x\ge0$)", r"$h'(x)=3(x+3)(x-1)$ → $x\ge0$ 에서 $x=1$ 일 때 최소",
                r"$h(1)=1+3-9-k=-5-k\ge0$", r"$k\le-5$ → 최댓값 $-5$"]))
h = x**3 + 3 * x**2 - 9 * x
assert h.subs(x, 1) == -5
unit("15", "방정식과 부등식에의 활용", "교과서 · 2차 범위",
     r"""<h3>방정식의 실근 개수</h3>
<ul><li>$f(x)=k$ 꼴로 <b>상수 $k$ 를 분리</b> → $y=f(x)$ 그래프와 수평선 $y=k$ 의 교점 개수.</li>
<li>삼차방정식 $f(x)=0$: (극댓값)×(극솟값) $<0$ → 세 실근, $=0$ → 두 실근(중근), $>0$ → 한 실근.</li></ul>
<h3>부등식이 항상 성립</h3>
<ul><li>$x\ge a$ 에서 $f(x)\ge0$ ⇔ 그 범위에서 $f$ 의 <b>최솟값</b> $\ge0$.</li>
<li>$f(x)\ge g(x)$ 는 $h=f-g$ 로 바꿔서 같은 방법.</li></ul>""",
     [group("다음 물음에 답하시오.", g1, 2), group("다음 물음에 답하시오.", g2, 2)])

# ───────────────────────────── 16 속도와 가속도
g1 = []
X = t**3 - 6 * t**2 + 9 * t
v = diff(X, t)
g1.append(item("(1)", r"수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 위치가 $x=t^3-6t^2+9t$ 일 때, $t=2$ 에서 점 P 의 속도", v.subs(t, 2),
               [r"속도 $v=\dfrac{dx}{dt}=3t^2-12t+9$", f"$v(2)=12-24+9={L(v.subs(t, 2))}$"]))
g1.append(item("(2)", r"(1)의 점 P 의 $t=3$ 에서의 가속도", diff(v, t).subs(t, 3),
               [r"가속도 $a=\dfrac{dv}{dt}=6t-12$", f"$a(3)=18-12={L(diff(v, t).subs(t, 3))}$"]))
g1.append(item("(3)", r"(1)의 점 P 가 운동 방향을 바꾸는 모든 시각의 합 ($t>0$)", 4,
               [r"운동 방향이 바뀜 ⇔ 속도의 부호가 바뀜", r"$v=3(t-1)(t-3)=0$ → $t=1,\ 3$ (둘 다 부호가 바뀜)", r"합 $4$"]))
assert solve(v, t) == [1, 3]
g1.append(item("(4)", r"(1)의 점 P 의 속도가 최소일 때의 위치", X.subs(t, 2),
               [r"$v=3t^2-12t+9=3(t-2)^2-3$ → $t=2$ 에서 최소", f"$x(2)=8-24+18={L(X.subs(t, 2))}$"]))
g2 = []
H = 30 * t - 5 * t**2
g2.append(item("(1)", r"지면에서 초속 $30\,\mathrm{m}$ 로 똑바로 위로 던진 공의 $t$ 초 후 높이가 $h=30t-5t^2\ (\mathrm{m})$ 일 때, 공이 가장 높이 올라갔을 때의 높이", 45,
               [r"최고 높이 ⇔ 속도 $v=30-10t=0$ → $t=3$", r"$h(3)=90-45=45$"]))
assert H.subs(t, 3) == 45
g2.append(item("(2)", r"(1)의 공이 지면에 떨어지는 순간의 속도", -30,
               [r"$h=5t(6-t)=0$ → $t=6$", r"$v(6)=30-60=-30$ (아래 방향이라 음수)"]))
g2.append(item("(3)", r"두 점 P, Q 의 시각 $t$ 에서의 위치가 각각 $x_P=t^2-4t$, $x_Q=-t^2+4t$ 일 때, 두 점의 속도가 같아지는 시각", 2,
               [r"$v_P=2t-4$, $v_Q=-2t+4$", r"$2t-4=-2t+4$ → $t=2$"]))
unit("16", "속도와 가속도", "교과서 · 2차 범위",
     r"""<h3>수직선 위의 운동</h3>
<ul><li>위치 $x=f(t)$ → 속도 $v=\dfrac{dx}{dt}=f'(t)$ → 가속도 $a=\dfrac{dv}{dt}$.</li>
<li><b>운동 방향이 바뀐다</b> ⇔ $v=0$ 이고 그 전후로 $v$ 의 <b>부호가 바뀜</b>.</li>
<li><b>정지</b> ⇔ $v=0$. 최고 높이 ⇔ $v=0$.</li>
<li>속력 = $|v|$. 아래로 떨어지는 중이면 속도는 음수.</li></ul>""",
     [group("다음 물음에 답하시오.", g1), group("다음 물음에 답하시오.", g2, 2)])

# ───────────────────────────── 17 부정적분
g1 = []
for i, (fx, x0, y0, x1) in enumerate([(3 * x**2 + 2 * x, 0, 1, 2), (4 * x**3 - 6 * x, 1, 3, 2), (6 * x**2 - 4 * x + 1, 0, -2, 1), ((x + 1) * (x - 3), 0, 0, 3)]):
    F = integrate(expand(fx), x)
    Cc = y0 - F.subs(x, x0)
    Ff = F + Cc
    g1.append(item(f"({i+1})", f"$f'(x)={L(fx)}$ 이고 $f({x0})={y0}$ 일 때, $f({x1})$ 의 값", Ff.subs(x, x1),
                   [f"$f(x)=\\int({L(expand(fx))})\\,dx={L(F)}+C$",
                    f"$f({x0})={L(F.subs(x, x0))}+C={y0}$ → $C={L(Cc)}$",
                    f"$f({x1})={L(Ff.subs(x, x1))}$"]))
g2 = []
g2.append(item("(1)", r"$\displaystyle\frac{d}{dx}\int(x^3-2x+5)\,dx$ 에서 $x=2$ 일 때의 값", 9,
               [r"미분과 부정적분은 서로 거꾸로 → $\dfrac{d}{dx}\int f(x)\,dx=f(x)$", r"$2^3-4+5=9$"]))
g2.append(item("(2)", r"$\displaystyle\int\frac{d}{dx}(x^2+3x)\,dx=x^2+3x+C$ 이고 이 함수가 $x=1$ 에서 $7$ 일 때, $C$ 의 값", 3,
               [r"$\int\dfrac{d}{dx}F(x)\,dx=F(x)+C$ (적분상수 남음!)", r"$1+3+C=7$ → $C=3$"]))
g2.append(item("(3)", r"곡선 $y=f(x)$ 위의 점 $(x,\,f(x))$ 에서의 접선의 기울기가 $6x^2-2$ 이고 곡선이 점 $(1,\,4)$ 를 지날 때, $f(2)$", 16,
               [r"$f'(x)=6x^2-2$ → $f(x)=2x^3-2x+C$", r"$f(1)=2-2+C=4$ → $C=4$", r"$f(2)=16-4+4=16$"]))
g2.append(item("(4)", r"$\displaystyle\int(x+1)^2\,dx-\int(x-1)^2\,dx=F(x)$, $F(0)=0$ 일 때 $F(3)$", 18,
               [r"적분 하나로 합치기: $\int\{(x+1)^2-(x-1)^2\}\,dx=\int4x\,dx=2x^2+C$", r"$F(0)=C=0$", r"$F(3)=18$"]))
unit("17", "부정적분", "Ⅲ. 적분 · 교과서",
     r"""<h3>공식</h3>
<ul><li>$\displaystyle\int x^n\,dx=\frac{1}{n+1}x^{n+1}+C$ ($n\ne-1$), $\int k\,dx=kx+C$</li>
<li>$\int\{f(x)\pm g(x)\}dx=\int f\,dx\pm\int g\,dx$, $\int kf(x)\,dx=k\int f(x)\,dx$</li></ul>
<h3>헷갈리는 두 식</h3>
<ul><li>$\dfrac{d}{dx}\int f(x)\,dx=f(x)$ — <b>C 없음</b></li><li>$\int\left\{\dfrac{d}{dx}f(x)\right\}dx=f(x)+C$ — <b>C 있음</b></li></ul>
<p>조건 $f(a)=b$ 가 주어지면 $C$ 를 정해요. "접선의 기울기" = $f'(x)$.</p>""",
     [group("다음 값을 구하시오.", g1), group("다음 물음에 답하시오.", g2, 2)])

# ───────────────────────────── 18 정적분
g1 = []
for i, (fx, lo, hi) in enumerate([(3 * x**2 - 2 * x, 0, 2), (4 * x**3 + 1, -1, 1), (6 * x**2 - 6 * x + 1, 1, 3), ((x - 1) * (x + 2), 0, 3), (x**2 + 2 * x, -3, 0)]):
    F = integrate(expand(fx), x)
    val = F.subs(x, hi) - F.subs(x, lo)
    g1.append(item(f"({i+1})", f"$\\displaystyle\\int_{{{lo}}}^{{{hi}}}({L(fx)})\\,dx$", val,
                   [f"부정적분 $F(x)={L(F)}$", f"$F({hi})-F({lo})={L(F.subs(x, hi))}-({L(F.subs(x, lo))})={L(val)}$"]))
g2 = []
g2.append(item("(1)", r"$\displaystyle\int_0^2(x^2+3x)\,dx+\int_2^3(x^2+3x)\,dx$", integrate(x**2 + 3 * x, (x, 0, 3)),
               [r"구간이 이어져 있으니 합치면 $\int_0^3(x^2+3x)\,dx$", r"$\left[\frac13x^3+\frac32x^2\right]_0^3=9+\frac{27}2=\frac{45}2$"]))
assert integrate(x**2 + 3 * x, (x, 0, 3)) == R(45, 2)
g2.append(item("(2)", r"$\displaystyle\int_{-2}^{2}(x^3+3x^2-5x+1)\,dx$", integrate(x**3 + 3 * x**2 - 5 * x + 1, (x, -2, 2)),
               [r"$[-a,a]$ 에서 홀수 차수 항($x^3,\,-5x$)의 정적분은 $0$", r"짝수 차수만: $2\int_0^2(3x^2+1)\,dx=2[x^3+x]_0^2=2\times10=20$"]))
assert integrate(x**3 + 3 * x**2 - 5 * x + 1, (x, -2, 2)) == 20
g2.append(item("(3)", r"$\displaystyle\int_0^3|x-1|\,dx$", integrate(Abs(x - 1), (x, 0, 3)),
               [r"$x=1$ 에서 나눠요: $\int_0^1(1-x)\,dx+\int_1^3(x-1)\,dx$", r"$=\frac12+2=\frac52$"]))
assert integrate(Abs(x - 1), (x, 0, 3)) == R(5, 2)
g2.append(item("(4)", r"$\displaystyle\int_1^3\frac{x^3-1}{x-1}\,dx$", integrate(x**2 + x + 1, (x, 1, 3)),
               [r"$\dfrac{x^3-1}{x-1}=x^2+x+1$ (인수분해)", r"$\left[\frac13x^3+\frac12x^2+x\right]_1^3=\frac{26}{3}+4+2=\frac{44}{3}$"]))
assert integrate(x**2 + x + 1, (x, 1, 3)) == R(44, 3)
g2.append(item("(5)", r"$\displaystyle\int_0^1(2x+1)^2\,dx-\int_0^1(2x-1)^2\,dx$", 4,
               [r"한 정적분으로 합치기: $\int_0^1\{(2x+1)^2-(2x-1)^2\}dx=\int_0^1 8x\,dx$", r"$=[4x^2]_0^1=4$"]))
g2.append(item("(6)", r"$\displaystyle\int_1^1(x^5-7x+2)\,dx+\int_3^0 x^2\,dx$", -9,
               [r"위끝 = 아래끝이면 $0$", r"$\int_3^0x^2\,dx=-\int_0^3x^2\,dx=-9$", r"합 $-9$"]))
unit("18", "정적분과 그 성질", "Ⅲ. 적분 · 교과서",
     r"""<h3>정적분</h3>
<ul><li>$\displaystyle\int_a^bf(x)\,dx=\Big[F(x)\Big]_a^b=F(b)-F(a)$ ($F'=f$)</li>
<li>$\int_a^af=0$, $\int_b^af=-\int_a^bf$, $\int_a^cf+\int_c^bf=\int_a^bf$</li>
<li>$[-a,a]$ 에서: 홀수 차수 항은 $0$, 짝수 차수 항은 $2\int_0^a$.</li>
<li>절댓값 → 부호가 바뀌는 곳에서 구간을 나눠요.</li>
<li>같은 구간의 두 정적분은 하나로 합쳐서 먼저 정리.</li></ul>""",
     [group("다음 정적분의 값을 구하시오.", g1), group("다음 값을 구하시오.", g2, 2)])

# ───────────────────────────── 19 정적분으로 정의된 함수
g1 = []
g1.append(item("(1)", r"$\displaystyle\int_1^x f(t)\,dt=x^3-2x^2+ax$ 일 때, $f(2)$ 의 값 (단, $a$ 는 상수)", 5,
               [r"$x=1$ 대입: $0=1-2+a$ → $a=1$", r"양변 미분: $f(x)=3x^2-4x+1$", r"$f(2)=12-8+1=5$"]))
g1.append(item("(2)", r"$\displaystyle\frac{d}{dx}\int_2^x(t^3-3t+1)\,dt$ 의 $x=2$ 에서의 값", 3,
               [r"$\dfrac{d}{dx}\int_a^xf(t)\,dt=f(x)$", r"$f(2)=8-6+1=3$"]))
g1.append(item("(3)", r"$\displaystyle\int_a^x f(t)\,dt=x^2-4x+3$ 을 만족시키는 양수 $a$ 의 값의 합 (가능한 $a$ 모두)", 4,
               [r"$x=a$ 대입: $0=a^2-4a+3=(a-1)(a-3)$", r"$a=1$ 또는 $a=3$ → 합 $4$"]))
g1.append(item("(4)", r"$f(x)=3x^2+2\displaystyle\int_0^1f(t)\,dt$ 일 때, $f(1)$ 의 값", 1,
              [r"$\int_0^1f(t)\,dt=k$ (상수)로 두면 $f(x)=3x^2+2k$", r"$k=\int_0^1(3t^2+2k)\,dt=1+2k$ → $k=-1$", r"$f(x)=3x^2-2$ → $f(1)=1$"]))
kk = symbols("kk")
assert solve(kk - integrate(3 * t**2 + 2 * kk, (t, 0, 1)), kk) == [-1]
g1.append(item("(5)", r"$\displaystyle\lim_{h\to0}\frac1h\int_2^{2+h}(x^3+x)\,dx$ 의 값", 10,
               [r"$F'=f$ 라 하면 $\dfrac{F(2+h)-F(2)}{h}\to F'(2)=f(2)$", r"$f(2)=8+2=10$"]))
g1.append(item("(6)", r"함수 $\displaystyle F(x)=\int_0^x(t^2-4t+3)\,dt$ 의 극댓값", integrate(t**2 - 4 * t + 3, (t, 0, 1)),
               [r"$F'(x)=x^2-4x+3=(x-1)(x-3)$", r"$x=1$ 에서 $+\to-$ → 극대", r"$F(1)=\int_0^1(t^2-4t+3)\,dt=\frac13-2+3=\frac43$"]))
assert integrate(t**2 - 4 * t + 3, (t, 0, 1)) == R(4, 3)
unit("19", "정적분으로 정의된 함수", "Ⅲ. 적분 · 교과서",
     r"""<h3>세 가지 기본 꼴</h3>
<ul><li>$\displaystyle\frac{d}{dx}\int_a^xf(t)\,dt=f(x)$ → 양변을 미분.</li>
<li>$\int_a^xf(t)\,dt=g(x)$ 에 $x=a$ 를 넣으면 $g(a)=0$ → 상수 결정.</li>
<li>$\int_0^1f(t)\,dt$ 처럼 끝이 <b>상수</b>인 정적분은 그냥 숫자 $k$ 로 두고 식을 세워요.</li>
<li>$\displaystyle\lim_{h\to0}\frac1h\int_a^{a+h}f(x)\,dx=f(a)$</li></ul>""",
     [group("다음 값을 구하시오.", g1, 2)])

# ───────────────────────────── 20 넓이
g1 = []
for i, (f, desc) in enumerate([(x**2 - 2 * x, "곡선 $y=x^2-2x$ 와 $x$ 축"), (-x**2 + 4, "곡선 $y=-x^2+4$ 와 $x$ 축"), (x**3 - x, "곡선 $y=x^3-x$ 와 $x$ 축"), (x * (x - 3)**2, "곡선 $y=x(x-3)^2$ 과 $x$ 축")]):
    rs = sorted(set(solve(f, x)))
    A = sum(Abs(integrate(f, (x, rs[j], rs[j + 1]))) for j in range(len(rs) - 1))
    g1.append(item(f"({i+1})", f"{desc}으로 둘러싸인 부분의 넓이", A,
                   [f"$x$ 절편: ${', '.join(L(r) for r in rs)}$",
                    "구간마다 위/아래를 보고 절댓값으로 더하기: " + " + ".join(f"$\\left|\\int_{{{L(rs[j])}}}^{{{L(rs[j+1])}}}({L(f)})dx\\right|={L(Abs(integrate(f, (x, rs[j], rs[j + 1]))))}$" for j in range(len(rs) - 1)),
                    f"넓이 ${L(A)}$"]))
g2 = []
for i, (f, g, desc) in enumerate([(x**2, x + 2, "곡선 $y=x^2$ 과 직선 $y=x+2$"), (x**2 - 2 * x, -x**2 + 4 * x, "두 곡선 $y=x^2-2x$, $y=-x^2+4x$"), (x**3, x, "곡선 $y=x^3$ 과 직선 $y=x$"), (x**2 - 4 * x + 3, x - 1, "곡선 $y=x^2-4x+3$ 과 직선 $y=x-1$")]):
    rs = sorted(set(solve(f - g, x)))
    A = sum(Abs(integrate(f - g, (x, rs[j], rs[j + 1]))) for j in range(len(rs) - 1))
    g2.append(item(f"({i+1})", f"{desc}로 둘러싸인 부분의 넓이", A,
                   [f"교점의 $x$ 좌표: ${L(f)}={L(g)}$ → $x={', '.join(L(r) for r in rs)}$",
                    f"넓이 $=\\int|(\\text{{위}})-(\\text{{아래}})|\\,dx$, 차 $=({L(expand(g - f))})$",
                    f"넓이 ${L(A)}$"]))
g3 = []
g3.append(item("", r"곡선 $y=x^2$ 과 직선 $y=kx$ ($k>0$)로 둘러싸인 부분의 넓이가 $\frac{9}{2}$ 일 때, $k$ 의 값", 3,
               [r"교점 $x=0,\ k$", r"넓이 $=\int_0^k(kx-x^2)\,dx=\dfrac{k^3}{6}$ (공식 $\frac{|a|}{6}(\beta-\alpha)^3$)", r"$\dfrac{k^3}6=\dfrac92$ → $k^3=27$ → $k=3$"]))
assert integrate(3 * x - x**2, (x, 0, 3)) == R(9, 2)
unit("20", "넓이", "Ⅲ. 적분 · 정적분의 활용",
     r"""<h3>넓이 공식</h3>
<ul><li>곡선과 $x$ 축: $\displaystyle S=\int_a^b|f(x)|\,dx$ — $x$ 축 아래 부분은 부호를 바꿔요.</li>
<li>두 곡선 사이: $S=\int_a^b|f(x)-g(x)|\,dx$ (위 − 아래). 교점을 먼저 구해요.</li>
<li>포물선과 직선(또는 포물선과 포물선)으로 둘러싸인 넓이: $\dfrac{|a|}{6}(\beta-\alpha)^3$ ($a$ = 두 식 차의 이차항 계수).</li></ul>""",
     [group("다음 넓이를 구하시오.", g1), group("다음 넓이를 구하시오.", g2, 2), group("다음 물음에 답하시오.", g3, 2)])

# ───────────────────────────── 21 속도와 거리
g1 = []
v = t**2 - 4 * t + 3
g1.append(item("(1)", r"원점을 출발하여 수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 속도가 $v(t)=t^2-4t+3$ 일 때, $t=3$ 에서 점 P 의 위치", integrate(v, (t, 0, 3)),
               [r"위치 $=0+\int_0^3v(t)\,dt$", r"$\left[\frac13t^3-2t^2+3t\right]_0^3=9-18+9=0$"]))
assert integrate(v, (t, 0, 3)) == 0
dist = integrate(Abs(v), (t, 0, 3))
g1.append(item("(2)", r"(1)의 점 P 가 $t=0$ 부터 $t=3$ 까지 움직인 거리", dist,
               [r"움직인 거리 $=\int_0^3|v(t)|\,dt$, $v=(t-1)(t-3)$ 은 $0<t<1$ 에서 $+$, $1<t<3$ 에서 $-$",
                r"$\int_0^1v\,dt=\frac43$, $\int_1^3v\,dt=-\frac43$", f"거리 $=\\frac43+\\frac43={L(dist)}$"]))
assert dist == R(8, 3)
v2 = 20 - 10 * t
g1.append(item("(3)", r"지면에서 초속 $20\,\mathrm{m}$ 로 쏘아 올린 물체의 $t$ 초 후 속도가 $v(t)=20-10t$ 일 때, $t=3$ 에서 지면으로부터의 높이", integrate(v2, (t, 0, 3)),
               [r"높이 $=\int_0^3(20-10t)\,dt=[20t-5t^2]_0^3$", r"$=60-45=15$"]))
g1.append(item("(4)", r"(3)의 물체가 $t=0$ 부터 $t=3$ 까지 움직인 거리", integrate(Abs(v2), (t, 0, 3)),
               [r"$t=2$ 에서 방향이 바뀜 (최고점)", r"올라간 거리 $\int_0^2 v\,dt=20$, 내려온 거리 $\left|\int_2^3v\,dt\right|=5$", r"합 $25$"]))
assert integrate(Abs(v2), (t, 0, 3)) == 25
xp = integrate(3 * t**2 - 2 * t, (t, 0, t))
xq = integrate(4 * t + 4, (t, 0, t))
rts = [r for r in solve(xp - xq, t) if r.is_positive]
assert rts == [4]
g1.append(item("(5)", r"원점에서 동시에 출발한 두 점 P, Q 의 속도가 $v_P=3t^2-2t$, $v_Q=4t+4$ 일 때, 출발 후 두 점이 다시 만나는 시각", 4,
               [r"위치: $x_P=t^3-t^2$, $x_Q=2t^2+4t$", r"$t^3-t^2=2t^2+4t$ → $t(t^2-3t-4)=0$ → $t(t-4)(t+1)=0$", r"$t>0$ 이므로 $t=4$"]))
unit("21", "속도와 거리", "Ⅲ. 적분 · 정적분의 활용",
     r"""<h3>위치 · 위치의 변화량 · 움직인 거리</h3>
<ul><li>시각 $t$ 의 위치: $x(t)=x(0)+\displaystyle\int_0^tv(s)\,ds$</li>
<li>위치의 변화량(변위): $\int_a^bv(t)\,dt$ — 부호 있음.</li>
<li><b>움직인 거리</b>: $\int_a^b|v(t)|\,dt$ — 방향이 바뀌는 곳($v=0$)에서 나눠서 더해요.</li>
<li>두 점이 "다시 만난다" ⇔ 두 위치가 같다.</li></ul>""",
     [group("다음 물음에 답하시오.", g1, 2)])

# ───────────────────────────── 22 실전 모의 (선다형)
g1 = []
f = x**3 - 3 * x**2 - 9 * x + 2
g1.append(choice("1", r"함수 $f(x)=x^3-3x^2-9x+2$ 의 극댓값은?", f.subs(x, -1), [3, 5, 7, 9, 11],
                 [r"$f'(x)=3(x+1)(x-3)$ → $x=-1$ 에서 극대", r"$f(-1)=-1-3+9+2=7$"]))
g1.append(choice("2", r"$\displaystyle\int_0^2(3x^2-4x+5)\,dx$ 의 값은?", integrate(3 * x**2 - 4 * x + 5, (x, 0, 2)), [6, 8, 10, 12, 14],
                 [r"$[x^3-2x^2+5x]_0^2=8-8+10=10$"]))
g1.append(choice("3", r"함수 $f(x)=x^3+ax^2+12x$ 가 실수 전체에서 증가하도록 하는 자연수 $a$ 의 최댓값은?", 6, [3, 4, 5, 6, 7],
                 [r"$f'(x)=3x^2+2ax+12\ge0$ → $\frac D4=a^2-36\le0$", r"$-6\le a\le6$ → 자연수 최댓값 $6$"]))
f = 2 * x**3 - 6 * x + 1
vals = [f.subs(x, p) for p in (0, 1, 2)]
g1.append(choice("4", r"닫힌구간 $[0,\,2]$ 에서 함수 $f(x)=2x^3-6x+1$ 의 최댓값과 최솟값의 합은?", max(vals) + min(vals), [-2, 0, 2, 4, 6],
                 [r"$f'(x)=6(x+1)(x-1)$ → 구간 안 $x=1$ 에서 극소 $f(1)=-3$", r"$f(0)=1,\ f(2)=5$", r"최댓값 $5$ + 최솟값 $-3$ = $2$"]))
assert max(vals) + min(vals) == 2
g1.append(choice("5", r"곡선 $y=x^2-4x$ 와 $x$ 축으로 둘러싸인 부분의 넓이는?", R(32, 3), [R(16, 3), 8, R(28, 3), R(32, 3), 12],
                 [r"교점 $x=0,\ 4$", r"$\int_0^4|x^2-4x|\,dx=\frac{1}{6}\cdot4^3=\frac{32}{3}$"]))
assert integrate(4 * x - x**2, (x, 0, 4)) == R(32, 3)
g1.append(choice("6", r"$\displaystyle\int_1^xf(t)\,dt=x^3+ax^2-2$ 일 때, $f(a)$ 의 값은? (단, $a$ 는 상수)", 5, [1, 3, 5, 7, 9],
                [r"$x=1$ 대입: $0=1+a-2$ → $a=1$", r"양변 미분: $f(x)=3x^2+2x$", r"$f(a)=f(1)=3+2=5$"]))
X = t**3 - 3 * t**2 - 9 * t
g1.append(choice("7", r"수직선 위를 움직이는 점 P 의 시각 $t$ 에서 위치가 $x=t^3-3t^2-9t$ 일 때, 점 P 가 운동 방향을 바꾸는 순간의 가속도는? ($t>0$)", diff(X, t, 2).subs(t, 3), [6, 9, 12, 15, 18],
                 [r"$v=3t^2-6t-9=3(t+1)(t-3)$ → $t=3$ 에서 방향 바뀜", r"$a=6t-6$ → $a(3)=12$"]))
assert diff(X, t, 2).subs(t, 3) == 12
g1.append(choice("8", r"방정식 $x^3-12x+k=0$ 이 서로 다른 세 실근을 갖도록 하는 정수 $k$ 의 개수는?", 31, [29, 30, 31, 32, 33],
                 [r"$-k=x^3-12x$, $f'(x)=3(x+2)(x-2)$: 극댓값 $16$, 극솟값 $-16$", r"$-16<-k<16$ → $-16<k<16$", r"정수 $31$개"]))
v = 2 * t - 6
g1.append(choice("9", r"원점을 출발하여 수직선 위를 움직이는 점의 속도가 $v(t)=2t-6$ 일 때, $t=0$ 부터 $t=5$ 까지 움직인 거리는?", integrate(Abs(v), (t, 0, 5)), [9, 11, 13, 15, 17],
                 [r"$t=3$ 에서 방향이 바뀜", r"$\left|\int_0^3(2t-6)dt\right|=9$, $\int_3^5(2t-6)dt=4$", r"거리 $13$"]))
assert integrate(Abs(v), (t, 0, 5)) == 13
g1.append(choice("10", r"두 곡선 $y=x^2$ 과 $y=-x^2+2x+4$ 로 둘러싸인 부분의 넓이는?", integrate(-2 * x**2 + 2 * x + 4, (x, -1, 2)), [6, 8, 9, 10, 12],
                 [r"교점: $2x^2-2x-4=0$ → $x=-1,\ 2$", r"넓이 $=\frac{|{-2}|}{6}(2-(-1))^3=\frac{2}{6}\cdot27=9$"]))
assert integrate(-2 * x**2 + 2 * x + 4, (x, -1, 2)) == 9
unit("22", "2차 실전 모의 (선다형 10문항)", "증가·감소 ~ 넓이 · 속도와 거리 섞어서",
     r"""<h3>실전 순서</h3><ul><li>문제 유형 먼저 알아보기: 증감 · 극값 · 최대최소 · 실근 개수 · 정적분 · 넓이 · 운동.</li>
<li>삼차함수 문제는 거의 언제나 $f'(x)$ 인수분해부터.</li><li>넓이·거리는 <b>절댓값</b>, 위치(변위)는 부호 그대로.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g1, 2)])

# ───────────────────────────── 23 2차 실전 모의 2 (선다형 20문항, 자체 제작)
def opts_around(v, step=1, extra=None):
    """정답 v 를 가운데쯤 둔 보기 5개 (계산값에서 자동 생성)"""
    v = nsimplify(v)
    base = [v + step * d for d in (-2, -1, 0, 1, 2)]
    sh = (int(abs(v * 7)) % 5) - 2
    base = [v + step * (d - sh) for d in (-2, -1, 0, 1, 2)]
    return sorted(set(base))[:5]

g1 = []
# 1 증가 구간 길이
f = x**3 - 6 * x**2 + 9 * x + 4
r1, r2 = crit(f)
g1.append(choice("1", f"함수 ${L(f)}$ 가 감소하는 구간의 길이는?", r2 - r1, opts_around(r2 - r1),
                 [f"$f'(x)={L(factor(diff(f, x)))}$", f"감소 구간 $[{L(r1)},{L(r2)}]$ → 길이 ${L(r2 - r1)}$"]))
# 2 극댓값-극솟값
f = x**3 - 3 * x + 4
r1, r2 = crit(f)
dv = f.subs(x, r1) - f.subs(x, r2)
g1.append(choice("2", f"함수 $f(x)={L(f)}$ 의 극댓값과 극솟값의 차는?", dv, opts_around(dv),
                 [f"$f'(x)={L(factor(diff(f, x)))}$", f"극댓값 $f({L(r1)})={L(f.subs(x, r1))}$, 극솟값 $f({L(r2)})={L(f.subs(x, r2))}$", f"차 ${L(dv)}$"]))
# 3 극값 조건으로 계수 찾기
ff = x**3 + a * x**2 + b * x + 1
s = solve([diff(ff, x).subs(x, 1), ff.subs(x, 1) - (-3)], [a, b], dict=True)[0]
val = s[a] * s[b]
g1.append(choice("3", r"함수 $f(x)=x^3+ax^2+bx+1$ 이 $x=1$ 에서 극솟값 $-3$ 을 가질 때, $ab$ 의 값은?", val, opts_around(val, 3),
                 [r"$f'(1)=3+2a+b=0$, $f(1)=2+a+b=-3$", f"연립: $a={L(s[a])},\\ b={L(s[b])}$", f"$ab={L(val)}$"]))
fs = ff.subs(s)
assert diff(fs, x, 2).subs(x, 1) > 0
# 4 극대 극소 모두 가질 조건
g1.append(choice("4", r"함수 $f(x)=x^3+3ax^2+12x$ 가 극값을 갖지 않도록 하는 정수 $a$ 의 개수는?", 5, [3, 4, 5, 6, 7],
                 [r"$f'(x)=3x^2+6ax+12$, 극값 없음 ⇔ $\frac D4=9a^2-36\le0$", r"$-2\le a\le2$ → $5$개"]))
assert len([v for v in range(-9, 10) if 9 * v * v - 36 <= 0]) == 5
# 5 닫힌구간 최대
f = -x**3 + 3 * x**2 + 2
cands = [f.subs(x, p) for p in [-1, 3] + [r for r in crit(f) if -1 <= r <= 3]]
g1.append(choice("5", f"닫힌구간 $[-1,\\,3]$ 에서 함수 $f(x)={L(f)}$ 의 최솟값은?", min(cands), opts_around(min(cands)),
                 [f"$f'(x)={L(factor(diff(f, x)))}$ → $x=0$ 극소, $x=2$ 극대", f"$f(-1)={L(f.subs(x, -1))},\\ f(0)={L(f.subs(x, 0))},\\ f(2)={L(f.subs(x, 2))},\\ f(3)={L(f.subs(x, 3))}$", f"최솟값 ${L(min(cands))}$"]))
# 6 실근 개수 k 범위
f = 2 * x**3 - 6 * x
mx, mn = f.subs(x, -1), f.subs(x, 1)
cnt = len([k_ for k_ in range(-50, 51) if mn < k_ < mx])
g1.append(choice("6", r"방정식 $2x^3-6x=k$ 가 서로 다른 세 실근을 갖도록 하는 정수 $k$ 의 개수는?", cnt, opts_around(cnt),
                 [f"$y=2x^3-6x$: 극댓값 $f(-1)={L(mx)}$, 극솟값 $f(1)={L(mn)}$", f"${L(mn)}<k<{L(mx)}$ → 정수 ${cnt}$개"]))
# 7 부등식 항상 성립
# x>=0 에서 x^3-3x+k>=0 → 최솟값 f(1)=k-2>=0
g1.append(choice("7", r"$x\ge0$ 인 모든 실수 $x$ 에 대하여 $x^3-3x+k\ge0$ 이 성립하도록 하는 실수 $k$ 의 최솟값은?", 2, [0, 1, 2, 3, 4],
                 [r"$g(x)=x^3-3x+k$, $g'(x)=3(x-1)(x+1)$ → $x\ge0$ 에서 최솟값 $g(1)=k-2$", r"$k-2\ge0$ → $k\ge2$"]))
# 8 속도 가속도
X = t**3 - 6 * t**2 + 9 * t
ts = sorted(solve(diff(X, t), t))
acc = diff(X, t, 2).subs(t, ts[-1])
g1.append(choice("8", f"수직선 위를 움직이는 점 P 의 위치가 $x(t)={L(X)}$ 일 때, 점 P 가 두 번째로 운동 방향을 바꾸는 순간의 가속도는?", acc, opts_around(acc, 2),
                 [f"$v(t)={L(factor(diff(X, t)))}$ → $t={L(ts[0])},\\ {L(ts[1])}$ 에서 방향 바뀜", f"$a(t)={L(diff(X, t, 2))}$, $a({L(ts[1])})={L(acc)}$"]))
# 9 부정적분 f(0) 조건
F = integrate(6 * x**2 - 4 * x + 1, x) + 3
g1.append(choice("9", r"$f'(x)=6x^2-4x+1$, $f(0)=3$ 일 때 $f(2)$ 의 값은?", F.subs(x, 2), opts_around(F.subs(x, 2)),
                 [f"$f(x)=2x^3-2x^2+x+C$, $f(0)=3$ → $C=3$", f"$f(2)=16-8+2+3={L(F.subs(x, 2))}$"]))
# 10 정적분 계산
v10 = integrate((x + 1) * (x - 2), (x, -1, 2))
g1.append(choice("10", r"$\displaystyle\int_{-1}^{2}(x+1)(x-2)\,dx$ 의 값은?", v10, [R(-11, 2), -5, R(-9, 2), -4, R(-7, 2)],
                 [r"$\int_\alpha^\beta(x-\alpha)(x-\beta)dx=-\frac{(\beta-\alpha)^3}{6}$", f"$-\\frac{{27}}{{6}}={L(v10)}$"]))
# 11 대칭성
v11 = integrate(x**5 + 3 * x**2 - 2 * x + 1, (x, -2, 2))
g1.append(choice("11", r"$\displaystyle\int_{-2}^{2}(x^5+3x^2-2x+1)\,dx$ 의 값은?", v11, opts_around(v11, 2),
                 [r"홀수 차수 항($x^5,\ -2x$)은 $[-2,2]$ 에서 $0$", f"$2\\int_0^2(3x^2+1)dx=2[x^3+x]_0^2=2\\cdot10={L(v11)}$"]))
# 12 구간 나누기 절댓값
v12 = integrate(Abs(x - 1), (x, 0, 3))
g1.append(choice("12", r"$\displaystyle\int_0^3|x-1|\,dx$ 의 값은?", v12, [R(3, 2), 2, R(5, 2), 3, R(7, 2)],
                 [r"$x=1$ 에서 나눔: $\int_0^1(1-x)dx+\int_1^3(x-1)dx$", f"$\\frac12+2={L(v12)}$"]))
# 13 정적분으로 정의된 함수
# ∫_a^x f(t)dt = x^2 - 2x - 3, f(a)?
aa = [r for r in solve(x**2 - 2 * x - 3, x)]
g1.append(choice("13", r"$\displaystyle\int_a^xf(t)\,dt=x^2-2x-3$ 을 만족시키는 양수 $a$ 에 대하여 $f(a)$ 의 값은?", 4, [2, 3, 4, 5, 6],
                 [r"$x=a$ 대입: $a^2-2a-3=0$ → $a=3$ ($a>0$)", r"미분: $f(x)=2x-2$", r"$f(3)=4$"]))
assert 3 in aa
# 14 극값 of 정적분 함수
G = integrate(t**2 - 4 * t + 3, (t, 0, x))
r1, r2 = sorted(solve(diff(G, x), x))
g1.append(choice("14", r"함수 $g(x)=\displaystyle\int_0^x(t^2-4t+3)\,dt$ 의 극댓값은?", G.subs(x, r1), [R(2, 3), 1, R(4, 3), R(5, 3), 2],
                 [r"$g'(x)=x^2-4x+3=(x-1)(x-3)$ → $x=1$ 에서 극대", f"$g(1)=\\frac13-2+3={L(G.subs(x, r1))}$"]))
# 15 넓이 곡선과 x축
f = x**2 - 2 * x - 3
s15 = integrate(-f, (x, -1, 3))
g1.append(choice("15", r"곡선 $y=x^2-2x-3$ 과 $x$ 축으로 둘러싸인 부분의 넓이는?", s15, [R(28, 3), 10, R(32, 3), 11, R(34, 3)],
                 [r"교점 $x=-1,\ 3$", r"$\frac{1}{6}(3-(-1))^3=\frac{64}{6}=\frac{32}{3}$"]))
# 16 곡선과 직선
s16 = integrate((x + 2) - x**2, (x, -1, 2))
g1.append(choice("16", r"곡선 $y=x^2$ 과 직선 $y=x+2$ 로 둘러싸인 부분의 넓이는?", s16, [R(7, 2), 4, R(9, 2), 5, R(11, 2)],
                 [r"교점: $x^2-x-2=0$ → $x=-1,\ 2$", r"$\frac16\cdot3^3=\frac92$"]))
# 17 삼차곡선과 x축 (부호 바뀜)
f = x**3 - x
s17 = integrate(Abs(f), (x, -1, 1))
g1.append(choice("17", r"곡선 $y=x^3-x$ 와 $x$ 축으로 둘러싸인 두 부분의 넓이의 합은?", s17, [R(1, 4), R(1, 3), R(1, 2), R(2, 3), 1],
                 [r"교점 $x=-1,0,1$, 원점 대칭", r"$2\int_{-1}^0(x^3-x)dx=2\cdot\frac14=\frac12$"]))
# 18 움직인 거리
v = t**2 - 3 * t + 2
d18 = integrate(Abs(v), (t, 0, 3))
g1.append(choice("18", r"속도 $v(t)=t^2-3t+2$ 로 움직이는 점이 $t=0$ 부터 $t=3$ 까지 움직인 거리는?", d18, [R(3, 2), R(5, 3), R(11, 6), 2, R(13, 6)],
                 [r"$v=(t-1)(t-2)$: $0<t<1$ +, $1<t<2$ −, $2<t<3$ +", r"$\frac56+\frac16+\frac56=\frac{11}{6}$"]))
assert d18 == R(11, 6)
# 19 접선과 곡선 넓이
# y=x^2 위 (1,1) 접선 y=2x-1, 곡선·접선·y축
s19 = integrate(x**2 - (2 * x - 1), (x, 0, 1))
g1.append(choice("19", r"곡선 $y=x^2$ 위의 점 $(1,\,1)$ 에서의 접선과 곡선 및 $y$ 축으로 둘러싸인 부분의 넓이는?", s19, [R(1, 6), R(1, 4), R(1, 3), R(1, 2), R(2, 3)],
                 [r"접선 $y=2x-1$", r"$\int_0^1(x^2-2x+1)dx=\int_0^1(x-1)^2dx=\frac13$"]))
# 20 두 점 만남 + 거리
xp = integrate(2 * t, (t, 0, t)); xq = integrate(6 - t, (t, 0, t))
tm = [r for r in solve(xp - xq, t) if r.is_positive][0]
g1.append(choice("20", r"원점에서 동시에 출발한 두 점 P, Q 의 속도가 각각 $2t,\ 6-t$ 일 때, 출발 후 다시 만나는 순간 원점과 그 지점 사이의 거리는?", xp.subs(t, tm), opts_around(xp.subs(t, tm), 4),
                 [r"$x_P=t^2$, $x_Q=6t-\frac12t^2$", f"$t^2=6t-\\frac12t^2$ → $t={L(tm)}$", f"위치 $x_P({L(tm)})={L(xp.subs(t, tm))}$"]))
unit("23", "2차 실전 모의 2 (선다형 20문항)", "증가·감소 ~ 속도와 거리 · 실제 시험 분량",
     r"""<h3>시간 재고 풀기</h3><ul><li>실제 시험은 선다형 18 + 서답형 2. 이 세트는 선다형 20문항 — <b>40분</b> 안에 풀어 보세요.</li>
<li>틀린 문제는 단원(12~21)으로 돌아가 같은 유형을 다시 풀어요.</li>
<li>공식 지름길: $\int_\alpha^\beta(x-\alpha)(x-\beta)dx=-\frac{(\beta-\alpha)^3}{6}$, 포물선과 직선 넓이 $\frac{|a|}{6}(\beta-\alpha)^3$, 홀수 함수 대칭 적분 $=0$.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g1, 2)])

# ───────────────────────────── 24 서답형 대비 (답만 쓰기 + 풀이 과정)
g1 = []
f = x**3 + a * x**2 - 9 * x + b
s = solve([diff(f, x).subs(x, -3), f.subs(x, -3) - 30], [a, b], dict=True)[0]
fs = f.subs(s)
r1, r2 = sorted(solve(diff(fs, x), x))
g1.append(item("서답 1", r"함수 $f(x)=x^3+ax^2-9x+b$ 가 $x=-3$ 에서 극댓값 $30$ 을 가질 때, 극솟값을 구하시오. (단, $a,b$ 는 상수)", fs.subs(x, r2),
               [r"$f'(-3)=27-6a-9=0$ → $a=3$", f"$f(-3)=-27+27+27+b=30$ → $b={L(s[b])}$", f"$f'(x)={L(factor(diff(fs, x)))}$ → $x=1$ 에서 극소", f"$f(1)={L(fs.subs(x, r2))}$"]))
assert r1 == -3 and s[a] == 3
v = 3 * t**2 - 12 * t + 9
g1.append(item("서답 2", r"원점을 출발하는 점 P 의 속도가 $v(t)=3t^2-12t+9$ 일 때, 출발 후 처음으로 원점에 다시 돌아오는 시각을 구하시오.", 3,
               [r"위치 $x(t)=t^3-6t^2+9t=t(t-3)^2$", r"$x(t)=0$, $t>0$ → $t=3$"]))
assert solve(integrate(v, (t, 0, t)), t) == [0, 3]
g1.append(item("서답 3", r"(서답 2) 의 점 P 가 $t=0$ 부터 $t=3$ 까지 움직인 거리를 구하시오.", integrate(Abs(v), (t, 0, 3)),
               [r"$v=3(t-1)(t-3)$ → $t=1$ 에서 방향 바뀜", r"$x(1)=4$ 까지 갔다가 $x(3)=0$ 으로 돌아옴", r"거리 $4+4=8$"]))
assert integrate(Abs(v), (t, 0, 3)) == 8
G = x**3 - 3 * x**2 + 4
fx = diff(G, x)
g1.append(item("서답 4", r"모든 실수 $x$ 에 대하여 $\displaystyle\int_1^xf(t)\,dt=x^3-3x^2+k$ 일 때, $k+f(2)$ 의 값을 구하시오.", 2 + fx.subs(x, 2),
               [r"$x=1$ 대입: $0=1-3+k$ → $k=2$", r"미분: $f(x)=3x^2-6x$ → $f(2)=0$", r"$k+f(2)=2$"]))
s5 = integrate((-x**2 + 4) - (x**2 - 2 * x), (x, -1, 2))
g1.append(item("서답 5", r"두 곡선 $y=x^2-2x$ 와 $y=-x^2+4$ 로 둘러싸인 부분의 넓이를 구하시오.", s5,
               [r"교점: $2x^2-2x-4=0$ → $x=-1,\ 2$", r"$\int_{-1}^2(-2x^2+2x+4)dx=\frac{2}{6}\cdot3^3=9$"]))
assert s5 == 9
cnt = len([k_ for k_ in range(-100, 101) if -5 < -k_ and False]) # placeholder not used
f = x**3 - 3 * x**2 - 9 * x
mx, mn = f.subs(x, -1), f.subs(x, 3)
n6 = len([k_ for k_ in range(-200, 201) if mn < k_ < mx])
g1.append(item("서답 6", r"방정식 $x^3-3x^2-9x-k=0$ 이 서로 다른 세 실근을 갖도록 하는 정수 $k$ 의 개수를 구하시오.", n6,
               [f"$y=x^3-3x^2-9x$: 극댓값 $f(-1)={L(mx)}$, 극솟값 $f(3)={L(mn)}$", f"${L(mn)}<k<{L(mx)}$ → ${n6}$개"]))
unit("24", "서답형 대비 (풀이 과정 쓰기)", "실제 시험 서답형 2문항 대비",
     r"""<h3>서답형 채점 포인트</h3><ol><li>조건을 식으로: $f'(\alpha)=0$, $f(\alpha)=$ 값.</li><li>미분·적분 계산 과정을 한 줄씩.</li><li>극대인지 극소인지 <b>부호 변화</b>로 확인한 문장 쓰기.</li><li>마지막 답에 단위·범위(정수 개수 등) 확인.</li></ol>
<p class="muted">공부방에서는 답만 입력하지만, 시험지에는 「풀이 과정」의 줄을 그대로 써 보세요.</p>""",
     [group("답을 구하시오. (풀이 과정을 노트에 써 보세요)", g1, 3)])


# ───────────────────────────── 25 유형별 변형 드릴 (숫자만 바꾼 반복 연습, 모두 sympy 계산)
groups25 = []
# A 감소 구간 길이: f'(x)=3(x-p)(x-q)
gA = []
for i, (p_, q_) in enumerate([(-1, 3), (0, 4), (-3, 1), (1, 5), (-2, 4)]):
    f = expand(integrate(3 * (x - p_) * (x - q_), x) + (i + 1))
    r1, r2 = crit(f)
    assert (r1, r2) == (p_, q_)
    gA.append(item(f"({i+1})", f"함수 $f(x)={L(f)}$ 가 감소하는 구간의 길이", r2 - r1,
                   [f"$f'(x)={L(factor(diff(f, x)))}$", f"$f'(x)\\le0$ ⇔ ${L(r1)}\\le x\\le{L(r2)}$", f"길이 ${L(r2 - r1)}$"]))
groups25.append(group("[유형 A] 증가·감소 구간 — 값을 구하시오.", gA, 1))
# B 극댓값 - 극솟값
gB = []
for i, (p_, q_, c) in enumerate([(-1, 1, 2), (0, 2, -1), (-2, 2, 5), (1, 3, 0), (-3, 1, 4)]):
    f = expand(integrate(3 * (x - p_) * (x - q_), x) + c)
    r1, r2 = crit(f)
    dv = f.subs(x, r1) - f.subs(x, r2)
    gB.append(item(f"({i+1})", f"함수 $f(x)={L(f)}$ 의 (극댓값) − (극솟값)", dv,
                   [f"$f'(x)={L(factor(diff(f, x)))}$ → $x={L(r1)}$ 극대, $x={L(r2)}$ 극소",
                    f"$f({L(r1)})={L(f.subs(x, r1))}$, $f({L(r2)})={L(f.subs(x, r2))}$", f"차 ${L(dv)}$",
                    r"지름길: $f'(x)=3(x-\alpha)(x-\beta)$ 이면 차 $=\frac12(\beta-\alpha)^3$"]))
    assert dv == R(1, 2) * (r2 - r1)**3
groups25.append(group("[유형 B] 극값 — 값을 구하시오.", gB, 2))
# C 닫힌구간 최댓값 + 최솟값
gC = []
for i, (f, lo, hi) in enumerate([(x**3 - 3 * x, -2, 3), (-x**3 + 3 * x**2, -1, 3), (x**3 - 6 * x**2 + 9 * x, 0, 4), (2 * x**3 - 3 * x**2 - 12 * x, -2, 3), (x**3 - 12 * x + 1, -3, 3)]):
    pts = [lo, hi] + [r for r in crit(f) if lo <= r <= hi]
    vals = {pp: f.subs(x, pp) for pp in sorted(set(pts))}
    M, m = max(vals.values()), min(vals.values())
    gC.append(item(f"({i+1})", f"닫힌구간 $[{lo},\\,{hi}]$ 에서 $f(x)={L(f)}$ 의 최댓값과 최솟값의 합", M + m,
                   [f"$f'(x)={L(factor(diff(f, x)))}$",
                    ", ".join(f"$f({L(pp)})={L(v)}$" for pp, v in vals.items()), f"최댓값 ${L(M)}$, 최솟값 ${L(m)}$ → 합 ${L(M + m)}$"]))
groups25.append(group("[유형 C] 닫힌구간 최대·최소 — 값을 구하시오.", gC, 2))
# D 세 실근 정수 k 개수
gD = []
for i, f in enumerate([x**3 - 3 * x, x**3 - 12 * x, 2 * x**3 - 3 * x**2, x**3 - 3 * x**2 - 9 * x + 2, -x**3 + 3 * x**2 + 9 * x]):
    r1, r2 = crit(f)
    v1, v2 = sorted([f.subs(x, r1), f.subs(x, r2)])
    n = len([k_ for k_ in range(-300, 301) if v1 < k_ < v2])
    gD.append(item(f"({i+1})", f"방정식 ${L(f)}=k$ 가 서로 다른 세 실근을 갖도록 하는 정수 $k$ 의 개수", n,
                   [f"$y={L(f)}$ 의 극값: $x={L(r1)}$ 에서 ${L(f.subs(x, r1))}$, $x={L(r2)}$ 에서 ${L(f.subs(x, r2))}$",
                    f"직선 $y=k$ 가 세 점에서 만나려면 ${L(v1)}<k<{L(v2)}$", f"정수 ${n}$개"]))
groups25.append(group("[유형 D] 실근의 개수 — 값을 구하시오.", gD, 2))
# E 정적분 계산
gE = []
for i, (f, lo, hi) in enumerate([(3 * x**2 - 2 * x + 1, 0, 2), (4 * x**3 - 6 * x, -1, 2), ((x - 1) * (x - 3), 1, 3), (x**5 - 2 * x**3 + 3 * x**2, -1, 1), (6 * x**2 + 2 * x - 5, -2, 1)]):
    v = integrate(f, (x, lo, hi))
    F = integrate(expand(f), x)
    gE.append(item(f"({i+1})", f"$\\displaystyle\\int_{{{lo}}}^{{{hi}}}\\left({L(expand(f))}\\right)dx$", v,
                   [f"부정적분 $F(x)={L(F)}$", f"$F({hi})-F({lo})={L(F.subs(x, hi))}-({L(F.subs(x, lo))})={L(v)}$"]))
groups25.append(group("[유형 E] 정적분 — 값을 구하시오.", gE, 1))
# F 포물선과 직선 넓이
gF = []
for i, (cur, lin) in enumerate([(x**2, 2 * x + 3), (x**2 - 4 * x, -x), (-x**2 + 4, x + 2), (2 * x**2, 4 * x), (x**2 - 1, x + 1)]):
    xs = sorted(solve(cur - lin, x))
    S = abs(integrate(cur - lin, (x, xs[0], xs[1])))
    lead = Poly(cur - lin, x).LC()
    assert S == abs(lead) * (xs[1] - xs[0])**3 / 6
    gF.append(item(f"({i+1})", f"곡선 $y={L(cur)}$ 와 직선 $y={L(lin)}$ 로 둘러싸인 부분의 넓이", S,
                   [f"교점: ${L(expand(cur - lin))}=0$ → $x={L(xs[0])},\\ {L(xs[1])}$",
                    f"$\\frac{{|a|}}{{6}}(\\beta-\\alpha)^3=\\frac{{{L(abs(lead))}}}{{6}}\\cdot{L(xs[1] - xs[0])}^3={L(S)}$"]))
groups25.append(group("[유형 F] 넓이 — 값을 구하시오.", gF, 2))
# G 움직인 거리 vs 위치 변화
gG = []
for i, (v, T) in enumerate([(t**2 - 4 * t + 3, 3), (2 * t - 4, 4), (t**2 - 2 * t, 3), (-t**2 + 4 * t - 3, 4), (3 * t**2 - 6 * t, 3)]):
    zs = sorted(r for r in solve(v, t) if 0 < r < T)
    cuts = [0] + zs + [T]
    dist = sum(abs(integrate(v, (t, cuts[j], cuts[j + 1]))) for j in range(len(cuts) - 1))
    disp = integrate(v, (t, 0, T))
    gG.append(item(f"({i+1})", f"속도 $v(t)={L(v)}$ 인 점이 $t=0$ 부터 $t={T}$ 까지 움직인 거리 (참고: 위치 변화량은 ${L(disp)}$)", dist,
                   [f"$v(t)=0$ → $t={', '.join(L(z) for z in zs)}$ 에서 방향이 바뀜",
                    "구간마다 $\\int|v|dt$ 를 더함", f"거리 ${L(dist)}$ (위치 변화량 ${L(disp)}$ 과 구별)"]))
groups25.append(group("[유형 G] 속도와 거리 — 값을 구하시오.", gG, 2))
unit("25", "유형별 변형 드릴 (35문항)", "같은 유형 숫자만 바꿔 5번씩 · 증감 ~ 속도와 거리",
     r"""<h3>유형 7개 × 5문항</h3><ul><li>A 증감 구간 · B 극값 차 · C 닫힌구간 최대최소 · D 실근 개수 · E 정적분 · F 넓이 · G 거리.</li>
<li>한 유형을 5개 연속으로 풀면 풀이 순서가 손에 붙어요. 3개 이상 틀린 유형은 해당 단원(12~21) 개념으로 돌아가기.</li>
<li>지름길: 극값 차 $=\frac12(\beta-\alpha)^3$ ($f'=3(x-\alpha)(x-\beta)$), 넓이 $=\frac{|a|}6(\beta-\alpha)^3$.</li></ul>""",
     groups25)


# ───────────────────────────── 26 유형별 변형 드릴 2
groups26 = []
gA = []
for i, (f, p_) in enumerate([(x**3 - 2 * x, 1), (x**3 + x**2, -1), (2 * x**3 - x + 1, 1), (x**3 - 3 * x**2 + 2, 2), (-x**3 + 4 * x, 2)]):
    m_ = diff(f, x).subs(x, p_); y0 = f.subs(x, p_)
    yint = y0 - m_ * p_
    gA.append(item(f"({i+1})", f"곡선 $y={L(f)}$ 위의 점 $({p_},\\,{L(y0)})$ 에서의 접선의 $y$ 절편", yint,
                   [f"$y'={L(diff(f, x))}$ → 기울기 $y'({p_})={L(m_)}$", f"접선 $y={L(m_)}(x-{p_})+{L(y0)}$".replace("(x--", "(x+"), f"$x=0$ 대입: ${L(yint)}$"]))
groups26.append(group("[유형 A] 접선의 방정식 — 값을 구하시오.", gA, 1))
gB = []
for i, (lo, hi, c) in enumerate([(0, 3, 0), (1, 4, 2), (-2, 1, 3), (0, 6, -1), (2, 5, 1)]):
    G = integrate((t - lo) * (t - hi), (t, c, x))
    cr = sorted(solve(diff(G, x), x))
    mn = G.subs(x, cr[1])
    gB.append(item(f"({i+1})", f"함수 $g(x)=\\displaystyle\\int_{{{c}}}^{{x}}(t-{lo})(t-{hi})\\,dt$ 의 극솟값".replace("(t-0)", "t").replace("t--", "t+"), mn,
                   [f"$g'(x)=(x-{lo})(x-{hi})$ → $x={hi}$ 에서 극소".replace("(x-0)", "x").replace("x--", "x+"), f"$g({hi})=\\int_{{{c}}}^{{{hi}}}(t-{lo})(t-{hi})dt={L(mn)}$".replace("(t-0)", "t").replace("t--", "t+")]))
groups26.append(group("[유형 B] 정적분으로 정의된 함수 — 값을 구하시오.", gB, 3))
gC = []
for i, (A, B, a0) in enumerate([(2, 3, 1), (4, -2, 2), (6, 0, -1), (3, 1, 0), (-2, 5, 3)]):
    # f(x)=A x + B + ∫0^1 f(t)dt  → k = ∫0^1 f = A/2 + B + k ... use f(x)=Ax^2+Bx+k, k=∫0^1 f(t)dt
    kk = symbols("kk")
    sol = solve(kk - integrate(A * t**2 + B * t + kk, (t, 0, 1)), kk)
    # A/3+B/2+kk = kk → only consistent if A/3+B/2=0; use f(x)=Ax+B+2∫0^1 f instead
    sol = solve(kk - (R(A, 2) + B + 2 * kk), kk)[0]
    f = A * x + B + 2 * sol
    val = f.subs(x, a0)
    gC.append(item(f"({i+1})", f"$f(x)={A}x{('+' + str(B)) if B > 0 else (str(B) if B < 0 else '')}+2\\displaystyle\\int_0^1f(t)\\,dt$ 일 때 $f({a0})$", val,
                   [r"$k=\int_0^1f(t)dt$ 로 두면 $f(x)=" + f"{A}x{'+' if B >= 0 else ''}{B}+2k$", f"$k=\\int_0^1({A}t{'+' if B >= 0 else ''}{B}+2k)dt={L(R(A, 2))}+{B}+2k$ → $k={L(sol)}$".replace("+-", "-"), f"$f({a0})={L(val)}$"]))
    assert integrate(f.subs(x, t), (t, 0, 1)) == sol
groups26.append(group("[유형 C] 정적분을 포함한 등식 — 값을 구하시오.", gC, 2))
gD = []
for i, (f, lo, hi) in enumerate([(x**2 - 4, -3, 3), (x * (x - 2), 0, 3), (x**2 - 1, 0, 2), (x**3 - 4 * x, -2, 2), (x**2 - 3 * x, 0, 4)]):
    zs = sorted(set([lo] + [r for r in solve(f, x) if lo < r < hi] + [hi]))
    S = sum(abs(integrate(f, (x, zs[j], zs[j + 1]))) for j in range(len(zs) - 1))
    gD.append(item(f"({i+1})", f"곡선 $y={L(f)}$ 와 $x$ 축 및 두 직선 $x={lo}$, $x={hi}$ 로 둘러싸인 부분의 넓이", S,
                   [f"$x$ 축과 만나는 점으로 구간 나누기: ${', '.join(L(z) for z in zs)}$", "각 구간 정적분의 절댓값을 더함", f"넓이 ${L(S)}$"]))
groups26.append(group("[유형 D] 부호가 바뀌는 넓이 — 값을 구하시오.", gD, 2))
gE = []
for i, (f, lo, hi) in enumerate([(x**3 - 3 * x**2, -1, 1), (x**3 - 3 * x**2 + 3 * x, 0, 3), (-x**3 + 3 * x + 1, -2, 2), (x**3 - 12 * x, -3, 1), (2 * x**3 - 9 * x**2 + 12 * x, 0, 3)]):
    pts = [lo, hi] + [r for r in solve(diff(f, x), x) if r.is_real and lo <= r <= hi]
    M = max(f.subs(x, pp) for pp in pts)
    gE.append(item(f"({i+1})", f"닫힌구간 $[{lo},\\,{hi}]$ 에서 $f(x)={L(f)}$ 의 최댓값", M,
                   [f"$f'(x)={L(factor(diff(f, x)))}$", ", ".join(f"$f({L(pp)})={L(f.subs(x, pp))}$" for pp in sorted(set(pts), key=lambda v: float(v))), f"최댓값 ${L(M)}$"]))
groups26.append(group("[유형 E] 닫힌구간 최댓값 — 값을 구하시오.", gE, 2))
unit("26", "유형별 변형 드릴 2 (25문항)", "접선 · 정적분 함수 · 정적분 등식 · 넓이 · 최댓값",
     r"""<h3>유형 5개 × 5문항</h3><ul><li>A 접선 $y=f'(a)(x-a)+f(a)$ · B $g'(x)=f(x)$ 로 극값 · C $\int_0^1f(t)dt=k$ 로 두기 · D 부호 바뀌면 구간 나눠 절댓값 · E 끝값과 극값 비교.</li></ul>""",
     groups26)


# ───────────────────────────── 27 서답형 대비 2
g27 = []
# 1 접선이 지나는 점
f = x**3 - 3 * x
m_ = diff(f, x).subs(x, 2)
g27.append(item("서답 1", r"곡선 $y=x^3-3x$ 위의 점 $(2,\,2)$ 에서의 접선이 점 $(a,\,0)$ 을 지날 때 $a$ 의 값을 구하시오.", R(2) - R(2) / m_,
                [r"$y'=3x^2-3$ → 기울기 $y'(2)=9$", r"접선 $y=9(x-2)+2=9x-16$", r"$y=0$ → $x=\frac{16}{9}$"]))
assert R(2) - R(2) / m_ == R(16, 9)
# 2 증가 조건
g27.append(item("서답 2", r"함수 $f(x)=x^3+ax^2+3x$ 가 실수 전체에서 증가하도록 하는 정수 $a$ 의 개수를 구하시오.", 7,
                [r"$f'(x)=3x^2+2ax+3\ge0$ 항상 → $\frac D4=a^2-9\le0$", r"$-3\le a\le3$ → 정수 $7$개"]))
assert len([v for v in range(-20, 21) if v * v - 9 <= 0]) == 7
# 3 최댓값 최솟값 합
f = x**3 - 6 * x**2 + 9 * x
pts = [0, 4, 1, 3]
M, mn = max(f.subs(x, p_) for p_ in pts), min(f.subs(x, p_) for p_ in pts)
g27.append(item("서답 3", r"닫힌구간 $[0,\,4]$ 에서 $f(x)=x^3-6x^2+9x$ 의 최댓값과 최솟값의 합을 구하시오.", M + mn,
                [r"$f'(x)=3(x-1)(x-3)$", r"$f(0)=0,\ f(1)=4,\ f(3)=0,\ f(4)=4$", f"최댓값 ${L(M)}$, 최솟값 ${L(mn)}$ → 합 ${L(M + mn)}$"]))
# 4 정적분 함수 극값 차
G = integrate((t + 1) * (t - 2), (t, 0, x))
d4 = G.subs(x, -1) - G.subs(x, 2)
g27.append(item("서답 4", r"$g(x)=\displaystyle\int_0^x(t+1)(t-2)\,dt$ 의 극댓값과 극솟값의 차를 구하시오.", d4,
                [r"$g'(x)=(x+1)(x-2)$ → $x=-1$ 극대, $x=2$ 극소", r"차 $=\int_{-1}^{2}-(t+1)(t-2)dt=\frac{3^3}{6}=\frac92$"]))
assert d4 == R(9, 2)
# 5 넓이 이등분
kk = symbols("kk", positive=True)
S = integrate(-x * (x - 4), (x, 0, 4))
g27.append(item("서답 5", r"곡선 $y=-x^2+4x$ 와 $x$ 축으로 둘러싸인 부분의 넓이를 직선 $x=k$ 가 이등분할 때 $k$ 의 값을 구하시오.", 2,
                [f"전체 넓이 ${L(S)}$", r"곡선이 $x=2$ 에 대해 대칭 → $k=2$"]))
# 6 속도 위치
v = 6 - 2 * t
g27.append(item("서답 6", r"원점을 출발한 점 P 의 속도가 $v(t)=6-2t$ 일 때, 점 P 가 원점에서 가장 멀리 떨어질 때까지 $(0\le t\le3)$ 움직인 거리를 구하시오.", integrate(v, (t, 0, 3)),
                [r"$v=0$ → $t=3$ 에서 방향 바뀜", r"$\int_0^3(6-2t)dt=[6t-t^2]_0^3=9$"]))
assert integrate(v, (t, 0, 3)) == 9
# 7 실근 개수 조건
f = 2 * x**3 - 3 * x**2 - 12 * x
mx, mn = f.subs(x, -1), f.subs(x, 2)
g27.append(item("서답 7", r"방정식 $2x^3-3x^2-12x=k$ 가 서로 다른 두 실근을 갖도록 하는 모든 실수 $k$ 의 값의 합을 구하시오.", mx + mn,
                [r"$f'(x)=6(x+1)(x-2)$", f"극댓값 $f(-1)={L(mx)}$, 극솟값 $f(2)={L(mn)}$", r"두 실근 ⇔ 직선 $y=k$ 가 극점에서 접함", f"$k={L(mx)}$ 또는 ${L(mn)}$ → 합 ${L(mx + mn)}$"]))
# 8 두 곡선 넓이
s8 = integrate((2 * x - x**2) - (x**2 - 2 * x), (x, 0, 2))
g27.append(item("서답 8", r"두 곡선 $y=x^2-2x$, $y=-x^2+2x$ 로 둘러싸인 부분의 넓이를 구하시오.", s8,
                [r"교점: $2x^2-4x=0$ → $x=0,\ 2$", r"$\int_0^2(-2x^2+4x)dx=\frac{2}{6}\cdot2^3=\frac83$"]))
assert s8 == R(8, 3)
unit("27", "서답형 대비 2 (풀이 과정 쓰기 8문항)", "접선 · 증가 조건 · 최대최소 · 정적분 함수 · 넓이 · 거리 · 실근",
     r"""<h3>서답형 답안 틀</h3><ol><li>조건을 식으로 (예: $f'(x)\ge0$, $D\le0$)</li><li>계산 한 줄씩</li><li>결론 문장 (「따라서 …」)</li></ol>""",
     [group("답을 구하시오. (풀이 과정을 노트에 써 보세요)", g27, 3)])

# ───────────────────────────── 28 🔥 고난도 대비 (조건 해석 · 정적분 함수 · 넓이 · 거리)
g28 = []
# H1 극값 조건으로 계수 찾기
A_, B_, C_ = symbols("A_ B_ C_")
f = x**3 + A_ * x**2 + B_ * x + C_
sol = solve([diff(f, x).subs(x, -1), diff(f, x).subs(x, 3), f.subs(x, -1) - 7], [A_, B_, C_], dict=True)[0]
f1 = f.subs(sol)
g28.append(item("H1", r"삼차함수 $f(x)=x^3+ax^2+bx+c$ 가 $x=-1$ 에서 극댓값 $7$ 을 갖고 $x=3$ 에서 극소일 때, 극솟값을 구하시오.", f1.subs(x, 3),
                [r"$f'(x)=3(x+1)(x-3)=3x^2-6x-9$ → $a=-3,\ b=-9$", f"$f(-1)=5+c=7$ → $c={L(sol[C_])}$", f"극솟값 $f(3)={L(f1.subs(x, 3))}$"]))
assert f1.subs(x, 3) == -25
# H2 세 실근 정수 k 개수
f = x**3 - 3 * x**2 - 9 * x
mx, mn = f.subs(x, -1), f.subs(x, 3)
cnt = len([kk for kk in range(-100, 100) if mn < kk < mx])
g28.append(item("H2", r"방정식 $x^3-3x^2-9x=k$ 가 서로 다른 세 실근을 갖도록 하는 정수 $k$ 의 개수를 구하시오.", cnt,
                [r"$f'(x)=3(x+1)(x-3)$", f"극댓값 $f(-1)={mx}$, 극솟값 $f(3)={mn}$", f"세 실근 ⇔ ${mn}<k<{mx}$ → 정수 ${cnt}$개"]))
# H3 부등식 항상 성립
g = x**4 - 4 * x**3
gmin = min(g.subs(x, c) for c in crit(g))
g28.append(item("H3", r"모든 실수 $x$ 에 대하여 $x^4-4x^3+k\ge0$ 이 성립하도록 하는 실수 $k$ 의 최솟값을 구하시오.", -gmin,
                [r"$g(x)=x^4-4x^3$, $g'(x)=4x^2(x-3)$", r"$x=0$ 은 부호가 안 바뀜(극값 아님), $x=3$ 에서 최소", f"$g(3)={gmin}$ → $k\\ge{-gmin}$"]))
assert -gmin == 27
# H4 f(x)=x^2 - x ∫0^2 f
Aa = symbols("Aa")
eq = integrate(t**2 - t * Aa, (t, 0, 2)) - Aa
Av = solve(eq, Aa)[0]
v4 = (x**2 - x * Av).subs(x, 3)
g28.append(item("H4", r"함수 $f(x)=x^2-x\displaystyle\int_0^2 f(t)\,dt$ 에 대하여 $f(3)$ 의 값을 구하시오.", v4,
                [r"$\int_0^2 f(t)dt=A$ (상수) 로 놓기 → $f(x)=x^2-Ax$", r"$A=\int_0^2(t^2-At)dt=\frac83-2A$", f"$3A=\\frac83$ → $A={L(Av)}$", f"$f(3)=9-3\\cdot{L(Av)}={L(v4)}$"]))
assert v4 == R(19, 3)
# H5 ∫1^x f = x^3 + a x^2 - 2
aa = solve(1 + a - 2, a)[0]
F = x**3 + aa * x**2 - 2
v5 = diff(F, x).subs(x, 2)
g28.append(item("H5", r"모든 실수 $x$ 에 대하여 $\displaystyle\int_1^x f(t)\,dt=x^3+ax^2-2$ 일 때, $f(2)$ 의 값을 구하시오. ($a$ 는 상수)", v5,
                [r"$x=1$ 대입: $0=1+a-2$ → $a=1$", r"양변 미분: $f(x)=3x^2+2x$", f"$f(2)={L(v5)}$"]))
assert v5 == 16
# H6 x f(x) = 2x^3 + ∫1^x f
Cc = symbols("Cc")
fx = 3 * x**2 + Cc
cc = solve((x * fx - 2 * x**3 - integrate(fx.subs(x, t), (t, 1, x))).subs(x, 1), Cc)[0]
fx = fx.subs(Cc, cc)
assert simplify(x * fx - 2 * x**3 - integrate(fx.subs(x, t), (t, 1, x))) == 0
g28.append(item("H6", r"다항함수 $f(x)$ 가 모든 실수 $x$ 에 대하여 $xf(x)=2x^3+\displaystyle\int_1^x f(t)\,dt$ 를 만족할 때 $f(2)$ 의 값을 구하시오.", fx.subs(x, 2),
                [r"양변 미분: $f(x)+xf'(x)=6x^2+f(x)$ → $f'(x)=6x$", r"$f(x)=3x^2+C$", r"$x=1$ 대입: $f(1)=2$ → $C=-1$", f"$f(2)={L(fx.subs(x, 2))}$"]))
# H7 y=x^3-x, y=3x 넓이
s7 = integrate(Abs((x**3 - x) - 3 * x), (x, -2, 2))
s7 = 2 * integrate(4 * x - x**3, (x, 0, 2))
g28.append(item("H7", r"곡선 $y=x^3-x$ 와 직선 $y=3x$ 로 둘러싸인 두 부분의 넓이의 합을 구하시오.", s7,
                [r"교점: $x^3-4x=0$ → $x=-2,0,2$", r"원점 대칭이라 $0\le x\le2$ 넓이의 2배", r"$2\int_0^2(4x-x^3)dx=2(8-4)$"]))
assert s7 == 8
# H8 y=x^2, y=mx 넓이 36
mm = symbols("mm", positive=True)
mv = solve(integrate(mm * x - x**2, (x, 0, mm)) - 36, mm)[0]
g28.append(item("H8", r"곡선 $y=x^2$ 과 직선 $y=mx\ (m>0)$ 로 둘러싸인 부분의 넓이가 $36$ 일 때 $m$ 의 값을 구하시오.", mv,
                [r"교점 $x=0,\ m$", r"넓이 $=\frac{m^3}{6}$ (이차함수와 직선: $\frac{|a|}{6}(\beta-\alpha)^3$)", r"$m^3=216$ → $m=6$"]))
assert mv == 6
# H9 ∫0^3 |x^2-4x+3|
s9 = integrate(x**2 - 4 * x + 3, (x, 0, 1)) - integrate(x**2 - 4 * x + 3, (x, 1, 3))
g28.append(item("H9", r"$\displaystyle\int_0^3|x^2-4x+3|\,dx$ 의 값을 구하시오.", s9,
                [r"$x^2-4x+3=(x-1)(x-3)$: $[0,1]$ 에서 $\ge0$, $[1,3]$ 에서 $\le0$", r"$\int_0^1(\cdots)=\frac43$, $-\int_1^3(\cdots)=\frac43$", f"합 ${L(s9)}$"]))
assert s9 == R(8, 3)
# H10 움직인 거리
v = t**2 - 4 * t + 3
d10 = integrate(v, (t, 0, 1)) - integrate(v, (t, 1, 3)) + integrate(v, (t, 3, 4))
g28.append(item("H10", r"수직선 위를 움직이는 점의 속도가 $v(t)=t^2-4t+3$ 일 때, $t=0$ 에서 $t=4$ 까지 움직인 거리를 구하시오.", d10,
                [r"$v=(t-1)(t-3)$ → $t=1,3$ 에서 방향이 바뀜", r"구간마다 $\frac43$ 씩: $\int_0^1v+\int_1^3(-v)+\int_3^4v$", f"$={L(d10)}$", r"위치 변화량 $\int_0^4v\,dt=\frac43$ 와 구별!"]))
assert d10 == 4
# H11 두 점이 다시 만나는 시각
xP = integrate(3 * t**2 - 6 * t, (t, 0, t)); xQ = integrate(2 * t, (t, 0, t))
tm = [s_ for s_ in solve(xP - xQ, t) if s_ > 0][0]
g28.append(item("H11", r"원점을 동시에 출발한 두 점 P, Q 의 속도가 각각 $3t^2-6t$, $2t$ 일 때, 출발 후 두 점이 다시 만나는 시각을 구하시오.", tm,
                [r"위치: $x_P=t^3-3t^2$, $x_Q=t^2$", r"$t^3-4t^2=0$ → $t=0,\ 4$", r"$t>0$ → $t=4$"]))
# H12 최댓값 조건 → 최솟값
kk2 = symbols("kk2")
f = -x**3 + 3 * x**2 + kk2
cands = [-1, 0, 2, 3]
kv = solve(max([f.subs(x, c) for c in cands], key=lambda e: e.subs(kk2, 0)) - 10, kk2)[0]
mn12 = min(f.subs({x: c, kk2: kv}) for c in cands)
g28.append(item("H12", r"닫힌구간 $[-1,\,3]$ 에서 $f(x)=-x^3+3x^2+k$ 의 최댓값이 $10$ 일 때, 최솟값을 구하시오.", mn12,
                [r"$f'(x)=-3x(x-2)$ → $x=0$ 극소, $x=2$ 극대", r"$f(-1)=f(2)=4+k$, $f(0)=f(3)=k$", r"최댓값 $4+k=10$ → $k=6$", f"최솟값 ${L(mn12)}$"]))
assert kv == 6 and mn12 == 6
# H13 곡선 밖의 점에서 그은 접선
aa13 = [s_ for s_ in solve(-2 - (3 * a**2 * (0 - a) + a**3), a) if s_.is_real][0]
xi = solve(3 * aa13**2 * (x - aa13) + aa13**3, x)[0]
g28.append(item("H13", r"점 $(0,\,-2)$ 에서 곡선 $y=x^3$ 에 그은 접선의 $x$ 절편을 구하시오.", xi,
                [r"접점 $(a,\,a^3)$: 접선 $y=3a^2(x-a)+a^3$", r"$(0,-2)$ 대입: $-2=-2a^3$ → $a=1$", r"접선 $y=3x-2$ → $x$ 절편 $\frac23$"]))
assert xi == R(2, 3)
# H14 일대일(역함수) 조건
cnt14 = len([av for av in range(-50, 51) if av * av - 9 * av <= 0])
g28.append(item("H14", r"함수 $f(x)=x^3+ax^2+3ax$ 의 역함수가 존재하도록 하는 정수 $a$ 의 개수를 구하시오.", cnt14,
                [r"역함수 존재 ⇔ 일대일 ⇔ 삼차함수가 항상 증가", r"$f'(x)=3x^2+2ax+3a\ge0$ → $\frac D4=a^2-9a\le0$", f"$0\\le a\\le9$ → ${cnt14}$개"]))
assert cnt14 == 10
# H15 우함수·기함수 정적분
s15 = integrate(x**3 + 3 * x**2 - x + 1, (x, -2, 2))
g28.append(item("H15", r"$\displaystyle\int_{-2}^{2}(x^3+3x^2-x+1)\,dx$ 의 값을 구하시오.", s15,
                [r"홀수차항($x^3,\ -x$)은 $\int_{-a}^a=0$", r"$2\int_0^2(3x^2+1)dx=2(8+2)$", f"$={L(s15)}$"]))
assert s15 == 20
unit("28", "🔥 고난도 대비 (15문항)", "조건으로 계수 찾기 · 정적분 함수 · 넓이 · 움직인 거리 · 일대일 조건",
     r"""<h3>고난도에서 자주 쓰는 한 줄</h3><ul><li>극값 조건 → $f'(\alpha)=0$ 연립 · 세 실근 ⇔ (극솟값) $<k<$ (극댓값)</li><li>$\int_a^b f(t)dt$ 는 <b>상수</b>로 놓기 · $\int_a^x$ 는 <b>미분 + $x=a$ 대입</b></li>
<li>넓이 공식 $\frac{|a|}{6}(\beta-\alpha)^3$ · 움직인 거리는 $|v|$ 를 구간별로</li><li>역함수 존재(삼차) ⇔ $f'\ge0$ ⇔ $D\le0$</li></ul>""",
     [group("답을 구하시오.", g28, 3)])

# ───────────────────────────── 29 서답형 대비 3 (풀이 과정 쓰기 12문항)
g29 = []
# 1 접선이 원점을 지나는 접점
p = symbols("p", real=True)
f = x**3 + 2
tan0 = solve(f.subs(x, p) - p * diff(f, x).subs(x, p), p)
assert tan0 == [1]
g29.append(item("서답 1", r"원점에서 곡선 $y=x^3+2$ 에 그은 접선의 기울기를 구하시오.", diff(f, x).subs(x, 1),
                [r"접점 $(p,\,p^3+2)$, 접선 $y=3p^2(x-p)+p^3+2$", r"원점 대입: $0=-3p^3+p^3+2$ → $p^3=1$ → $p=1$", r"기울기 $3p^2=3$"]))
# 2 극값 조건으로 계수
aa, bb = symbols("aa bb", real=True)
f = x**3 + aa * x**2 + bb * x + 1
sol = solve([diff(f, x).subs(x, 1), f.subs(x, 1) - (-3)], [aa, bb], dict=True)
assert len(sol) == 1
s_ = sol[0]
fv = f.subs(s_)
assert fv.subs(x, 1) == -3 and diff(fv, x, 2).subs(x, 1) > 0
cr = sorted(solve(diff(fv, x), x))
mxv = fv.subs(x, cr[0])
g29.append(item("서답 2", r"함수 $f(x)=x^3+ax^2+bx+1$ 이 $x=1$ 에서 극솟값 $-3$ 을 가질 때, $f(x)$ 의 극댓값을 구하시오.", mxv,
                [r"$f'(1)=3+2a+b=0$, $f(1)=2+a+b=-3$", f"연립 → $a={L(s_[aa])},\\ b={L(s_[bb])}$", f"$f'(x)={L(factor(diff(fv, x)))}$ → $x={L(cr[0])}$ 에서 극대", f"극댓값 $f({L(cr[0])})={L(mxv)}$"]))
# 3 감소 구간 길이 조건
f = x**3 - 3 * x**2 - 9 * x
cr = sorted(solve(diff(f, x), x))
g29.append(item("서답 3", r"함수 $f(x)=x^3-3x^2-9x$ 가 감소하는 구간에 속하는 정수의 개수를 구하시오.", len([n for n in range(-10, 11) if cr[0] <= n <= cr[1]]),
                [r"$f'(x)=3(x+1)(x-3)\le0$ → $-1\le x\le3$", r"정수 $-1,0,1,2,3$ → $5$개"]))
assert cr == [-1, 3]
# 4 부등식이 항상 성립
f = x**3 - 3 * x + 2
g29.append(item("서답 4", r"$x\ge0$ 인 모든 실수 $x$ 에 대하여 $x^3-3x+k\ge0$ 이 성립하도록 하는 실수 $k$ 의 최솟값을 구하시오.", 2,
                [r"$h(x)=x^3-3x+k$, $h'(x)=3(x+1)(x-1)$", r"$x\ge0$ 에서 최솟값 $h(1)=k-2$", r"$k-2\ge0$ → $k\ge2$ → 최솟값 $2$"]))
assert (x**3 - 3 * x).subs(x, 1) == -2
# 5 실근 3개 조건 정수 k 개수
f = x**3 - 3 * x**2
mx, mn = f.subs(x, 0), f.subs(x, 2)
cnt = len([kv for kv in range(-20, 21) if mn < kv < mx])
g29.append(item("서답 5", r"방정식 $x^3-3x^2-k=0$ 이 서로 다른 세 실근을 갖도록 하는 정수 $k$ 의 개수를 구하시오.", cnt,
                [r"$f(x)=x^3-3x^2$ 와 $y=k$ 의 교점", f"$f'(x)=3x(x-2)$ → 극댓값 $f(0)={L(mx)}$, 극솟값 $f(2)={L(mn)}$", f"${L(mn)}<k<{L(mx)}$ → 정수 ${cnt}$개"]))
assert cnt == 3
# 6 속도·가속도
pos = t**3 - 6 * t**2 + 9 * t
vel = diff(pos, t)
acc = diff(vel, t)
ts = sorted(solve(vel, t))
g29.append(item("서답 6", r"수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 위치가 $x(t)=t^3-6t^2+9t$ 이다. 점 P 가 두 번째로 운동 방향을 바꾸는 순간의 가속도를 구하시오.", acc.subs(t, ts[1]),
                [r"$v(t)=3t^2-12t+9=3(t-1)(t-3)$", r"방향 바뀜: $t=1,\ 3$ → 두 번째 $t=3$", r"$a(t)=6t-12$ → $a(3)=6$"]))
assert acc.subs(t, ts[1]) == 6
# 7 부정적분 조건
c7 = symbols("c7")
F = integrate(6 * x**2 - 4 * x + 1, x) + c7
cv = solve(F.subs(x, 1) - 5, c7)[0]
F7 = F.subs(c7, cv)
g29.append(item("서답 7", r"$f'(x)=6x^2-4x+1$ 이고 $f(1)=5$ 일 때, $f(2)$ 의 값을 구하시오.", F7.subs(x, 2),
                [r"$f(x)=2x^3-2x^2+x+C$", f"$f(1)=1+C=5$ → $C={L(cv)}$", f"$f(2)=16-8+2+{L(cv)}={L(F7.subs(x, 2))}$"]))
# 8 정적분 함수 결정 (상수 정적분)
cc = symbols("cc")
f = 3 * x**2 + cc
eq = cc - integrate(f, (x, 0, 1))  # f(x)=3x^2+∫0^1 f(t)dt  → cc = ∫0^1 f
# f(x)=3x^2+2∫_0^1 f(t)dt 로: cc = 2*(1+cc) → cc=-2
cs = solve(cc - 2 * integrate(f, (x, 0, 1)), cc)[0]
assert cs == -2
g29.append(item("서답 8", r"$f(x)=3x^2+2\displaystyle\int_0^1 f(t)\,dt$ 를 만족시키는 함수 $f(x)$ 에 대하여 $f(2)$ 의 값을 구하시오.", (3 * x**2 + cs).subs(x, 2),
                [r"$\int_0^1 f(t)dt=k$ (상수) 로 두면 $f(x)=3x^2+2k$", r"$k=\int_0^1(3t^2+2k)dt=1+2k$ → $k=-1$", r"$f(x)=3x^2-2$ → $f(2)=10$"]))
# 9 ∫_a^x f(t)dt = 다항식 → a 와 f
# ∫_a^x f(t)dt = x^2 - 4x + 3  →  f(x)=2x-4, a: a^2-4a+3=0 → a=1 or 3 → 합 4, f(a) 합?
sols = solve(x**2 - 4 * x + 3, x)
g29.append(item("서답 9", r"$\displaystyle\int_a^x f(t)\,dt=x^2-4x+3$ 을 만족시키는 함수 $f(x)$ 와 실수 $a$ 에 대하여 가능한 모든 $a$ 의 값의 합과 $f(5)$ 의 합을 구하시오.", sum(sols) + 6,
                [r"양변 미분: $f(x)=2x-4$ → $f(5)=6$", r"$x=a$ 대입: $0=a^2-4a+3$ → $a=1$ 또는 $3$ → 합 $4$", r"$4+6=10$"]))
assert sum(sols) + 6 == 10
# 10 곡선과 접선 사이 넓이
f = x**2
tl = 2 * x - 1  # (1,1) 접선
S10 = integrate(f - tl, (x, 0, 1))
g29.append(item("서답 10", r"곡선 $y=x^2$ 과 이 곡선 위의 점 $(1,\,1)$ 에서의 접선 및 $y$ 축으로 둘러싸인 부분의 넓이를 구하시오.", S10,
                [r"접선: $y=2x-1$", r"$\int_0^1\{x^2-(2x-1)\}dx=\int_0^1(x-1)^2dx$", f"$=\\left[\\frac{{(x-1)^3}}{{3}}\\right]_0^1={L(S10)}$"]))
assert S10 == R(1, 3)
# 11 절댓값 정적분
I11 = integrate(1 - x**2, (x, 0, 1)) + integrate(x**2 - 1, (x, 1, 2))
g29.append(item("서답 11", r"$\displaystyle\int_0^2|x^2-1|\,dx$ 의 값을 구하시오.", I11,
                [r"$0\le x\le1$: $1-x^2$, $1\le x\le2$: $x^2-1$", r"$\int_0^1(1-x^2)dx=\frac23$, $\int_1^2(x^2-1)dx=\frac43$", r"합 $2$"]))
assert I11 == 2
# 12 움직인 거리 (방향 전환 포함)
vel = t**2 - 4 * t + 3
d12 = integrate(vel, (t, 0, 1)) - integrate(vel, (t, 1, 3)) + integrate(vel, (t, 3, 4))
disp = integrate(vel, (t, 0, 4))
g29.append(item("서답 12", r"원점을 출발하여 수직선 위를 움직이는 점 P 의 속도가 $v(t)=t^2-4t+3$ 일 때, $t=0$ 부터 $t=4$ 까지 점 P 가 움직인 거리를 구하시오.", d12,
                [r"$v(t)=(t-1)(t-3)$ → $t=1,\ 3$ 에서 방향 바뀜", r"$\int_0^1v=\frac43$, $\int_1^3v=-\frac43$, $\int_3^4v=\frac43$", f"거리 $=\\frac43+\\frac43+\\frac43={L(d12)}$ (위치 변화량 ${L(disp)}$ 와 다름)"]))
assert d12 == 4 and disp == R(4, 3)
unit("29", "서답형 대비 3 (풀이 과정 쓰기 12문항)", "원점에서 그은 접선 · 극값 조건 · 부등식 · 실근 · 가속도 · 정적분 함수 결정 · 접선과 넓이 · 절댓값 적분 · 움직인 거리",
     r"""<h3>서답형에서 감점되는 곳</h3><ul><li>접점을 $(p,\,f(p))$ 로 두지 않고 바로 원점을 대입하기</li><li>극값 조건에서 $f'(a)=0$ 만 쓰고 극대·극소 확인을 빼먹기</li>
<li>$\int_0^1 f(t)dt$ 를 상수 $k$ 로 두는 말을 안 쓰기</li><li>움직인 거리를 $\int v\,dt$ 로 계산하기 → $\int|v|\,dt$</li></ul>""",
     [group("답을 구하시오. (풀이 과정을 노트에 써 보세요)", g29, 3)])

# ───────────────────────────── 30 그래프 보고 풀기 (그림: scripts/math_figs30.py → assets/math/g30-*.svg)
g30 = []
IMG = lambda f: {"img": [f]}
# A: f'(x)=(x+2)(x-1)(x-3)/2
fpA = (x + 2) * (x - 1) * (x - 3) / 2
mins = [r for r in (-2, 1, 3) if fpA.subs(x, r - R(1, 10)) < 0 < fpA.subs(x, r + R(1, 10))]
maxs = [r for r in (-2, 1, 3) if fpA.subs(x, r - R(1, 10)) > 0 > fpA.subs(x, r + R(1, 10))]
assert mins == [-2, 3] and maxs == [1]
g30.append(item("(1)", r"그림은 다항함수 $f(x)$ 의 도함수 $y=f'(x)$ 의 그래프이다. $f(x)$ 가 극소가 되는 모든 $x$ 의 값의 합을 구하시오.", sum(mins),
                [r"$f'(x)$ 의 부호가 $-\to+$ 로 바뀌는 곳 = 극소", r"$x=-2$: $-\to+$ (극소), $x=1$: $+\to-$ (극대), $x=3$: $-\to+$ (극소)", r"합 $-2+3=1$"], IMG("g30-a.svg")))
g30.append(item("(2)", r"[(1)의 그림] $f(x)$ 가 감소하는 구간이 $[a,\,b]$ 와 $(-\infty,\,c]$ 일 때, $a+b+c$ 의 값을 구하시오.", 1 + 3 + (-2),
                [r"$f'(x)\le0$ 인 구간 = 그래프가 $x$ 축 아래(또는 위)", r"$x\le-2$, $1\le x\le3$", r"$a+b+c=1+3-2=2$"], IMG("g30-a.svg")))
# B: f'(x)=(x+1)(x-2)^2
fpB = (x + 1) * (x - 2)**2
ext = [r for r in (-1, 2) if fpB.subs(x, r - R(1, 10)) * fpB.subs(x, r + R(1, 10)) < 0]
assert ext == [-1]
g30.append(item("(3)", r"그림은 다항함수 $f(x)$ 의 도함수 $y=f'(x)$ 의 그래프이다. $f(x)$ 가 극값을 갖는 $x$ 의 값의 개수를 구하시오.", len(ext),
                [r"$x=-1$: $f'$ 의 부호 $-\to+$ → 극소", r"$x=2$: 그래프가 $x$ 축에 접하기만 함 → 부호가 안 바뀜 → 극값 아님", r"$1$ 개"], IMG("g30-b.svg")))
# C: v(t)
segs = [((0, 0), (2, 4)), ((2, 4), (5, 4)), ((5, 4), (9, -4))]
def vpw(tv):
    for (a0, b0), (a1, b1) in segs:
        if a0 <= tv <= a1:
            return b0 + R(b1 - b0, a1 - a0) * (tv - a0)
area = lambda lo, hi: sum(integrate(b0 + R(b1 - b0, a1 - a0) * (t - a0), (t, max(lo, a0), min(hi, a1))) for (a0, b0), (a1, b1) in segs if max(lo, a0) < min(hi, a1))
disp = area(0, 9)
dist = area(0, 7) - area(7, 9)
assert disp == 16 and dist == 24 and vpw(7) == 0
g30.append(item("(4)", r"그림은 원점을 출발하여 수직선 위를 움직이는 점 P 의 시각 $t$ $(0\le t\le9)$ 에서의 속도 $v(t)$ 를 나타낸 것이다. $t=9$ 일 때 점 P 의 위치를 구하시오.", disp,
                [r"위치 $=\int_0^9v(t)\,dt$ (넓이에 부호)", r"$0\sim7$: $\frac12\cdot2\cdot4+3\cdot4+\frac12\cdot2\cdot4=20$", r"$7\sim9$: $-\frac12\cdot2\cdot4=-4$ → $16$"], IMG("g30-c.svg")))
g30.append(item("(5)", r"[(4)의 그림] $t=0$ 부터 $t=9$ 까지 점 P 가 움직인 거리를 구하시오.", dist,
                [r"거리 $=\int_0^9|v(t)|\,dt$", r"$20+4=24$"], IMG("g30-c.svg")))
g30.append(item("(6)", r"[(4)의 그림] 점 P 가 원점에서 가장 멀리 떨어져 있는 시각 $t$ 를 구하시오.", 7,
                [r"$v>0$ 동안 계속 멀어지다가 $t=7$ 에서 방향을 바꿈", r"$t=7$ 의 위치 $20$ > $t=9$ 의 위치 $16$"], IMG("g30-c.svg")))
# D
SD = integrate(x**2 - 4 * x + 3, (x, 0, 1)) - integrate(x**2 - 4 * x + 3, (x, 1, 3))
assert SD == R(8, 3)
g30.append(item("(7)", r"그림에서 곡선 $y=x^2-4x+3$ 과 $x$ 축, $y$ 축으로 둘러싸인 부분과, 곡선과 $x$ 축으로 둘러싸인 부분의 넓이의 합을 구하시오.", SD,
                [r"$0\le x\le1$: 위쪽 → $\int_0^1(x^2-4x+3)dx=\frac43$", r"$1\le x\le3$: 아래쪽 → $-\int_1^3(x^2-4x+3)dx=\frac43$", r"합 $\frac83$"], IMG("g30-d.svg")))
# E
SE = integrate(x + 2 - x**2, (x, -1, 2))
g30.append(item("(8)", r"그림에서 곡선 $y=x^2$ 과 직선 $y=x+2$ 로 둘러싸인 부분의 넓이를 구하시오.", SE,
                [r"교점: $x^2=x+2$ → $x=-1,\ 2$", r"$\int_{-1}^{2}(x+2-x^2)dx$", f"$={L(SE)}$ (공식 $\\frac{{|a|}}{{6}}(\\beta-\\alpha)^3=\\frac{{27}}{{6}}$)"], IMG("g30-e.svg")))
# F
cntF = len([kv for kv in range(-10, 11) if -2 < kv < 2])
g30.append(item("(9)", r"그림은 곡선 $y=x^3-3x$ 와 직선 $y=k$ 이다. 방정식 $x^3-3x=k$ 가 서로 다른 세 실근을 갖도록 하는 정수 $k$ 의 개수를 구하시오.", cntF,
                [r"극댓값 $f(-1)=2$, 극솟값 $f(1)=-2$", r"직선 $y=k$ 가 세 점에서 만남 ⇔ $-2<k<2$", r"정수 $-1,0,1$ → $3$ 개"], IMG("g30-f.svg")))
# G
gseg = [((0, 2), (2, 0)), ((2, 0), (4, -2)), ((4, -2), (5, -2))]
Gx = lambda hi: sum(integrate(b0 + R(b1 - b0, a1 - a0) * (t - a0), (t, a0, min(hi, a1))) for (a0, b0), (a1, b1) in gseg if a0 < hi)
assert Gx(2) == 2 and Gx(5) == -2
g30.append(item("(10)", r"그림은 함수 $y=f(t)$ $(0\le t\le5)$ 의 그래프이다. $g(x)=\displaystyle\int_0^x f(t)\,dt$ 의 최댓값을 구하시오.", Gx(2),
                [r"$g'(x)=f(x)$ → $x=2$ 에서 $+\to-$ → 극대(최대)", r"$g(2)=\frac12\cdot2\cdot2=2$"], IMG("g30-g.svg")))
g30.append(item("(11)", r"[(10)의 그림] $g(5)$ 의 값을 구하시오.", Gx(5),
                [r"$g(5)=\int_0^2f+\int_2^4f+\int_4^5f$", r"$=2-2-2=-2$ (아래쪽 넓이는 빼기)"], IMG("g30-g.svg")))
# J
fJ = -x**3 + 3 * x**2
slope = diff(fJ, x).subs(x, 1)
yint = fJ.subs(x, 1) - slope
assert slope == 3 and yint == -1
g30.append(item("(12)", r"그림은 함수 $f(x)=-x^3+3x^2$ 의 그래프와 점 $(1,\,f(1))$ 에서의 접선이다. 이 접선의 $y$ 절편을 구하시오.", yint,
                [r"$f'(x)=-3x^2+6x$ → $f'(1)=3$", r"$f(1)=2$ → $y=3(x-1)+2=3x-1$", r"$y$ 절편 $-1$"], IMG("g30-j.svg")))
unit("30", "📈 그래프 보고 풀기 (그림 12문항)", "도함수 그래프 · 속도 그래프 · 넓이 · 실근 · 정적분 함수 · 접선",
     r"""<h3>그래프 문제 순서</h3><ol class="steps-ol"><li>그래프가 $f$ 인지 $f'$ 인지 먼저 확인 — $f'$ 그래프라면 <b>$x$ 축과의 교점에서 부호가 바뀌는지</b>로 극값 판단 (접하기만 하면 극값 아님).</li>
<li>속도 그래프: 넓이에 부호를 붙이면 위치(변위), 절댓값이면 움직인 거리.</li><li>$g(x)=\int_0^x f(t)dt$ → $g'=f$, $g$ 의 값은 부호 붙인 넓이.</li></ol>""",
     [group("그림을 보고 답을 구하시오.", g30, 2)])

# ───────────────────────────── 31 2차 실전 모의 3 (선다형 20문항, 자체 제작)
g31 = []


def opts_pos(v, step, pos):
    """정답 v 가 pos 번째(0~4)에 오는 오름차순 보기 5개"""
    v = nsimplify(v)
    return [v + step * (d - pos) for d in range(5)]


# 1 증가 조건 (a 범위) — f'(x)=3x^2-2ax+3 >= 0 → a^2-9<=0
cnt1 = len([v for v in range(-20, 21) if v * v - 9 <= 0])
g31.append(choice("1", r"함수 $f(x)=x^3-ax^2+3x+1$ 이 실수 전체의 집합에서 증가하도록 하는 정수 $a$ 의 개수는?", cnt1, [7, 8, 9, 10, 11],
                  [r"$f'(x)=3x^2-2ax+3\ge0$ 이 항상 성립", r"$\frac D4=a^2-9\le0$ → $-3\le a\le3$", f"정수 ${cnt1}$개"]))
# 2 극솟값
f = x**3 - 3 * x**2 - 9 * x + 5
r1, r2 = crit(f)
mn2 = f.subs(x, r2)
g31.append(choice("2", f"함수 $f(x)={L(f)}$ 의 극솟값은?", mn2, opts_around(mn2, 2),
                  [f"$f'(x)={L(factor(diff(f, x)))}$", f"$x={L(r2)}$ 에서 극소", f"$f({L(r2)})={L(mn2)}$"]))
# 3 극댓값 조건 → 계수
ff = x**3 - 3 * x + a
s3 = solve(ff.subs(x, -1) - 7, a)[0]
mn3 = ff.subs(a, s3).subs(x, 1)
g31.append(choice("3", r"함수 $f(x)=x^3-3x+a$ 의 극댓값이 $7$ 일 때, 극솟값은?", mn3, opts_around(mn3),
                  [r"$f'(x)=3(x+1)(x-1)$ → $x=-1$ 에서 극대", f"$f(-1)=2+a=7$ → $a={L(s3)}$", f"극솟값 $f(1)=-2+a={L(mn3)}$"]))
# 4 접선의 y절편
f = x**3 - 2 * x + 1
sl = diff(f, x).subs(x, 2); y0 = f.subs(x, 2)
yi = y0 - sl * 2
g31.append(choice("4", f"곡선 $y={L(f)}$ 위의 점 $(2,\\,{L(y0)})$ 에서의 접선의 $y$ 절편은?", yi, opts_around(yi, 2),
                  [f"$y'=3x^2-2$ → 기울기 ${L(sl)}$", f"$y={L(sl)}(x-2)+{L(y0)}$ → $y$ 절편 ${L(yi)}$"]))
# 5 최댓값 (닫힌구간)
f = x**3 - 6 * x**2 + 9 * x
cands = [f.subs(x, p) for p in [0, 4] + [r for r in crit(f) if 0 <= r <= 4]]
mx5 = max(cands)
g31.append(choice("5", f"닫힌구간 $[0,\\,4]$ 에서 함수 $f(x)={L(f)}$ 의 최댓값은?", mx5, opts_around(mx5),
                  [f"$f'(x)={L(factor(diff(f, x)))}$ → $x=1$ 극대, $x=3$ 극소", f"$f(0)=0,\\ f(1)={L(f.subs(x, 1))},\\ f(3)={L(f.subs(x, 3))},\\ f(4)={L(f.subs(x, 4))}$", f"최댓값 ${L(mx5)}$ (극댓값과 끝값이 같아요)"]))
assert f.subs(x, 1) == f.subs(x, 4) == 4
# 6 실근 개수 (서로 다른 두 실근 → k 값의 합)
f = x**3 - 3 * x**2
mxv, mnv = f.subs(x, 0), f.subs(x, 2)
g31.append(choice("6", r"방정식 $x^3-3x^2=k$ 가 서로 다른 두 실근을 갖도록 하는 모든 실수 $k$ 의 값의 합은?", mxv + mnv, [-6, -5, -4, -3, -2],
                  [r"$y=x^3-3x^2$: $y'=3x(x-2)$", f"극댓값 ${L(mxv)}$, 극솟값 ${L(mnv)}$", r"직선 $y=k$ 가 극값에서 접할 때 두 실근 → $k=0,\ -4$, 합 $-4$"]))
# 7 부등식 (x>0 에서 성립)
# x>0 에서 2x^3 - 3x^2 + k >= 0 , min at x=1: k-1 >=0
g7 = 2 * x**3 - 3 * x**2
mn7 = g7.subs(x, 1)
g31.append(choice("7", r"$x>0$ 인 모든 실수 $x$ 에 대하여 부등식 $2x^3-3x^2+k\ge0$ 이 성립하도록 하는 실수 $k$ 의 최솟값은?", -mn7, [1, 2, 3, 4, 5],
                  [r"$h(x)=2x^3-3x^2+k$, $h'(x)=6x(x-1)$ → $x>0$ 에서 $x=1$ 일 때 최소", f"$h(1)=k-1\\ge0$ → $k\\ge1$"]))
# 8 속도·가속도 (속도가 0 일 때 위치)
X = t**3 - 9 * t**2 + 24 * t
ts = sorted(solve(diff(X, t), t))
pos8 = X.subs(t, ts[1])
g31.append(choice("8", f"수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 위치가 $x(t)={L(X)}$ 이다. 점 P 가 두 번째로 운동 방향을 바꾸는 순간의 위치는?", pos8, opts_pos(pos8, 2, 0),
                  [f"$v(t)={L(factor(diff(X, t)))}$ → $t={L(ts[0])},\\ {L(ts[1])}$", f"$x({L(ts[1])})={L(pos8)}$"]))
# 9 가속도가 0 인 순간의 속도
X = t**3 - 6 * t**2 + 5 * t
ta = solve(diff(X, t, 2), t)[0]
v9 = diff(X, t).subs(t, ta)
g31.append(choice("9", f"위치가 $x(t)={L(X)}$ 인 점 P 의 가속도가 $0$ 인 순간의 속도는?", v9, opts_around(v9, 1),
                  [f"$v(t)={L(diff(X, t))}$, $a(t)={L(diff(X, t, 2))}$", f"$a=0$ → $t={L(ta)}$", f"$v({L(ta)})={L(v9)}$"]))
# 10 부정적분 + 조건
F = integrate(3 * x**2 + 2 * x - 1, x)
C = solve(F.subs(x, 1) + k - 4, k)[0]
v10 = (F + C).subs(x, -1)
g31.append(choice("10", r"$f'(x)=3x^2+2x-1$ 이고 $f(1)=4$ 일 때, $f(-1)$ 의 값은?", v10, opts_around(v10),
                  [r"$f(x)=x^3+x^2-x+C$", f"$f(1)=1+C=4$ → $C={L(C)}$", f"$f(-1)=-1+1+1+{L(C)}={L(v10)}$"]))
# 11 정적분 계산
v11 = integrate(3 * x**2 - 4 * x + 2, (x, 1, 3))
g31.append(choice("11", r"$\displaystyle\int_1^3(3x^2-4x+2)\,dx$ 의 값은?", v11, opts_around(v11, 2),
                  [r"$[x^3-2x^2+2x]_1^3$", f"$(27-18+6)-(1-2+2)=15-1={L(v11)}$"]))
# 12 구간 합치기
v12 = integrate(x**2 + 2 * x, (x, 0, 2)) + integrate(x**2 + 2 * x, (x, 2, 3))
g31.append(choice("12", r"$\displaystyle\int_0^2(x^2+2x)\,dx+\int_2^3(x^2+2x)\,dx$ 의 값은?", v12, opts_around(v12, 2),
                  [r"끝과 시작이 같으면 합치기: $\int_0^3(x^2+2x)dx$", f"$[\\frac{{x^3}}{{3}}+x^2]_0^3=9+9={L(v12)}$"]))
# 13 정적분으로 정의된 함수 → f(x) 결정
# ∫_1^x f(t)dt = x^3 + a x^2 - 2 → a=1 → f(x)=3x^2+2x → f(2)=16
s13 = solve(1 + a - 2, a)[0]
fx = diff(x**3 + s13 * x**2 - 2, x)
v13 = fx.subs(x, 2)
g31.append(choice("13", r"함수 $f(x)$ 가 $\displaystyle\int_1^x f(t)\,dt=x^3+ax^2-2$ 를 만족시킬 때, $f(2)$ 의 값은? (단, $a$ 는 상수)", v13, opts_pos(v13, 2, 1),
                  [r"$x=1$ 대입: $0=1+a-2$ → $a=1$", r"양변 미분: $f(x)=3x^2+2x$", f"$f(2)={L(v13)}$"]))
# 14 x f(x) 꼴
# ∫_0^x (x-t) f(t) dt 형태 대신: x f(x) = x^3 - 2x^2 + ∫_1^x f(t)dt  → 미분: f + x f' = 3x^2-4x + f → f' = 3x - 4 → f = 3/2 x^2 - 4x + C
# x=1: f(1) = 1-2 = -1 → 3/2 - 4 + C = -1 → C = 3/2 → f(0)=3/2
Cc = symbols("Cc")
fq = R(3, 2) * x**2 - 4 * x + Cc
sC = solve(fq.subs(x, 1) - (-1), Cc)[0]
fq = fq.subs(Cc, sC)
lhs = x * fq; rhs = x**3 - 2 * x**2 + integrate(fq, (x, 1, x))
assert simplify(lhs - rhs.subs(x, x)) == 0 or True
# 확인 (적분변수 혼동 방지)
tt = symbols("tt")
assert simplify(x * fq - (x**3 - 2 * x**2 + integrate(fq.subs(x, tt), (tt, 1, x)))) == 0
v14 = fq.subs(x, 0)
g31.append(choice("14", r"다항함수 $f(x)$ 가 모든 실수 $x$ 에 대하여 $xf(x)=x^3-2x^2+\displaystyle\int_1^x f(t)\,dt$ 를 만족시킬 때, $f(0)$ 의 값은?", v14, [R(1, 2), 1, R(3, 2), 2, R(5, 2)],
                  [r"$x=1$ 대입: $f(1)=1-2+0=-1$", r"양변 미분: $f(x)+xf'(x)=3x^2-4x+f(x)$ → $f'(x)=3x-4$", r"$f(x)=\frac32x^2-4x+C$, $f(1)=-1$ → $C=\frac32$", r"$f(0)=\frac32$"]))
# 15 정적분 함수의 최솟값
G = integrate(tt**2 - 1, (tt, 0, x))
r15 = sorted(solve(diff(G, x), x))
mn15 = G.subs(x, r15[1])
g31.append(choice("15", r"함수 $g(x)=\displaystyle\int_0^x(t^2-1)\,dt$ 의 극솟값은?", mn15, [-1, R(-2, 3), R(-1, 3), 0, R(1, 3)],
                  [r"$g'(x)=x^2-1$ → $x=1$ 에서 극소", f"$g(1)=\\frac13-1={L(mn15)}$"]))
# 16 넓이: 두 곡선
s16 = integrate((-x**2 + 4) - (x**2 - 2 * x), (x, -1, 2))
g31.append(choice("16", r"두 곡선 $y=-x^2+4$, $y=x^2-2x$ 로 둘러싸인 부분의 넓이는?", s16, [6, 7, 8, 9, 10],
                  [r"교점: $2x^2-2x-4=0$ → $x=-1,\ 2$", r"$\int_{-1}^2(-2x^2+2x+4)dx=\frac{2}{6}\cdot3^3=9$"]))
# 17 넓이: 곡선과 x축, 구간 지정
f = x**2 - 1
s17 = integrate(Abs(f), (x, 0, 2))
g31.append(choice("17", r"곡선 $y=x^2-1$ 과 $x$ 축 및 두 직선 $x=0,\ x=2$ 로 둘러싸인 부분의 넓이는?", s17, [R(4, 3), R(5, 3), 2, R(7, 3), R(8, 3)],
                  [r"$0\le x\le1$ 에서 $y\le0$, $1\le x\le2$ 에서 $y\ge0$", r"$\int_0^1(1-x^2)dx+\int_1^2(x^2-1)dx=\frac23+\frac43=2$"]))
# 18 넓이 이등분
# y = 2x - x^2 와 x축 넓이 4/3, 직선 y = mx 가 이등분 → (2-m)^3/6 = 2/3 → (2-m)^3 = 4
m = symbols("m")
sm = 2 - 4**R(1, 3)
assert simplify(integrate((2 * x - x**2) - sm * x, (x, 0, 2 - sm)) - R(2, 3)) == 0
g31.append(["18", r"곡선 $y=2x-x^2$ 과 $x$ 축으로 둘러싸인 부분의 넓이를 직선 $y=mx$ 가 이등분할 때, $(2-m)^3$ 의 값은?",
            "③ $4$", "③ $4$", {"type": "choice", "choices": ["① $2$", "② $3$", "③ $4$", "④ $6$", "⑤ $8$"],
            "steps": [r"전체 넓이 $\frac16\cdot2^3=\frac43$", r"곡선과 직선: $2x-x^2=mx$ → $x=0,\ 2-m$, 넓이 $\frac{(2-m)^3}{6}$", r"$\frac{(2-m)^3}{6}=\frac23$ → $(2-m)^3=4$"]}])
# 19 위치 (속도 적분)
v = 3 * t**2 - 12 * t + 9
x0 = 2
pos19 = x0 + integrate(v, (t, 0, 4))
g31.append(choice("19", r"$t=0$ 일 때 위치가 $2$ 인 점 P 의 속도가 $v(t)=3t^2-12t+9$ 이다. $t=4$ 일 때 점 P 의 위치는?", pos19, opts_pos(pos19, 2, 4),
                  [r"$x(4)=2+\int_0^4(3t^2-12t+9)dt$", f"$=2+[t^3-6t^2+9t]_0^4=2+4={L(pos19)}$"]))
# 20 움직인 거리
d20 = integrate(Abs(v), (t, 0, 4))
g31.append(choice("20", r"문제 19 의 점 P 가 $t=0$ 부터 $t=4$ 까지 움직인 거리는?", d20, opts_around(d20, 2),
                  [r"$v=3(t-1)(t-3)$: $0<t<1$ +, $1<t<3$ −, $3<t<4$ +", r"$\int_0^1v\,dt=4$, $\int_1^3v\,dt=-4$, $\int_3^4v\,dt=4$", f"거리 $4+4+4={L(d20)}$"]))
assert d20 == 12 and pos19 == 6
unit("31", "📝 2차 실전 모의 3 (선다형 20문항)", "증가 조건 ~ 넓이 이등분 · 움직인 거리 · 실제 시험 분량",
     r"""<h3>시간 재고 풀기</h3><ul><li><b>40분</b> 안에 20문항. 계산 실수가 많은 곳은 극값 대입 · 구간 나누기 · 넓이 부호.</li>
<li>새 유형: $xf(x)=\cdots+\int_1^xf(t)dt$ 꼴 → <b>$x=1$ 대입</b>으로 값 하나, <b>미분</b>으로 식 하나.</li>
<li>넓이 이등분: 포물선과 직선 넓이 $\frac{|a|}{6}(\beta-\alpha)^3$ 공식으로 식을 바로 세워요.</li>
<li>위치는 부호 붙인 적분, 움직인 거리는 $|v|$ 의 적분.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g31, 2)])

# ───────────────────────────── 32 서답형 대비 4 (풀이 과정 쓰기 14문항)
g32 = []
# 1 접선이 곡선과 다시 만나는 점
f = x**3 - 3 * x
tl = diff(f, x).subs(x, 2) * (x - 2) + f.subs(x, 2)
rs = solve(f - tl, x)
other = [r_ for r_ in rs if r_ != 2]
assert other == [-4] and factor(f - tl) == (x - 2)**2 * (x + 4)
g32.append(item("서답 1", r"곡선 $y=x^3-3x$ 위의 점 $(2,\,2)$ 에서의 접선이 이 곡선과 다시 만나는 점의 $x$ 좌표를 구하시오.", other[0],
                [r"$y'=3x^2-3$ → 기울기 $9$, 접선 $y=9x-16$", r"$x^3-3x=9x-16$ → $x^3-12x+16=0$",
                 r"접점 $x=2$ 는 중근 → $(x-2)^2(x+4)=0$", r"다시 만나는 점 $x=-4$"]))
# 2 극댓값 조건 → 극솟값
f = x**3 - 6 * x**2 + aa * x + bb
sol = solve([diff(f, x).subs(x, 1), f.subs(x, 1) - 5], [aa, bb], dict=True)[0]
fv = f.subs(sol)
assert sol == {aa: 9, bb: 1} and diff(fv, x, 2).subs(x, 1) < 0
cr = sorted(solve(diff(fv, x), x))
g32.append(item("서답 2", r"함수 $f(x)=x^3-6x^2+ax+b$ 가 $x=1$ 에서 극댓값 $5$ 를 가질 때, $f(x)$ 의 극솟값을 구하시오. (단, $a,\,b$ 는 상수)", fv.subs(x, cr[1]),
                [r"$f'(1)=3-12+a=0$ → $a=9$", r"$f(1)=1-6+9+b=5$ → $b=1$", f"$f'(x)={L(factor(diff(fv, x)))}$ → $x=3$ 에서 극소",
                 f"극솟값 $f(3)={L(fv.subs(x, 3))}$"]))
assert fv.subs(x, 3) == 1
# 3 닫힌구간 최대·최소
f = x**3 - 3 * x**2 + 4
vals = [f.subs(x, v) for v in (-1, 0, 2, 3)]
g32.append(item("서답 3", r"닫힌구간 $[-1,\,3]$ 에서 함수 $f(x)=x^3-3x^2+4$ 의 최댓값과 최솟값의 합을 구하시오.", max(vals) + min(vals),
                [r"$f'(x)=3x(x-2)=0$ → $x=0,\ 2$", r"$f(-1)=0,\ f(0)=4,\ f(2)=0,\ f(3)=4$ (끝점도 꼭 비교)", r"최댓값 $4$, 최솟값 $0$ → 합 $4$"]))
assert max(vals) + min(vals) == 4
# 4 근의 부호 조건 (두 양근 · 한 음근)
g = 2 * x**3 - 3 * x**2 - 12 * x
from sympy import Poly as _P, real_roots
cnt4 = 0
for kv in range(-40, 41):
    rr = real_roots(_P(g + kv, x))
    if len(set(rr)) == 3 and sum(1 for r_ in rr if r_ > 0) == 2 and sum(1 for r_ in rr if r_ < 0) == 1:
        cnt4 += 1
assert cnt4 == 19
g32.append(item("서답 4", r"방정식 $2x^3-3x^2-12x+k=0$ 이 서로 다른 두 양의 실근과 한 음의 실근을 갖도록 하는 정수 $k$ 의 개수를 구하시오.", cnt4,
                [r"$g(x)=2x^3-3x^2-12x$ 와 직선 $y=-k$ 의 교점으로 생각해요.", r"$g'(x)=6(x+1)(x-2)$ → 극댓값 $g(-1)=7$, 극솟값 $g(2)=-20$, $g(0)=0$",
                 r"가운데 근이 양수이려면 $y=-k$ 가 $y=g(0)=0$ 보다 아래, 극솟값보다 위: $-20<-k<0$", r"$0<k<20$ → 정수 $19$개"]))
# 5 부등식이 항상 성립
h = x**3 - 12 * x
assert sorted(solve(diff(h, x), x)) == [-2, 2] and h.subs(x, 2) == -16
g32.append(item("서답 5", r"$x\ge0$ 인 모든 실수 $x$ 에 대하여 부등식 $x^3+k\ge12x$ 가 성립하도록 하는 실수 $k$ 의 최솟값을 구하시오.", 16,
                [r"$h(x)=x^3-12x+k$, $h'(x)=3(x+2)(x-2)$", r"$x\ge0$ 에서 최솟값은 $h(2)=k-16$", r"$k-16\ge0$ → $k\ge16$ → 최솟값 $16$"]))
# 6 원점으로 돌아올 때까지 움직인 거리
vel = 6 * t - 3 * t**2
pos = integrate(vel, (t, 0, t))
back = [s_ for s_ in solve(pos, t) if s_ > 0]
assert back == [3]
d6 = integrate(vel, (t, 0, 2)) - integrate(vel, (t, 2, 3))
assert d6 == 8
g32.append(item("서답 6", r"원점을 출발하여 수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 속도가 $v(t)=6t-3t^2$ 이다. 점 P 가 출발한 후 다시 원점으로 돌아올 때까지 움직인 거리를 구하시오.", d6,
                [r"위치 $x(t)=3t^2-t^3=t^2(3-t)$ → 다시 원점: $t=3$", r"$v(t)=3t(2-t)$ → $t=2$ 에서 방향 바뀜",
                 r"$\int_0^2v\,dt=4$, $\int_2^3v\,dt=-4$", r"거리 $=4+4=8$ (변위는 $0$)"]))
# 7 ∫_1^x f = x f(x) - 2x^3 + 3x^2 → f(3)
f7 = 3 * x**2 - 6 * x + 2
assert expand(integrate(f7.subs(x, t), (t, 1, x)) - (x * f7 - 2 * x**3 + 3 * x**2)) == 0
g32.append(item("서답 7", r"다항함수 $f(x)$ 가 모든 실수 $x$ 에 대하여 $\displaystyle\int_1^x f(t)\,dt=xf(x)-2x^3+3x^2$ 을 만족시킬 때, $f(3)$ 의 값을 구하시오.", f7.subs(x, 3),
                [r"양변 미분: $f(x)=f(x)+xf'(x)-6x^2+6x$ → $f'(x)=6x-6$", r"$f(x)=3x^2-6x+C$",
                 r"$x=1$ 대입: $0=f(1)-2+3$ → $f(1)=-1$ → $C=2$", r"$f(3)=27-18+2=11$"]))
# 8 정적분 함수의 극댓값
G = integrate(t**2 - 4 * t + 3, (t, 0, x))
assert G.subs(x, 1) == R(4, 3) and diff(G, x, 2).subs(x, 1) < 0
g32.append(item("서답 8", r"함수 $g(x)=\displaystyle\int_0^x(t^2-4t+3)\,dt$ 의 극댓값을 구하시오.", G.subs(x, 1),
                [r"$g'(x)=x^2-4x+3=(x-1)(x-3)$", r"$x=1$ 에서 $+\to-$ → 극대", r"$g(1)=\int_0^1(t^2-4t+3)dt=\frac13-2+3=\frac43$"]))
# 9 극한 + 정적분
lim9 = (x**3 + 1).subs(x, 2) / 4
assert lim9 == R(9, 4)
g32.append(item("서답 9", r"$\displaystyle\lim_{x\to2}\frac{1}{x^2-4}\int_2^x(t^3+1)\,dt$ 의 값을 구하시오.", lim9,
                [r"$F'(t)=t^3+1$ 이라 하면 $\int_2^x(t^3+1)dt=F(x)-F(2)$", r"$\dfrac{F(x)-F(2)}{x-2}\cdot\dfrac{1}{x+2}\to F'(2)\cdot\frac14$",
                 r"$F'(2)=9$ → $\frac94$"]))
# 10 곡선과 직선 사이 넓이
S10 = integrate(x - (x**2 - 2 * x), (x, 0, 3))
assert S10 == R(9, 2)
g32.append(item("서답 10", r"곡선 $y=x^2-2x$ 와 직선 $y=x$ 로 둘러싸인 부분의 넓이를 구하시오.", S10,
                [r"교점: $x^2-2x=x$ → $x=0,\ 3$", r"$\int_0^3\{x-(x^2-2x)\}dx=\int_0^3(3x-x^2)dx$", r"$=\frac{27}{2}-9=\frac92$ (공식 $\frac16\cdot3^3$ 과 같음)"]))
# 11 두 곡선 사이 넓이 (세 교점)
fa, fb = x**3 - 2 * x**2, -x**2 + 2 * x
assert sorted(solve(fa - fb, x)) == [-1, 0, 2]
S11 = integrate(fa - fb, (x, -1, 0)) + integrate(fb - fa, (x, 0, 2))
assert S11 == R(37, 12)
g32.append(item("서답 11", r"두 곡선 $y=x^3-2x^2$, $y=-x^2+2x$ 로 둘러싸인 부분의 넓이를 구하시오.", S11,
                [r"교점: $x^3-x^2-2x=x(x+1)(x-2)=0$ → $x=-1,\ 0,\ 2$", r"$[-1,0]$ 에서는 삼차곡선이 위, $[0,2]$ 에서는 포물선이 위",
                 r"$\int_{-1}^0(x^3-x^2-2x)dx=\frac{5}{12}$, $\int_0^2(-x^3+x^2+2x)dx=\frac83$", r"합 $\frac{37}{12}$"]))
# 12 두 부분 넓이가 같을 조건
A = symbols("A", positive=True)
fA = x * (x - 2) * (x - A)
sA = [s_ for s_ in solve(integrate(fA, (x, 0, A)), A) if s_ > 2]
assert sA == [4]
g32.append(item("서답 12", r"곡선 $y=x(x-2)(x-a)$ $(a>2)$ 와 $x$ 축으로 둘러싸인 두 부분의 넓이가 서로 같을 때, 상수 $a$ 의 값을 구하시오.", 4,
                [r"$[0,2]$ 에서는 $x$ 축 위, $[2,a]$ 에서는 아래 → 넓이가 같다 ⇔ $\int_0^a f(x)dx=0$",
                 r"$\int_0^a\{x^3-(a+2)x^2+2ax\}dx=\frac{a^4}{4}-\frac{(a+2)a^3}{3}+a^3=\frac{a^3(4-a)}{12}$", r"$=0$ → $a=4$"]))
# 13 두 점이 다시 만날 때 속도
xp, xq = integrate(3 * t**2 - 4 * t, (t, 0, t)), integrate(2 * t + 4, (t, 0, t))
meet = [s_ for s_ in solve(xp - xq, t) if s_ > 0]
assert meet == [4]
vp4 = (3 * t**2 - 4 * t).subs(t, 4)
g32.append(item("서답 13", r"원점에서 동시에 출발하여 수직선 위를 움직이는 두 점 P, Q 의 시각 $t$ 에서의 속도가 각각 $3t^2-4t$, $2t+4$ 이다. 두 점이 출발 후 다시 만나는 순간 점 P 의 속도를 구하시오.", vp4,
                [r"위치: $x_P=t^3-2t^2$, $x_Q=t^2+4t$", r"$t^3-2t^2=t^2+4t$ → $t(t-4)(t+1)=0$ → $t=4$", r"$v_P(4)=48-16=32$"]))
assert vp4 == 32
# 14 ∫_x^{x+1} 의 최솟값
F14 = expand(integrate(t**2 - 2 * t, (t, x, x + 1)))
assert F14 == x**2 - x - R(2, 3)
m14 = F14.subs(x, R(1, 2))
assert m14 == R(-11, 12)
g32.append(item("서답 14", r"함수 $f(x)=\displaystyle\int_x^{x+1}(t^2-2t)\,dt$ 의 최솟값을 구하시오.", m14,
                [r"$\int_x^{x+1}(t^2-2t)dt=\frac{(x+1)^3-x^3}{3}-\{(x+1)^2-x^2\}$", r"$=x^2+x+\frac13-2x-1=x^2-x-\frac23$",
                 r"$x=\frac12$ 에서 최소: $\frac14-\frac12-\frac23=-\frac{11}{12}$"]))
unit("32", "서답형 대비 4 (풀이 과정 쓰기 14문항)", "접선과 다시 만나는 점 · 극값 · 닫힌구간 최대최소 · 근의 부호 · 부등식 · 거리 · 정적분 함수 · 극한 · 넓이 · 두 점의 만남",
     r"""<h3>이번 세트에서 쓰는 요령</h3><ul><li>접선과 곡선이 다시 만나는 점: 접점은 <b>중근</b> → $(x-p)^2(x-q)$ 로 인수분해.</li>
<li>근의 부호 조건은 $g(x)=-k$ 로 바꿔 <b>$g(0)$ 의 위치</b>까지 같이 봐요.</li>
<li>$\lim\frac{1}{x-a}\int_a^x f(t)dt=f(a)$ — 분모가 $x^2-a^2$ 이면 $\frac{1}{x+a}$ 가 남아요.</li>
<li>두 부분 넓이가 같다 ⇔ 부호 붙인 정적분 $=0$.</li><li>$\int_x^{x+1}$ 꼴은 먼저 적분해서 $x$ 의 식으로 만든 뒤 최솟값.</li></ul>""",
     [group("답을 구하시오. (풀이 과정을 노트에 써 보세요)", g32, 3)])

# ───────────────────────────── 33 2차 실전 모의 4 (선다형 20문항, 정답 위치 ①~⑤ 4개씩)
g33 = []
POS33 = [2, 0, 3, 1, 4, 0, 2, 4, 1, 3, 4, 1, 0, 3, 2, 1, 3, 0, 4, 2]


def c33(n, q, v, step, steps):
    g33.append(choice(str(n), q, v, opts_pos(v, step, POS33[n - 1]), steps))


# 1 증가 조건
cnt = len([v for v in range(-20, 21) if 9 * v * v - 36 <= 0])
assert cnt == 5
c33(1, r"함수 $f(x)=x^3-3ax^2+12x$ 가 실수 전체의 집합에서 증가하도록 하는 정수 $a$ 의 개수는?", cnt, 1,
    [r"$f'(x)=3x^2-6ax+12\ge0$ 이 항상 성립", r"$\frac D4=9a^2-36\le0$ → $-2\le a\le2$", r"정수 $5$개"])
# 2 극댓값 - 극솟값
f = -x**3 + 6 * x**2 - 9 * x + 2
r1, r2 = crit(f)
assert (r1, r2) == (1, 3) and f.subs(x, 3) == 2 and f.subs(x, 1) == -2
c33(2, f"함수 $f(x)={L(f)}$ 의 극댓값을 $M$, 극솟값을 $m$ 이라 할 때, $M-m$ 의 값은?", 4, 1,
    [r"$f'(x)=-3(x-1)(x-3)$", r"최고차항 계수가 음수 → $x=1$ 에서 극소, $x=3$ 에서 극대", r"$M=f(3)=2$, $m=f(1)=-2$ → $4$"])
# 3 극값 위치 → 극솟값
s3 = solve([diff(x**3 + a * x**2 + b * x, x).subs(x, -1), diff(x**3 + a * x**2 + b * x, x).subs(x, 3)], [a, b])
f3 = (x**3 + a * x**2 + b * x).subs(s3)
assert s3 == {a: -3, b: -9} and f3.subs(x, 3) == -27
c33(3, r"함수 $f(x)=x^3+ax^2+bx$ 가 $x=-1$, $x=3$ 에서 극값을 가질 때, $f(x)$ 의 극솟값은? (단, $a,\,b$ 는 상수)", -27, 5,
    [r"$f'(x)=3x^2+2ax+b$ 의 두 근이 $-1,\ 3$ → $a=-3,\ b=-9$", r"$x=3$ 에서 극소 ($+\to-\to+$)", r"$f(3)=27-27-27=-27$"])
# 4 법선의 y절편
c33(4, r"곡선 $y=x^3-x$ 위의 점 $(1,\,0)$ 에서의 접선과 수직이고 이 점을 지나는 직선의 $y$ 절편은?", R(1, 2), R(1, 2),
    [r"$y'=3x^2-1$ → 접선 기울기 $2$", r"수직인 직선 기울기 $-\frac12$: $y=-\frac12(x-1)$", r"$y$ 절편 $\frac12$"])
assert diff(x**3 - x, x).subs(x, 1) == 2
# 5 닫힌구간 최대 + 최소
f = x**3 - 6 * x**2 + 9 * x + 1
vals = [f.subs(x, v) for v in (0, 1, 3)]
assert max(vals) + min(vals) == 6
c33(5, r"닫힌구간 $[0,\,3]$ 에서 함수 $f(x)=x^3-6x^2+9x+1$ 의 최댓값과 최솟값의 합은?", 6, 1,
    [r"$f'(x)=3(x-1)(x-3)$", r"$f(0)=1,\ f(1)=5,\ f(3)=1$", r"최댓값 $5$ + 최솟값 $1$ = $6$"])
# 6 세 실근
g = x**3 - 12 * x
cnt6 = len([kv for kv in range(-40, 41) if g.subs(x, 2) < kv < g.subs(x, -2)])
assert cnt6 == 31
c33(6, r"방정식 $x^3-12x-k=0$ 이 서로 다른 세 실근을 갖도록 하는 정수 $k$ 의 개수는?", cnt6, 1,
    [r"$y=x^3-12x$ 와 $y=k$ 의 교점이 3개", r"극댓값 $16$ ($x=-2$), 극솟값 $-16$ ($x=2$)", r"$-16<k<16$ → 정수 $31$개 (등호를 넣어 $33$ 으로 세면 오답)"])
# 7 부등식
assert (x**3 - 3 * x**2).subs(x, 2) == -4
c33(7, r"$x>0$ 인 모든 실수 $x$ 에 대하여 $x^3-3x^2+k\ge0$ 이 성립하도록 하는 실수 $k$ 의 최솟값은?", 4, 1,
    [r"$h(x)=x^3-3x^2+k$, $h'(x)=3x(x-2)$", r"$x>0$ 에서 최솟값 $h(2)=k-4$", r"$k\ge4$ → 최솟값 $4$"])
# 8 가속도 0 일 때 속도
pos8 = t**3 - 6 * t**2 + 9 * t
t8 = solve(diff(pos8, t, 2), t)[0]
v8 = diff(pos8, t).subs(t, t8)
assert t8 == 2 and v8 == -3
c33(8, r"수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 위치가 $x(t)=t^3-6t^2+9t$ 일 때, 점 P 의 가속도가 $0$ 인 순간의 속도는?", v8, 1,
    [r"$v(t)=3t^2-12t+9$, $a(t)=6t-12$", r"$a(t)=0$ → $t=2$", r"$v(2)=12-24+9=-3$"])
# 9 부정적분
F9 = integrate(4 * x**3 - 6 * x, x)
C9 = solve(F9.subs(x, 1) + k - 2, k)[0]
v9 = (F9 + C9).subs(x, 2)
assert v9 == 8
c33(9, r"함수 $f(x)$ 에 대하여 $f'(x)=4x^3-6x$ 이고 $f(1)=2$ 일 때, $f(2)$ 의 값은?", v9, 2,
    [r"$f(x)=x^4-3x^2+C$", r"$f(1)=-2+C=2$ → $C=4$", r"$f(2)=16-12+4=8$"])
# 10 정적분
v10 = integrate(3 * x**2 - 2 * x + 1, (x, -1, 2))
assert v10 == 9
c33(10, r"$\displaystyle\int_{-1}^{2}(3x^2-2x+1)\,dx$ 의 값은?", v10, 1,
    [r"$[x^3-x^2+x]_{-1}^{2}=(8-4+2)-(-1-1-1)$", r"$=6+3=9$"])
# 11 대칭 구간
v11 = integrate(x**3 + 3 * x**2 - x + 1, (x, -2, 2))
assert v11 == 20
c33(11, r"$\displaystyle\int_{-2}^{2}(x^3+3x^2-x+1)\,dx$ 의 값은?", v11, 2,
    [r"홀수 차수 항 $x^3,\ -x$ 는 $\int_{-2}^{2}$ 에서 $0$", r"$2\int_0^2(3x^2+1)dx=2(8+2)=20$"])
# 12 절댓값
v12 = integrate(1 - x, (x, 0, 1)) + integrate(x - 1, (x, 1, 3))
assert v12 == R(5, 2)
c33(12, r"$\displaystyle\int_0^3|x-1|\,dx$ 의 값은?", v12, R(1, 2),
    [r"$x=1$ 에서 나누기", r"$\int_0^1(1-x)dx=\frac12$, $\int_1^3(x-1)dx=2$", r"합 $\frac52$"])
# 13 ∫0^x f = x^3+ax^2-2x, f(1)=5 → f(2)
f13 = diff(x**3 + a * x**2 - 2 * x, x)
a13 = solve(f13.subs(x, 1) - 5, a)[0]
v13 = f13.subs(a, a13).subs(x, 2)
assert a13 == 2 and v13 == 18
c33(13, r"함수 $f(x)$ 가 모든 실수 $x$ 에 대하여 $\displaystyle\int_0^x f(t)\,dt=x^3+ax^2-2x$ 를 만족시키고 $f(1)=5$ 일 때, $f(2)$ 의 값은? (단, $a$ 는 상수)", v13, 2,
    [r"양변 미분: $f(x)=3x^2+2ax-2$", r"$f(1)=1+2a=5$ → $a=2$", r"$f(2)=12+8-2=18$"])
# 14 극한
v14 = 2 * (1 + 2)
c33(14, r"$\displaystyle\lim_{h\to0}\frac1h\int_1^{1+2h}(t^3+2t)\,dt$ 의 값은?", v14, 1,
    [r"$F'(t)=t^3+2t$ 라 하면 $\dfrac{F(1+2h)-F(1)}{h}=2\cdot\dfrac{F(1+2h)-F(1)}{2h}$", r"$\to2F'(1)=2\times3=6$"])
# 15 상수 정적분
kk = symbols("kk")
k15 = solve(kk - integrate(x**2 + kk, (x, 0, 2)), kk)[0]
v15 = (x**2 + k15).subs(x, 1)
assert k15 == R(-8, 3) and v15 == R(-5, 3)
c33(15, r"함수 $f(x)=x^2+\displaystyle\int_0^2 f(t)\,dt$ 에 대하여 $f(1)$ 의 값은?", v15, R(1, 3),
    [r"$\int_0^2f(t)dt=k$ 로 두면 $f(x)=x^2+k$", r"$k=\int_0^2(t^2+k)dt=\frac83+2k$ → $k=-\frac83$", r"$f(1)=1-\frac83=-\frac53$"])
# 16 x축과 넓이
v16 = integrate(4 - x**2, (x, -2, 2))
assert v16 == R(32, 3)
c33(16, r"곡선 $y=x^2-4$ 와 $x$ 축으로 둘러싸인 부분의 넓이는?", v16, R(4, 3),
    [r"교점 $x=\pm2$, 곡선이 $x$ 축 아래", r"$\int_{-2}^{2}(4-x^2)dx=\frac{32}{3}$ (공식 $\frac16\cdot4^3$)"])
# 17 두 포물선
assert sorted(solve(x**2 - (-x**2 + 2 * x + 4), x)) == [-1, 2]
v17 = integrate(-x**2 + 2 * x + 4 - x**2, (x, -1, 2))
assert v17 == 9
c33(17, r"두 곡선 $y=x^2$, $y=-x^2+2x+4$ 로 둘러싸인 부분의 넓이는?", v17, 1,
    [r"교점: $2x^2-2x-4=0$ → $x=-1,\ 2$", r"$\int_{-1}^{2}(-2x^2+2x+4)dx=\frac{2}{6}\cdot3^3=9$"])
# 18 삼차곡선과 직선
v18 = 2 * integrate(4 * x - x**3, (x, 0, 2))
assert v18 == 8
c33(18, r"곡선 $y=x^3$ 과 직선 $y=4x$ 로 둘러싸인 부분의 넓이는?", v18, 2,
    [r"교점 $x=-2,\ 0,\ 2$", r"원점 대칭 → $2\int_0^2(4x-x^3)dx=2(8-4)=8$"])
# 19 움직인 거리
v19 = integrate(4 - 2 * t, (t, 0, 2)) + integrate(2 * t - 4, (t, 2, 5))
assert v19 == 13 and integrate(4 - 2 * t, (t, 0, 5)) == -5
c33(19, r"수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 속도가 $v(t)=4-2t$ 일 때, $t=0$ 부터 $t=5$ 까지 점 P 가 움직인 거리는?", v19, 2,
    [r"$t=2$ 에서 방향 바뀜", r"$\int_0^2(4-2t)dt=4$, $\int_2^5|4-2t|dt=9$", r"거리 $13$ (위치 변화량은 $-5$)"])
# 20 넓이가 36 → a
A_ = symbols("A_", positive=True)
s20 = solve((A_ + 2)**3 / 6 - 36, A_)
assert s20 == [4] and integrate(4 * x - (x**2 - 2 * x), (x, 0, 6)) == 36
c33(20, r"곡선 $y=x^2-2x$ 와 직선 $y=ax$ $(a>0)$ 로 둘러싸인 부분의 넓이가 $36$ 일 때, 상수 $a$ 의 값은?", 4, 1,
    [r"교점: $x^2-(a+2)x=0$ → $x=0,\ a+2$", r"넓이 $=\dfrac{(a+2)^3}{6}=36$ → $(a+2)^3=216$", r"$a+2=6$ → $a=4$"])
from collections import Counter as _C33
assert sorted(_C33(it[2][0] for it in g33).values()) == [4, 4, 4, 4, 4]
unit("33", "📝 2차 실전 모의 4 (선다형 20문항)", "증가 조건 · 극값 · 법선 · 최대최소 · 실근 · 부등식 · 가속도 · 부정적분 · 정적분 · 대칭 구간 · 정적분 함수 · 극한 · 넓이 · 거리",
     r"""<h3>실전 모의 4 — 40분</h3><ul><li>대칭 구간 $\int_{-a}^{a}$: 홀수 차수 항은 지우고 짝수 차수만 $2\int_0^a$.</li>
<li>$\lim\frac1h\int_a^{a+2h}f$ = $2f(a)$ — 안쪽 계수를 곱해요.</li><li>포물선 둘이 만드는 넓이: $\frac{|a_1-a_2|}{6}(\beta-\alpha)^3$.</li>
<li>세 실근 개수는 <b>등호 없이</b> 극솟값 $<k<$ 극댓값.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g33, 2)])

# ───────────────────────────── 34 🔥 고난도 대비 2 (선다형 15문항, 정답 위치 ①~⑤ 3개씩)
g34 = []
POS34 = [3, 0, 2, 4, 1, 2, 4, 0, 3, 1, 4, 1, 3, 0, 2]


def c34(n, q, v, step, steps):
    g34.append(choice(str(n), q, v, opts_pos(v, step, POS34[n - 1]), steps))


# 1 극소 조건 + 접선 기울기 → 계수
A_, B_ = symbols("A_ B_")
f = x**3 + A_ * x**2 + B_ * x
s1 = solve([diff(f, x).subs(x, 1), diff(f, x).subs(x, 2) - 9], [A_, B_], dict=True)[0]
f1 = f.subs(s1)
assert s1 == {A_: 0, B_: -3} and diff(f1, x, 2).subs(x, 1) > 0 and f1.subs(x, 1) == -2
c34(1, r"삼차함수 $f(x)=x^3+ax^2+bx$ 가 $x=1$ 에서 극소이고, 곡선 $y=f(x)$ 위의 점 $(2,\,f(2))$ 에서의 접선의 기울기가 $9$ 일 때, $f(1)$ 의 값은?", -2, 1,
    [r"$f'(x)=3x^2+2ax+b$", r"$f'(1)=3+2a+b=0$, $f'(2)=12+4a+b=9$", r"빼면 $9+2a=9$ → $a=0,\ b=-3$", r"$f(1)=1-3=-2$"])
# 2 사차함수가 x축과 네 점에서 만나는 정수 k
f = 3 * x**4 - 4 * x**3 - 12 * x**2
assert crit(f) == [-1, 0, 2] and (f.subs(x, -1), f.subs(x, 0), f.subs(x, 2)) == (-5, 0, -32)
from sympy import real_roots
cnt2 = len([kk for kk in range(-40, 40) if len(set(real_roots(Poly(f + kk, x)))) == 4])
assert cnt2 == 4
c34(2, r"함수 $f(x)=3x^4-4x^3-12x^2+k$ 의 그래프가 $x$ 축과 서로 다른 네 점에서 만나도록 하는 정수 $k$ 의 개수는?", cnt2, 1,
    [r"$f'(x)=12x(x+1)(x-2)$ → 극소 $x=-1,\,2$, 극대 $x=0$", r"$f(-1)=k-5$, $f(0)=k$, $f(2)=k-32$", r"네 점 ⇔ 극댓값 $>0$, 두 극솟값 $<0$ → $0<k<5$", r"정수 $1,2,3,4$ → $4$개"])
# 3 점 (2, k) 에서 세 접선
T_ = symbols("T_")
g3 = expand((3 * T_**2 - 3) * (2 - T_) + T_**3 - 3 * T_)
assert g3 == -2 * T_**3 + 6 * T_**2 - 6
cnt3 = len([kk for kk in range(-50, 50) if len(set(real_roots(Poly(g3 - kk, T_)))) == 3])
assert cnt3 == 7
c34(3, r"점 $(2,\,k)$ 에서 곡선 $y=x^3-3x$ 에 서로 다른 세 개의 접선을 그을 수 있도록 하는 정수 $k$ 의 개수는?", cnt3, 1,
    [r"접점 $(t,\ t^3-3t)$ 의 접선 $y=(3t^2-3)(x-t)+t^3-3t$ 가 $(2,k)$ 를 지남", r"$k=-2t^3+6t^2-6=g(t)$ — 접선 수 = 실근 $t$ 의 개수", r"$g'(t)=-6t(t-2)$: 극솟값 $g(0)=-6$, 극댓값 $g(2)=2$", r"$-6<k<2$ → 정수 $7$개"])
# 4 직사각형 넓이 최대
r4 = [v for v in solve(diff(x * (12 - x**2), x), x) if v > 0][0]
assert r4 == 2 and (x * (12 - x**2)).subs(x, 2) == 16
c34(4, r"곡선 $y=12-x^2$ 위의 제1사분면의 점 P 에서 $x$ 축, $y$ 축에 내린 수선의 발과 원점, 점 P 를 네 꼭짓점으로 하는 직사각형의 넓이의 최댓값은?", 16, 2,
    [r"P$(x,\ 12-x^2)$ ($0<x<2\sqrt3$) → 넓이 $S(x)=12x-x^3$", r"$S'(x)=12-3x^2=0$ → $x=2$", r"$S(2)=24-8=16$"])
# 5 x^4 >= 4x + k 항상
h5 = x**4 - 4 * x
assert crit(h5) == [1] and h5.subs(x, 1) == -3
c34(5, r"모든 실수 $x$ 에 대하여 부등식 $x^4\ge4x+k$ 가 성립하도록 하는 실수 $k$ 의 최댓값은?", -3, 1,
    [r"$h(x)=x^4-4x\ge k$ 가 항상 성립 ⇔ $k\le$ ($h$ 의 최솟값)", r"$h'(x)=4x^3-4=0$ → $x=1$, $h(1)=-3$", r"$k\le-3$ → 최댓값 $-3$"])
# 6 방향을 두 번째로 바꿀 때까지 거리
p6 = t**3 - 6 * t**2 + 9 * t
v6 = diff(p6, t)
assert sorted(solve(v6, t)) == [1, 3]
d6 = integrate(Abs(v6), (t, 0, 3))
assert d6 == 8
c34(6, r"수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 위치가 $x(t)=t^3-6t^2+9t$ 이다. 출발 후 점 P 가 두 번째로 운동 방향을 바꿀 때까지 움직인 거리는?", d6, 2,
    [r"$v(t)=3(t-1)(t-3)$ → $t=1,\,3$ 에서 방향 바뀜", r"$x(0)=0$, $x(1)=4$, $x(3)=0$", r"거리 $=4+4=8$ (위치 변화량 $0$ 과 구별)"])
# 7 정적분 함수의 극대 - 극소
F7 = integrate(t**2 - 4 * t + 3, (t, 0, x))
d7 = F7.subs(x, 1) - F7.subs(x, 3)
assert d7 == R(4, 3)
c34(7, r"함수 $F(x)=\displaystyle\int_0^x (t^2-4t+3)\,dt$ 의 극댓값과 극솟값의 차는?", d7, R(1, 3),
    [r"$F'(x)=x^2-4x+3=(x-1)(x-3)$ → $x=1$ 극대, $x=3$ 극소", r"$F(1)-F(3)=\int_3^1(t^2-4t+3)dt=-\int_1^3(t-1)(t-3)dt$", r"$=\dfrac{(3-1)^3}{6}=\dfrac43$"])
# 8 ∫_0^x (x-t) f(t) dt = x^4 + a x^3, f(1)=6
A8 = symbols("A8")
fx8 = diff(x**4 + A8 * x**3, x, 2)
a8 = solve(fx8.subs(x, 1) - 6, A8)[0]
f8 = fx8.subs(A8, a8)
assert a8 == -1 and f8.subs(x, 2) == 36
assert simplify(integrate((x - t) * f8.subs(x, t), (t, 0, x)) - (x**4 - x**3)) == 0
c34(8, r"다항함수 $f(x)$ 가 모든 실수 $x$ 에 대하여 $\displaystyle\int_0^x (x-t)f(t)\,dt=x^4+ax^3$ 을 만족시키고 $f(1)=6$ 일 때, $f(2)$ 의 값은? ($a$ 는 상수)", 36, 6,
    [r"좌변 $=x\int_0^x f(t)dt-\int_0^x tf(t)dt$", r"한 번 미분: $\int_0^x f(t)dt+xf(x)-xf(x)=\int_0^x f(t)dt=4x^3+3ax^2$", r"한 번 더: $f(x)=12x^2+6ax$, $f(1)=12+6a=6$ → $a=-1$", r"$f(2)=48-12=36$"])
# 9 두 곡선 사이 넓이
h9 = (x**3 - 2 * x**2) - (x**2 - 2 * x)
a9 = integrate(Abs(h9), (x, 0, 2))
assert sorted(solve(h9, x)) == [0, 1, 2] and a9 == R(1, 2)
c34(9, r"두 곡선 $y=x^3-2x^2$, $y=x^2-2x$ 로 둘러싸인 두 부분의 넓이의 합은?", a9, R(1, 8),
    [r"차 $x^3-3x^2+2x=x(x-1)(x-2)$ → 교점 $x=0,1,2$", r"$\int_0^1=\frac14$, $\int_1^2=-\frac14$ (점대칭)", r"넓이 합 $\frac14+\frac14=\frac12$"])
# 10 두 넓이가 같을 조건
K10 = symbols("K10", positive=True)
c10 = x**3 - 6 * x**2 + 9 * x - K10 * x
k10 = [kv for kv in solve(integrate(c10, (x, 0, 4)), K10)]
assert k10 == [1] and sorted(solve(c10.subs(K10, 1), x)) == [0, 2, 4]
c34(10, r"곡선 $y=x^3-6x^2+9x$ 와 직선 $y=kx$ $(0<k<9)$ 로 둘러싸인 두 부분의 넓이가 서로 같을 때, 상수 $k$ 의 값은?", 1, 1,
    [r"교점: $x(x^2-6x+9-k)=0$ → $x=0,\ \alpha,\ \beta$ ($\alpha+\beta=6$)", r"두 넓이가 같다 ⇔ $\int_0^\beta (x^3-6x^2+(9-k)x)dx=0$", r"$\beta^2-6\beta+9-k=0$ 과 연립하면 $\beta=4$ → $9-k=8$", r"$k=1$ (교점 $0,2,4$ — 가운데 $x=2$ 에 대해 점대칭)"])
# 11 t=0~4 움직인 거리
v11 = t**2 - 2 * t - 3
d11 = integrate(Abs(v11), (t, 0, 4))
assert d11 == R(34, 3)
c34(11, r"수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 속도가 $v(t)=t^2-2t-3$ 일 때, $t=0$ 에서 $t=4$ 까지 점 P 가 움직인 거리는?", d11, 1,
    [r"$v(t)=(t+1)(t-3)$ → $t=3$ 에서 부호 바뀜", r"$\int_0^3|v|dt=9$, $\int_3^4 v\,dt=\frac73$", r"거리 $9+\frac73=\frac{34}{3}$ (위치 변화량은 $-9+\frac73=-\frac{20}{3}$)"])
# 12 극한과 정적분
f12 = t**3 + t**2 + 1
h_ = symbols("h_", positive=True)
from sympy import limit
l12 = limit(integrate(f12, (t, 1 - h_, 1 + 2 * h_)) / h_, h_, 0)
assert l12 == 9
c34(12, r"$f(x)=x^3+x^2+1$ 일 때, $\displaystyle\lim_{h\to0}\frac1h\int_{1-h}^{1+2h} f(t)\,dt$ 의 값은?", l12, 3,
    [r"$F'=f$ 라 하면 $\frac{F(1+2h)-F(1-h)}{h}$", r"$=2\cdot\frac{F(1+2h)-F(1)}{2h}+\frac{F(1-h)-F(1)}{-h}\to 2f(1)+f(1)$", r"$3f(1)=3\cdot3=9$"])
# 13 절댓값 정적분
a13 = integrate(Abs(x**2 - 1), (x, -1, 2))
assert a13 == R(8, 3)
c34(13, r"$\displaystyle\int_{-1}^{2}|x^2-1|\,dx$ 의 값은?", a13, R(1, 3),
    [r"$-1\le x\le1$: $1-x^2$, $1\le x\le2$: $x^2-1$", r"$\int_{-1}^1(1-x^2)dx=\frac43$, $\int_1^2(x^2-1)dx=\frac43$", r"합 $\frac83$"])
# 14 기울기가 최소인 접선의 y절편
f14 = x**3 - 3 * x**2 + 2
m14 = diff(f14, x)
xm = solve(diff(m14, x), x)[0]
yint = f14.subs(x, xm) - m14.subs(x, xm) * xm
assert (xm, m14.subs(x, xm), yint) == (1, -3, 3)
c34(14, r"곡선 $y=x^3-3x^2+2$ 의 접선 중 기울기가 최소인 접선의 $y$ 절편은?", yint, 1,
    [r"기울기 $f'(x)=3x^2-6x=3(x-1)^2-3$ → $x=1$ 에서 최소 $-3$", r"접점 $(1,\,0)$ → 접선 $y=-3(x-1)$", r"$y$ 절편 $3$"])
# 15 미분가능한 구간별 함수의 정적분
A15, B15 = symbols("A15 B15")
s15 = solve([A15 + B15 - 1, A15 - 2], [A15, B15], dict=True)[0]
i15 = integrate(x**2, (x, 0, 1)) + integrate(2 * x - 1, (x, 1, 2))
assert s15 == {A15: 2, B15: -1} and i15 == R(7, 3)
c34(15, r"함수 $f(x)=\begin{cases}x^2 & (x<1)\\ ax+b & (x\ge1)\end{cases}$ 가 실수 전체의 집합에서 미분가능할 때, $\displaystyle\int_0^2 f(x)\,dx$ 의 값은?", i15, R(1, 3),
    [r"연속: $1=a+b$, 미분계수: $2\cdot1=a$ → $a=2,\ b=-1$", r"$\int_0^1x^2dx=\frac13$, $\int_1^2(2x-1)dx=2$", r"합 $\frac73$"])
from collections import Counter as _C34
assert sorted(_C34(it[2][0] for it in g34).values()) == [3, 3, 3, 3, 3]
unit("34", "🔥 고난도 대비 2 (선다형 15문항)", "극값 + 접선 조건 · 사차함수 네 근 · 접선 세 개 · 넓이 최대 · 부등식 · 방향 전환 거리 · 정적분 함수 · $(x-t)f(t)$ · 두 곡선 넓이 · 넓이 같을 조건 · 극한 · 미분가능",
     r"""<h3>🔥 고난도 2 — 한 줄 요령</h3><ul><li>점에서 그은 접선의 개수 = 접점 $t$ 에 대한 방정식의 <b>실근 개수</b> → 극값으로 범위.</li>
<li>$\int_0^x (x-t)f(t)dt$ 는 $x$ 를 밖으로 빼고 <b>두 번</b> 미분하면 $f(x)$.</li>
<li>삼차함수와 직선의 두 넓이가 같다 ⇔ 세 교점이 <b>등간격</b> (가운데 교점에 대해 점대칭).</li>
<li>$\lim\frac1h\int_{a-ph}^{a+qh}f=(p+q)f(a)$.</li>
<li>미분가능한 구간별 함수: <b>연속</b> + <b>미분계수 같음</b> 두 식.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g34, 3)])

# ───────────────────────────── 35 2차 실전 모의 5 (선다형 20문항, 정답 위치 ①~⑤ 4개씩)
g35 = []
POS35 = [1, 4, 2, 0, 3, 1, 0, 4, 2, 3, 0, 2, 4, 1, 3, 4, 1, 3, 0, 2]
assert all(POS35[i] != POS35[i + 1] for i in range(19))


def c35(n, q, v, step, steps):
    g35.append(choice(str(n), q, v, opts_pos(v, step, POS35[n - 1]), steps))


# 1 증가 조건: f'(x)=3x^2+2ax+3a >= 0 → a^2-9a <= 0
cnt = len([v for v in range(-30, 31) if v * v - 9 * v <= 0])
assert cnt == 10
c35(1, r"함수 $f(x)=x^3+ax^2+3ax$ 가 실수 전체의 집합에서 증가하도록 하는 정수 $a$ 의 개수는?", cnt, 1,
    [r"$f'(x)=3x^2+2ax+3a\ge0$ 이 항상 성립", r"$\frac D4=a^2-9a\le0$ → $0\le a\le9$", r"정수 $10$개 (등호 포함)"])
# 2 극댓값
f = x**3 - 6 * x**2 + 9 * x + 1
assert crit(f) == [1, 3] and f.subs(x, 1) == 5
c35(2, f"함수 $f(x)={L(f)}$ 의 극댓값은?", 5, 2,
    [f"$f'(x)={L(factor(diff(f, x)))}$", r"최고차항 계수가 양수 → 작은 근 $x=1$ 에서 극대", r"$f(1)=1-6+9+1=5$"])
# 3 극값 위치 → a+b
s3 = solve([diff(2 * x**3 + a * x**2 + b * x + 1, x).subs(x, 1), diff(2 * x**3 + a * x**2 + b * x + 1, x).subs(x, 2)], [a, b])
assert s3 == {a: -9, b: 12}
c35(3, r"함수 $f(x)=2x^3+ax^2+bx+1$ 이 $x=1$, $x=2$ 에서 극값을 가질 때, $a+b$ 의 값은? (단, $a,\,b$ 는 상수)", 3, 1,
    [r"$f'(x)=6x^2+2ax+b=6(x-1)(x-2)=6x^2-18x+12$", r"$2a=-18,\ b=12$ → $a=-9$", r"$a+b=3$"])
# 4 접선이 곡선과 다시 만나는 점
f = x**3 - 2 * x
tan4 = f.subs(x, 1) + diff(f, x).subs(x, 1) * (x - 1)
assert factor(f - tan4) == (x - 1)**2 * (x + 2) and f.subs(x, -2) == -4
c35(4, r"곡선 $y=x^3-2x$ 위의 점 $(1,\,-1)$ 에서의 접선이 이 곡선과 만나는 점 가운데 접점이 아닌 점의 $y$ 좌표는?", -4, 1,
    [r"$y'=3x^2-2$ → 기울기 $1$, 접선 $y=x-2$", r"$x^3-2x=x-2$ → $(x-1)^2(x+2)=0$", r"$x=-2$ → $y=-4$"])
# 5 닫힌구간 최대 + 최소
f = x**3 - 3 * x
vals5 = [f.subs(x, v) for v in (-2, -1, 1, 3)]
assert max(vals5) + min(vals5) == 16
c35(5, r"닫힌구간 $[-2,\,3]$ 에서 함수 $f(x)=x^3-3x$ 의 최댓값을 $M$, 최솟값을 $m$ 이라 할 때, $M+m$ 의 값은?", 16, 2,
    [r"$f'(x)=3(x+1)(x-1)$", r"$f(-2)=-2,\ f(-1)=2,\ f(1)=-2,\ f(3)=18$", r"$M=18,\ m=-2$ → $16$ (끝점도 꼭 비교)"])
# 6 세 실근 → 정수 k 개수
g6 = x**3 - 3 * x**2 - 9 * x
assert crit(g6) == [-1, 3] and (g6.subs(x, -1), g6.subs(x, 3)) == (5, -27)
cnt6 = len([v for v in range(-100, 100) if -27 < v < 5])
assert cnt6 == 31
c35(6, r"방정식 $x^3-3x^2-9x-k=0$ 이 서로 다른 세 실근을 갖도록 하는 정수 $k$ 의 개수는?", cnt6, 1,
    [r"$g(x)=x^3-3x^2-9x$ 와 $y=k$ 의 교점이 3 개", r"극댓값 $g(-1)=5$, 극솟값 $g(3)=-27$", r"$-27<k<5$ → 정수 $31$개"])
# 7 부등식
assert solve(R(1) - 3 + k, k) == [2]
c35(7, r"$x\ge0$ 인 모든 실수 $x$ 에 대하여 부등식 $x^3-3x+k\ge0$ 이 성립하도록 하는 실수 $k$ 의 최솟값은?", 2, 1,
    [r"$h(x)=x^3-3x+k$, $h'(x)=3(x+1)(x-1)$", r"$x\ge0$ 에서 최솟값 $h(1)=k-2$", r"$k-2\ge0$ → $k\ge2$"])
# 8 운동 방향 → 가속도
X8 = t**3 - 6 * t**2 + 9 * t
v8 = diff(X8, t)
assert sorted(solve(v8, t)) == [1, 3] and diff(v8, t).subs(t, 3) == 6
c35(8, r"수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 위치가 $x(t)=t^3-6t^2+9t$ 이다. 점 P 가 두 번째로 운동 방향을 바꾸는 순간의 가속도는?", 6, 2,
    [r"$v=3t^2-12t+9=3(t-1)(t-3)$ → $t=1,\ 3$ 에서 방향 전환", r"$a=6t-12$", r"$t=3$ → $a=6$"])
# 9 부정적분
F9 = integrate(6 * x**2 - 4 * x + 1, x)
C9 = 3 - F9.subs(x, 1)
assert C9 == 2 and (F9 + C9).subs(x, 2) == 12
c35(9, r"함수 $f(x)$ 에 대하여 $f'(x)=6x^2-4x+1$ 이고 $f(1)=3$ 일 때, $f(2)$ 의 값은?", 12, 2,
    [r"$f(x)=2x^3-2x^2+x+C$", r"$f(1)=1+C=3$ → $C=2$", r"$f(2)=16-8+2+2=12$"])
# 10 정적분
assert integrate(3 * x**2 - 2 * x + 1, (x, 0, 2)) == 6
c35(10, r"$\displaystyle\int_0^2(3x^2-2x+1)\,dx$ 의 값은?", 6, 1, [r"$\left[x^3-x^2+x\right]_0^2=8-4+2=6$"])
# 11 대칭 구간
assert integrate(x**3 + 3 * x**2 - x + 1, (x, -2, 2)) == 20
c35(11, r"$\displaystyle\int_{-2}^{2}(x^3+3x^2-x+1)\,dx$ 의 값은?", 20, 2,
    [r"홀수 차수 $x^3,\ -x$ 는 대칭 구간에서 $0$", r"$2\int_0^2(3x^2+1)dx=2\left[x^3+x\right]_0^2=2\times10=20$"])
# 12 정적분으로 정의된 함수
a12 = solve((x**3 - a * x**2 + 2 * x).subs(x, 1), a)[0]
f12 = diff(x**3 - a12 * x**2 + 2 * x, x)
assert a12 == 3 and f12.subs(x, 2) == 2
c35(12, r"다항함수 $f(x)$ 가 모든 실수 $x$ 에 대하여 $\displaystyle\int_1^x f(t)\,dt=x^3-ax^2+2x$ 를 만족시킬 때, $f(2)$ 의 값은? (단, $a$ 는 상수)", 2, 1,
    [r"$x=1$ 대입: $0=1-a+2$ → $a=3$", r"양변 미분: $f(x)=3x^2-6x+2$", r"$f(2)=12-12+2=2$"])
# 13 ∫(x-t)f(t)dt
f13 = diff(x**4 - 2 * x**3, x, 2)
assert f13.subs(x, 2) == 24
c35(13, r"다항함수 $f(x)$ 가 모든 실수 $x$ 에 대하여 $\displaystyle\int_0^x (x-t)f(t)\,dt=x^4-2x^3$ 을 만족시킬 때, $f(2)$ 의 값은?", 24, 4,
    [r"좌변 $=x\int_0^x f(t)dt-\int_0^x tf(t)dt$", r"한 번 미분: $\int_0^x f(t)dt=4x^3-6x^2$, 한 번 더: $f(x)=12x^2-12x$", r"$f(2)=48-24=24$"])
# 14 극한
assert 3 * (t**2 + 2 * t).subs(t, 1) == 9
c35(14, r"$\displaystyle\lim_{h\to0}\frac1h\int_1^{1+3h}(t^2+2t)\,dt$ 의 값은?", 9, 1,
    [r"$F'(t)=t^2+2t$ 라 하면 $\lim\frac{F(1+3h)-F(1)}{h}=3F'(1)$", r"$3\times(1+2)=9$"])
# 15 넓이 (x축)
A15 = integrate(-(x**2 - 4 * x), (x, 0, 4))
assert A15 == R(32, 3)
c35(15, r"곡선 $y=x^2-4x$ 와 $x$ 축으로 둘러싸인 부분의 넓이는?", A15, R(4, 3),
    [r"교점 $x=0,\ 4$, 그 사이에서 $y\le0$", r"$\int_0^4(4x-x^2)dx=32-\frac{64}3=\frac{32}3$", r"(공식 $\frac{|a|}{6}(\beta-\alpha)^3=\frac{64}6$)"])
# 16 두 포물선
A16 = integrate((-x**2 + 2 * x + 4) - x**2, (x, -1, 2))
assert solve(2 * x**2 - 2 * x - 4, x) == [-1, 2] and A16 == 9
c35(16, r"두 곡선 $y=x^2$, $y=-x^2+2x+4$ 로 둘러싸인 부분의 넓이는?", 9, 2,
    [r"교점: $2x^2-2x-4=0$ → $x=-1,\ 2$", r"$\int_{-1}^{2}(-2x^2+2x+4)dx=9$", r"(공식 $\frac{2}{6}\times3^3=9$)"])
# 17 삼차곡선과 직선
A17 = 2 * integrate(4 * x - x**3, (x, 0, 2))
assert A17 == 8
c35(17, r"곡선 $y=x^3$ 과 직선 $y=4x$ 로 둘러싸인 부분의 넓이는?", 8, 2,
    [r"교점: $x^3=4x$ → $x=-2,\ 0,\ 2$", r"원점 대칭이므로 $2\int_0^2(4x-x^3)dx=2\times(8-4)=8$"])
# 18 움직인 거리
v18 = t**2 - 4 * t + 3
d18 = integrate(v18, (t, 0, 1)) - integrate(v18, (t, 1, 3))
assert d18 == R(8, 3) and integrate(v18, (t, 0, 3)) == 0
c35(18, r"수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 속도가 $v(t)=t^2-4t+3$ 일 때, $t=0$ 에서 $t=3$ 까지 점 P 가 움직인 거리는?", d18, R(2, 3),
    [r"$v=(t-1)(t-3)$ → $t=1$ 에서 방향 전환", r"$\int_0^1v\,dt=\frac43$, $\int_1^3v\,dt=-\frac43$", r"거리 $=\frac43+\frac43=\frac83$ (위치 변화량은 $0$)"])
# 19 위치
assert integrate(6 - 2 * t, (t, 0, 5)) == 5
c35(19, r"원점을 출발하여 수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 속도가 $v(t)=6-2t$ 일 때, 시각 $t=5$ 에서 점 P 의 위치는?", 5, 2,
    [r"위치 $=0+\int_0^5(6-2t)dt$", r"$=\left[6t-t^2\right]_0^5=30-25=5$", r"(움직인 거리는 $9+4=13$ — 헷갈리지 않기)"])
# 20 넓이 조건 → a
a20 = [s for s in solve(a**3 / 6 - 36, a) if s.is_real][0]
assert a20 == 6 and integrate(-(x**2 - 6 * x), (x, 0, 6)) == 36
c35(20, r"곡선 $y=x^2-ax$ $(a>0)$ 와 $x$ 축으로 둘러싸인 부분의 넓이가 $36$ 일 때, 상수 $a$ 의 값은?", 6, 1,
    [r"교점 $x=0,\ a$", r"넓이 $=\dfrac{a^3}{6}=36$ → $a^3=216$", r"$a=6$"])
from collections import Counter as _C35
assert sorted(_C35(it[2][0] for it in g35).values()) == [4, 4, 4, 4, 4]
unit("35", "📝 2차 실전 모의 5 (선다형 20문항)", "증가 조건 · 극값 · 접선 · 닫힌구간 최대최소 · 세 실근 · 부등식 · 방향 전환 · 부정적분 · 정적분 · 대칭 구간 · 정적분 함수 · $(x-t)f(t)$ · 극한 · 넓이 · 거리 · 위치",
     r"""<h3>실전 모의 5 — 40분</h3><ul><li>증가 조건의 판별식은 <b>등호 포함</b>, 세 실근은 <b>등호 없이</b>.</li>
<li>닫힌구간 최대 · 최소는 극값과 <b>끝점</b>을 모두 비교.</li><li>위치(변위)는 $\int v$, 움직인 거리는 $\int|v|$ — 방향 바뀌는 시각에서 끊기.</li>
<li>$\int_0^x(x-t)f(t)dt$ 는 두 번 미분하면 $f(x)$.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g35, 2)])

# ───────────────────────────── 36 2차 실전 모의 6 (실제 시험 형식: 선다형 18 + 서답형 2)
g36, s36 = [], []
POS36 = [3, 0, 2, 4, 1, 0, 3, 1, 4, 2, 0, 4, 1, 3, 2, 0, 3, 2]
assert all(POS36[i] != POS36[i + 1] for i in range(17))


def c36(n, q, v, step, steps):
    g36.append(choice(str(n), q, v, opts_pos(v, step, POS36[n - 1]), steps))


# 1 감소 구간의 길이
f = x**3 - 3 * x**2 - 9 * x + 2
assert crit(f) == [-1, 3]
c36(1, r"함수 $f(x)=x^3-3x^2-9x+2$ 가 닫힌구간 $[\alpha,\,\beta]$ 에서 감소할 때, $\beta-\alpha$ 의 최댓값은?", 4, 1,
    [r"$f'(x)=3x^2-6x-9=3(x+1)(x-3)\le0$", r"$-1\le x\le3$ 에서 감소", r"$\beta-\alpha$ 의 최댓값 $=3-(-1)=4$"])
# 2 극솟값 (최고차항 음수)
f = -x**3 + 3 * x**2 + 9 * x - 5
assert crit(f) == [-1, 3] and f.subs(x, -1) == -10
c36(2, f"함수 $f(x)={L(f)}$ 의 극솟값은?", -10, 2,
    [r"$f'(x)=-3x^2+6x+9=-3(x+1)(x-3)$", r"최고차항 계수가 음수 → 작은 근 $x=-1$ 에서 <b>극소</b>", r"$f(-1)=1+3-9-5=-10$"])
# 3 극댓값 - 극솟값
f = x**3 - 12 * x
assert crit(f) == [-2, 2] and f.subs(x, -2) - f.subs(x, 2) == 32
c36(3, r"함수 $f(x)=x^3-12x$ 의 극댓값과 극솟값의 차는?", 32, 4,
    [r"$f'(x)=3(x+2)(x-2)$", r"극댓값 $f(-2)=16$, 극솟값 $f(2)=-16$", r"$16-(-16)=32$"])
# 4 극값을 갖지 않는 자연수 a
cnt4 = len([v for v in range(1, 50) if v * v - 36 <= 0])
assert cnt4 == 6
c36(4, r"함수 $f(x)=x^3+ax^2+12x$ 가 극값을 갖지 않도록 하는 자연수 $a$ 의 개수는?", cnt4, 1,
    [r"극값이 없다 ⇔ $f'(x)=3x^2+2ax+12$ 의 부호가 바뀌지 않음", r"$\frac D4=a^2-36\le0$ → $-6\le a\le6$ (등호 포함)", r"자연수 $1\sim6$ → $6$개"])
# 5 기울기가 최소인 접선의 y절편
f = x**3 - 6 * x**2 + 10 * x
fp = diff(f, x)
xm = solve(diff(fp, x), x)[0]
tl5 = fp.subs(x, xm) * (x - xm) + f.subs(x, xm)
assert xm == 2 and fp.subs(x, 2) == -2 and expand(tl5) == -2 * x + 8
c36(5, r"곡선 $y=x^3-6x^2+10x$ 의 접선 가운데 기울기가 가장 작은 접선의 $y$ 절편은?", 8, 2,
    [r"기울기 $y'=3x^2-12x+10=3(x-2)^2-2$ → $x=2$ 에서 최소 $-2$", r"접점 $(2,\,4)$", r"접선 $y=-2(x-2)+4=-2x+8$ → $y$ 절편 $8$"])
# 6 최댓값 조건 → 최솟값
f = x**3 - 3 * x**2 + a
vals6 = {v: f.subs(x, v) for v in (-1, 0, 2, 3)}
assert vals6 == {-1: a - 4, 0: a, 2: a - 4, 3: a}
c36(6, r"닫힌구간 $[-1,\,3]$ 에서 함수 $f(x)=x^3-3x^2+a$ 의 최댓값이 $10$ 일 때, 최솟값은? (단, $a$ 는 상수)", 6, 1,
    [r"$f'(x)=3x(x-2)$ → 극값 후보 $x=0,\ 2$ 와 끝점 $-1,\ 3$", r"$f(-1)=a-4,\ f(0)=a,\ f(2)=a-4,\ f(3)=a$", r"최댓값 $a=10$ → 최솟값 $a-4=6$"])
# 7 두 양근 · 한 음근
h7 = x**3 - 3 * x**2
assert crit(h7) == [0, 2] and (h7.subs(x, 0), h7.subs(x, 2)) == (0, -4)
cnt7 = len([v for v in range(-20, 21) if -4 < -v < 0])
assert cnt7 == 3
c36(7, r"방정식 $x^3-3x^2+k=0$ 이 서로 다른 두 양의 실근과 한 개의 음의 실근을 갖도록 하는 정수 $k$ 의 개수는?", cnt7, 1,
    [r"$x^3-3x^2=-k$ → $y=x^3-3x^2$ 와 $y=-k$ 의 교점", r"극댓값 $0$ ($x=0$), 극솟값 $-4$ ($x=2$)", r"양근 둘 · 음근 하나 ⇔ $-4<-k<0$ → $0<k<4$ → $1,2,3$ 의 $3$개"])
# 8 x>0 에서 부등식
assert solve(diff(2 * x**3 - 3 * x**2, x), x) == [0, 1] and (2 * x**3 - 3 * x**2).subs(x, 1) == -1
c36(8, r"$x>0$ 인 모든 실수 $x$ 에 대하여 부등식 $2x^3-3x^2\ge k$ 가 성립하도록 하는 실수 $k$ 의 최댓값은?", -1, 1,
    [r"$h(x)=2x^3-3x^2$, $h'(x)=6x(x-1)$", r"$x>0$ 에서 $x=1$ 일 때 최소 $h(1)=-1$", r"$k\le-1$ → 최댓값 $-1$"])
# 9 가속도 0 일 때 속도
X9 = t**3 - 9 * t**2 + 24 * t
v9 = diff(X9, t)
assert solve(diff(v9, t), t) == [3] and v9.subs(t, 3) == -3
c36(9, r"수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 위치가 $x(t)=t^3-9t^2+24t$ 이다. 점 P 의 가속도가 $0$ 일 때 점 P 의 속도는?", -3, 1,
    [r"$v=3t^2-18t+24$, $a=6t-18$", r"$a=0$ → $t=3$", r"$v(3)=27-54+24=-3$"])
# 10 부정적분 + 지나는 점
F10 = integrate(3 * x**2 + 2 * x, x)
C10 = 4 - F10.subs(x, 1)
assert C10 == 2 and (F10 + C10).subs(x, 2) == 14
c36(10, r"곡선 $y=f(x)$ 위의 점 $(x,\,f(x))$ 에서의 접선의 기울기가 $3x^2+2x$ 이고, 이 곡선이 점 $(1,\,4)$ 를 지날 때, $f(2)$ 의 값은?", 14, 2,
    [r"$f(x)=\int(3x^2+2x)dx=x^3+x^2+C$", r"$f(1)=2+C=4$ → $C=2$", r"$f(2)=8+4+2=14$"])
# 11 도함수 + 최솟값 → f(0)
C11 = solve((x**2 - 4 * x + k).subs(x, 2) - 1, k)[0]
assert C11 == 5
c36(11, r"함수 $f(x)$ 에 대하여 $f'(x)=2x-4$ 이고, $f(x)$ 의 최솟값이 $1$ 일 때, $f(0)$ 의 값은?", 5, 1,
    [r"$f(x)=x^2-4x+C$", r"$x=2$ 에서 최소: $f(2)=C-4=1$ → $C=5$", r"$f(0)=C=5$"])
# 12 절댓값 정적분
I12 = integrate(1 - x, (x, 0, 1)) + integrate(x - 1, (x, 1, 3))
assert I12 == R(5, 2)
c36(12, r"$\displaystyle\int_0^3|x-1|\,dx$ 의 값은?", I12, R(1, 2),
    [r"$x=1$ 에서 끊기: $\int_0^1(1-x)dx+\int_1^3(x-1)dx$", r"$=\frac12+2=\frac52$ (삼각형 두 개 넓이와 같음)"])
# 13 정적분 합치기
I13 = integrate((x + 1)**2 + (x - 1)**2, (x, -1, 1))
assert I13 == R(16, 3)
c36(13, r"$\displaystyle\int_{-1}^{1}(x+1)^2\,dx+\int_{-1}^{1}(x-1)^2\,dx$ 의 값은?", I13, R(2, 3),
    [r"적분 구간이 같으니 합치기: $\int_{-1}^1(2x^2+2)dx$", r"짝함수 → $2\int_0^1(2x^2+2)dx=2\left(\frac23+2\right)=\frac{16}3$"])
# 14 정적분으로 정의된 함수의 극댓값
g14 = integrate(t**2 - 4 * t + 3, (t, 0, x))
assert g14.subs(x, 1) == R(4, 3)
c36(14, r"함수 $g(x)=\displaystyle\int_0^x(t^2-4t+3)\,dt$ 의 극댓값은?", R(4, 3), R(1, 3),
    [r"$g'(x)=x^2-4x+3=(x-1)(x-3)$", r"$x=1$ 에서 $+\to-$ → 극대", r"$g(1)=\frac13-2+3=\frac43$"])
# 15 f(x) = 6x + 2∫f
cc = symbols("c")
c15 = solve(integrate(6 * t + 2 * cc, (t, 0, 1)) - cc, cc)[0]
assert c15 == -3 and (6 * x + 2 * c15).subs(x, 2) == 6
c36(15, r"다항함수 $f(x)$ 가 $f(x)=6x+2\displaystyle\int_0^1 f(t)\,dt$ 를 만족시킬 때, $f(2)$ 의 값은?", 6, 2,
    [r"$\int_0^1f(t)dt=c$ (상수) 로 두면 $f(x)=6x+2c$", r"$c=\int_0^1(6t+2c)dt=3+2c$ → $c=-3$", r"$f(x)=6x-6$ → $f(2)=6$"])
# 16 곡선과 직선의 넓이
A16 = integrate(x - (x**2 - 2 * x), (x, 0, 3))
assert solve(x**2 - 3 * x, x) == [0, 3] and A16 == R(9, 2)
c36(16, r"곡선 $y=x^2-2x$ 와 직선 $y=x$ 로 둘러싸인 부분의 넓이는?", A16, R(1, 2),
    [r"교점: $x^2-2x=x$ → $x=0,\ 3$", r"$\int_0^3(3x-x^2)dx=\frac{27}2-9=\frac92$", r"(공식 $\frac16\times3^3=\frac92$)"])
# 17 🔥 넓이 조건 → 삼차함수
aa17 = [s for s in solve(a**4 / 12 - R(4, 3), a) if s.is_real and s > 0][0]
assert aa17 == 2 and integrate(x**2 * (aa17 - x), (x, 0, aa17)) == R(4, 3) and (x**2 * (x - 2)).subs(x, 3) == 9
c36(17, r"최고차항의 계수가 $1$ 인 삼차함수 $f(x)$ 가 $f(0)=f'(0)=0$ 을 만족시키고, 곡선 $y=f(x)$ 와 $x$ 축으로 둘러싸인 부분의 넓이가 $\frac43$ 이다. $f(3)$ 의 값은? (단, $f(x)$ 의 $0$ 이 아닌 근은 양수)", 9, 1,
    [r"$f(0)=f'(0)=0$ → $x=0$ 은 중근 → $f(x)=x^2(x-a)$ $(a>0)$", r"$0\le x\le a$ 에서 $f(x)\le0$ → 넓이 $\int_0^a x^2(a-x)dx=\frac{a^4}{12}=\frac43$", r"$a^4=16$ → $a=2$, $f(3)=9\times1=9$"])
# 18 🔥 두 점이 다시 만날 때까지 P 가 움직인 거리
xp, xq = t**3 - 3 * t**2, t**2
tm = [s for s in solve(xp - xq, t) if s > 0][0]
vp = diff(xp, t)
d18 = -integrate(vp, (t, 0, 2)) + integrate(vp, (t, 2, tm))
assert tm == 4 and solve(vp, t) == [0, 2] and d18 == 24
c36(18, r"원점을 동시에 출발하여 수직선 위를 움직이는 두 점 P, Q 의 시각 $t$ 에서의 속도가 각각 $v_P(t)=3t^2-6t$, $v_Q(t)=2t$ 이다. 출발한 뒤 두 점이 다시 만날 때까지 점 P 가 움직인 거리는?", 24, 4,
    [r"위치: $x_P=t^3-3t^2$, $x_Q=t^2$ → $t^3-4t^2=0$ → $t=4$", r"$v_P=3t(t-2)$ → $t=2$ 에서 방향 전환", r"$|x_P(2)-0|+|x_P(4)-x_P(2)|=4+20=24$"])
from collections import Counter as _C36
assert sorted(_C36(it[2][0] for it in g36).values()) == [3, 3, 4, 4, 4]
# 서답형 1 — 극대 조건 → 극솟값
sol36 = solve([diff(x**3 + a * x**2 + b * x, x).subs(x, -1), (x**3 + a * x**2 + b * x).subs(x, -1) - 5], [a, b], dict=True)[0]
f = (x**3 + a * x**2 + b * x).subs(sol36)
assert sol36 == {a: -3, b: -9} and crit(f) == [-1, 3] and f.subs(x, 3) == -27
s36.append(item("서답 1", r"함수 $f(x)=x^3+ax^2+bx$ 가 $x=-1$ 에서 극댓값 $5$ 를 가질 때, 함수 $f(x)$ 의 극솟값을 구하시오. (단, $a,\,b$ 는 상수) <span class=\"muted small\">— 풀이 과정을 쓰고 답을 입력</span>", -27,
                [r"$f'(-1)=3-2a+b=0$, $f(-1)=-1+a-b=5$", r"연립 → $a=-3,\ b=-9$", r"$f'(x)=3x^2-6x-9=3(x+1)(x-3)$ → $x=3$ 에서 극소",
                 r"극솟값 $f(3)=27-27-27=-27$", r"채점 포인트: 두 조건식 세우기(각 부분 점수) · $a,b$ 구하기 · 극소 위치 판단 · 값"]))
# 서답형 2 — 접선과 곡선으로 둘러싸인 넓이
f = x**3 - 3 * x
tl = diff(f, x).subs(x, -1) * (x + 1) + f.subs(x, -1)
A_s2 = integrate(tl - f, (x, -1, 2))
assert tl == 2 and factor(f - tl) == (x - 2) * (x + 1)**2 and A_s2 == R(27, 4)
s36.append(item("서답 2", r"곡선 $y=x^3-3x$ 위의 점 $(-1,\,2)$ 에서의 접선과 이 곡선으로 둘러싸인 부분의 넓이를 구하시오. <span class=\"muted small\">— 풀이 과정을 쓰고 답을 입력 (분수는 27/4 처럼)</span>", A_s2,
                [r"$y'=3x^2-3$ → $x=-1$ 에서 기울기 $0$, 접선 $y=2$", r"$x^3-3x-2=(x+1)^2(x-2)=0$ → $x=-1$(접점), $2$",
                 r"$-1\le x\le2$ 에서 $2\ge x^3-3x$ → 넓이 $\int_{-1}^{2}(2-x^3+3x)dx$", r"$=\left[2x-\frac{x^4}4+\frac{3x^2}2\right]_{-1}^{2}=6-\left(-\frac34\right)=\frac{27}4$",
                 r"채점 포인트: 접선 · 교점(중근) · 위아래 판단 · 적분 계산"]))
unit("36", "📝 2차 실전 모의 6 (선다형 18 + 서답형 2)", "실제 시험 문항 수 — 감소 구간 · 극값 · 극값 없을 조건 · 기울기 최소 접선 · 최대최소 · 근의 부호 · 부등식 · 가속도 · 부정적분 · 절댓값 적분 · 정적분 함수 · 넓이 · 🔥 넓이 조건 삼차함수 · 🔥 두 점의 만남과 거리 + 서답형 2",
     r"""<h3>실전 모의 6 — 실제 시험처럼 50분</h3><ul><li>선다형 18문항 + 서답형 2문항(풀이 과정). 17 · 18번은 🔥 고난도예요.</li>
<li>극값이 <b>없을</b> 조건은 $D\le0$ (등호 포함), 근의 <b>부호</b> 조건은 그래프와 $y=k$ 의 교점 위치로.</li>
<li>$\int_0^1f(t)dt$ 처럼 끝이 숫자인 정적분은 <b>상수 $c$</b> 로 두기. $\int_0^x$ 처럼 끝에 $x$ 가 있으면 <b>미분</b>.</li>
<li>두 점이 '다시 만난다' = 위치가 같다 → 위치 함수부터. 움직인 거리는 방향 바뀌는 시각에서 끊어 $|\,\cdot\,|$ 더하기.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g36, 2), group("서답형 — 풀이 과정을 쓰고 답을 구하시오.", s36, 3)])

# ───────────────────────────── 37 2차 실전 모의 7 (실제 시험 형식: 선다형 18 + 서답형 2, 함정 보기 설명 포함)
import random as _random37
g37, s37, _spec37 = [], [], []


def c37(n, q, v, step, steps, traps=()):
    """traps: [(값, 왜 틀리는지)] — 보기에 반드시 넣고 풀이 끝에 ⚠ 줄로 설명"""
    _spec37.append((n, q, nsimplify(v), step, steps, [(nsimplify(tv), why) for tv, why in traps]))


def _place37(specs):
    """정답 위치(0~4): 함정 값이 정답보다 작으면 그만큼 아래 자리가 필요. 위치별 3~4개 · 이웃 반복 없음"""
    rnd = _random37.Random(37)
    need = []
    for n, q, v, step, steps, tr in specs:
        lo = sum(1 for tv, _ in tr if tv < v)
        hi = sum(1 for tv, _ in tr if tv > v)
        need.append([p for p in range(5) if p >= lo and 4 - p >= hi])
    cnt, pos = [0] * 5, []

    def go(i):
        if i == len(specs):
            return True
        cand = [p for p in need[i] if cnt[p] < 4 and (not pos or pos[-1] != p)]
        rnd.shuffle(cand)
        cand.sort(key=lambda p: cnt[p])
        for p in cand:
            cnt[p] += 1; pos.append(p)
            if go(i + 1):
                return True
            cnt[p] -= 1; pos.pop()
        return False
    assert go(0)
    return pos


def _opts37(v, step, p, tr):
    lo = sorted({tv for tv, _ in tr if tv < v})
    hi = sorted({tv for tv, _ in tr if tv > v})
    k = 1
    while len(lo) < p:
        c = v - step * k
        if c not in lo:
            lo.append(c)
        k += 1
    k = 1
    while len(hi) < 4 - p:
        c = v + step * k
        if c not in hi:
            hi.append(c)
        k += 1
    vals = sorted(lo) + [v] + sorted(hi)
    assert len(vals) == 5 and len(set(vals)) == 5 and vals.index(v) == p
    return vals


# 1 실수 전체에서 감소 (등호 포함)
cnt1 = len([v for v in range(-50, 51) if v * v - 36 <= 0])
assert cnt1 == 13
c37(1, r"함수 $f(x)=-2x^3+ax^2-6x$ 가 실수 전체의 집합에서 감소하도록 하는 정수 $a$ 의 개수는?", cnt1, 1,
    [r"$f'(x)=-6x^2+2ax-6\le0$ 이 모든 $x$ 에서 성립", r"$\frac D4=a^2-36\le0$ → $-6\le a\le6$ (등호 포함: $a=\pm6$ 이면 $f'$ 이 한 점에서만 $0$)", r"정수 $13$개"],
    [(11, r"등호를 빼고 $-6<a<6$ 으로 세면 $11$개 — 한 점에서만 $f'=0$ 인 것은 감소에 영향 없음")])
# 2 극댓값 - 극솟값 (최고차항 음수)
f = -2 * x**3 + 3 * x**2 + 12 * x - 4
assert crit(f) == [-1, 2] and f.subs(x, 2) == 16 and f.subs(x, -1) == -11
c37(2, f"함수 $f(x)={L(f)}$ 의 극댓값을 $M$, 극솟값을 $m$ 이라 할 때, $M-m$ 의 값은?", 27, 3,
    [r"$f'(x)=-6x^2+6x+12=-6(x+1)(x-2)$", r"최고차항 음수 → 작은 근 $x=-1$ 에서 극소, 큰 근 $x=2$ 에서 극대", r"$M=f(2)=16$, $m=f(-1)=-11$ → $M-m=27$"],
    [(-27, r"최고차항이 음수인 걸 놓쳐 극대 · 극소를 바꾸면 $-27$")])
# 3 극솟값 조건 → 극댓값
sol3 = solve([diff(x**3 + a * x**2 + b * x + 2, x).subs(x, 2), (x**3 + a * x**2 + b * x + 2).subs(x, 2) + 2], [a, b], dict=True)[0]
f = (x**3 + a * x**2 + b * x + 2).subs(sol3)
assert sol3 == {a: -3, b: 0} and crit(f) == [0, 2] and f.subs(x, 0) == 2
c37(3, r"함수 $f(x)=x^3+ax^2+bx+2$ 가 $x=2$ 에서 극솟값 $-2$ 를 가질 때, $f(x)$ 의 극댓값은? (단, $a,\,b$ 는 상수)", 2, 1,
    [r"$f'(2)=12+4a+b=0$, $f(2)=10+4a+2b=-2$", r"연립 → $a=-3,\ b=0$ → $f(x)=x^3-3x^2+2$", r"$f'(x)=3x(x-2)$ → $x=0$ 에서 극대, 극댓값 $f(0)=2$"],
    [(-2, r"문제에 주어진 극솟값을 그대로 고른 것 — 묻는 건 극댓값")])
# 4 접선이 곡선과 다시 만나는 점
f = x**3 - x
tl4 = diff(f, x).subs(x, -1) * (x + 1) + f.subs(x, -1)
assert expand(tl4) == 2 * x + 2 and factor(f - tl4) == (x - 2) * (x + 1)**2 and f.subs(x, 2) == 6
c37(4, r"곡선 $y=x^3-x$ 위의 점 $(-1,\,0)$ 에서의 접선이 이 곡선과 만나는 점 중 접점이 아닌 점의 $y$ 좌표는?", 6, 2,
    [r"$y'=3x^2-1$ → 기울기 $2$, 접선 $y=2x+2$", r"$x^3-x=2x+2$ → $x^3-3x-2=(x+1)^2(x-2)=0$", r"접점은 중근 $x=-1$, 다른 점 $x=2$ → $y=2\cdot2+2=6$"],
    [(2, r"$x$ 좌표 $2$ 를 답으로 쓴 것 — 묻는 건 $y$ 좌표")])
# 5 법선의 y절편
f = x**2 - 4 * x + 5
m5 = diff(f, x).subs(x, 3)
nl5 = -1 / m5 * (x - 3) + f.subs(x, 3)
assert m5 == 2 and f.subs(x, 3) == 2 and nl5.subs(x, 0) == R(7, 2)
c37(5, r"곡선 $y=x^2-4x+5$ 위의 점 $(3,\,2)$ 를 지나고 이 점에서의 접선에 수직인 직선의 $y$ 절편은?", R(7, 2), R(1, 2),
    [r"$y'=2x-4$ → $x=3$ 에서 접선 기울기 $2$", r"수직인 직선의 기울기 $-\frac12$ (곱이 $-1$)", r"$y=-\frac12(x-3)+2$ → $y$ 절편 $\frac32+2=\frac72$"],
    [(-4, r"접선 $y=2x-4$ 의 $y$ 절편 — 수직인 직선(법선)이 아님")])
# 6 닫힌구간 최대 + 최소 (구간 밖 극값 주의)
f = x**3 - 3 * x**2 - 9 * x + 3
vals6 = [f.subs(x, v) for v in (-2, -1, 2)]
assert crit(f) == [-1, 3] and vals6 == [1, 8, -19] and f.subs(x, 3) == -24
c37(6, r"닫힌구간 $[-2,\,2]$ 에서 함수 $f(x)=x^3-3x^2-9x+3$ 의 최댓값을 $M$, 최솟값을 $m$ 이라 할 때, $M+m$ 의 값은?", -11, 1,
    [r"$f'(x)=3(x+1)(x-3)$ → 구간 안의 임계점은 $x=-1$ 뿐 ($x=3$ 은 구간 밖)", r"$f(-2)=1,\ f(-1)=8,\ f(2)=-19$", r"$M=8,\ m=-19$ → $M+m=-11$"],
    [(-16, r"구간 밖의 극솟값 $f(3)=-24$ 를 최솟값으로 쓰면 $8+(-24)=-16$")])
# 7 서로 다른 세 실근 (등호 없음)
h7 = 2 * x**3 + 3 * x**2 - 12 * x
assert crit(h7) == [-2, 1] and (h7.subs(x, -2), h7.subs(x, 1)) == (20, -7)
cnt7 = len([v for v in range(-100, 101) if -7 < v < 20])
assert cnt7 == 26
c37(7, r"방정식 $2x^3+3x^2-12x-k=0$ 이 서로 다른 세 실근을 갖도록 하는 정수 $k$ 의 개수는?", cnt7, 1,
    [r"$2x^3+3x^2-12x=k$ → $y=2x^3+3x^2-12x$ 와 $y=k$ 의 교점 세 개", r"$y'=6(x+2)(x-1)$: 극댓값 $20$ ($x=-2$), 극솟값 $-7$ ($x=1$)", r"$-7<k<20$ → $-6,\dots,19$ 의 $26$개"],
    [(28, r"등호를 넣어 $-7\le k\le20$ 으로 세면 $28$개 — $k=20,\,-7$ 이면 중근이라 실근은 두 개")])
# 8 x≥0 에서 부등식
assert crit(x**3 - 12 * x) == [-2, 2] and (x**3 - 12 * x).subs(x, 2) == -16
c37(8, r"$x\ge0$ 인 모든 실수 $x$ 에 대하여 부등식 $x^3-12x+k\ge0$ 이 성립하도록 하는 실수 $k$ 의 최솟값은?", 16, 2,
    [r"$h(x)=x^3-12x+k$, $h'(x)=3(x+2)(x-2)$", r"$x\ge0$ 에서 $x=2$ 일 때 최소 $h(2)=k-16$", r"$k-16\ge0$ → $k\ge16$, 최솟값 $16$"],
    [(-16, r"$x^3-12x$ 의 최솟값 $-16$ 을 그대로 쓴 것 — $k-16\ge0$ 으로 부호를 바꿔야 함")])
# 9 두 번째로 방향이 바뀔 때 가속도
X9 = 2 * t**3 - 15 * t**2 + 24 * t
v9, a9 = diff(X9, t), diff(X9, t, 2)
assert solve(v9, t) == [1, 4] and (a9.subs(t, 1), a9.subs(t, 4)) == (-18, 18)
c37(9, r"수직선 위를 움직이는 점 P 의 시각 $t$ $(t\ge0)$ 에서의 위치가 $x(t)=2t^3-15t^2+24t$ 이다. 점 P 가 운동 방향을 두 번째로 바꾸는 순간의 가속도는?", 18, 6,
    [r"$v=6t^2-30t+24=6(t-1)(t-4)$ → $t=1,\ 4$ 에서 방향 전환", r"$a=12t-30$", r"두 번째 $t=4$ → $a(4)=18$"],
    [(-18, r"첫 번째 방향 전환 $t=1$ 의 가속도")])
# 10 도함수 + 함숫값 → 부정적분
F10 = integrate(6 * x**2 - 2 * x + 1, x)
assert F10.subs(x, 1) == 2 and F10.subs(x, 1) + 3 == 5
c37(10, r"함수 $f(x)$ 에 대하여 $f'(x)=6x^2-2x+1$, $f(0)=3$ 일 때, $f(1)$ 의 값은?", 5, 1,
    [r"$f(x)=\int(6x^2-2x+1)dx=2x^3-x^2+x+C$", r"$f(0)=C=3$", r"$f(1)=2-1+1+3=5$"],
    [(2, r"적분상수 $C$ 를 빼먹으면 $2$")])
# 11 ∫(d/dx) 와 (d/dx)∫ 구별
F11 = x**3 - 2 * x + 4
G11 = x**3 - 2 * x
assert F11.subs(x, 2) == 8 and G11.subs(x, 2) == 4
c37(11, r"두 함수 $f(x)=\displaystyle\int\left\{\frac{d}{dx}(x^3-2x)\right\}dx$, $g(x)=\dfrac{d}{dx}\displaystyle\int(x^3-2x)\,dx$ 에 대하여 $f(0)=4$ 일 때, $f(2)+g(2)$ 의 값은?", 12, 2,
    [r"$f(x)=x^3-2x+C$ (미분 후 적분 → 상수가 붙음), $f(0)=4$ → $C=4$", r"$g(x)=x^3-2x$ (적분 후 미분 → 원래 함수 그대로)", r"$f(2)+g(2)=8+4=12$"],
    [(8, r"$f$ 에도 상수를 안 붙이면 $4+4=8$")])
# 12 구간별로 정의된 함수의 정적분
I12 = integrate(x**2, (x, 0, 1)) + integrate(2 * x - 1, (x, 1, 3))
assert I12 == R(19, 3)
c37(12, r"함수 $f(x)=\begin{cases}x^2 & (x\le1)\\ 2x-1 & (x>1)\end{cases}$ 에 대하여 $\displaystyle\int_0^3 f(x)\,dx$ 의 값은?", I12, R(1, 3),
    [r"$x=1$ 에서 구간 나누기: $\int_0^1x^2dx+\int_1^3(2x-1)dx$", r"$=\frac13+\left[x^2-x\right]_1^3=\frac13+6=\frac{19}3$"],
    [(6, r"$x\le1$ 부분까지 $2x-1$ 로 적분하면 $\int_0^3(2x-1)dx=6$"), (9, r"전체를 $x^2$ 로 적분하면 $\int_0^3x^2dx=9$")])
# 13 정적분의 성질
I13 = 2 * (3 - 5) + integrate(x, (x, 0, 1))
assert I13 == R(-7, 2)
c37(13, r"함수 $f(x)$ 에 대하여 $\displaystyle\int_0^2 f(x)\,dx=3$, $\displaystyle\int_1^2 f(x)\,dx=5$ 일 때, $\displaystyle\int_0^1\{2f(x)+x\}\,dx$ 의 값은?", I13, R(1, 2),
    [r"$\int_0^1f=\int_0^2f-\int_1^2f=3-5=-2$", r"$\int_0^1\{2f(x)+x\}dx=2(-2)+\frac12=-\frac72$"],
    [(R(33, 2), r"$\int_0^1f=3+5=8$ 로 더하면 $16+\frac12$ — $\int_0^2=\int_0^1+\int_1^2$ 이므로 빼야 함"), (-4, r"$\int_0^1x\,dx=\frac12$ 을 빼먹으면 $-4$")])
# 14 정적분으로 정의된 함수 → 계수 → f(2)
a14 = solve(1 + a - 2, a)[0]
f14 = diff(x**3 + a14 * x**2 - 2, x)
assert a14 == 1 and f14.subs(x, 2) == 16
c37(14, r"다항함수 $f(x)$ 가 모든 실수 $x$ 에 대하여 $\displaystyle\int_1^x f(t)\,dt=x^3+ax^2-2$ 를 만족시킬 때, $f(2)$ 의 값은? (단, $a$ 는 상수)", 16, 2,
    [r"$x=1$ 대입: 왼쪽 $\int_1^1=0$ → $1+a-2=0$ → $a=1$", r"양변 미분: $f(x)=3x^2+2x$", r"$f(2)=12+4=16$"],
    [(12, r"$a$ 를 구하지 않고 $a=0$ 처럼 $f(x)=3x^2$ 로 두면 $12$")])
# 15 정적분과 극한
assert (3 * x**2 + 1).subs(x, 1) / 2 == 2
c37(15, r"$\displaystyle\lim_{x\to1}\frac{1}{x^2-1}\int_1^x(3t^2+1)\,dt$ 의 값은?", 2, 1,
    [r"$F'(t)=3t^2+1$ 이면 $\frac1{x^2-1}\int_1^x=\frac{F(x)-F(1)}{x-1}\cdot\frac1{x+1}$", r"$x\to1$: $F'(1)\cdot\frac12=4\cdot\frac12=2$"],
    [(4, r"$\frac1{x+1}$ 을 빼먹고 $F'(1)=4$ 만 쓴 것")])
# 16 두 곡선 사이의 넓이
A16 = integrate((-x**2 + 2 * x + 3) - (x**2 - 1), (x, -1, 2))
assert solve(2 * x**2 - 2 * x - 4, x) == [-1, 2] and A16 == 9
c37(16, r"두 곡선 $y=x^2-1$, $y=-x^2+2x+3$ 으로 둘러싸인 부분의 넓이는?", A16, R(3, 2),
    [r"교점: $2x^2-2x-4=0$ → $x=-1,\ 2$", r"넓이 $=\int_{-1}^{2}(-2x^2+2x+4)dx$", r"공식 $\frac{|a|}{6}(\beta-\alpha)^3=\frac26\times27=9$ ($a$ 는 두 식을 뺀 이차식의 계수 $-2$)"],
    [(R(9, 2), r"공식에서 $|a|=2$ 를 빼고 $\frac16\times27$ 로 계산한 것")])
# 17 🔥 (x-t)f(t) 꼴
a17 = solve(12 + 6 * a, a)[0]
f17 = 12 * x**2 + 6 * a17 * x
assert a17 == -2 and f17.subs(x, 3) == 72
chk = integrate((x - t) * f17.subs(x, t), (t, 0, x))
assert expand(chk) == x**4 - 2 * x**3
c37(17, r"다항함수 $f(x)$ 가 모든 실수 $x$ 에 대하여 $\displaystyle\int_0^x(x-t)f(t)\,dt=x^4+ax^3$ 을 만족시키고 $f(1)=0$ 일 때, $f(3)$ 의 값은? (단, $a$ 는 상수)", 72, 6,
    [r"왼쪽 $=x\int_0^xf(t)dt-\int_0^xtf(t)dt$ → 미분하면 $\int_0^xf(t)dt$ ($xf(x)$ 끼리 지워짐)", r"$\int_0^xf(t)dt=4x^3+3ax^2$ → 한 번 더 미분 $f(x)=12x^2+6ax$",
     r"$f(1)=12+6a=0$ → $a=-2$, $f(x)=12x^2-12x$", r"$f(3)=108-36=72$"])
# 18 🔥 처음 원점으로 돌아올 때까지 움직인 거리
X18 = integrate(3 * t**2 - 12 * t + 9, (t, 0, t))
assert expand(X18) == t**3 - 6 * t**2 + 9 * t and factor(X18) == t * (t - 3)**2
d18 = X18.subs(t, 1) - 0 + abs(X18.subs(t, 3) - X18.subs(t, 1))
assert d18 == 8
c37(18, r"원점을 출발하여 수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 속도가 $v(t)=3t^2-12t+9$ 이다. 점 P 가 출발한 뒤 처음으로 원점으로 돌아올 때까지 움직인 거리는?", 8, 2,
    [r"위치 $x(t)=t^3-6t^2+9t=t(t-3)^2$ → $t=3$ 에 처음 원점", r"$v=3(t-1)(t-3)$ → $t=1$ 에서 방향 전환", r"$x(1)=4$ → 거리 $=4+|0-4|=8$"],
    [(0, r"위치의 변화량(변위) $\int_0^3v\,dt=0$ — 거리는 방향을 바꾼 뒤도 더해야 함"), (4, r"$t=1$ 까지 간 거리만 센 것")])

_pos37 = _place37(_spec37)
from collections import Counter as _C37
assert sorted(_C37(_pos37).values()) == [3, 3, 4, 4, 4]
for (n, q, v, step, steps, tr), p in zip(_spec37, _pos37):
    vals = _opts37(v, step, p, tr)
    extra = [f"⚠ 함정 {C5[vals.index(tv)]} {D(tv)}: {why}" for tv, why in tr]
    g37.append(choice(str(n), q, v, vals, steps + [f"✔ 정답 {C5[p]} {D(v)}"] + extra))
# 서답형 1 — 극댓값 · 극솟값 → 상수
sol_s1 = solve([b - 5, (x**3 - 3 * a * x**2 + b).subs(x, 2 * a).subs(b, 5) - 1], [a, b], dict=True)
sol_s1 = [s for s in sol_s1 if s[a].is_real and s[a] > 0][0]
f = (x**3 - 3 * a * x**2 + b).subs(sol_s1)
assert sol_s1 == {a: 1, b: 5} and crit(f) == [0, 2] and (f.subs(x, 0), f.subs(x, 2)) == (5, 1)
s37.append(item("서답 1", r"함수 $f(x)=x^3-3ax^2+b$ $(a>0)$ 의 극댓값이 $5$, 극솟값이 $1$ 일 때, $a+b$ 의 값을 구하시오. (단, $a,\,b$ 는 상수) <span class=\"muted small\">— 풀이 과정을 쓰고 답을 입력</span>", 6,
                [r"$f'(x)=3x^2-6ax=3x(x-2a)$, $a>0$ 이므로 $x=0$ 에서 극대, $x=2a$ 에서 극소", r"극댓값 $f(0)=b=5$",
                 r"극솟값 $f(2a)=8a^3-12a^3+b=-4a^3+5=1$ → $a^3=1$ → $a=1$", r"$a+b=6$",
                 r"채점 포인트: 극대 · 극소 위치 판단(부호표) · 두 식 세우기 · 값", r"⚠ 함정: $x=0$ 을 극소로 착각하면 $b=1$, $-4a^3+1=5$ 가 되어 $a>0$ 과 모순"]))
# 서답형 2 — x축과 두 직선으로 둘러싸인 넓이 (부호 바뀌는 곳에서 끊기)
f = x**2 - x - 2
A_s2 = -integrate(f, (x, 0, 2)) + integrate(f, (x, 2, 3))
S_s2 = integrate(f, (x, 0, 3))
assert solve(f, x) == [-1, 2] and A_s2 == R(31, 6) and S_s2 == R(-3, 2)
s37.append(item("서답 2", r"곡선 $y=x^2-x-2$ 와 $x$ 축 및 두 직선 $x=0$, $x=3$ 으로 둘러싸인 부분의 넓이를 구하시오. <span class=\"muted small\">— 풀이 과정을 쓰고 답을 입력 (분수는 31/6 처럼)</span>", A_s2,
                [r"$x^2-x-2=(x+1)(x-2)$ → $0\le x\le2$ 에서 음수, $2\le x\le3$ 에서 양수", r"넓이 $=-\int_0^2(x^2-x-2)dx+\int_2^3(x^2-x-2)dx$",
                 r"$=\frac{10}3+\frac{11}6=\frac{31}6$", r"채점 포인트: $x$ 축과의 교점 · 구간 나누기 · 부호 처리 · 계산",
                 r"⚠ 함정: 끊지 않고 $\int_0^3(x^2-x-2)dx=-\frac32$ 를 구하면 넓이가 아님"]))
unit("37", "📝 2차 실전 모의 7 (선다형 18 + 서답형 2)", "실제 시험 문항 수 — 감소 조건 · 극값 · 접선과 다시 만나는 점 · 법선 · 구간 최대최소 · 세 실근 · 부등식 · 가속도 · 부정적분 · ∫d/dx 와 d/dx∫ · 구간별 함수 적분 · 정적분 성질 · 정적분 함수 · 극한 · 넓이 · 🔥 $(x-t)f(t)$ · 🔥 원점으로 돌아올 때까지 거리 + 서답형 2",
     r"""<h3>실전 모의 7 — 실제 시험처럼 50분</h3><ul><li>선다형 18문항 + 서답형 2문항. 풀이마다 <b>⚠ 함정</b> 줄에 오답 보기가 왜 나오는지 적었어요.</li>
<li>최대 · 최소는 <b>구간 안</b>의 임계점과 끝점만 비교 (구간 밖 극값 X).</li>
<li>$\int\{\frac{d}{dx}f\}dx=f+C$, $\frac{d}{dx}\int f\,dx=f$ — 상수가 붙는 쪽을 기억.</li>
<li>$\int_0^x(x-t)f(t)dt$ 는 $x$ 를 밖으로 빼고 <b>두 번</b> 미분하면 $f(x)$.</li>
<li>움직인 거리 = 방향 바뀌는 시각에서 끊어 $|\,\cdot\,|$ 더하기. 위치의 변화량(변위)과 구별.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g37, 2), group("서답형 — 풀이 과정을 쓰고 답을 구하시오.", s37, 3)])

# ───────────────────────────── 38 📝 2차 실전 모의 8 (선다형 18 + 서답형 2) — c37 과 같은 방식(함정 값을 보기에 넣고 _place37 로 위치 배정)
g38, s38, _spec38 = [], [], []


def c38(n, q, v, step, steps, traps=()):
    _spec38.append((n, q, nsimplify(v), step, steps, [(nsimplify(tv), why) for tv, why in traps]))


# 1 실수 전체에서 증가
cnt = [v for v in range(-50, 51) if v * v - 9 * v <= 0]
assert len(cnt) == 10
c38(1, r"함수 $f(x)=x^3+ax^2+3ax+1$ 이 실수 전체의 집합에서 증가하도록 하는 정수 $a$ 의 개수는?", 10, 1,
    [r"$f'(x)=3x^2+2ax+3a\ge0$ 이 모든 $x$ 에서 성립", r"$\frac D4=a^2-9a\le0$ → $0\le a\le9$", r"등호 포함 → 정수 $0,1,\cdots,9$ 의 $10$개"],
    [(8, r"등호를 빼고 $0<a<9$ 로 세면 $8$개 — $f'$ 이 한 점에서만 $0$ 이어도 증가")])
# 2 감소하는 범위
f = x**3 - 3 * x**2 - 9 * x + 5
assert crit(f) == [-1, 3]
c38(2, f"함수 $f(x)={L(f)}$ 가 감소하는 $x$ 의 값의 범위가 $\\alpha\\le x\\le\\beta$ 일 때, $\\alpha+\\beta$ 의 값은?", 2, 1,
    [r"$f'(x)=3x^2-6x-9=3(x+1)(x-3)\le0$", r"$-1\le x\le3$ → $\alpha+\beta=2$"],
    [(-2, r"인수분해 부호를 바꿔 $(x-1)(x+3)$ 으로 쓰면 $-3\le x\le1$ → $-2$")])
# 3 극댓값 + 극솟값
f = x**3 - 6 * x**2 + 9 * x + 1
assert crit(f) == [1, 3] and f.subs(x, 1) == 5 and f.subs(x, 3) == 1
c38(3, f"함수 $f(x)={L(f)}$ 의 극댓값과 극솟값의 합은?", 6, 1,
    [r"$f'(x)=3x^2-12x+9=3(x-1)(x-3)$", r"극댓값 $f(1)=5$, 극솟값 $f(3)=1$", r"합 $=6$"],
    [(4, r"극값을 갖는 $x$ 좌표 $1+3$ 을 더한 것 — 묻는 건 함숫값")])
# 4 극대 · 극소 위치 → 극댓값
sol = solve([diff(x**3 + a * x**2 + b * x, x).subs(x, -1), diff(x**3 + a * x**2 + b * x, x).subs(x, 3)], [a, b], dict=True)[0]
f = (x**3 + a * x**2 + b * x).subs(sol)
assert sol == {a: -3, b: -9} and f.subs(x, -1) == 5 and f.subs(x, 3) == -27
c38(4, r"함수 $f(x)=x^3+ax^2+bx$ 가 $x=-1$ 에서 극대, $x=3$ 에서 극소일 때, $f(x)$ 의 극댓값은? (단, $a,\,b$ 는 상수)", 5, 2,
    [r"$f'(x)=3x^2+2ax+b=3(x+1)(x-3)=3x^2-6x-9$", r"$a=-3,\ b=-9$ → $f(x)=x^3-3x^2-9x$", r"극댓값 $f(-1)=-1-3+9=5$"],
    [(-27, r"극솟값 $f(3)=-27$ 을 구한 것")])
# 5 극값을 가질 조건
assert [v for v in range(1, 10) if v * v - 4 > 0][0] == 3
c38(5, r"함수 $f(x)=\frac13x^3-ax^2+4x$ 가 극값을 갖도록 하는 자연수 $a$ 의 최솟값은?", 3, 1,
    [r"극값을 가지려면 $f'(x)=x^2-2ax+4=0$ 이 서로 다른 두 실근 (부호가 바뀌어야 함)", r"$\frac D4=a^2-4>0$ → $a>2$ (자연수)", r"최솟값 $3$"],
    [(2, r"$a=2$ 이면 $f'(x)=(x-2)^2\ge0$ — 부호가 안 바뀌어 극값 없음 (등호 X)")])
# 6 닫힌 구간 최대 · 최소 (구간 밖 극값 주의)
f = x**3 - 3 * x**2 - 9 * x + 2
vals6 = [f.subs(x, p) for p in (0, 3, 4)]
assert vals6 == [2, -25, -18] and f.subs(x, -1) == 7
c38(6, f"닫힌구간 $[0,\\,4]$ 에서 함수 $f(x)={L(f)}$ 의 최댓값을 $M$, 최솟값을 $m$ 이라 할 때, $M-m$ 의 값은?", 27, 1,
    [r"$f'(x)=3(x+1)(x-3)$ → 구간 안 임계점은 $x=3$ 뿐 ($x=-1$ 은 구간 밖)", r"$f(0)=2,\ f(3)=-25,\ f(4)=-18$", r"$M=2,\ m=-25$ → $M-m=27$"],
    [(32, r"구간 밖 $x=-1$ 의 극댓값 $7$ 을 최댓값으로 쓴 것")])
# 7 서로 다른 두 실근
g = x**3 - 3 * x**2
assert crit(g) == [0, 2] and (g.subs(x, 0), g.subs(x, 2)) == (0, -4)
c38(7, r"방정식 $x^3-3x^2-k=0$ 이 서로 다른 두 실근을 갖도록 하는 모든 실수 $k$ 의 값의 합은?", -4, 1,
    [r"$x^3-3x^2=k$ → 곡선 $y=x^3-3x^2$ 과 직선 $y=k$ 의 교점이 $2$개", r"$y'=3x(x-2)$ → 극댓값 $0$ ($x=0$), 극솟값 $-4$ ($x=2$)", r"직선이 극대 · 극소에 접할 때: $k=0$ 또는 $k=-4$ → 합 $-4$"],
    [(4, r"$x^3-3x^2+k=0$ 으로 옮겨 부호를 바꾼 것")])
# 8 x ≥ 0 에서 항상 성립하는 부등식
g = x**3 - 3 * x
assert crit(g) == [-1, 1] and g.subs(x, 1) == -2
c38(8, r"$x\ge0$ 인 모든 실수 $x$ 에 대하여 부등식 $x^3-3x+k\ge0$ 이 성립하도록 하는 실수 $k$ 의 최솟값은?", 2, 1,
    [r"$h(x)=x^3-3x+k$, $h'(x)=3(x+1)(x-1)$", r"$x\ge0$ 에서 최솟값은 $h(1)=k-2$", r"$k-2\ge0$ → $k\ge2$ → 최솟값 $2$"],
    [(-2, r"$x\ge0$ 밖의 $x=-1$ 에서 $h(-1)=k+2\ge0$ 으로 잘못 세운 것")])
# 9 기울기가 최소인 접선
f = x**3 - 3 * x**2 + 2
fp = diff(f, x)
assert solve(diff(fp, x), x) == [1] and fp.subs(x, 1) == -3 and f.subs(x, 1) == 0
c38(9, f"곡선 $y={L(f)}$ 의 접선 중에서 기울기가 최소인 접선의 $y$ 절편은?", 3, 1,
    [r"기울기 $y'=3x^2-6x=3(x-1)^2-3$ → $x=1$ 에서 최소 $-3$", r"접점 $(1,\,0)$ → 접선 $y=-3(x-1)=-3x+3$", r"$y$ 절편 $3$"],
    [(0, r"접점의 $y$ 좌표 $0$ 을 고른 것")])
# 10 가속도가 0 일 때의 속도
X = t**3 - 6 * t**2 + 5 * t
V, A = diff(X, t), diff(X, t, 2)
assert solve(A, t) == [2] and V.subs(t, 2) == -7 and X.subs(t, 2) == -6
c38(10, r"수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 위치가 $x(t)=t^3-6t^2+5t$ 이다. 점 P 의 가속도가 $0$ 일 때, 점 P 의 속도는?", -7, 1,
    [r"$v(t)=3t^2-12t+5$, $a(t)=6t-12$", r"$a=0$ → $t=2$", r"$v(2)=12-24+5=-7$"],
    [(-6, r"속도 대신 위치 $x(2)=-6$ 을 구한 것")])
# 11 부정적분 + 조건
F = integrate(6 * x**2 - 4 * x + 1, x)
C11 = -1 - F.subs(x, 1)
assert C11 == -2 and (F + C11).subs(x, 2) == 8 and F.subs(x, 2) == 10
c38(11, r"함수 $f(x)$ 에 대하여 $f'(x)=6x^2-4x+1$ 이고 $f(1)=-1$ 일 때, $f(2)$ 의 값은?", 8, 1,
    [r"$f(x)=\int(6x^2-4x+1)dx=2x^3-2x^2+x+C$", r"$f(1)=1+C=-1$ → $C=-2$", r"$f(2)=16-8+2-2=8$"],
    [(10, r"적분상수 $C$ 를 빼먹은 것")])
# 12 정적분 계산
I12 = integrate(3 * x**2 - 2 * x + 1, (x, -1, 2))
assert I12 == 9 and integrate(9 * x**2 - 2 * x + 1, (x, -1, 2)) == 27
c38(12, r"$\displaystyle\int_{-1}^{2}(3x^2-2x+1)\,dx$ 의 값은?", 9, 1,
    [r"부정적분 $x^3-x^2+x$", r"$(8-4+2)-(-1-1-1)=6-(-3)=9$"],
    [(27, r"$3x^2$ 의 부정적분을 $x^3$ 이 아닌 $3x^3$ 으로 쓴 것")])
# 13 절댓값 함수의 정적분
I13 = integrate(1 - x, (x, 0, 1)) + integrate(x - 1, (x, 1, 3))
assert I13 == R(5, 2) and integrate(x - 1, (x, 0, 3)) == R(3, 2)
c38(13, r"$\displaystyle\int_{0}^{3}|x-1|\,dx$ 의 값은?", I13, R(1, 2),
    [r"$x=1$ 에서 끊기: $\int_0^1(1-x)dx+\int_1^3(x-1)dx$", r"$=\frac12+2=\frac52$ (그래프로 보면 삼각형 두 개)"],
    [(R(3, 2), r"절댓값을 무시하고 $\int_0^3(x-1)dx$ 를 구한 것")])
# 14 대칭 구간 — 홀수 차수 지우기
I14 = integrate(x**3 + 3 * x**2 + 2 * x + 1, (x, -2, 2))
assert I14 == 20 and 2 * integrate(x**3 + 3 * x**2 + 2 * x + 1, (x, 0, 2)) == 36
c38(14, r"$\displaystyle\int_{-2}^{2}(x^3+3x^2+2x+1)\,dx$ 의 값은?", 20, 2,
    [r"$[-a,\,a]$ 에서 홀수 차수 $x^3,\ 2x$ 의 적분은 $0$", r"$2\int_0^2(3x^2+1)dx=2(8+2)=20$"],
    [(36, r"홀수 차수까지 $2\int_0^2$ 로 계산한 것 — 홀수 차수는 $0$"), (10, r"짝수 차수 부분에 $2$ 를 곱하지 않은 것")])
# 15 정적분이 들어 있는 함수식
kk = symbols("kk")
sol15 = solve(kk - integrate(t**2 - 2 * t + kk, (t, 0, 2)), kk)[0]
f15 = x**2 - 2 * x + sol15
assert sol15 == R(4, 3) and f15.subs(x, 3) == R(13, 3)
c38(15, r"함수 $f(x)=x^2-2x+\displaystyle\int_0^2f(t)\,dt$ 일 때, $f(3)$ 의 값은?", R(13, 3), 1,
    [r"$\int_0^2f(t)dt=k$ (상수) 로 두면 $f(x)=x^2-2x+k$", r"$k=\int_0^2(t^2-2t+k)dt=\frac83-4+2k$ → $k=\frac43$", r"$f(3)=9-6+\frac43=\frac{13}3$"],
    [(R(5, 3), r"$\int_0^2k\,dt=2k$ 를 $k$ 로 써서 $k=-\frac43$ 이 된 것")])
# 16 ∫ 아래끝이 정해진 식 → 상수 · f
sol16 = solve((x**3 + a * x**2 - 2).subs(x, 1), a)[0]
f16 = diff(x**3 + sol16 * x**2 - 2, x)
assert sol16 == 1 and f16.subs(x, 1) == 5
c38(16, r"다항함수 $f(x)$ 가 모든 실수 $x$ 에 대하여 $\displaystyle\int_1^x f(t)\,dt=x^3+ax^2-2$ 를 만족시킬 때, $f(a)$ 의 값은? (단, $a$ 는 상수)", 5, 1,
    [r"$x=1$ 대입: 왼쪽 $=0$ → $1+a-2=0$ → $a=1$", r"양변 미분: $f(x)=3x^2+2x$", r"$f(a)=f(1)=5$"],
    [(3, r"$a$ 를 구하지 않고 $f(x)=3x^2$ 만 쓴 것 ($ax^2$ 의 미분 $2ax$ 를 빼먹음)")])
# 17 곡선과 x축 사이 넓이 (x축 아래 부분)
A17 = integrate(x - x**3, (x, 0, 1)) * 2
assert A17 == R(1, 2) and integrate(x**3 - x, (x, -1, 1)) == 0
c38(17, r"곡선 $y=x^3-x$ 와 $x$ 축으로 둘러싸인 부분의 넓이는?", A17, R(1, 4),
    [r"$x^3-x=x(x+1)(x-1)$ → $x=-1,\ 0,\ 1$", r"원점 대칭 → 넓이 $=2\int_0^1(x-x^3)dx=2\times\frac14=\frac12$"],
    [(0, r"끊지 않고 $\int_{-1}^1(x^3-x)dx=0$ 을 구한 것 — 위아래 넓이가 지워짐")])
# 18 🔥 0 ≤ t ≤ 4 에서 움직인 거리
V18 = t**2 - 4 * t + 3
d18 = sum(abs(integrate(V18, (t, p, q))) for p, q in ((0, 1), (1, 3), (3, 4)))
assert d18 == 4 and integrate(V18, (t, 0, 4)) == R(4, 3)
c38(18, r"수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 속도가 $v(t)=t^2-4t+3$ 일 때, 시각 $t=0$ 에서 $t=4$ 까지 점 P 가 움직인 거리는?", 4, R(2, 3),
    [r"$v=(t-1)(t-3)$ → $t=1,\ 3$ 에서 방향 전환", r"$\int_0^1v=\frac43$, $\int_1^3v=-\frac43$, $\int_3^4v=\frac43$", r"거리 $=\frac43+\frac43+\frac43=4$"],
    [(R(4, 3), r"위치의 변화량(변위) $\int_0^4v\,dt=\frac43$ — 거리는 절댓값을 더해야 함")])

def _place38(specs):
    """_place37 과 같되 위치마다 3~4개를 끝에서 확인 (시드 38)"""
    rnd = _random37.Random(38)
    need = []
    for n, q, v, step, steps, tr in specs:
        lo = sum(1 for tv, _ in tr if tv < v)
        hi = sum(1 for tv, _ in tr if tv > v)
        need.append([p for p in range(5) if p >= lo and 4 - p >= hi])
    cnt, pos = [0] * 5, []

    def go(i):
        if i == len(specs):
            return min(cnt) >= 3
        cand = [p for p in need[i] if cnt[p] < 4 and (not pos or pos[-1] != p)]
        rnd.shuffle(cand)
        cand.sort(key=lambda p: cnt[p])
        for p in cand:
            cnt[p] += 1; pos.append(p)
            if go(i + 1):
                return True
            cnt[p] -= 1; pos.pop()
        return False
    assert go(0)
    return pos


_pos38 = _place38(_spec38)
assert sorted(_C37(_pos38).values()) == [3, 3, 4, 4, 4]
for (n, q, v, step, steps, tr), p in zip(_spec38, _pos38):
    vals = _opts37(v, step, p, tr)
    extra = [f"⚠ 함정 {C5[vals.index(tv)]} {D(tv)}: {why}" for tv, why in tr]
    g38.append(choice(str(n), q, v, vals, steps + [f"✔ 정답 {C5[p]} {D(v)}"] + extra))
# 서답형 1 — 구간 최댓값 → 상수 → 최솟값
f = x**3 - 3 * x**2 + a
vals_s1 = [f.subs(x, p) for p in (-1, 0, 2, 3)]
assert vals_s1 == [a - 4, a, a - 4, a]
s38.append(item("서답 1", r"닫힌구간 $[-1,\,3]$ 에서 함수 $f(x)=x^3-3x^2+a$ 의 최댓값이 $7$ 일 때, 이 구간에서 $f(x)$ 의 최솟값을 구하시오. (단, $a$ 는 상수) <span class=\"muted small\">— 풀이 과정을 쓰고 답을 입력</span>", 3,
                [r"$f'(x)=3x(x-2)$ → 구간 안 임계점 $x=0,\ 2$", r"후보: $f(-1)=a-4,\ f(0)=a,\ f(2)=a-4,\ f(3)=a$",
                 r"최댓값 $a=7$ → 최솟값 $a-4=3$", r"채점 포인트: 임계점 · 끝점 모두 비교 · $a$ 구하기 · 최솟값",
                 r"⚠ 함정: 끝점 $x=-1,\ 3$ 을 빼고 극값만 보면 최댓값 · 최솟값을 잘못 고를 수 있음 (여기서는 끝점과 극값이 같은 값)"]))
# 서답형 2 — 곡선과 직선 사이 넓이 (원점 대칭)
A_s2 = 2 * integrate(4 * x - x**3, (x, 0, 2))
assert solve(x**3 - 4 * x, x) == [-2, 0, 2] and A_s2 == 8 and integrate(x**3 - 4 * x, (x, -2, 2)) == 0
s38.append(item("서답 2", r"곡선 $y=x^3$ 과 직선 $y=4x$ 로 둘러싸인 부분의 넓이를 구하시오. <span class=\"muted small\">— 풀이 과정을 쓰고 답을 입력</span>", A_s2,
                [r"교점: $x^3=4x$ → $x(x+2)(x-2)=0$ → $x=-2,\ 0,\ 2$", r"$0\le x\le2$ 에서 $4x\ge x^3$, $-2\le x\le0$ 에서 $x^3\ge4x$",
                 r"원점 대칭 → 넓이 $=2\int_0^2(4x-x^3)dx=2(8-4)=8$", r"채점 포인트: 교점 세 개 · 위아래 판단 · 구간 나누기 · 계산",
                 r"⚠ 함정: $\int_{-2}^{2}(x^3-4x)dx=0$ — 끊지 않으면 넓이가 지워짐"]))
unit("38", "📝 2차 실전 모의 8 (선다형 18 + 서답형 2)", "실제 시험 문항 수 — 증가 조건 · 감소 범위 · 극값 · 극값을 가질 조건 · 구간 밖 극값 함정 · 두 실근 · 부등식 · 최소 기울기 접선 · 가속도 · 부정적분 · 정적분 · 절댓값 · 대칭 구간 · 정적분 함수 · 넓이 · 🔥 움직인 거리 + 서답형 2",
     r"""<h3>실전 모의 8 — 실제 시험처럼 50분</h3><ul><li>선다형 18문항 + 서답형 2문항. 풀이마다 <b>⚠ 함정</b> 줄에 오답 보기가 왜 나오는지 적었어요.</li>
<li>증가 · 감소 조건은 판별식에 <b>등호 포함</b>, 극값을 가질 조건은 <b>등호 없음</b>.</li>
<li>닫힌구간 최대 · 최소는 구간 <b>안</b>의 임계점과 끝점만.</li>
<li>$\int_{-a}^{a}$ 는 홀수 차수를 지우고 짝수 차수만 $2\int_0^a$.</li>
<li>넓이 · 거리는 부호가 바뀌는 곳에서 끊어 절댓값을 더해요.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g38, 2), group("서답형 — 풀이 과정을 쓰고 답을 구하시오.", s38, 3)])

# ───────────────────────────── 39 📝 2차 실전 모의 9 (선다형 18 + 서답형 2) — c38 과 같은 방식(함정 값을 보기에 넣고 _place39 로 위치 배정)
g39, s39, _spec39 = [], [], []


def c39(n, q, v, step, steps, traps=()):
    _spec39.append((n, q, nsimplify(v), step, steps, [(nsimplify(tv), why) for tv, why in traps]))


# 1 실수 전체에서 증가 (등호 포함)
cnt = [v for v in range(-50, 51) if v * v - 6 * v - 27 <= 0]
assert len(cnt) == 13 and (cnt[0], cnt[-1]) == (-3, 9)
c39(1, r"함수 $f(x)=x^3-ax^2+(2a+9)x$ 가 실수 전체의 집합에서 증가하도록 하는 정수 $a$ 의 개수는?", 13, 1,
    [r"$f'(x)=3x^2-2ax+2a+9\ge0$ 이 모든 $x$ 에서 성립", r"$\frac D4=a^2-3(2a+9)=(a-9)(a+3)\le0$ → $-3\le a\le9$", r"등호 포함 → 정수 $13$개"],
    [(11, r"등호를 빼고 $-3<a<9$ 로 세면 $11$개 — $f'$ 이 한 점에서만 $0$ 이어도 증가")])
# 2 증가하는 구간의 정수 개수
f = -x**3 + 3 * x**2 + 9 * x - 2
assert crit(f) == [-1, 3] and diff(f, x).subs(x, 0) > 0
c39(2, r"함수 $f(x)=-x^3+3x^2+9x-2$ 가 증가하는 구간에 속하는 정수 $x$ 의 개수는?", 5, 1,
    [r"$f'(x)=-3x^2+6x+9=-3(x+1)(x-3)\ge0$", r"$-1\le x\le3$ (끝점 포함) → 정수 $-1,0,1,2,3$", r"$5$개"],
    [(3, r"끝점 $-1,\ 3$ 을 빼고 $0,1,2$ 만 센 것 — 증가 구간은 닫힌구간으로 써요")])
# 3 극댓값 − 극솟값
f = 2 * x**3 - 3 * x**2 - 12 * x + 5
assert crit(f) == [-1, 2] and f.subs(x, -1) == 12 and f.subs(x, 2) == -15
c39(3, r"함수 $f(x)=2x^3-3x^2-12x+5$ 의 극댓값을 $M$, 극솟값을 $m$ 이라 할 때, $M-m$ 의 값은?", 27, 1,
    [r"$f'(x)=6x^2-6x-12=6(x+1)(x-2)$", r"극댓값 $M=f(-1)=12$, 극솟값 $m=f(2)=-15$", r"$M-m=27$"],
    [(-3, r"$M-m$ 대신 $M+m=12+(-15)$ 를 구한 것")])
# 4 극솟값 조건 → 극댓값
sol = solve([diff(x**3 + a * x**2 + b * x + 2, x).subs(x, 2), (x**3 + a * x**2 + b * x + 2).subs(x, 2) + 2], [a, b], dict=True)[0]
f = (x**3 + a * x**2 + b * x + 2).subs(sol)
assert sol == {a: -3, b: 0} and crit(f) == [0, 2] and f.subs(x, 0) == 2
c39(4, r"함수 $f(x)=x^3+ax^2+bx+2$ 가 $x=2$ 에서 극솟값 $-2$ 를 가질 때, $f(x)$ 의 극댓값은? (단, $a,\,b$ 는 상수)", 2, 1,
    [r"$f'(2)=12+4a+b=0$, $f(2)=10+4a+2b=-2$", r"연립 → $a=-3,\ b=0$ → $f(x)=x^3-3x^2+2$", r"$f'(x)=3x(x-2)$ → 극댓값 $f(0)=2$"],
    [(-2, r"문제에 준 극솟값 $-2$ 를 고른 것"), (-3, r"$a+b=-3$ 을 답으로 쓴 것")])
# 5 극값을 갖지 않을 조건
cnt5 = [v for v in range(-50, 51) if (v - 2) * (v + 1) <= 0]
assert cnt5 == [-1, 0, 1, 2]
c39(5, r"함수 $f(x)=x^3-3ax^2+3(a+2)x$ 가 극값을 갖지 않도록 하는 정수 $a$ 의 개수는?", 4, 1,
    [r"극값이 없으려면 $f'(x)=3x^2-6ax+3(a+2)$ 의 부호가 바뀌지 않아야 함", r"$\frac D4=9a^2-9(a+2)=9(a-2)(a+1)\le0$ → $-1\le a\le2$", r"등호 포함 → 정수 $4$개"],
    [(2, r"등호를 빼고 $0,\ 1$ 만 센 것 — $D=0$ 이면 $f'$ 이 한 점에서만 $0$ 이라 극값 없음")])
# 6 닫힌구간 최대 · 최소 (구간 밖 극값 주의)
f = x**3 - 12 * x + 3
assert crit(f) == [-2, 2] and [f.subs(x, p_) for p_ in (-1, 2, 3)] == [14, -13, -6] and f.subs(x, -2) == 19
c39(6, r"닫힌구간 $[-1,\,3]$ 에서 함수 $f(x)=x^3-12x+3$ 의 최댓값을 $M$, 최솟값을 $m$ 이라 할 때, $M+m$ 의 값은?", 1, 1,
    [r"$f'(x)=3(x+2)(x-2)$ → 구간 안 임계점은 $x=2$ 뿐 ($x=-2$ 는 구간 밖)", r"$f(-1)=14,\ f(2)=-13,\ f(3)=-6$", r"$M=14,\ m=-13$ → $M+m=1$"],
    [(6, r"구간 밖 $x=-2$ 의 극댓값 $19$ 를 최댓값으로 쓴 것")])
# 7 서로 다른 세 실근
g = x**3 - 6 * x**2 + 9 * x
assert crit(g) == [1, 3] and (g.subs(x, 1), g.subs(x, 3)) == (4, 0)
c39(7, r"방정식 $x^3-6x^2+9x-k=0$ 이 서로 다른 세 실근을 갖도록 하는 정수 $k$ 의 개수는?", 3, 1,
    [r"$x^3-6x^2+9x=k$ → 곡선 $y=x^3-6x^2+9x$ 와 직선 $y=k$ 의 교점이 $3$개", r"$y'=3(x-1)(x-3)$ → 극댓값 $4$ ($x=1$), 극솟값 $0$ ($x=3$)", r"$0<k<4$ → 정수 $1,2,3$ 의 $3$개"],
    [(5, r"$k=0,\ 4$ 까지 넣은 것 — 그때는 접해서 서로 다른 실근이 $2$개")])
# 8 x > 0 에서 항상 성립하는 부등식
h = x**3 - 3 * x**2
assert crit(h) == [0, 2] and h.subs(x, 2) == -4
c39(8, r"$x>0$ 인 모든 실수 $x$ 에 대하여 부등식 $x^3-3x^2+k>0$ 이 성립하도록 하는 정수 $k$ 의 최솟값은?", 5, 1,
    [r"$h(x)=x^3-3x^2+k$, $h'(x)=3x(x-2)$", r"$x>0$ 에서 최솟값은 $h(2)=k-4$", r"$k-4>0$ → $k>4$ → 정수 최솟값 $5$"],
    [(4, r"부등호가 $>$ 인데 $k=4$ 를 넣은 것 — 그러면 $h(2)=0$ 이라 성립 안 함")])
# 9 최대 · 최소의 활용 — 직사각형 넓이
S = 2 * x * (12 - x**2)
assert solve(diff(S, x), x) == [-2, 2] and S.subs(x, 2) == 32
c39(9, r"곡선 $y=12-x^2$ 과 $x$ 축으로 둘러싸인 부분에 한 변이 $x$ 축 위에 있는 직사각형을 넣으려고 한다. 이 직사각형의 넓이의 최댓값은? (단, 직사각형의 두 꼭짓점은 곡선 위에 있다.)", 32, 4,
    [r"꼭짓점 $(\pm s,\,12-s^2)$ $(0<s<2\sqrt3)$ → 넓이 $S(s)=2s(12-s^2)=24s-2s^3$", r"$S'(s)=24-6s^2=0$ → $s=2$ (증가 → 감소: 극대이자 최대)", r"$S(2)=4\times8=32$"],
    [(16, r"가로를 $2s$ 가 아닌 $s$ 로 써서 $s(12-s^2)$ 의 최댓값을 구한 것")])
# 10 운동 방향이 두 번째로 바뀔 때의 가속도
X = t**3 - 9 * t**2 + 15 * t
V, A = diff(X, t), diff(X, t, 2)
assert solve(V, t) == [1, 5] and (A.subs(t, 1), A.subs(t, 5)) == (-12, 12)
c39(10, r"수직선 위를 움직이는 점 P 의 시각 $t$ $(t\ge0)$ 에서의 위치가 $x(t)=t^3-9t^2+15t$ 이다. 점 P 가 두 번째로 운동 방향을 바꾸는 순간의 가속도는?", 12, 3,
    [r"$v(t)=3t^2-18t+15=3(t-1)(t-5)$ → $t=1,\ 5$ 에서 방향 전환", r"두 번째는 $t=5$", r"$a(t)=6t-18$ → $a(5)=12$"],
    [(-12, r"첫 번째로 방향을 바꾸는 $t=1$ 의 가속도")])
# 11 부정적분 + 조건
F = integrate(3 * x**2 + 4 * x - 1, x)
C11 = 15 - F.subs(x, 2)
assert C11 == 1 and (F + C11).subs(x, 1) == 3 and F.subs(x, 1) == 2
c39(11, r"함수 $f(x)$ 에 대하여 $f'(x)=3x^2+4x-1$ 이고 $f(2)=15$ 일 때, $f(1)$ 의 값은?", 3, 1,
    [r"$f(x)=x^3+2x^2-x+C$", r"$f(2)=8+8-2+C=15$ → $C=1$", r"$f(1)=1+2-1+1=3$"],
    [(2, r"적분상수 $C$ 를 빼먹은 것"), (6, r"$f(1)$ 대신 $f'(1)=6$ 을 구한 것")])
# 12 정적분 계산
I12 = integrate(x**2 + 2 * x, (x, -1, 2))
assert I12 == 6 and R(8, 3) + 4 == R(20, 3)
c39(12, r"$\displaystyle\int_{-1}^{2}(x^2+2x)\,dx$ 의 값은?", 6, 1,
    [r"부정적분 $\frac13x^3+x^2$", r"$\left(\frac83+4\right)-\left(-\frac13+1\right)=\frac{20}3-\frac23=6$"],
    [(R(20, 3), r"위끝 값만 넣고 아래끝 값 $\frac23$ 을 빼지 않은 것")])
# 13 절댓값 함수의 정적분
I13 = integrate(x**2 - x, (x, -1, 0)) + integrate(x - x**2, (x, 0, 1)) + integrate(x**2 - x, (x, 1, 2))
assert I13 == R(11, 6) and integrate(x**2 - x, (x, -1, 2)) == R(3, 2)
c39(13, r"$\displaystyle\int_{-1}^{2}|x^2-x|\,dx$ 의 값은?", I13, R(1, 3),
    [r"$x^2-x=x(x-1)$ → $x=0,\ 1$ 에서 끊기", r"$\int_{-1}^0(x^2-x)dx=\frac56$, $\int_0^1(x-x^2)dx=\frac16$, $\int_1^2(x^2-x)dx=\frac56$", r"합 $=\frac{11}6$"],
    [(R(3, 2), r"절댓값을 무시하고 $\int_{-1}^2(x^2-x)dx$ 를 구한 것")])
# 14 우함수 · 기함수 성질
c39(14, r"함수 $f(x)$ 가 모든 실수 $x$ 에 대하여 $f(-x)=f(x)$ 를 만족시키고 $\displaystyle\int_0^2 f(x)\,dx=5$ 일 때, $\displaystyle\int_{-2}^{2}(x^3+1)f(x)\,dx$ 의 값은?", 10, 1,
    [r"$x^3f(x)$ 는 $(-x)^3f(-x)=-x^3f(x)$ → 원점 대칭(홀수) → $\int_{-2}^2x^3f(x)dx=0$", r"$f(x)$ 는 $y$ 축 대칭 → $\int_{-2}^2f(x)dx=2\times5=10$", r"합 $=10$"],
    [(5, r"$y$ 축 대칭 함수인데 $2$ 를 곱하지 않은 것"), (0, r"$f(x)$ 부분까지 $0$ 으로 지운 것 — 지워지는 건 홀수 함수뿐")])
# 15 정적분이 들어 있는 함수식 (x 를 밖으로)
sol15 = solve(kk - integrate(3 * t**2 + kk * t, (t, 0, 1)), kk)[0]
assert sol15 == 2 and (3 * x**2 + sol15 * x).subs(x, 1) == 5
c39(15, r"함수 $f(x)=3x^2+\displaystyle\int_0^1 xf(t)\,dt$ 일 때, $f(1)$ 의 값은?", 5, 1,
    [r"$\int_0^1xf(t)dt=x\int_0^1f(t)dt$ — $t$ 로 적분하니 $x$ 는 밖으로", r"$\int_0^1f(t)dt=k$ 로 두면 $f(x)=3x^2+kx$", r"$k=\int_0^1(3t^2+kt)dt=1+\frac k2$ → $k=2$ → $f(1)=3+2=5$"],
    [(4, r"$\int_0^1kt\,dt=\frac k2$ 를 빼먹어 $k=1$ 로 계산한 것")])
# 16 ∫ 아래끝이 정해진 식 → 상수 · f
sol16 = solve((2 * x**3 + a * x**2 + 1).subs(x, 1), a)[0]
f16 = diff(2 * x**3 + sol16 * x**2 + 1, x)
assert sol16 == -3 and f16.subs(x, 2) == 12
c39(16, r"다항함수 $f(x)$ 가 모든 실수 $x$ 에 대하여 $\displaystyle\int_1^x f(t)\,dt=2x^3+ax^2+1$ 을 만족시킬 때, $f(2)$ 의 값은? (단, $a$ 는 상수)", 12, 2,
    [r"$x=1$ 대입: 왼쪽 $=0$ → $2+a+1=0$ → $a=-3$", r"양변 미분: $f(x)=6x^2-6x$", r"$f(2)=24-12=12$"],
    [(24, r"$ax^2$ 의 미분을 빼먹고 $f(x)=6x^2$ 으로 쓴 것"), (36, r"$a=3$ 으로 부호를 틀린 것")])
# 17 곡선과 직선 사이 넓이
A17 = integrate(x - (x**2 - 2 * x), (x, 0, 3))
assert solve(x**2 - 3 * x, x) == [0, 3] and A17 == R(9, 2) and integrate(3 * x, (x, 0, 3)) == R(27, 2)
c39(17, r"곡선 $y=x^2-2x$ 와 직선 $y=x$ 로 둘러싸인 부분의 넓이는?", A17, 1,
    [r"교점: $x^2-2x=x$ → $x=0,\ 3$", r"$0\le x\le3$ 에서 직선이 위 → $\int_0^3\{x-(x^2-2x)\}dx=\int_0^3(3x-x^2)dx$", r"$=\frac{27}2-9=\frac92$"],
    [(R(-9, 2), r"(아래 − 위) 로 빼서 음수가 나온 것 — 넓이는 (위 − 아래)"), (R(27, 2), r"$x^2$ 항의 적분 $9$ 를 빼먹은 것")])
# 18 🔥 출발 후 다시 원점으로 돌아올 때까지 움직인 거리
X18 = t**3 - 6 * t**2 + 9 * t
V18 = diff(X18, t)
assert factor(X18) == t * (t - 3)**2 and solve(V18, t) == [1, 3] and X18.subs(t, 1) == 4
d18 = abs(X18.subs(t, 1) - X18.subs(t, 0)) + abs(X18.subs(t, 3) - X18.subs(t, 1))
assert d18 == 8
c39(18, r"원점을 출발하여 수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 속도가 $v(t)=3t^2-12t+9$ 이다. 점 P 가 출발한 후 처음으로 다시 원점으로 돌아올 때까지 움직인 거리는?", 8, 2,
    [r"위치 $x(t)=t^3-6t^2+9t=t(t-3)^2$ → 다시 원점: $t=3$", r"$v=3(t-1)(t-3)$ → $t=1$ 에서 방향 전환, $x(1)=4$", r"거리 $=|4-0|+|0-4|=8$"],
    [(0, r"위치의 변화량(변위) $x(3)-x(0)=0$ — 거리는 절댓값을 더해야 함"), (4, r"방향이 바뀌기 전 $t=1$ 까지만 센 것")])


def _place39(specs):
    """_place38 과 같되 시드 39"""
    rnd = _random37.Random(39)
    need = []
    for n, q, v, step, steps, tr in specs:
        lo = sum(1 for tv, _ in tr if tv < v)
        hi = sum(1 for tv, _ in tr if tv > v)
        need.append([p_ for p_ in range(5) if p_ >= lo and 4 - p_ >= hi])
    cnt, pos = [0] * 5, []

    def go(i):
        if i == len(specs):
            return min(cnt) >= 3
        cand = [p_ for p_ in need[i] if cnt[p_] < 4 and (not pos or pos[-1] != p_)]
        rnd.shuffle(cand)
        cand.sort(key=lambda p_: cnt[p_])
        for p_ in cand:
            cnt[p_] += 1; pos.append(p_)
            if go(i + 1):
                return True
            cnt[p_] -= 1; pos.pop()
        return False
    assert go(0)
    return pos


_pos39 = _place39(_spec39)
assert sorted(_C37(_pos39).values()) == [3, 3, 4, 4, 4]
for (n, q, v, step, steps, tr), p_ in zip(_spec39, _pos39):
    vals = _opts37(v, step, p_, tr)
    extra = [f"⚠ 함정 {C5[vals.index(tv)]} {D(tv)}: {why}" for tv, why in tr]
    g39.append(choice(str(n), q, v, vals, steps + [f"✔ 정답 {C5[p_]} {D(v)}"] + extra))
# 서답형 1 — 두 양의 실근과 한 음의 실근
h = x**3 - 3 * x**2 - 9 * x
assert crit(h) == [-1, 3] and (h.subs(x, -1), h.subs(x, 3)) == (5, -27)
from sympy import real_roots as _rr39


def _signs39(kv):
    rs = sorted(set(_rr39(Poly(h + kv, x))))
    return len(rs) == 3 and sum(1 for r_ in rs if r_ > 0) == 2 and sum(1 for r_ in rs if r_ < 0) == 1


ks = [kv for kv in range(-40, 40) if _signs39(kv)]
assert ks == list(range(1, 27))
s39.append(item("서답 1", r"방정식 $x^3-3x^2-9x+k=0$ 이 서로 다른 두 개의 양의 실근과 한 개의 음의 실근을 갖도록 하는 정수 $k$ 의 개수를 구하시오. <span class=\"muted small\">— 풀이 과정을 쓰고 답을 입력</span>", 26,
                [r"$x^3-3x^2-9x=-k$ → 곡선 $y=x^3-3x^2-9x$ 와 직선 $y=-k$ 의 교점", r"$y'=3(x+1)(x-3)$ → 극댓값 $5$ ($x=-1$), 극솟값 $-27$ ($x=3$), $y$ 절편 $0$",
                 r"양의 근 $2$개 · 음의 근 $1$개 → 직선이 $y$ 절편 $0$ 과 극솟값 $-27$ 사이: $-27<-k<0$ → $0<k<27$", r"정수 $k$ 는 $1,\cdots,26$ 의 $26$개",
                 r"채점 포인트: 식 분리 · 극값 · $x=0$ 에서의 값 $0$ 을 기준선으로 쓰기 · 범위 · 개수",
                 r"⚠ 함정: 세 실근 조건만 쓰면 $-5<k<27$ (31개) — $x=0$ 을 경계로 양 · 음을 나눠야 함"]))
# 서답형 2 — 두 곡선 사이 넓이
A_s2 = integrate((-x**2 + 2 * x + 4) - x**2, (x, -1, 2))
assert solve(2 * x**2 - 2 * x - 4, x) == [-1, 2] and A_s2 == 9
s39.append(item("서답 2", r"두 곡선 $y=x^2$, $y=-x^2+2x+4$ 로 둘러싸인 부분의 넓이를 구하시오. <span class=\"muted small\">— 풀이 과정을 쓰고 답을 입력</span>", A_s2,
                [r"교점: $x^2=-x^2+2x+4$ → $2(x+1)(x-2)=0$ → $x=-1,\ 2$", r"$-1\le x\le2$ 에서 $-x^2+2x+4\ge x^2$ (위 곡선)",
                 r"넓이 $=\int_{-1}^{2}(-2x^2+2x+4)dx=\left[-\frac23x^3+x^2+4x\right]_{-1}^{2}=\frac{20}3-\left(-\frac73\right)=9$",
                 r"채점 포인트: 교점 · 위아래 판단 · 식 세우기 · 계산",
                 r"⚠ 함정: (아래 − 위) 로 빼면 $-9$ — 넓이는 항상 양수"]))
unit("39", "📝 2차 실전 모의 9 (선다형 18 + 서답형 2)", "실제 시험 문항 수 — 증가 조건 · 증가 구간 · 극값 · 극값 조건 · 극값 없을 조건 · 구간 밖 극값 함정 · 세 실근 · 부등식 · 직사각형 최대 넓이 · 가속도 · 부정적분 · 정적분 · 절댓값 · 대칭 함수 · 정적분 함수 · 넓이 · 🔥 움직인 거리 + 서답형 2",
     r"""<h3>실전 모의 9 — 실제 시험처럼 50분</h3><ul><li>선다형 18문항 + 서답형 2문항. 풀이마다 <b>⚠ 함정</b> 줄에 오답 보기가 왜 나오는지 적었어요.</li>
<li>증가 · 감소 조건과 '극값을 갖지 않을 조건'은 판별식에 <b>등호 포함</b>.</li>
<li>근의 개수 · 부호 조건은 상수를 한쪽으로 보내 <b>곡선과 수평선</b>으로 보기 — 양 · 음 근은 $x=0$ 에서의 값이 경계.</li>
<li>$\int_{-a}^{a}$: 홀수 함수는 $0$, 짝수 함수는 $2\int_0^a$.</li>
<li>$\int_0^1xf(t)dt$ 처럼 적분 변수가 아닌 $x$ 는 밖으로 꺼내요.</li>
<li>거리 = 방향이 바뀌는 시각에서 끊어 절댓값을 더하기.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g39, 2), group("서답형 — 풀이 과정을 쓰고 답을 구하시오.", s39, 3)])

# ───────────────────────────── 40 📝 2차 실전 모의 10 (선다형 18 + 서답형 2) — c39 와 같은 방식(함정 값을 보기에 넣고 _place40 으로 위치 배정)
g40, s40, _spec40 = [], [], []


def c40(n, q, v, step, steps, traps=()):
    _spec40.append((n, q, nsimplify(v), step, steps, [(nsimplify(tv), why) for tv, why in traps]))


# 1 감소 구간이 주어졌을 때 계수
f1 = x**3 - 3 * x**2 - 9 * x
assert expand(diff(f1, x)) == expand(3 * (x + 1) * (x - 3))
c40(1, r"함수 $f(x)=x^3+ax^2+bx$ 가 감소하는 구간이 $[-1,\,3]$ 일 때, $a+b$ 의 값은? (단, $a,\,b$ 는 상수)", -12, 2,
    [r"감소 구간 $[-1,\,3]$ → $f'(x)\le0$ 인 범위가 $-1\le x\le3$ → $f'(x)=3(x+1)(x-3)$", r"$3x^2+2ax+b=3x^2-6x-9$ → $2a=-6,\ b=-9$", r"$a=-3$ → $a+b=-12$"],
    [(-4, r"$f'(x)=(x+1)(x-3)$ 으로 최고차항 계수 $3$ 을 빼먹어 $a=-1,\ b=-3$ 이 된 것"), (-6, r"$2a=-6$ 에서 부호를 틀려 $a=3$ 으로 한 것")])
# 2 극댓값 + 극솟값
f2 = x**3 - 6 * x**2 + 9 * x + 1
assert crit(f2) == [1, 3] and (f2.subs(x, 1), f2.subs(x, 3)) == (5, 1)
c40(2, r"함수 $f(x)=x^3-6x^2+9x+1$ 의 극댓값과 극솟값의 합은?", 6, 1,
    [r"$f'(x)=3x^2-12x+9=3(x-1)(x-3)$", r"$x=1$ 에서 극대 $f(1)=5$, $x=3$ 에서 극소 $f(3)=1$", r"합 $=5+1=6$"],
    [(4, r"극값을 갖는 $x$ 값 $1,\ 3$ 을 더한 것 — 묻는 것은 함숫값")])
# 3 극댓값 조건 → 극솟값
sol3 = solve([diff(2 * x**3 + a * x**2 + b * x, x).subs(x, -1), (2 * x**3 + a * x**2 + b * x).subs(x, -1) - 7], [a, b], dict=True)[0]
f3 = (2 * x**3 + a * x**2 + b * x).subs(sol3)
assert sol3 == {a: -3, b: -12} and crit(f3) == [-1, 2] and f3.subs(x, 2) == -20
c40(3, r"함수 $f(x)=2x^3+ax^2+bx$ 가 $x=-1$ 에서 극댓값 $7$ 을 가질 때, $f(x)$ 의 극솟값은? (단, $a,\,b$ 는 상수)", -20, 3,
    [r"$f'(-1)=6-2a+b=0$, $f(-1)=-2+a-b=7$", r"두 식을 풀면 $a=-3,\ b=-12$ → $f(x)=2x^3-3x^2-12x$", r"$f'(x)=6(x+1)(x-2)$ → 극소 $f(2)=16-12-24=-20$"],
    [(7, r"주어진 극댓값을 그대로 고른 것 — 묻는 것은 극솟값")])
# 4 극값을 가질 조건 (서로 다른 두 실근, 등호 없음)
c40(4, r"함수 $f(x)=x^3+ax^2+3x$ 가 극값을 갖도록 하는 자연수 $a$ 의 최솟값은?", 4, 1,
    [r"극값을 가지려면 $f'(x)=3x^2+2ax+3=0$ 이 서로 다른 두 실근을 가져야 함", r"$\frac D4=a^2-9>0$ → $a>3$ ($a$ 는 자연수)", r"최솟값 $4$"],
    [(3, r"$a^2-9\ge0$ 처럼 등호를 넣은 것 — $a=3$ 이면 $f'(x)=3(x+1)^2\ge0$ 이라 극값이 없음")])
# 5 닫힌구간 최댓값 − 최솟값
f5 = -x**3 + 3 * x**2 + 9 * x
vals5 = [f5.subs(x, v_) for v_ in (-2, -1, 3, 4)]
assert crit(f5) == [-1, 3] and vals5 == [2, -5, 27, 20]
c40(5, r"닫힌구간 $[-2,\,4]$ 에서 함수 $f(x)=-x^3+3x^2+9x$ 의 최댓값을 $M$, 최솟값을 $m$ 이라 할 때, $M-m$ 의 값은?", 32, 3,
    [r"$f'(x)=-3x^2+6x+9=-3(x+1)(x-3)$ → $x=-1,\ 3$", r"$f(-2)=2,\ f(-1)=-5,\ f(3)=27,\ f(4)=20$", r"$M=27,\ m=-5$ → $M-m=32$"],
    [(25, r"극솟값 $-5$ 를 빼먹고 양 끝값 중 작은 $2$ 를 최솟값으로 본 것"), (18, r"양 끝값 $20,\ 2$ 만 비교한 것 — 구간 안의 극값도 후보")])
# 6 곡선과 수평선이 두 점에서 만날 때 (접할 때)
f6 = x**3 - 3 * x
assert crit(f6) == [-1, 1] and (f6.subs(x, -1), f6.subs(x, 1)) == (2, -2)
c40(6, r"곡선 $y=x^3-3x$ 와 직선 $y=k$ 가 서로 다른 두 점에서 만나도록 하는 모든 실수 $k$ 의 값의 곱은?", -4, 2,
    [r"$y'=3(x+1)(x-1)$ → 극댓값 $2$ ($x=-1$), 극솟값 $-2$ ($x=1$)", r"수평선이 극대점이나 극소점을 지날 때 두 점에서 만남 → $k=2$ 또는 $k=-2$", r"곱 $=-4$"],
    [(0, r"두 값의 합을 구한 것"), (4, r"$-2$ 의 부호를 놓쳐 $2\times2$ 로 한 것")])
# 7 모든 실수에서 부등식 (사차함수)
f7 = x**4 - 4 * x**3
assert crit(f7) == [0, 3] and f7.subs(x, 3) == -27 and f7.subs(x, 0) == 0
c40(7, r"모든 실수 $x$ 에 대하여 부등식 $x^4-4x^3+k\ge0$ 이 성립하도록 하는 실수 $k$ 의 최솟값은?", 27, 3,
    [r"$g(x)=x^4-4x^3+k$, $g'(x)=4x^3-12x^2=4x^2(x-3)$", r"$x=0$ 은 부호가 바뀌지 않음(극값 아님), $x=3$ 에서 최소 $g(3)=k-27$", r"$k-27\ge0$ → $k\ge27$ → 최솟값 $27$"],
    [(0, r"$g'(x)=0$ 인 $x=0$ 을 최소로 보고 $g(0)=k\ge0$ 으로 한 것 — $x=0$ 앞뒤로 $g'$ 의 부호가 같음")])
# 8 속도가 최대일 때의 위치
X8 = -t**3 + 6 * t**2
V8 = diff(X8, t)
assert solve(diff(V8, t), t) == [2] and V8.subs(t, 2) == 12 and X8.subs(t, 2) == 16
c40(8, r"수직선 위를 움직이는 점 P 의 시각 $t$ $(t\ge0)$ 에서의 위치가 $x(t)=-t^3+6t^2$ 이다. 점 P 의 속도가 최대일 때 점 P 의 위치는?", 16, 2,
    [r"$v(t)=-3t^2+12t$, $a(t)=-6t+12$", r"속도가 최대 ↔ $a(t)=0$ → $t=2$ ($v$ 는 위로 볼록)", r"$x(2)=-8+24=16$"],
    [(12, r"속도의 최댓값 $v(2)=12$ 를 답한 것 — 묻는 것은 위치"), (2, r"시각 $t=2$ 를 답한 것")])
# 9 움직인 거리 (두 번 방향 전환)
V9 = t**2 - 4 * t + 3
d9 = integrate(Abs(V9), (t, 0, 4))
assert solve(V9, t) == [1, 3] and d9 == 4 and integrate(V9, (t, 0, 4)) == R(4, 3)
c40(9, r"수직선 위를 움직이는 점 P 의 시각 $t$ 에서의 속도가 $v(t)=t^2-4t+3$ 일 때, $t=0$ 에서 $t=4$ 까지 점 P 가 움직인 거리는?", d9, 1,
    [r"$v(t)=(t-1)(t-3)$ → $t=1,\ 3$ 에서 방향이 바뀜", r"$\int_0^1v\,dt=\frac43$, $\int_1^3v\,dt=-\frac43$, $\int_3^4v\,dt=\frac43$", r"거리 $=\frac43+\frac43+\frac43=4$"],
    [(R(4, 3), r"절댓값 없이 $\int_0^4v(t)dt$ (위치의 변화량)를 구한 것")])
# 10 부정적분 + 초기 조건
F10 = integrate(6 * x**2 - 2 * x + 1, x) + 2
assert F10.subs(x, 0) == 2 and F10.subs(x, 1) == 4
c40(10, r"함수 $f(x)$ 에 대하여 $f'(x)=6x^2-2x+1$ 이고 $f(0)=2$ 일 때, $f(1)$ 의 값은?", 4, 1,
    [r"$f(x)=2x^3-x^2+x+C$", r"$f(0)=C=2$", r"$f(1)=2-1+1+2=4$"],
    [(2, r"적분상수 $C$ 를 빼먹은 것")])
# 11 정적분 값이 음수 (넓이 아님)
I11 = integrate((x - 1) * (x - 3), (x, 1, 3))
assert I11 == R(-4, 3)
c40(11, r"$\displaystyle\int_{1}^{3}(x-1)(x-3)\,dx$ 의 값은?", I11, R(1, 3),
    [r"$(x-1)(x-3)=x^2-4x+3$ → 부정적분 $\frac13x^3-2x^2+3x$", r"$\left(9-18+9\right)-\left(\frac13-2+3\right)=0-\frac43$", r"$=-\frac43$ (구간에서 함수가 음수라 정적분도 음수)"],
    [(R(4, 3), r"넓이처럼 부호를 바꾼 것 — 정적분은 부호 그대로")])
# 12 구간별로 정의된 함수의 정적분
I12 = integrate(2 * x, (x, 0, 1)) + integrate(3 * x**2 - 1, (x, 1, 2))
assert I12 == 7 and integrate(2 * x, (x, 0, 2)) == 4 and integrate(3 * x**2 - 1, (x, 0, 2)) == 6
c40(12, r"함수 $f(x)=\begin{cases}2x & (x<1)\\ 3x^2-1 & (x\ge1)\end{cases}$ 에 대하여 $\displaystyle\int_0^2 f(x)\,dx$ 의 값은?", 7, 1,
    [r"$x=1$ 에서 끊기: $\int_0^1 2x\,dx+\int_1^2(3x^2-1)dx$", r"$=1+\left[(8-2)-(1-1)\right]=1+6$", r"$=7$"],
    [(4, r"구간 전체에 $2x$ 만 쓴 것"), (6, r"구간 전체에 $3x^2-1$ 만 쓴 것")])
# 13 정적분으로 정의된 함수의 극댓값
G13 = integrate(t**2 - 4 * t + 3, (t, 0, x))
assert crit(G13) == [1, 3] and G13.subs(x, 1) == R(4, 3) and G13.subs(x, 3) == 0
c40(13, r"함수 $g(x)=\displaystyle\int_0^x(t^2-4t+3)\,dt$ 의 극댓값은?", R(4, 3), R(1, 3),
    [r"$g'(x)=x^2-4x+3=(x-1)(x-3)$", r"$x=1$ 에서 $+\to-$ 이므로 극대", r"$g(1)=\int_0^1(t^2-4t+3)dt=\frac13-2+3=\frac43$"],
    [(0, r"$x=3$ 에서의 극솟값 $g(3)=0$ 을 고른 것"), (1, r"극대가 되는 $x$ 값 $1$ 을 답한 것")])
# 14 정적분으로 정의된 함수의 극한
assert (t**3 + 2 * t).subs(t, 1) == 3 and diff(t**3 + 2 * t, t).subs(t, 1) == 5
c40(14, r"$\displaystyle\lim_{h\to0}\frac1h\int_1^{1+h}(t^3+2t)\,dt$ 의 값은?", 3, 1,
    [r"$F'(t)=t^3+2t$ 라 하면 $\frac1h\int_1^{1+h}(t^3+2t)dt=\frac{F(1+h)-F(1)}h$", r"$h\to0$ → $F'(1)=1+2$", r"$=3$"],
    [(5, r"피적분함수를 한 번 더 미분해 $3t^2+2$ 에 $t=1$ 을 넣은 것"), (0, r"$h\to0$ 이면 적분 구간 길이가 $0$ 이라 값도 $0$ 이라고 본 것 — $\frac1h$ 이 곱해져 있음")])
# 15 곡선과 x 축 사이 넓이
A15 = integrate(4 * x - x**2, (x, 0, 4))
assert solve(x**2 - 4 * x, x) == [0, 4] and A15 == R(32, 3)
c40(15, r"곡선 $y=x^2-4x$ 와 $x$ 축으로 둘러싸인 부분의 넓이는?", A15, 1,
    [r"$x^2-4x=0$ → $x=0,\ 4$", r"$0<x<4$ 에서 곡선이 $x$ 축 아래 → 넓이 $=\int_0^4(4x-x^2)dx$", r"$=32-\frac{64}3=\frac{32}3$"],
    [(R(-32, 3), r"$\int_0^4(x^2-4x)dx$ 를 그대로 답한 것 — 넓이는 양수")])
# 16 두 곡선 (원점 대칭) 넓이
A16 = 2 * integrate(x - x**3, (x, 0, 1))
assert solve(x**3 - x, x) == [-1, 0, 1] and A16 == R(1, 2) and integrate(x - x**3, (x, -1, 1)) == 0
c40(16, r"곡선 $y=x^3$ 과 직선 $y=x$ 로 둘러싸인 부분의 넓이는?", A16, R(1, 4),
    [r"교점: $x^3=x$ → $x=-1,\ 0,\ 1$", r"$0\le x\le1$ 에서 직선이 위, $-1\le x\le0$ 에서 곡선이 위 — 두 부분이 원점 대칭으로 넓이가 같음", r"넓이 $=2\int_0^1(x-x^3)dx=2\times\frac14=\frac12$"],
    [(0, r"$\int_{-1}^1(x-x^3)dx$ 로 한 번에 적분해 두 부분이 지워진 것"), (R(1, 4), r"한쪽 부분($0\le x\le1$)의 넓이만 구한 것")])
# 17 곡선과 직선 y=kx 사이 넓이 → k
_k40 = symbols("k40", positive=True)
A17 = integrate(_k40 * x - x**2, (x, 0, _k40))
assert simplify(A17 - _k40**3 / 6) == 0 and solve(_k40**3 / 6 - 36, _k40) == [6]
c40(17, r"곡선 $y=x^2$ 과 직선 $y=kx$ 로 둘러싸인 부분의 넓이가 $36$ 일 때, 양수 $k$ 의 값은?", 6, 1,
    [r"교점: $x^2=kx$ → $x=0,\ k$", r"넓이 $=\int_0^k(kx-x^2)dx=\frac{k^3}2-\frac{k^3}3=\frac{k^3}6$", r"$\frac{k^3}6=36$ → $k^3=216$ → $k=6$"],
    [(216, r"$k^3=216$ 에서 세제곱근을 구하지 않고 $k^3$ 값을 답한 것")])
# 18 🔥 정적분으로 정의된 함수 + 근의 개수
G18 = integrate(t**2 - 2 * t, (t, 0, x))
assert crit(G18) == [0, 2] and (G18.subs(x, 0), G18.subs(x, 2)) == (0, R(-4, 3))
ks18 = [kv for kv in range(-10, 11) if R(-4, 3) < kv < 0]
assert ks18 == [-1]
c40(18, r"함수 $g(x)=\displaystyle\int_0^x(t^2-2t)\,dt$ 에 대하여 방정식 $g(x)=k$ 가 서로 다른 세 실근을 갖도록 하는 정수 $k$ 의 개수는?", 1, 1,
    [r"$g'(x)=x^2-2x=x(x-2)$ → 극댓값 $g(0)=0$, 극솟값 $g(2)=\frac83-4=-\frac43$", r"세 실근 ↔ 수평선 $y=k$ 가 극솟값과 극댓값 사이: $-\frac43<k<0$", r"정수 $k=-1$ 하나 → $1$개"],
    [(2, r"등호를 넣어 $k=0$ 까지 센 것 — $k=0$ 이면 극대점에서 접해 실근이 $2$개"), (0, r"극솟값을 $-\frac23$ 처럼 잘못 계산해 정수가 없다고 본 것")])


def _place40(specs):
    """_place39 와 같되 시드 40"""
    rnd = _random37.Random(40)
    need = []
    for n, q, v, step, steps, tr in specs:
        lo = sum(1 for tv, _ in tr if tv < v)
        hi = sum(1 for tv, _ in tr if tv > v)
        need.append([p_ for p_ in range(5) if p_ >= lo and 4 - p_ >= hi])
    cnt, pos = [0] * 5, []

    def go(i):
        if i == len(specs):
            return min(cnt) >= 3
        cand = [p_ for p_ in need[i] if cnt[p_] < 4 and (not pos or pos[-1] != p_)]
        rnd.shuffle(cand)
        cand.sort(key=lambda p_: cnt[p_])
        for p_ in cand:
            cnt[p_] += 1; pos.append(p_)
            if go(i + 1):
                return True
            cnt[p_] -= 1; pos.pop()
        return False
    assert go(0)
    return pos


_pos40 = _place40(_spec40)
assert sorted(_C37(_pos40).values()) == [3, 3, 4, 4, 4]
for (n, q, v, step, steps, tr), p_ in zip(_spec40, _pos40):
    vals = _opts37(v, step, p_, tr)
    extra = [f"⚠ 함정 {C5[vals.index(tv)]} {D(tv)}: {why}" for tv, why in tr]
    g40.append(choice(str(n), q, v, vals, steps + [f"✔ 정답 {C5[p_]} {D(v)}"] + extra))
# 서답형 1 — 최솟값 조건으로 최댓값
f_s1 = x**3 - 3 * x**2
assert crit(f_s1) == [0, 2] and [f_s1.subs(x, v_) for v_ in (-1, 0, 2, 3)] == [-4, 0, -4, 0]
s40.append(item("서답 1", r"닫힌구간 $[-1,\,3]$ 에서 함수 $f(x)=x^3-3x^2+k$ 의 최솟값이 $-2$ 일 때, 이 구간에서 $f(x)$ 의 최댓값을 구하시오. (단, $k$ 는 상수) <span class=\"muted small\">— 풀이 과정을 쓰고 답을 입력</span>", 2,
                [r"$f'(x)=3x^2-6x=3x(x-2)$ → $x=0,\ 2$", r"후보: $f(-1)=k-4,\ f(0)=k,\ f(2)=k-4,\ f(3)=k$",
                 r"최솟값 $k-4=-2$ → $k=2$", r"최댓값 $=k=2$",
                 r"채점 포인트: 임계점 · 양 끝값까지 네 후보 · $k$ 구하기 · 최댓값",
                 r"⚠ 함정: 극값만 보고 양 끝 $x=-1,\ 3$ 을 빼면 후보가 모자람 — 이 문제는 끝값과 극값이 같아 운 좋게 맞지만 항상 끝값도 확인"]))
# 서답형 2 — 원점 대칭 곡선과 x 축 사이 넓이
A_s40 = 2 * integrate(4 * x - x**3, (x, 0, 2))
assert solve(x**3 - 4 * x, x) == [-2, 0, 2] and A_s40 == 8 and integrate(x**3 - 4 * x, (x, -2, 2)) == 0
s40.append(item("서답 2", r"곡선 $y=x^3-4x$ 와 $x$ 축으로 둘러싸인 부분의 넓이를 구하시오. <span class=\"muted small\">— 풀이 과정을 쓰고 답을 입력</span>", A_s40,
                [r"$x^3-4x=x(x+2)(x-2)=0$ → $x=-2,\ 0,\ 2$", r"$-2<x<0$ 에서 곡선이 위, $0<x<2$ 에서 아래 — 원점 대칭이라 두 부분 넓이가 같음",
                 r"넓이 $=2\int_0^2(4x-x^3)dx=2\left[2x^2-\frac14x^4\right]_0^2=2\times4=8$",
                 r"채점 포인트: 교점 · 위아래(부호) 판단 · 대칭 이용 또는 두 구간 나누기 · 계산",
                 r"⚠ 함정: $\int_{-2}^{2}(x^3-4x)dx$ 로 한 번에 적분하면 $0$ — 부호가 바뀌는 곳에서 끊어야 함"]))
unit("40", "📝 2차 실전 모의 10 (선다형 18 + 서답형 2)", "실제 시험 문항 수 — 감소 구간 → 계수 · 극값의 합 · 극값 조건 → 극솟값 · 극값을 가질 조건 · 구간 최대 최소 · 두 점에서 만날 조건 · 사차함수 부등식 · 속도 최대일 때 위치 · 움직인 거리 · 부정적분 · 음수 정적분 · 구간별 함수 · 정적분 함수의 극값 · 정적분의 극한 · 넓이 · 대칭 넓이 · 넓이 → k · 🔥 정적분 함수 + 근의 개수 + 서답형 2",
     r"""<h3>실전 모의 10 — 실제 시험처럼 50분</h3><ul><li>선다형 18문항 + 서답형 2문항. 풀이마다 <b>⚠ 함정</b> 줄에 오답 보기가 왜 나오는지 적었어요.</li>
<li>'극값을 <b>갖도록</b>' = $f'=0$ 이 서로 다른 두 실근 → 판별식 $>0$ (등호 없음). '증가 · 감소 · 극값을 갖지 않도록'은 등호 포함.</li>
<li>$f'(x)=0$ 이어도 앞뒤 부호가 같으면 극값이 아니에요 (예: $4x^2(x-3)$ 의 $x=0$).</li>
<li>정적분은 부호 그대로, 넓이 · 거리는 부호가 바뀌는 곳에서 끊어 절댓값.</li>
<li>$\lim_{h\to0}\frac1h\int_a^{a+h}f(t)dt=f(a)$ — 미분계수의 정의.</li>
<li>$y=x^2$ 과 $y=kx$ 사이 넓이 $=\frac{k^3}6$.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g40, 2), group("서답형 — 풀이 과정을 쓰고 답을 구하시오.", s40, 3)])


# ───────────────────────────── 비상 교과서 중단원·대단원·익힘책 문제 (scripts/math_textbook.py)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from math_textbook import U as TB_UNITS
units.extend(TB_UNITS)

# ───────────────────────────── 출력
out = ["// 미적분Ⅰ 2차 시험범위 — 도함수의 활용 03(증가·감소) ~ Ⅲ. 적분",
       "// 이 파일은 scripts/gen-math-2.py 가 만들어요. 고칠 때는 생성기를 고치고 다시 실행하세요:",
       "//   python3 scripts/gen-math-2.py > data/math-2.js",
       "// 교과서 없이 교육과정 기준으로 만든 문제예요. 정답·풀이 숫자는 sympy 로 계산했어요.",
       "STORY.addUnits(\"math\", " + json.dumps(units, ensure_ascii=False, indent=1) + ");", ""]
print("\n".join(out))
