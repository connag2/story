# 사용법: python3 scripts/gen-geometry.py > data/geometry.js   (sympy 필요: pip install sympy)
# data/geometry.js 생성기 — 기하 (Ⅰ. 이차곡선 ~ Ⅲ. 벡터), 2학년 2학기 2차 시험범위
# 1~11은 교육과정 기준, T1~T11은 천재 교과서 문제(scripts/geo_textbook.py, 2026-12-09). 정답은 sympy 로 다시 계산해서 assert 로 확인해요.
import json
from sympy import symbols, Rational as R, sqrt, nsimplify, latex, cos, pi, Matrix, solve, simplify, Eq, expand, diff, Poly

x, y, z, k, m = symbols("x y z k m", real=True)
L = lambda e: latex(e)
D = lambda e: "$" + L(e) + "$"
SRC = "공부방 자체 제작 · 교육과정 기준"
C5 = "①②③④⑤"


def chk(got, want):
    assert simplify(nsimplify(got) - nsimplify(want)) == 0, (got, want)


def ans_str(v):
    v = nsimplify(v)
    if v.is_Integer:
        return str(int(v))
    if v.is_Rational:
        return f"{v.p}/{v.q}"
    raise ValueError(v)


def item(label, q, v, steps, check=None):
    if check is not None:
        chk(check, v)
    v = nsimplify(v)
    return [label, q, D(v), [ans_str(v)], {"steps": steps}]


def choice(label, q, v, opts, steps, check=None):
    if check is not None:
        chk(check, v)
    v = nsimplify(v)
    vals = [nsimplify(o) for o in opts]
    assert vals.count(v) == 1, (q, v, vals)
    cs = [f"{C5[i]} {D(o).replace(chr(92) + 'frac', chr(92) + 'dfrac')}" for i, o in enumerate(vals)]
    right = cs[vals.index(v)]
    return [label, q, right, right, {"type": "choice", "choices": cs, "steps": steps}]


units = []


def unit(uid, title, sub, concept, groups):
    units.append({"id": uid, "title": title, "sub": sub, "concept": concept, "groups": groups})


def group(q, items, stars=1):
    return {"stars": stars, "src": SRC, "q": q, "items": items}


def on(expr, **pt):
    S = {'x': x, 'y': y, 'z': z}
    return simplify(expr.subs({S[n]: v for n, v in pt.items()})) == 0


# ═════════════════════════════ Ⅰ. 이차곡선
# ── 1 포물선
g = [
    item("(1)", r"포물선 $y^2=12x$ 의 초점의 $x$ 좌표", 3, [r"$y^2=4px$ 꼴: $4p=12$ → $p=3$", r"초점 $(3,\,0)$"]),
    item("(2)", r"포물선 $x^2=-8y$ 의 준선이 $y=c$ 일 때 $c$", 2, [r"$x^2=4py$ 꼴: $4p=-8$ → $p=-2$", r"초점 $(0,-2)$, 준선 $y=-p=2$"]),
    item("(3)", r"포물선 $y^2=8x$ 위의 점 P 에서 초점까지의 거리가 $6$ 일 때, 점 P 의 $x$ 좌표", 4,
         [r"$p=2$, 준선 $x=-2$", r"포물선의 정의: (초점까지 거리) = (준선까지 거리) = $x+2$", r"$x+2=6$ → $x=4$"]),
    item("(4)", r"초점이 $(2,\,0)$ 이고 준선이 $x=-2$ 인 포물선 위의 점 중 $x$ 좌표가 $5$ 인 점에서 초점까지의 거리", 7,
         [r"초점까지 거리 = 준선 $x=-2$ 까지 거리", r"$5-(-2)=7$"]),
    item("(5)", r"포물선 $(y-1)^2=4(x+2)$ 의 초점을 $(a,\,b)$ 라 할 때 $a+b$", 0,
         [r"$y^2=4x$ ($p=1$, 초점 $(1,0)$) 를 $x$ 축으로 $-2$, $y$ 축으로 $1$ 평행이동", r"초점 $(-1,\,1)$ → $a+b=0$"]),
    item("(6)", r"포물선 $y^2-4y-8x+12=0$ 의 초점을 $(a,\,b)$ 라 할 때 $a+b$", 5,
         [r"완전제곱식: $(y-2)^2=8x-8=8(x-1)$", r"$y^2=8x$ (초점 $(2,0)$) 를 $(1,\,2)$ 만큼 평행이동", r"초점 $(3,\,2)$ → $a+b=5$"]),
]
assert on((y - 2)**2 - 8 * (x - 1) - (y**2 - 4 * y - 8 * x + 12), x=0, y=0) and simplify((y - 2)**2 - 8 * (x - 1) - (y**2 - 4 * y - 8 * x + 12)) == 0
unit("1", "포물선", "Ⅰ. 이차곡선",
     r"""<h3>포물선</h3><ul>
<li>정의: 한 점(초점)과 한 직선(준선)까지 거리가 같은 점의 자취.</li>
<li>$y^2=4px$: 초점 $(p,\,0)$, 준선 $x=-p$ · $x^2=4py$: 초점 $(0,\,p)$, 준선 $y=-p$.</li>
<li>평행이동 꼴 $(y-n)^2=4p(x-m)$: 꼭짓점 $(m,n)$, 초점 $(m+p,\,n)$ — 완전제곱식으로 바꿔서 읽어요.</li>
<li>초점까지 거리 문제 → <b>준선까지 거리로 바꾸기</b>가 핵심.</li></ul>""",
     [group("다음 값을 구하시오.", g)])

# ── 2 타원
g = [
    item("(1)", r"타원 $\dfrac{x^2}{25}+\dfrac{y^2}{9}=1$ 의 두 초점 사이의 거리", 8, [r"$c^2=a^2-b^2=25-9=16$ → $c=4$", r"초점 $(\pm4,\,0)$ → 거리 $8$"]),
    item("(2)", r"타원 $\dfrac{x^2}{25}+\dfrac{y^2}{9}=1$ 위의 점 P 와 두 초점 F, F' 에 대하여 $\overline{PF}+\overline{PF'}$", 10, [r"타원의 정의: 두 초점까지 거리의 합 = 장축의 길이 $2a$", r"$2\times5=10$"]),
    item("(3)", r"(2)에서 삼각형 PF'F 의 둘레의 길이 (P 는 $x$ 축 위에 있지 않음)", 18, [r"$\overline{PF}+\overline{PF'}=10$", r"$\overline{FF'}=2c=8$", r"둘레 $18$"]),
    item("(4)", r"두 초점이 $(\pm3,\,0)$ 이고 장축의 길이가 $10$ 인 타원 $\dfrac{x^2}{a^2}+\dfrac{y^2}{b^2}=1$ 에서 $b^2$", 16, [r"$2a=10$ → $a^2=25$", r"$b^2=a^2-c^2=25-9=16$"]),
    item("(5)", r"타원 $\dfrac{x^2}{16}+\dfrac{y^2}{25}=1$ 의 초점의 좌표가 $(0,\,\pm c)$ 일 때 $c$ ($c>0$)", 3, [r"$y^2$ 아래가 더 큼 → 초점이 $y$ 축 위", r"$c^2=25-16=9$ → $c=3$"]),
    item("(6)", r"타원 $4x^2+9y^2=36$ 의 단축의 길이", 4, [r"양변을 $36$ 으로 나누기: $\dfrac{x^2}{9}+\dfrac{y^2}{4}=1$", r"$b=2$ → 단축의 길이 $2b=4$"]),
]
unit("2", "타원", "Ⅰ. 이차곡선",
     r"""<h3>타원</h3><ul>
<li>정의: 두 초점까지 거리의 <b>합</b>이 일정($=2a$, 장축의 길이).</li>
<li>$\dfrac{x^2}{a^2}+\dfrac{y^2}{b^2}=1$ ($a>b>0$): 초점 $(\pm c,0)$, $c^2=a^2-b^2$.</li>
<li>분모가 큰 쪽 축 위에 초점과 장축이 있어요.</li>
<li>삼각형 PFF' 둘레 = $2a+2c$.</li></ul>""",
     [group("다음 값을 구하시오.", g)])

# ── 3 쌍곡선
g = [
    item("(1)", r"쌍곡선 $\dfrac{x^2}{16}-\dfrac{y^2}{9}=1$ 의 두 초점 사이의 거리", 10, [r"$c^2=a^2+b^2=16+9=25$ → $c=5$", r"거리 $2c=10$"]),
    item("(2)", r"쌍곡선 $\dfrac{x^2}{16}-\dfrac{y^2}{9}=1$ 위의 점 P 와 두 초점 F, F' 에 대하여 $|\overline{PF}-\overline{PF'}|$", 8, [r"쌍곡선의 정의: 거리의 차 = 주축의 길이 $2a$", r"$2\times4=8$"]),
    item("(3)", r"쌍곡선 $\dfrac{x^2}{16}-\dfrac{y^2}{9}=1$ 의 점근선 중 기울기가 양수인 것의 기울기", R(3, 4), [r"점근선 $y=\pm\dfrac bax$", r"$\dfrac34$"]),
    item("(4)", r"두 초점이 $(\pm5,\,0)$ 이고 주축의 길이가 $6$ 인 쌍곡선 $\dfrac{x^2}{a^2}-\dfrac{y^2}{b^2}=1$ 에서 $b^2$", 16, [r"$2a=6$ → $a^2=9$", r"$b^2=c^2-a^2=25-9=16$"]),
    item("(5)", r"쌍곡선 $\dfrac{x^2}{9}-\dfrac{y^2}{16}=-1$ 의 초점의 좌표가 $(0,\,\pm c)$ 일 때 $c$", 5, [r"우변이 $-1$ → 초점이 $y$ 축 위", r"$c^2=9+16=25$ → $c=5$"]),
    item("(6)", r"쌍곡선 $\dfrac{x^2}{16}-\dfrac{y^2}{9}=1$ 위의 점 P 에 대하여 $\overline{PF}=10$ 일 때 $\overline{PF'}$ 의 값 중 큰 것", 18, [r"$|\overline{PF}-\overline{PF'}|=8$", r"$\overline{PF'}=10-8=2$ 또는 $10+8=18$", r"초점까지 거리는 $c-a=1$ 이상이면 되므로 둘 다 가능 → 큰 값 $18$"]),
]
unit("3", "쌍곡선", "Ⅰ. 이차곡선",
     r"""<h3>쌍곡선</h3><ul>
<li>정의: 두 초점까지 거리의 <b>차</b>가 일정($=2a$, 주축의 길이).</li>
<li>$\dfrac{x^2}{a^2}-\dfrac{y^2}{b^2}=1$: 초점 $(\pm c,0)$, $c^2=a^2+b^2$ (타원과 부호 반대!).</li>
<li>점근선 $y=\pm\dfrac bax$. 우변이 $-1$ 이면 초점이 $y$ 축 위.</li></ul>""",
     [group("다음 값을 구하시오.", g)])

# ── 4 이차곡선과 직선 · 접선
assert on(x**2 / 4 - y**2 / 5 - 1, x=3, y=R(5, 2))
assert on(x**2 / 8 + y**2 / 2 - 1, x=2, y=1)
g = [
    item("(1)", r"포물선 $y^2=8x$ 에 접하고 기울기가 $2$ 인 직선의 $y$ 절편", 1, [r"$y^2=4px$ 의 기울기 $m$ 접선: $y=mx+\dfrac pm$", r"$p=2,\ m=2$ → $y=2x+1$"]),
    item("(2)", r"포물선 $y^2=4x$ 위의 점 $(4,\,4)$ 에서의 접선의 $y$ 절편", 2, [r"접선 $y_1y=2p(x+x_1)$: $4y=2(x+4)$", r"$y=\dfrac12x+2$ → $y$ 절편 $2$"]),
    item("(3)", r"타원 $\dfrac{x^2}{8}+\dfrac{y^2}{2}=1$ 위의 점 $(2,\,1)$ 에서의 접선과 $x$ 축, $y$ 축으로 둘러싸인 삼각형의 넓이", 4,
         [r"접선 $\dfrac{x_1x}{a^2}+\dfrac{y_1y}{b^2}=1$: $\dfrac{2x}{8}+\dfrac{y}{2}=1$", r"$x$ 절편 $4$, $y$ 절편 $2$", r"넓이 $\frac12\cdot4\cdot2=4$"]),
    item("(4)", r"타원 $\dfrac{x^2}{16}+\dfrac{y^2}{9}=1$ 에 접하고 기울기가 $1$ 인 직선 중 $y$ 절편이 양수인 것의 $y$ 절편", 5,
         [r"기울기 $m$ 접선: $y=mx\pm\sqrt{a^2m^2+b^2}$", r"$\sqrt{16+9}=5$ → $y=x+5$"]),
    item("(5)", r"쌍곡선 $\dfrac{x^2}{4}-\dfrac{y^2}{5}=1$ 위의 점 $\left(3,\,\frac52\right)$ 에서의 접선의 $y$ 절편", -2,
         [r"접선 $\dfrac{x_1x}{a^2}-\dfrac{y_1y}{b^2}=1$: $\dfrac{3x}{4}-\dfrac{y}{2}=1$", r"$x=0$ → $y=-2$"]),
    item("(6)", r"직선 $y=x+k$ 가 포물선 $y^2=4x$ 와 서로 다른 두 점에서 만나도록 하는 $k$ 의 범위가 $k<c$ 일 때 $c$", 1,
         [r"대입: $(x+k)^2=4x$ → $x^2+(2k-4)x+k^2=0$", r"$\dfrac D4=(k-2)^2-k^2=4-4k>0$", r"$k<1$"]),
]
unit("4", "이차곡선과 직선 · 접선", "Ⅰ. 이차곡선",
     r"""<h3>접선의 방정식</h3><table class="ctable">
<tr><th></th><th>곡선 위의 점 $(x_1,y_1)$</th><th>기울기 $m$</th></tr>
<tr><td>$y^2=4px$</td><td>$y_1y=2p(x+x_1)$</td><td>$y=mx+\dfrac pm$</td></tr>
<tr><td>타원 $\frac{x^2}{a^2}+\frac{y^2}{b^2}=1$</td><td>$\frac{x_1x}{a^2}+\frac{y_1y}{b^2}=1$</td><td>$y=mx\pm\sqrt{a^2m^2+b^2}$</td></tr>
<tr><td>쌍곡선 $\frac{x^2}{a^2}-\frac{y^2}{b^2}=1$</td><td>$\frac{x_1x}{a^2}-\frac{y_1y}{b^2}=1$</td><td>$y=mx\pm\sqrt{a^2m^2-b^2}$</td></tr></table>
<p>곡선과 직선의 위치 관계: 연립한 이차방정식의 판별식 $D>0$ 두 점, $D=0$ 접함, $D<0$ 안 만남.</p>""",
     [group("다음 값을 구하시오.", g, 2)])

# ═════════════════════════════ Ⅱ. 공간도형과 공간좌표
g = [
    item("(1)", r"정육면체의 한 모서리와 꼬인 위치에 있는 모서리의 개수", 4, [r"정육면체 모서리 $12$개 중 자신 $1$, 평행 $3$, 만나는 것 $4$", r"꼬인 위치: $12-1-3-4=4$"]),
    item("(2)", r"점 P 에서 평면 $\alpha$ 에 내린 수선의 발을 H, H 에서 $\alpha$ 위의 직선 $l$ 에 내린 수선의 발을 Q 라 하자. $\overline{PH}=3$, $\overline{HQ}=4$ 일 때 $\overline{PQ}$", 5,
         [r"삼수선의 정리: $\overline{PH}\perp\alpha$, $\overline{HQ}\perp l$ 이면 $\overline{PQ}\perp l$", r"직각삼각형 PHQ: $\overline{PQ}=\sqrt{9+16}=5$"], check=sqrt(9 + 16)),
    item("(3)", r"(2)에서 $\overline{PQ}=13$, $\overline{HQ}=5$ 일 때 점 P 와 평면 $\alpha$ 사이의 거리", 12, [r"$\overline{PH}=\sqrt{13^2-5^2}=12$"], check=sqrt(169 - 25)),
    item("(4)", r"공간에서 서로 다른 세 평면으로 나눌 수 있는 공간의 최대 개수", 8, [r"세 평면이 좌표평면처럼 한 점에서 만날 때", r"$8$ 개(팔분공간)"]),
    item("(5)", r"한 변의 길이가 $2$ 인 정육면체 ABCD-EFGH 에서 $\overline{AG}^2$ (대각선의 길이의 제곱)", 12, [r"$\overline{AG}^2=2^2+2^2+2^2=12$"]),
]
unit("5", "직선과 평면의 위치 관계 · 삼수선", "Ⅱ. 공간도형과 공간좌표",
     r"""<h3>위치 관계</h3><ul>
<li>두 직선: 한 점에서 만남 · 평행 · <b>꼬인 위치</b>(만나지도 평행하지도 않음).</li>
<li>직선과 평면이 수직 ⇔ 평면 위의 <b>서로 만나는 두 직선</b>과 수직.</li></ul>
<h3>삼수선의 정리</h3><p>$\overline{PH}\perp\alpha$, $\overline{HQ}\perp l$ ⇒ $\overline{PQ}\perp l$ (거꾸로도 성립). 직각삼각형 PHQ 에서 피타고라스.</p>""",
     [group("다음 값을 구하시오.", g, 2)])

g = [
    item("(1)", r"넓이가 $10$ 인 도형이 평면 $\alpha$ 와 $60^\circ$ 를 이룰 때, $\alpha$ 위로의 정사영의 넓이", 5, [r"$S'=S\cos\theta=10\cdot\frac12=5$"], check=10 * cos(pi / 3)),
    item("(2)", r"길이가 $6$ 인 선분이 평면과 $30^\circ$ 를 이룰 때, 정사영의 길이의 제곱", 27, [r"$l'=6\cos30^\circ=3\sqrt3$", r"제곱 $27$"], check=(6 * cos(pi / 6))**2),
    item("(3)", r"한 변의 길이가 $4$ 인 정사각형과 평면 $\alpha$ 가 이루는 각 $\theta$ 에 대하여 $\cos\theta=\frac34$ 일 때, $\alpha$ 위로의 정사영의 넓이", 12, [r"$16\times\frac34=12$"]),
    item("(4)", r"넓이가 $8$ 인 삼각형의 평면 $\alpha$ 위로의 정사영의 넓이가 $4\sqrt2$ 일 때, 두 평면이 이루는 각의 크기 ($^\circ$)", 45, [r"$\cos\theta=\dfrac{4\sqrt2}{8}=\dfrac{\sqrt2}{2}$", r"$\theta=45^\circ$"]),
]
unit("6", "이면각과 정사영", "Ⅱ. 공간도형과 공간좌표",
     r"""<h3>정사영</h3><ul><li>선분: $l'=l\cos\theta$ · 넓이: $S'=S\cos\theta$ ($\theta$: 두 평면(또는 선분과 평면)이 이루는 각).</li>
<li>이면각: 두 평면의 교선에 수직인 두 반직선이 이루는 각.</li></ul>""",
     [group("다음 값을 구하시오.", g, 2)])

A, B = Matrix([1, 2, 3]), Matrix([3, -1, 9])
P1 = (2 * Matrix([1, 2, 3]) + Matrix([4, 8, -3])) / 3
g = [
    item("(1)", r"두 점 $A(1,\,2,\,3)$, $B(3,\,-1,\,9)$ 사이의 거리", 7, [r"$\sqrt{2^2+(-3)^2+6^2}=\sqrt{49}=7$"], check=(B - A).norm()),
    item("(2)", r"두 점 $A(1,\,2,\,3)$, $B(4,\,8,\,-3)$ 에 대하여 선분 AB 를 $1:2$ 로 내분하는 점의 좌표를 $(a,b,c)$ 라 할 때 $a+b+c$", 7,
         [r"$\left(\dfrac{1\cdot4+2\cdot1}{3},\ \dfrac{8+4}{3},\ \dfrac{-3+6}{3}\right)=(2,\,4,\,1)$", r"합 $7$"], check=sum(P1)),
    item("(3)", r"세 점 $(1,0,2)$, $(3,4,-1)$, $(5,-1,5)$ 를 꼭짓점으로 하는 삼각형의 무게중심의 $x,y,z$ 좌표의 합", 6, [r"무게중심 $(3,\,1,\,2)$", r"합 $6$"]),
    item("(4)", r"점 $(2,\,-3,\,4)$ 에서 $xy$ 평면에 내린 수선의 발과 원점 사이의 거리의 제곱", 13, [r"$xy$ 평면 위로의 정사영: $(2,\,-3,\,0)$", r"$4+9=13$"]),
    item("(5)", r"구 $x^2+y^2+z^2-2x+4y-6z+k=0$ 의 반지름이 $3$ 일 때 $k$", 5,
         [r"$(x-1)^2+(y+2)^2+(z-3)^2=14-k$", r"$14-k=9$ → $k=5$"]),
    item("(6)", r"중심이 $(1,\,2,\,3)$ 이고 $xy$ 평면에 접하는 구의 반지름", 3, [r"$xy$ 평면까지 거리 = $|z$ 좌표$|=3$"]),
]
unit("7", "공간좌표 · 구", "Ⅱ. 공간도형과 공간좌표",
     r"""<h3>공간좌표</h3><ul><li>두 점 사이 거리 $\sqrt{(x_2-x_1)^2+(y_2-y_1)^2+(z_2-z_1)^2}$</li>
<li>$m:n$ 내분점 $\left(\dfrac{mx_2+nx_1}{m+n},\cdots\right)$, 무게중심은 세 좌표의 평균.</li>
<li>구: $(x-a)^2+(y-b)^2+(z-c)^2=r^2$. 좌표평면에 접하면 반지름 = 그 평면까지 거리.</li></ul>""",
     [group("다음 값을 구하시오.", g)])

# ═════════════════════════════ Ⅲ. 벡터
a2, b2 = Matrix([2, 1]), Matrix([-1, 3])
g = [
    item("(1)", r"$\vec a=(2,\,1)$, $\vec b=(-1,\,3)$ 일 때 $|\vec a+\vec b|^2$", 17, [r"$\vec a+\vec b=(1,\,4)$", r"$1+16=17$"], check=(a2 + b2).dot(a2 + b2)),
    item("(2)", r"(1)의 벡터에서 $2\vec a-\vec b$ 의 두 성분의 합", 4, [r"$2\vec a-\vec b=(5,\,-1)$", r"합 $4$"], check=sum(2 * a2 - b2)),
    item("(3)", r"$\vec a=(1,\,k)$, $\vec b=(2,\,6)$ 이 서로 평행할 때 $k$", 3, [r"$\vec b=2\vec a$ 꼴이어야: $(2,\,2k)=(2,\,6)$", r"$k=3$"]),
    item("(4)", r"$|\vec a|=3$, $|\vec b|=4$ 이고 두 벡터가 서로 수직일 때 $|\vec a+\vec b|$", 5, [r"$|\vec a+\vec b|^2=9+0+16=25$", r"$5$"]),
    item("(5)", r"평행사변형 ABCD 에서 $\overrightarrow{AB}=\vec a$, $\overrightarrow{AD}=\vec b$ 일 때 $\overrightarrow{AC}=p\vec a+q\vec b$ 이면 $p+q$", 2, [r"$\overrightarrow{AC}=\overrightarrow{AB}+\overrightarrow{BC}=\vec a+\vec b$", r"$p+q=2$"]),
    item("(6)", r"두 점 $A(1,\,2)$, $B(7,\,5)$ 에 대하여 선분 AB 를 $2:1$ 로 내분하는 점의 위치벡터의 두 성분의 합", 9, [r"$\dfrac{2\vec b+\vec a}{3}=\left(\dfrac{14+1}{3},\ \dfrac{10+2}{3}\right)=(5,\,4)$", r"합 $9$"]),
]
unit("8", "벡터의 연산 · 성분", "Ⅲ. 벡터",
     r"""<h3>벡터</h3><ul><li>덧셈: 삼각형법·평행사변형법. $\overrightarrow{AB}=\vec b-\vec a$ (위치벡터).</li>
<li>평행: $\vec b=k\vec a$. 성분 $(a_1,a_2)\parallel(b_1,b_2)$ ⇔ $a_1b_2=a_2b_1$.</li>
<li>크기 $|(a_1,a_2)|=\sqrt{a_1^2+a_2^2}$. 내분점 위치벡터 $\dfrac{m\vec b+n\vec a}{m+n}$.</li></ul>""",
     [group("다음 값을 구하시오.", g)])

g = [
    item("(1)", r"$\vec a=(3,\,4)$, $\vec b=(2,\,-1)$ 일 때 $\vec a\cdot\vec b$", 2, [r"$3\cdot2+4\cdot(-1)=2$"], check=Matrix([3, 4]).dot(Matrix([2, -1]))),
    item("(2)", r"$|\vec a|=2$, $|\vec b|=3$ 이고 두 벡터가 이루는 각이 $60^\circ$ 일 때 $\vec a\cdot\vec b$", 3, [r"$2\cdot3\cdot\cos60^\circ=3$"], check=6 * cos(pi / 3)),
    item("(3)", r"$|\vec a|=3$, $|\vec b|=2$, $\vec a\cdot\vec b=3$ 일 때 $|\vec a-\vec b|^2$", 7, [r"$|\vec a|^2-2\vec a\cdot\vec b+|\vec b|^2=9-6+4=7$"]),
    item("(4)", r"$\vec a=(1,\,2)$, $\vec b=(k,\,-1)$ 이 서로 수직일 때 $k$", 2, [r"$\vec a\cdot\vec b=k-2=0$", r"$k=2$"]),
    item("(5)", r"$\vec a=(1,\,0)$, $\vec b=(1,\,1)$ 이 이루는 각의 크기 ($^\circ$)", 45, [r"$\cos\theta=\dfrac{1}{1\cdot\sqrt2}=\dfrac{\sqrt2}{2}$", r"$45^\circ$"]),
    item("(6)", r"$|\vec a|=|\vec b|=2$, $|\vec a+\vec b|=2\sqrt3$ 일 때 $\vec a\cdot\vec b$", 2, [r"$12=4+2\vec a\cdot\vec b+4$", r"$\vec a\cdot\vec b=2$"]),
]
unit("9", "벡터의 내적", "Ⅲ. 벡터",
     r"""<h3>내적</h3><ul><li>$\vec a\cdot\vec b=|\vec a||\vec b|\cos\theta=a_1b_1+a_2b_2$</li>
<li>수직 ⇔ $\vec a\cdot\vec b=0$ · $|\vec a\pm\vec b|^2=|\vec a|^2\pm2\vec a\cdot\vec b+|\vec b|^2$</li>
<li>크기가 주어지면 <b>제곱해서</b> 내적을 끌어내요.</li></ul>""",
     [group("다음 값을 구하시오.", g, 2)])

g = [
    item("(1)", r"점 $(1,\,2)$ 를 지나고 방향벡터가 $(3,\,-1)$ 인 직선의 $y$ 절편", R(7, 3), [r"$\dfrac{x-1}{3}=\dfrac{y-2}{-1}$", r"$x=0$: $-\frac13=\dfrac{y-2}{-1}$ → $y=\frac73$"]),
    item("(2)", r"점 $(1,\,1)$ 을 지나고 법선벡터가 $(2,\,3)$ 인 직선의 $y$ 절편", R(5, 3), [r"$2(x-1)+3(y-1)=0$ → $2x+3y=5$", r"$y$ 절편 $\frac53$"]),
    item("(3)", r"방향벡터가 각각 $(1,\,2)$, $(2,\,-1)$ 인 두 직선이 이루는 각의 크기 ($^\circ$)", 90, [r"내적 $2-2=0$ → 수직", r"$90^\circ$"]),
    item("(4)", r"점 $C(1,\,2)$ 에 대하여 $|\vec p-\vec c|=3$ 을 만족시키는 점 P 가 나타내는 도형의 넓이를 $S$ 라 할 때 $\dfrac S\pi$", 9, [r"중심 $(1,2)$, 반지름 $3$ 인 원", r"넓이 $9\pi$"]),
    item("(5)", r"두 점 $A(-1,\,0)$, $B(3,\,0)$ 에 대하여 $\overrightarrow{PA}\cdot\overrightarrow{PB}=0$ 을 만족시키는 점 P 가 나타내는 원의 반지름", 2, [r"$\angle APB=90^\circ$ → 선분 AB 가 지름인 원", r"반지름 $\frac{4}{2}=2$"]),
]
unit("10", "직선과 원의 벡터방정식", "Ⅲ. 벡터",
     r"""<h3>벡터방정식</h3><ul><li>방향벡터 $\vec u=(u_1,u_2)$: $\vec p=\vec a+t\vec u$ ⇔ $\dfrac{x-x_1}{u_1}=\dfrac{y-y_1}{u_2}$</li>
<li>법선벡터 $\vec n=(a,b)$: $a(x-x_1)+b(y-y_1)=0$</li>
<li>원: $|\vec p-\vec c|=r$. $\overrightarrow{PA}\cdot\overrightarrow{PB}=0$ → AB 가 지름인 원.</li>
<li>두 직선의 각: 방향벡터의 내적으로 $\cos\theta=\dfrac{|\vec u\cdot\vec v|}{|\vec u||\vec v|}$.</li></ul>""",
     [group("다음 값을 구하시오.", g, 2)])

# ── 11 실전 모의
g = [
    choice("1", r"포물선 $y^2=16x$ 의 초점과 준선 사이의 거리는?", 8, [2, 4, 6, 8, 10], [r"$p=4$: 초점 $(4,0)$, 준선 $x=-4$", r"거리 $8$"]),
    choice("2", r"타원 $\dfrac{x^2}{36}+\dfrac{y^2}{20}=1$ 의 두 초점 사이의 거리는?", 8, [4, 6, 8, 10, 12], [r"$c^2=36-20=16$", r"$2c=8$"]),
    choice("3", r"쌍곡선 $\dfrac{x^2}{a^2}-\dfrac{y^2}{12}=1$ 의 한 초점이 $(4,\,0)$ 일 때 주축의 길이는?", 4, [2, 4, 6, 8, 10], [r"$a^2=16-12=4$", r"$2a=4$"]),
    choice("4", r"타원 $\dfrac{x^2}{4}+\dfrac{y^2}{3}=1$ 위의 점 $\left(1,\,\frac32\right)$ 에서의 접선의 $x$ 절편은?", 4, [1, 2, 3, 4, 5],
           [r"$\dfrac{x}{4}+\dfrac{(3/2)y}{3}=1$ → $\dfrac x4+\dfrac y2=1$", r"$x$ 절편 $4$"]),
    choice("5", r"두 점 $A(2,\,-1,\,3)$, $B(4,\,1,\,2)$ 사이의 거리는?", 3, [1, 2, 3, 4, 5], [r"$\sqrt{4+4+1}=3$"], check=sqrt(9)),
    choice("6", r"넓이가 $12$ 인 평면도형의 정사영의 넓이가 $6$ 일 때, 두 평면이 이루는 각의 크기는?", 60, [15, 30, 45, 60, 75], [r"$\cos\theta=\frac{6}{12}=\frac12$", r"$60^\circ$"]),
    choice("7", r"$\vec a=(2,\,k)$, $\vec b=(3,\,-6)$ 이 서로 수직일 때 $k$ 는?", 1, [-1, 0, 1, 2, 3], [r"$6-6k=0$", r"$k=1$"]),
    choice("8", r"$|\vec a|=1$, $|\vec b|=2$, $|2\vec a-\vec b|=2$ 일 때 $\vec a\cdot\vec b$ 는?", 1, [-1, 0, 1, 2, 3], [r"$4|\vec a|^2-4\vec a\cdot\vec b+|\vec b|^2=4$", r"$4-4\vec a\cdot\vec b+4=4$ → $\vec a\cdot\vec b=1$"]),
    choice("9", r"구 $(x-2)^2+(y+1)^2+(z-3)^2=25$ 와 $xy$ 평면이 만나서 생기는 원의 반지름은?", 4, [2, 3, 4, 5, 6], [r"중심에서 $xy$ 평면까지 거리 $3$", r"$\sqrt{25-9}=4$"], check=sqrt(16)),
    choice("10", r"정육면체 ABCD-EFGH 에서 두 직선 AB 와 GH 가 이루는 각의 크기는?", 0, [0, 30, 45, 60, 90], [r"$\overline{GH}\parallel\overline{AB}$ (같은 방향의 모서리)", r"평행한 두 직선이 이루는 각 $0^\circ$"]),
]
assert on(x**2 / 4 + y**2 / 3 - 1, x=1, y=R(3, 2))
unit("11", "2차 실전 모의 (선다형 10문항)", "이차곡선 · 공간 · 벡터 섞어서",
     r"""<h3>실전 체크</h3><ul><li>타원 $c^2=a^2-b^2$, 쌍곡선 $c^2=a^2+b^2$ 헷갈리지 않기.</li><li>공간: 삼수선 → 피타고라스, 정사영 → $\cos\theta$.</li><li>벡터 크기 조건은 제곱해서 내적으로.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g, 2)])

# ── 12 2차 실전 모의 2 (실제 시험처럼 선다형 20문항, 자체 제작)
A3 = lambda *v: Matrix(v)
P1, P2 = A3(1, 2, -1), A3(4, -1, 5)
a_, b_ = A3(1, 2, 2), A3(2, -1, 2)
n1 = A3(1, -2, 2)
g = [
    choice("1", r"포물선 $x^2=-12y$ 의 초점의 $y$ 좌표는?", -3, [-6, -3, -1, 3, 6], [r"$x^2=4py$, $4p=-12$ → $p=-3$", r"초점 $(0,-3)$"]),
    choice("2", r"포물선 $y^2=8x$ 위의 점 P 에서 초점까지의 거리가 $7$ 일 때, P 의 $x$ 좌표는?", 5, [3, 4, 5, 6, 7], [r"$p=2$, 준선 $x=-2$", r"정의: $x+2=7$ → $x=5$"]),
    choice("3", r"포물선 $(y-1)^2=4(x+2)$ 의 준선의 방정식이 $x=k$ 일 때 $k$ 는?", -3, [-4, -3, -2, -1, 0], [r"$y^2=4x$ 를 $x$ 축으로 $-2$, $y$ 축으로 $1$ 평행이동", r"원래 준선 $x=-1$ → $x=-3$"]),
    choice("4", r"두 초점이 $(\pm4,\,0)$ 이고 장축의 길이가 $10$ 인 타원의 단축의 길이는?", 6, [3, 4, 6, 8, 10], [r"$a=5$, $c=4$ → $b^2=25-16=9$", r"단축 $2b=6$"]),
    choice("5", r"타원 $\dfrac{x^2}{25}+\dfrac{y^2}{9}=1$ 위의 점 P 와 두 초점 F, F' 에 대하여 $\overline{PF}=3$ 일 때 $\overline{PF'}$ 는?", 7, [4, 5, 6, 7, 8], [r"$\overline{PF}+\overline{PF'}=2a=10$", r"$\overline{PF'}=7$"]),
    choice("6", r"타원 $\dfrac{x^2}{a^2}+\dfrac{y^2}{16}=1\ (a>4)$ 의 두 초점 사이 거리가 $6$ 일 때 $a^2$ 는?", 25, [20, 25, 32, 34, 41], [r"$c=3$, $c^2=a^2-16$", r"$a^2=25$"]),
    choice("7", r"쌍곡선 $\dfrac{x^2}{9}-\dfrac{y^2}{16}=1$ 의 두 초점 사이의 거리는?", 10, [5, 7, 8, 10, 14], [r"$c^2=9+16=25$", r"$2c=10$"]),
    choice("8", r"쌍곡선 $\dfrac{x^2}{4}-\dfrac{y^2}{b^2}=1$ 의 한 점근선이 $y=2x$ 일 때 $b^2$ 는?", 16, [4, 8, 12, 16, 20], [r"점근선 $y=\pm\frac ba x$, $\frac b2=2$ → $b=4$", r"$b^2=16$"]),
    choice("9", r"쌍곡선 $\dfrac{x^2}{16}-\dfrac{y^2}{9}=1$ 위의 점 P 에 대하여 $|\overline{PF}-\overline{PF'}|$ 는?", 8, [3, 4, 6, 8, 10], [r"$|\overline{PF}-\overline{PF'}|=2a=8$"]),
    choice("10", r"포물선 $y^2=4x$ 위의 점 $(1,\,2)$ 에서의 접선의 기울기는?", 1, [R(1, 2), 1, 2, 3, 4], [r"접선: $2y=2(x+1)$ → $y=x+1$", r"기울기 $1$"]),
    choice("11", r"쌍곡선 $\dfrac{x^2}{2}-y^2=1$ 위의 점 $(2,\,1)$ 에서의 접선의 $y$ 절편은?", -1, [-2, -1, 0, 1, 2], [r"$\dfrac{2x}{2}-1\cdot y=1$ → $y=x-1$", r"$y$ 절편 $-1$"]),
    choice("12", r"평면 $\alpha$ 밖의 점 P 에서 $\alpha$ 에 내린 수선의 발 H, $\alpha$ 위의 직선 $l$ 에 내린 수선의 발 Q 에 대하여 $\overline{PH}=3$, $\overline{HQ}=4$ 일 때 $\overline{PQ}$ 는?", 5, [3, 4, 5, 6, 7], [r"삼수선 정리: $\overline{HQ}\perp l$, $\triangle PHQ$ 는 직각삼각형", r"$\sqrt{9+16}=5$"], check=sqrt(25)),
    choice("13", r"넓이가 $8$ 인 삼각형을 이 삼각형과 $30^\circ$ 의 각을 이루는 평면에 정사영한 도형의 넓이를 $k\sqrt3$ 이라 할 때 $k$ 는?", 4, [2, 3, 4, 6, 8], [r"$S'=S\cos30^\circ=8\cdot\frac{\sqrt3}2=4\sqrt3$"], check=8 * sqrt(3) / 2 / sqrt(3)),
    choice("14", r"두 점 $A(1,\,2,\,-1)$, $B(4,\,-1,\,5)$ 를 $1:2$ 로 내분하는 점의 $z$ 좌표는?", (2 * P1 + P2)[2] / 3, [-1, 0, 1, 2, 3], [r"$z=\dfrac{1\cdot5+2\cdot(-1)}{3}=1$"]),
    choice("15", r"점 $(3,\,-4,\,5)$ 와 $x$ 축 사이의 거리는?", sqrt(41), [5, sqrt(34), sqrt(41), 5 * sqrt(2), 7], [r"$x$ 축까지 거리 $=\sqrt{y^2+z^2}=\sqrt{16+25}$"]),
    choice("16", r"구 $x^2+y^2+z^2-2x+4y-6z=2$ 의 반지름은?", 4, [2, 3, 4, 5, 6], [r"$(x-1)^2+(y+2)^2+(z-3)^2=2+1+4+9=16$", r"반지름 $4$"], check=sqrt(16)),
    choice("17", r"$\vec a=(1,\,2,\,2)$, $\vec b=(2,\,-1,\,2)$ 일 때 $\vec a\cdot\vec b$ 는?", a_.dot(b_), [0, 2, 4, 6, 8], [r"$2-2+4=4$"]),
    choice("18", r"(17)의 두 벡터가 이루는 각을 $\theta$ 라 할 때 $\cos\theta$ 는?", a_.dot(b_) / (a_.norm() * b_.norm()), [R(1, 9), R(2, 9), R(1, 3), R(4, 9), R(5, 9)], [r"$|\vec a|=|\vec b|=3$", r"$\cos\theta=\frac{4}{9}$"]),
    choice("19", r"$|\vec a|=2$, $|\vec b|=3$, $\vec a\cdot\vec b=-1$ 일 때 $|\vec a+2\vec b|^2$ 는?", 4 + 4 * (-1) + 4 * 9, [32, 34, 36, 38, 40], [r"$|\vec a|^2+4\vec a\cdot\vec b+4|\vec b|^2=4-4+36$"]),
    choice("20", r"점 $(1,\,1,\,1)$ 과 평면 $x-2y+2z+8=0$ 사이의 거리는?", 3, [1, 2, 3, 4, 5], [r"$\dfrac{|1-2+2+8|}{\sqrt{1+4+4}}=\dfrac93=3$"], check=abs(1 - 2 + 2 + 8) / n1.norm()),
]
assert on(y**2 - 4 * x, x=1, y=2) and on(x**2 / 2 - y**2 - 1, x=2, y=1)
unit("12", "2차 실전 모의 2 (선다형 20문항)", "실제 시험처럼 20문항 · 이차곡선 ~ 벡터",
     r"""<h3>실제 시험 분량 연습</h3><ul><li>2차 시험은 선다형 20문제(100점). 이 세트를 <b>40분</b> 안에.</li>
<li>정의 문제: 포물선(초점 거리 = 준선 거리), 타원(합 $2a$), 쌍곡선(차 $2a$).</li>
<li>접선 공식: $y_1y=2p(x+x_1)$, $\frac{x_1x}{a^2}\pm\frac{y_1y}{b^2}=1$.</li>
<li>공간: 삼수선, 정사영 $S\cos\theta$, 내분점, 구의 표준형, 점과 평면 거리.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g, 2)])

# ── 천재 교과서 문제 (scripts/geo_textbook.py) 를 대단원별로 앞에 끼워 넣기
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo_textbook import U as TB_UNITS
_all = {u["id"]: u for u in TB_UNITS + units}

# ───────────────────────────── 13 유형별 변형 드릴 (숫자만 바꿔 반복)
G13 = []
gA = []
for i, (pp, py) in enumerate([(1, 4), (2, 4), (3, 6), (1, 6), (4, 8)]):
    px = R(py**2, 4 * pp)
    assert on(y**2 - 4 * pp * x, x=px, y=py)
    gA.append(item(f"({i+1})", f"포물선 $y^2={4*pp}x$ 위의 점 $P({L(px)},\\,{py})$ 와 초점 $F$ 사이의 거리 $\\overline{{PF}}$", px + pp,
                   [f"$y^2=4px$ 에서 $p={pp}$, 초점 $({pp},0)$, 준선 $x=-{pp}$", f"$\\overline{{PF}}$ = 준선까지 거리 $={L(px)}+{pp}={L(px + pp)}$"]))
G13.append(group("[유형 A] 포물선의 정의 — 값을 구하시오.", gA, 1))
gB = []
for i, (a_, b_) in enumerate([(5, 4), (5, 3), (13, 5), (10, 6), (10, 8)]):
    c_ = sqrt(a_**2 - b_**2)
    gB.append(item(f"({i+1})", f"타원 $\\dfrac{{x^2}}{{{a_**2}}}+\\dfrac{{y^2}}{{{b_**2}}}=1$ 의 장축의 길이와 두 초점 사이의 거리의 합", 2 * a_ + 2 * c_,
                   [f"$a={a_},\\ b={b_}$, $c^2=a^2-b^2={a_**2 - b_**2}$ → $c={L(c_)}$", f"$2a+2c={2*a_}+{L(2*c_)}={L(2*a_ + 2*c_)}$"]))
G13.append(group("[유형 B] 타원 — 값을 구하시오.", gB, 1))
gC = []
for i, (a_, b_) in enumerate([(3, 4), (4, 3), (6, 8), (5, 12), (12, 5)]):
    c_ = sqrt(a_**2 + b_**2)
    gC.append(item(f"({i+1})", f"쌍곡선 $\\dfrac{{x^2}}{{{a_**2}}}-\\dfrac{{y^2}}{{{b_**2}}}=1$ 위의 점 $P$ 와 두 초점 $F,F'$ 에 대하여 $|\\overline{{PF}}-\\overline{{PF'}}|+\\overline{{FF'}}$", 2 * a_ + 2 * c_,
                   [f"$|\\overline{{PF}}-\\overline{{PF'}}|=2a={2*a_}$", f"$c^2=a^2+b^2={a_**2 + b_**2}$ → $\\overline{{FF'}}=2c={L(2*c_)}$", f"합 ${L(2*a_ + 2*c_)}$"]))
G13.append(group("[유형 C] 쌍곡선 — 값을 구하시오.", gC, 1))
gD = []
for i, (u, v) in enumerate([((1, 2, 3), (2, -1, 1)), ((3, 0, -2), (1, 4, 2)), ((2, 2, 1), (-1, 3, 4)), ((-1, 1, 2), (3, 2, -1)), ((4, -2, 1), (1, 1, 3))]):
    U, V = Matrix(u), Matrix(v)
    gD.append(item(f"({i+1})", f"$\\vec a=({u[0]},{u[1]},{u[2]}),\\ \\vec b=({v[0]},{v[1]},{v[2]})$ 일 때 $\\vec a\\cdot\\vec b$", U.dot(V),
                   [f"성분끼리 곱해서 더하기: ${u[0]}\\cdot({v[0]})+{u[1]}\\cdot({v[1]})+{u[2]}\\cdot({v[2]})={U.dot(V)}$"]))
G13.append(group("[유형 D] 내적 (성분) — 값을 구하시오.", gD, 1))
gE = []
for i, (p_, q_, ang, cs) in enumerate([(2, 3, "60^\\circ", R(1, 2)), (3, 4, "60^\\circ", R(1, 2)), (1, 2, "120^\\circ", R(-1, 2)), (4, 2, "120^\\circ", R(-1, 2)), (3, 5, "60^\\circ", R(1, 2))]):
    val = p_**2 + q_**2 + 2 * p_ * q_ * cs
    gE.append(item(f"({i+1})", f"$|\\vec a|={p_},\\ |\\vec b|={q_}$ 이고 두 벡터가 이루는 각의 크기가 ${ang}$ 일 때 $|\\vec a+\\vec b|^2$", val,
                   [f"$\\vec a\\cdot\\vec b={p_}\\cdot{q_}\\cdot({L(cs)})={L(p_*q_*cs)}$", f"$|\\vec a+\\vec b|^2=|\\vec a|^2+2\\vec a\\cdot\\vec b+|\\vec b|^2={p_**2}+{L(2*p_*q_*cs)}+{q_**2}={L(val)}$"]))
G13.append(group("[유형 E] 벡터의 크기와 내적 — 값을 구하시오.", gE, 2))
gF = []
for i, (A, B, mm, nn) in enumerate([((1, 2, 3), (4, 5, 6), 1, 2), ((0, -3, 2), (6, 3, -4), 2, 1), ((2, 1, -1), (-4, 7, 5), 1, 1), ((-1, 4, 0), (5, -2, 9), 2, 1), ((3, 3, 3), (-3, 9, 0), 1, 2)]):
    A_, B_ = Matrix(A), Matrix(B)
    P = (nn * A_ + mm * B_) / (mm + nn)
    gF.append(item(f"({i+1})", f"두 점 $A({A[0]},{A[1]},{A[2]}),\\ B({B[0]},{B[1]},{B[2]})$ 에 대하여 선분 $AB$ 를 ${mm}:{nn}$ {'으로' if nn in (3, 6) else '로'} 내분하는 점의 좌표를 $(a,b,c)$ 라 할 때 $a+b+c$", sum(P),
                   [f"내분점 $=\\dfrac{{{nn}A+{mm}B}}{{{mm+nn}}}=({L(P[0])},{L(P[1])},{L(P[2])})$", f"합 ${L(sum(P))}$"]))
G13.append(group("[유형 F] 공간좌표 내분점 — 값을 구하시오.", gF, 1))
gG = []
for i, (c, r2) in enumerate([((1, -2, 3), 9), ((2, 0, -1), 16), ((-3, 1, 2), 4), ((0, 4, -2), 25), ((1, 1, 1), 12)]):
    eq = sum((v - cc)**2 for v, cc in zip((x, y, z), c)) - r2
    from sympy import expand as _ex
    E = _ex(eq)
    gG.append(item(f"({i+1})", f"구 ${L(E)}=0$ 의 반지름의 길이를 $r$ 라 할 때 $r^2$", r2,
                   [f"완전제곱식: $(x-{c[0]})^2+(y-{c[1]})^2+(z-{c[2]})^2={r2}$".replace("--", "+"), f"중심 $({c[0]},{c[1]},{c[2]})$, $r^2={r2}$"]))
G13.append(group("[유형 G] 구의 방정식 — 값을 구하시오.", gG, 2))
unit("13", "유형별 변형 드릴 (35문항)", "같은 유형 숫자만 바꿔 5번씩 · 이차곡선 ~ 벡터",
     r"""<h3>유형 7개 × 5문항</h3><ul><li>A 포물선 정의 · B 타원 $c^2=a^2-b^2$ · C 쌍곡선 $c^2=a^2+b^2$ · D 내적 성분 · E $|\vec a+\vec b|^2$ · F 내분점 · G 구의 방정식.</li>
<li>한 유형에서 3개 이상 틀리면 그 단원 개념으로 돌아가기.</li></ul>""", G13)
_all["13"] = units.pop()

# ───────────────────────────── 14 유형별 변형 드릴 2
G14 = []
gA = []
for i, (u, v) in enumerate([((2, 1, -1), (1, None, 4)), ((3, -2, 1), (2, None, -4)), ((1, 4, 2), (-2, None, 3)), ((2, 2, 2), (5, None, -1)), ((4, 1, -3), (1, None, 2))]):
    kk = symbols("kk")
    vv = (v[0], kk, v[2])
    sol = solve(sum(a_ * b_ for a_, b_ in zip(u, vv)), kk)[0]
    gA.append(item(f"({i+1})", f"두 벡터 $\\vec a=({u[0]},{u[1]},{u[2]}),\\ \\vec b=({v[0]},k,{v[2]})$ 가 서로 수직일 때 $k$", sol,
                   [r"수직 ⇔ $\vec a\cdot\vec b=0$", f"${u[0]}\\cdot{v[0]}+{u[1]}k+({u[2]})({v[2]})=0$ → $k={L(sol)}$"]))
G14.append(group("[유형 A] 수직 조건 — 값을 구하시오.", gA, 1))
gB = []
for i, (u, p_) in enumerate([((1, 2, 3), 2), ((2, -1, 4), 3), ((3, 1, -2), -2), ((1, -3, 2), 4), ((2, 2, -1), -3)]):
    # (u0*p_, m, n) parallel → m = u1*p_, n = u2*p_ → m+n
    mm, nn = u[1] * p_, u[2] * p_
    gB.append(item(f"({i+1})", f"두 벡터 $({u[0]},{u[1]},{u[2]})$ 와 $({u[0]*p_},m,n)$ 이 서로 평행할 때 $m+n$", mm + nn,
                   [f"평행 ⇔ 한 벡터가 다른 벡터의 실수배: $x$ 성분 비 ${u[0]*p_}\\div{u[0]}={p_}$", f"$m={mm},\\ n={nn}$ → $m+n={mm + nn}$"]))
G14.append(group("[유형 B] 평행 조건 — 값을 구하시오.", gB, 1))
gC = []
for i, (S, ang, cs) in enumerate([(10, "60^\\circ", R(1, 2)), (12, "60^\\circ", R(1, 2)), (8, "60^\\circ", R(1, 2)), (18, "60^\\circ", R(1, 2)), (6, "0^\\circ", 1)]):
    gC.append(item(f"({i+1})", f"넓이가 ${S}$ 인 도형이 평면 $\\alpha$ 와 이루는 각의 크기가 ${ang}$ 일 때, 이 도형의 평면 $\\alpha$ 위로의 정사영의 넓이", S * cs,
                   [r"정사영 넓이 $S'=S\cos\theta$", f"${S}\\times{L(cs)}={L(S * cs)}$"]))
G14.append(group("[유형 C] 정사영의 넓이 — 값을 구하시오.", gC, 1))
gD = []
for i, (L_, th, cs) in enumerate([(6, "60^\\circ", R(1, 2)), (10, "60^\\circ", R(1, 2)), (4, "60^\\circ", R(1, 2)), (8, "90^\\circ", 0), (7, "0^\\circ", 1)]):
    gD.append(item(f"({i+1})", f"길이가 ${L_}$ 인 선분이 평면과 이루는 각의 크기가 ${th}$ 일 때, 평면 위로의 정사영의 길이", L_ * cs,
                   [r"정사영 길이 $l'=l\cos\theta$", f"${L_}\\times{L(cs)}={L(L_ * cs)}$"]))
G14.append(group("[유형 D] 정사영의 길이 — 값을 구하시오.", gD, 1))
gE = []
for i, (A, B) in enumerate([((1, 2, 2), (4, 6, 14)), ((0, 0, 0), (2, 3, 6)), ((1, -1, 3), (3, 1, 4)), ((2, 5, -1), (6, 5, 2)), ((-1, 0, 2), (1, 6, 5))]):
    d2 = sum((b_ - a_)**2 for a_, b_ in zip(A, B))
    d = sqrt(d2)
    gE.append(item(f"({i+1})", f"두 점 $A({A[0]},{A[1]},{A[2]}),\\ B({B[0]},{B[1]},{B[2]})$ 사이의 거리" if d.is_Integer else f"두 점 $A({A[0]},{A[1]},{A[2]}),\\ B({B[0]},{B[1]},{B[2]})$ 사이의 거리의 제곱", d if d.is_Integer else d2,
                   [r"$\overline{AB}=\sqrt{(x_2-x_1)^2+(y_2-y_1)^2+(z_2-z_1)^2}$", f"제곱합 $={d2}$" + (f" → $\\sqrt{{{d2}}}={L(d)}$" if d.is_Integer else "")]))
G14.append(group("[유형 E] 공간에서 두 점 사이의 거리 — 값을 구하시오.", gE, 1))
unit("14", "유형별 변형 드릴 2 (25문항)", "수직 · 평행 · 정사영 · 두 점 사이 거리",
     r"""<h3>유형 5개 × 5문항</h3><ul><li>A 수직 $\vec a\cdot\vec b=0$ · B 평행 $\vec b=t\vec a$ · C 정사영 넓이 $S\cos\theta$ · D 정사영 길이 $l\cos\theta$ · E 공간 두 점 거리.</li></ul>""", G14)
_all["14"] = units.pop()

# ───────────────────────────── 15 이차곡선 접선 · 초점 심화 드릴
G15 = []
gA = []
for i, (pp, y1) in enumerate([(1, 2), (2, 4), (1, 4), (3, 6), (2, -4)]):
    x1 = R(y1**2, 4 * pp)
    yint = R(2 * pp * x1, y1)
    T = y1 * y - 2 * pp * (x + x1)
    assert on(T, x=x1, y=y1) and on(T, x=0, y=yint)
    gA.append(item(f"({i+1})", f"포물선 $y^2={4*pp}x$ 위의 점 $({L(x1)},\\,{y1})$ 에서의 접선의 $y$ 절편", yint,
                   [r"$y^2=4px$ 위 $(x_1,y_1)$ 접선: $y_1y=2p(x+x_1)$", f"${y1}y={2*pp}(x+{L(x1)})$, $x=0$ → $y={L(yint)}$"]))
G15.append(group("[유형 A] 포물선 위의 점에서 접선 — 값을 구하시오.", gA, 2))
gB = []
for i, (a2, b2, x1, y1) in enumerate([(4, 3, 1, R(3, 2)), (8, 2, 2, 1), (9, 5, 2, R(5, 3)), (18, 9, 4, 1), (12, 4, 3, 1)]):
    assert R(x1**2, a2) + R(y1**2, b2) == 1
    xi, yi = R(a2, x1), b2 / R(y1)
    gB.append(item(f"({i+1})", f"타원 $\\dfrac{{x^2}}{{{a2}}}+\\dfrac{{y^2}}{{{b2}}}=1$ 위의 점 $({x1},\\,{L(y1)})$ 에서의 접선의 $x$ 절편과 $y$ 절편의 합", xi + yi,
                   [r"접선: $\frac{x_1x}{a^2}+\frac{y_1y}{b^2}=1$", f"$x$ 절편 $\\frac{{a^2}}{{x_1}}={L(xi)}$, $y$ 절편 $\\frac{{b^2}}{{y_1}}={L(yi)}$", f"합 ${L(xi + yi)}$"]))
G15.append(group("[유형 B] 타원 위의 점에서 접선 — 값을 구하시오.", gB, 2))
gC = []
for i, (pp, m_) in enumerate([(1, 1), (2, 1), (3, R(1, 2)), (4, 2), (2, R(1, 2))]):
    c_ = R(pp) / m_
    xs = solve((m_ * x + c_)**2 - 4 * pp * x, x)
    assert len(set(xs)) == 1
    gC.append(item(f"({i+1})", f"포물선 $y^2={4*pp}x$ 에 접하고 기울기가 ${L(m_)}$ 인 직선의 $y$ 절편", c_,
                   [r"기울기 $m$ 인 접선: $y=mx+\frac{p}{m}$", f"$p={pp}$ → $\\frac{{{pp}}}{{{L(m_)}}}={L(c_)}$", "판별식 $D=0$ 으로도 확인 가능"]))
G15.append(group("[유형 C] 기울기가 주어진 포물선의 접선 — 값을 구하시오.", gC, 2))
gD = []
for i, (a2, b2, m_) in enumerate([(4, 5, 1), (9, 7, 1), (16, 9, 1), (5, 4, 2), (8, 1, 1)]):
    c2 = a2 * m_**2 + b2
    xs = solve(b2 * x**2 + a2 * (m_ * x + sqrt(c2))**2 - a2 * b2, x)
    assert len(set(xs)) == 1
    gD.append(item(f"({i+1})", f"타원 $\\dfrac{{x^2}}{{{a2}}}+\\dfrac{{y^2}}{{{b2}}}=1$ 에 접하고 기울기가 ${m_}$ 인 직선의 $y$ 절편을 $k$ 라 할 때 $k^2$", c2,
                   [r"기울기 $m$ 인 접선: $y=mx\pm\sqrt{a^2m^2+b^2}$", f"$k^2={a2}\\cdot{m_**2}+{b2}={c2}$"]))
G15.append(group("[유형 D] 기울기가 주어진 타원의 접선 — 값을 구하시오.", gD, 2))
gE = []
for i, (a_, b_) in enumerate([(5, 3), (5, 4), (13, 12), (10, 8), (17, 15)]):
    c_ = sqrt(a_**2 - b_**2)
    gE.append(item(f"({i+1})", f"타원 $\\dfrac{{x^2}}{{{a_**2}}}+\\dfrac{{y^2}}{{{b_**2}}}=1$ 위의 점 $P$ 와 두 초점 $F,F'$ 로 만든 삼각형 $PFF'$ 의 둘레", 2 * a_ + 2 * c_,
                   [f"$\\overline{{PF}}+\\overline{{PF'}}=2a={2*a_}$", f"$c=\\sqrt{{{a_**2}-{b_**2}}}={L(c_)}$ → $\\overline{{FF'}}={L(2*c_)}$", f"둘레 ${L(2*a_ + 2*c_)}$"]))
G15.append(group("[유형 E] 타원의 정의 활용 — 값을 구하시오.", gE, 1))
unit("15", "이차곡선 접선 · 초점 심화 (25문항)", "점에서 접선 · 기울기 접선 · 초점 삼각형",
     r"""<h3>접선 공식</h3><ul><li>포물선 $y^2=4px$: 점 $(x_1,y_1)$ → $y_1y=2p(x+x_1)$ · 기울기 $m$ → $y=mx+\frac pm$</li>
<li>타원 $\frac{x^2}{a^2}+\frac{y^2}{b^2}=1$: 점 → $\frac{x_1x}{a^2}+\frac{y_1y}{b^2}=1$ · 기울기 $m$ → $y=mx\pm\sqrt{a^2m^2+b^2}$</li>
<li>쌍곡선: 점 → $\frac{x_1x}{a^2}-\frac{y_1y}{b^2}=1$ · 기울기 $m$ → $y=mx\pm\sqrt{a^2m^2-b^2}$</li></ul>""", G15)
_all["15"] = units.pop()

# ───────────────────────────── 16 쌍곡선 · 공간좌표 · 벡터 심화 드릴
G16 = []
gA = []
for i, (a_, b_) in enumerate([(3, 4), (4, 3), (5, 12), (6, 8), (8, 15)]):
    c_ = sqrt(a_**2 + b_**2)
    assert c_.is_Integer
    gA.append(item(f"({i+1})", f"쌍곡선 $\\dfrac{{x^2}}{{{a_**2}}}-\\dfrac{{y^2}}{{{b_**2}}}=1$ 의 두 초점 사이의 거리와 꼭짓점 사이의 거리의 합", 2 * c_ + 2 * a_,
                   [r"쌍곡선은 $c^2=a^2+b^2$ (타원과 부호가 반대)", f"$c=\\sqrt{{{a_**2}+{b_**2}}}={L(c_)}$ → 초점 사이 ${L(2*c_)}$", f"꼭짓점 사이 $2a={2*a_}$ → 합 ${L(2*c_ + 2*a_)}$"]))
G16.append(group("[유형 A] 쌍곡선의 초점과 꼭짓점 — 값을 구하시오.", gA, 1))
gB = []
for i, (a_, b_, pf) in enumerate([(3, 4, 10), (2, 3, 9), (4, 3, 12), (5, 12, 20), (1, 2, 7)]):
    other = pf + 2 * a_
    gB.append(item(f"({i+1})", f"쌍곡선 $\\dfrac{{x^2}}{{{a_**2}}}-\\dfrac{{y^2}}{{{b_**2}}}=1$ 의 두 초점을 $F,\\,F'$ 이라 하자. 오른쪽 가지 위의 점 $P$ 에 대하여 $\\overline{{PF}}={pf}$ ($F$ 는 오른쪽 초점) 일 때 $\\overline{{PF'}}$", other,
                   [r"쌍곡선의 정의: $|\overline{PF'}-\overline{PF}|=2a$", r"오른쪽 가지 위의 점은 왼쪽 초점 $F'$ 에서 더 멀어요 → $\overline{PF'}=\overline{PF}+2a$", f"${pf}+{2*a_}={other}$"]))
G16.append(group("[유형 B] 쌍곡선의 정의 — 값을 구하시오.", gB, 2))
gC = []
for i, (a2, b2, x1, y1) in enumerate([(4, 12, 4, 6), (1, 3, 2, 3), (9, 16, 5, R(16, 3)), (5, 4, 5, 4), (8, 4, 4, 2)]):
    assert simplify(R(x1**2, a2) - y1**2 / b2 - 1) == 0
    xi, yi = R(a2, x1), -b2 / y1
    T = x1 * x / a2 - y1 * y / b2 - 1
    assert on(T, x=xi, y=0) and on(T, x=0, y=yi)
    v = simplify(xi * yi)
    gC.append(item(f"({i+1})", f"쌍곡선 $\\dfrac{{x^2}}{{{a2}}}-\\dfrac{{y^2}}{{{b2}}}=1$ 위의 점 $({x1},\\,{L(y1)})$ 에서의 접선의 $x$ 절편과 $y$ 절편의 곱", v,
                   [r"접선: $\frac{x_1x}{a^2}-\frac{y_1y}{b^2}=1$", f"$x$ 절편 $\\frac{{a^2}}{{x_1}}={L(xi)}$, $y$ 절편 $-\\frac{{b^2}}{{y_1}}={L(simplify(yi))}$", f"곱 ${L(v)}$"]))
G16.append(group("[유형 C] 쌍곡선 위의 점에서 접선 — 값을 구하시오.", gC, 2))
gD = []
for i, (A, B, mm, nn) in enumerate([((1, 2, 3), (7, -4, 9), 1, 2), ((-2, 0, 5), (6, 8, -3), 3, 1), ((0, 3, -1), (5, -2, 9), 2, 3), ((4, 4, 4), (-2, 1, 7), 1, 1), ((1, -1, 2), (9, 7, -6), 3, 5)]):
    P = [R(mm * b + nn * a, mm + nn) for a, b in zip(A, B)]
    v = sum(P)
    gD.append(item(f"({i+1})", "두 점 $A(" + ",\\,".join(map(str, A)) + ")$, $B(" + ",\\,".join(map(str, B)) + f")$ 에 대하여 선분 $AB$ 를 ${mm}:{nn}$ {'으로' if nn in (3, 6) else '로'} 내분하는 점의 좌표를 $(a,\\,b,\\,c)$ 라 할 때 $a+b+c$", v,
                   [r"내분점 $\left(\frac{mx_2+nx_1}{m+n},\ \frac{my_2+ny_1}{m+n},\ \frac{mz_2+nz_1}{m+n}\right)$", f"$({L(P[0])},\\,{L(P[1])},\\,{L(P[2])})$", f"합 ${L(v)}$"]))
G16.append(group("[유형 D] 공간좌표의 내분점 — 값을 구하시오.", gD, 1))
gE = []
for i, (cx, cy, cz, r2) in enumerate([(1, -2, 3, 25), (2, 2, -4, 41), (-3, 1, 2, 13), (0, 4, -5, 34), (3, -1, 1, 10)]):
    # x^2+y^2+z^2 + px + qy + rz + d = 0
    pq = (-2 * cx, -2 * cy, -2 * cz); d = cx**2 + cy**2 + cz**2 - r2
    expr = x**2 + y**2 + z**2 + pq[0] * x + pq[1] * y + pq[2] * z + d
    assert simplify(expr - ((x - cx)**2 + (y - cy)**2 + (z - cz)**2 - r2)) == 0
    k_ = r2 - cz**2
    assert k_ > 0
    gE.append(item(f"({i+1})", f"구 ${L(expr)}=0$ 과 $xy$ 평면이 만나서 생기는 원의 넓이가 $k\\pi$ 일 때 $k$", k_,
                   [r"완전제곱식으로 중심과 반지름 구하기", f"$(x{-cx:+d})^2+(y{-cy:+d})^2+(z{-cz:+d})^2={r2}$ → 중심 $({cx},\\,{cy},\\,{cz})$, $r^2={r2}$",
                    f"$xy$ 평면($z=0$) 까지 거리 $|{cz}|$ → 원의 반지름$^2={r2}-{cz**2}={k_}$"]))
G16.append(group("[유형 E] 구와 좌표평면이 만나는 원 — 값을 구하시오.", gE, 3))
gF = []
for i, (na, nb, nab) in enumerate([(3, 4, sqrt(37)), (2, 3, sqrt(7)), (5, 3, 7), (4, 4, 4), (2, 2 * sqrt(2), 2 * sqrt(5))]):
    dot = simplify((nab**2 - na**2 - nb**2) / 2)
    v = simplify((na**2 + nb**2 - 2 * dot))   # |a-b|^2
    gF.append(item(f"({i+1})", f"$|\\vec a|={L(na)}$, $|\\vec b|={L(nb)}$, $|\\vec a+\\vec b|={L(nab)}$ 일 때 $|\\vec a-\\vec b|^2$", v,
                   [r"$|\vec a+\vec b|^2=|\vec a|^2+2\vec a\cdot\vec b+|\vec b|^2$", f"${L(nab**2)}={L(na**2)}+2\\vec a\\cdot\\vec b+{L(nb**2)}$ → $\\vec a\\cdot\\vec b={L(dot)}$",
                    f"$|\\vec a-\\vec b|^2={L(na**2)}+{L(nb**2)}-2({L(dot)})={L(v)}$"]))
G16.append(group("[유형 F] 벡터 크기와 내적 — 값을 구하시오.", gF, 3))
unit("16", "쌍곡선 · 공간좌표 · 벡터 심화 드릴 (30문항)", "쌍곡선 정의 · 접선 · 내분점 · 구와 평면 · 벡터 크기",
     r"""<h3>유형 6개 × 5문항</h3><ul><li>A 쌍곡선 $c^2=a^2+b^2$ · B 정의 $|\overline{PF}-\overline{PF'}|=2a$ · C 접선 $\frac{x_1x}{a^2}-\frac{y_1y}{b^2}=1$</li>
<li>D 공간 내분점 · E 구와 $xy$ 평면: (반지름)$^2-$(중심의 $z$ 좌표)$^2$ · F $|\vec a\pm\vec b|^2=|\vec a|^2\pm2\vec a\cdot\vec b+|\vec b|^2$</li></ul>""", G16)
_all["16"] = units.pop()

# ───────────────────────────── 17 공간벡터 · 공간좌표 심화 드릴 2
G17 = []
P3 = lambda v: "(" + ",\\,".join(L(c) for c in v) + ")"
gA = []
for i, (u, w) in enumerate([((1, 2, 2), (2, 2, 1)), ((2, 3, 6), (6, 2, 3)), ((1, 2, 2), (0, 3, 4)), ((2, 1, 2), (3, 0, 4)), ((1, 4, 8), (4, 4, 7))]):
    U, W = Matrix(u), Matrix(w)
    c = U.dot(W) / (U.norm() * W.norm())
    assert nsimplify(c).is_Rational
    gA.append(item(f"({i+1})", f"두 벡터 $\\vec a={P3(u)}$, $\\vec b={P3(w)}$ 가 이루는 각의 크기를 $\\theta$ 라 할 때 $\\cos\\theta$", c,
                   [r"$\cos\theta=\dfrac{\vec a\cdot\vec b}{|\vec a||\vec b|}$", f"$\\vec a\\cdot\\vec b={U.dot(W)}$, $|\\vec a|={L(U.norm())}$, $|\\vec b|={L(W.norm())}$", f"$\\cos\\theta={L(c)}$"]))
G17.append(group("[유형 A] 두 공간벡터가 이루는 각 — 값을 구하시오.", gA, 1))
gB = []
for i, (p_, q_, r_, s_) in enumerate([(1, 2, 3, -1), (2, 1, 4, 3), (3, -2, 2, 1), (1, 3, 6, -1), (2, 2, 5, 3)]):
    kv = solve(p_ * r_ + k * s_ + q_ * k, k)[0]
    gB.append(item(f"({i+1})", f"두 벡터 $\\vec a=({p_},\\,k,\\,{q_})$, $\\vec b=({r_},\\,{s_},\\,k)$ 가 서로 수직일 때 실수 $k$ 의 값", kv,
                   [r"수직 ⇔ $\vec a\cdot\vec b=0$", f"${p_ * r_}+{s_}k+{q_}k=0$", f"$k={L(kv)}$"]))
G17.append(group("[유형 B] 수직 조건 — 값을 구하시오.", gB, 1))
gC = []
for i, (A, B, C) in enumerate([((1, 2, 3), (4, -1, 0), (1, 5, 6)), ((0, 0, 6), (3, 3, 0), (6, -3, 3)), ((2, -1, 4), (-1, 5, 2), (5, 2, -3)), ((1, 1, 1), (4, 7, -2), (-2, 1, 4)), ((-3, 2, 5), (6, -4, 1), (0, 5, 3))]):
    Gc = [R(a1 + b1 + c1, 3) for a1, b1, c1 in zip(A, B, C)]
    gC.append(item(f"({i+1})", f"세 점 $A{P3(A)}$, $B{P3(B)}$, $C{P3(C)}$ 를 꼭짓점으로 하는 삼각형의 무게중심의 좌표를 $(a,\\,b,\\,c)$ 라 할 때 $a+b+c$", sum(Gc),
                   [r"무게중심 = 세 꼭짓점 좌표의 평균", f"$G={P3(Gc)}$", f"합 ${L(sum(Gc))}$"]))
G17.append(group("[유형 C] 삼각형의 무게중심 — 값을 구하시오.", gC, 1))
gD = []
for i, (A, B) in enumerate([((1, 2, 3), (5, 6, 1)), ((-2, 0, 4), (4, 2, -2)), ((0, 3, -1), (6, -1, 3)), ((3, 3, 3), (-1, 1, 7)), ((2, -4, 0), (0, 2, 6))]):
    r2 = sum((a1 - b1)**2 for a1, b1 in zip(A, B)) / R(4)
    ctr = [R(a1 + b1, 2) for a1, b1 in zip(A, B)]
    gD.append(item(f"({i+1})", f"두 점 $A{P3(A)}$, $B{P3(B)}$ 를 지름의 양 끝으로 하는 구의 반지름을 $r$ 라 할 때 $r^2$", r2,
                   [r"중심 = 선분 $AB$ 의 중점, 반지름 = $\frac12\overline{AB}$", f"중심 ${P3(ctr)}$", f"$\\overline{{AB}}^2={L(4 * r2)}$ → $r^2={L(r2)}$"]))
G17.append(group("[유형 D] 지름의 양 끝이 주어진 구 — 값을 구하시오.", gD, 2))
gE = []
for i, (u, w) in enumerate([((3, 4, 0), (1, 0, 0)), ((1, 2, 2), (0, 1, 1)), ((2, 2, 1), (1, 1, 0)), ((4, 0, 3), (1, 1, 1)), ((1, 3, 2), (2, 0, 1))]):
    U, W = Matrix(u), Matrix(w)
    tt = symbols("tt", real=True)
    expr = expand((U + tt * W).dot(U + tt * W))
    t0 = solve(diff(expr, tt), tt)[0]
    mn = expr.subs(tt, t0)
    chk_ = U.dot(U) - U.dot(W)**2 / W.dot(W)
    assert simplify(mn - chk_) == 0
    gE.append(item(f"({i+1})", f"$\\vec a={P3(u)}$, $\\vec b={P3(w)}$ 일 때, 실수 $t$ 에 대하여 $|\\vec a+t\\vec b|^2$ 의 최솟값", mn,
                   [r"$|\vec a+t\vec b|^2=|\vec b|^2t^2+2(\vec a\cdot\vec b)t+|\vec a|^2$ — $t$ 에 대한 이차식", f"$={L(expr)}$", f"$t={L(t0)}$ 에서 최솟값 ${L(mn)}$", r"(최소일 때 $\vec a+t\vec b\perp\vec b$)"]))
G17.append(group("[유형 E] 벡터 크기의 최솟값 — 값을 구하시오.", gE, 3))
gF = []
for i, (A, B) in enumerate([((1, 1, 0), (4, 5, 7)), ((0, 2, 3), (5, 14, -1)), ((2, -1, 1), (8, 7, 4)), ((-3, 0, 2), (5, 15, 9)), ((1, 2, 3), (13, 7, 0))]):
    l2 = (B[0] - A[0])**2 + (B[1] - A[1])**2
    l = sqrt(l2)
    assert l.is_Integer
    gF.append(item(f"({i+1})", f"두 점 $A{P3(A)}$, $B{P3(B)}$ 에 대하여 선분 $AB$ 의 $xy$ 평면 위로의 정사영의 길이", l,
                   [r"$xy$ 평면 위로의 정사영 → $z$ 좌표만 $0$ 으로: $A'$, $B'$", f"$\\sqrt{{{B[0] - A[0]}^2+{B[1] - A[1]}^2}}={L(l)}$"]))
G17.append(group("[유형 F] 선분의 정사영 길이 — 값을 구하시오.", gF, 1))
unit("17", "공간벡터 · 공간좌표 심화 드릴 2 (30문항)", "사잇각 · 수직 · 무게중심 · 구 · 크기 최솟값 · 정사영 길이",
     r"""<h3>유형 6개 × 5문항</h3><ul><li>A $\cos\theta=\frac{\vec a\cdot\vec b}{|\vec a||\vec b|}$ · B 수직 ⇔ 내적 $0$ · C 무게중심 = 평균</li>
<li>D 지름 양 끝 → 중심 = 중점, $r=\frac12\overline{AB}$ · E $|\vec a+t\vec b|^2$ 는 $t$ 의 이차식 (최소일 때 $\perp\vec b$) · F 정사영 = $z$ 좌표 지우기</li></ul>""", G17)
_all["17"] = units.pop()

# ───────────────────────────── 18 서답형 대비 (풀이 과정 쓰기 18문항)
G18 = []
s18 = []
# 1 포물선 정의
xp = solve(Eq(x + 2, 6), x)[0]
s18.append(item("서답 1", r"포물선 $y^2=8x$ 의 초점을 $\mathrm F$ 라 하자. 포물선 위의 점 $\mathrm P(a,\,b)$ 에 대하여 $\overline{\mathrm{PF}}=6$ 일 때, $b^2$ 의 값을 구하시오.", 8 * xp,
                [r"$y^2=4px$, $p=2$ → 초점 $(2,0)$, 준선 $x=-2$", r"포물선의 정의: $\overline{\mathrm{PF}}=$ (준선까지 거리) $=a+2=6$ → $a=4$", r"$b^2=8\times4=32$"], check=32))
# 2 타원 곱 최대
s18.append(item("서답 2", r"타원 $\dfrac{x^2}{25}+\dfrac{y^2}{9}=1$ 의 두 초점을 $\mathrm F$, $\mathrm F'$ 이라 할 때, 타원 위의 점 $\mathrm P$ 에 대하여 $\overline{\mathrm{PF}}\times\overline{\mathrm{PF'}}$ 의 최댓값을 구하시오.", 25,
                [r"타원의 정의: $\overline{\mathrm{PF}}+\overline{\mathrm{PF'}}=2a=10$", r"산술·기하 평균: $\overline{\mathrm{PF}}\cdot\overline{\mathrm{PF'}}\le\left(\frac{10}{2}\right)^2=25$", r"등호: $\overline{\mathrm{PF}}=\overline{\mathrm{PF'}}=5$ (단축의 끝점)"]))
# 3 타원 둘레
c3 = sqrt(25 - 16)
s18.append(item("서답 3", r"타원 $\dfrac{x^2}{25}+\dfrac{y^2}{16}=1$ 의 두 초점을 $\mathrm F$, $\mathrm F'$ 이라 하자. 타원 위의 점 $\mathrm P$ 에 대하여 삼각형 $\mathrm{PFF'}$ 의 둘레의 길이를 구하시오.", 10 + 2 * c3,
                [r"$\overline{\mathrm{PF}}+\overline{\mathrm{PF'}}=2a=10$", r"$c^2=a^2-b^2=9$ → $\overline{\mathrm{FF'}}=2c=6$", r"둘레 $=10+6=16$"], check=16))
# 4 쌍곡선 정의
s18.append(item("서답 4", r"쌍곡선 $\dfrac{x^2}{9}-\dfrac{y^2}{16}=1$ 의 두 초점 $\mathrm F(5,\,0)$, $\mathrm F'(-5,\,0)$ 에 대하여, 제1사분면 위의 점 $\mathrm P$ 가 $\overline{\mathrm{PF}}=4$ 를 만족시킬 때 $\overline{\mathrm{PF'}}$ 의 값을 구하시오.", 10,
                [r"$c^2=9+16=25$ → 초점 $(\pm5,0)$ ✔", r"오른쪽 가지 위의 점: $\overline{\mathrm{PF'}}-\overline{\mathrm{PF}}=2a=6$", r"$\overline{\mathrm{PF'}}=4+6=10$"]))
# 5 타원 기울기 접선
a5, b5, m5 = 2, 1, 1
n5 = a5**2 * m5**2 + b5**2
s18.append(item("서답 5", r"타원 $\dfrac{x^2}{4}+y^2=1$ 에 접하고 기울기가 $1$ 인 두 직선의 $y$ 절편을 $p$, $q$ 라 할 때, $(p-q)^2$ 의 값을 구하시오.", 4 * n5,
                [r"기울기 $m$ 인 접선: $y=mx\pm\sqrt{a^2m^2+b^2}$", r"$\sqrt{4\cdot1+1}=\sqrt5$ → $y=x\pm\sqrt5$", r"$(p-q)^2=(2\sqrt5)^2=20$"], check=20))
# 6 쌍곡선 접점 접선
assert R(9, 4) - R(25, 4) / 5 == 1
tl = solve(Eq(3 * x / 4 - R(5, 2) * y / 5, 1), y)[0]
xi = solve(tl, x)[0]
s18.append(item("서답 6", r"쌍곡선 $\dfrac{x^2}{4}-\dfrac{y^2}{5}=1$ 위의 점 $\left(3,\,\frac52\right)$ 에서의 접선의 $x$ 절편을 구하시오.", xi,
                [r"접점 $(x_1,y_1)$: $\dfrac{x_1x}{a^2}-\dfrac{y_1y}{b^2}=1$", r"$\dfrac{3x}{4}-\dfrac{y}{2}=1$", r"$y=0$ → $x=\frac43$"], check=R(4, 3)))
# 7 포물선 초점 현
xs7 = solve((x - 1)**2 - 4 * x, x)
s18.append(item("서답 7", r"포물선 $y^2=4x$ 의 초점을 지나고 기울기가 $1$ 인 직선이 포물선과 만나는 두 점을 $\mathrm A$, $\mathrm B$ 라 할 때, 선분 $\mathrm{AB}$ 의 길이를 구하시오.", sum(xs7) + 2,
                [r"초점 $(1,0)$, 준선 $x=-1$ · 직선 $y=x-1$", r"$(x-1)^2=4x$ → $x^2-6x+1=0$ → $x_1+x_2=6$", r"정의: $\overline{\mathrm{AF}}+\overline{\mathrm{BF}}=(x_1+1)+(x_2+1)=8$"], check=8))
G18.append(group("이차곡선 — 풀이 과정을 쓰고 답을 구하시오.", s18, 3))
s18b = []
# 8 최단 거리 (대칭)
A8, B8 = Matrix([1, 2, 3]), Matrix([4, -2, 3])
Bp = Matrix([4, -2, -3])
s18b.append(item("서답 8", r"두 점 $\mathrm A(1,\,2,\,3)$, $\mathrm B(4,\,-2,\,3)$ 과 $xy$ 평면 위의 점 $\mathrm P$ 에 대하여 $\overline{\mathrm{AP}}+\overline{\mathrm{PB}}$ 의 최솟값을 $d$ 라 할 때, $d^2$ 의 값을 구하시오.", (A8 - Bp).dot(A8 - Bp),
                [r"$\mathrm B$ 를 $xy$ 평면에 대칭: $\mathrm B'(4,\,-2,\,-3)$", r"$\overline{\mathrm{AP}}+\overline{\mathrm{PB}}=\overline{\mathrm{AP}}+\overline{\mathrm{PB'}}\ge\overline{\mathrm{AB'}}$", r"$\overline{\mathrm{AB'}}^2=3^2+4^2+6^2=61$"], check=61))
# 9 구와 평면 단면
r9 = 1 + 4 + 9 - 5
s18b.append(item("서답 9", r"구 $x^2+y^2+z^2-2x+4y-6z+5=0$ 을 평면 $z=1$ 로 자른 단면의 넓이가 $k\pi$ 일 때, $k$ 의 값을 구하시오.", r9 - (3 - 1)**2,
                [r"$(x-1)^2+(y+2)^2+(z-3)^2=9$ → 중심 $(1,-2,3)$, 반지름 $3$", r"중심에서 평면 $z=1$ 까지 거리 $2$", r"단면 반지름$^2=9-4=5$ → $k=5$"], check=5))
# 10 xy평면 접하는 구와 yz평면
s18b.append(item("서답 10", r"중심이 $(2,\,3,\,4)$ 이고 $xy$ 평면에 접하는 구가 $yz$ 평면과 만나서 생기는 원의 넓이가 $k\pi$ 일 때, $k$ 의 값을 구하시오.", 4**2 - 2**2,
                [r"$xy$ 평면에 접함 → 반지름 $=|z|=4$", r"중심에서 $yz$ 평면까지 거리 $=|x|=2$", r"원의 반지름$^2=16-4=12$"], check=12))
# 11 내분점
A11, B11 = Matrix([1, 3, -2]), Matrix([4, 0, 7])
P11 = (2 * A11 + 1 * B11) / 3
s18b.append(item("서답 11", r"두 점 $\mathrm A(1,\,3,\,-2)$, $\mathrm B(4,\,0,\,7)$ 에 대하여 선분 $\mathrm{AB}$ 를 $1:2$ 로 내분하는 점의 좌표를 $(a,\,b,\,c)$ 라 할 때, $a+b+c$ 의 값을 구하시오.", sum(P11),
                [r"내분점 $=\dfrac{1\cdot\mathrm B+2\cdot\mathrm A}{3}$", r"$\left(\frac{4+2}{3},\,\frac{0+6}{3},\,\frac{7-4}{3}\right)=(2,\,2,\,1)$", r"합 $5$"], check=5))
# 12 정사영 넓이
s18b.append(item("서답 12", r"평면 $\alpha$ 위의 도형을 평면 $\beta$ 위로 정사영한 도형의 넓이가 $6$ 이다. 두 평면이 이루는 각의 크기가 $60^\circ$ 일 때, 처음 도형의 넓이를 구하시오.", 12,
                [r"정사영 넓이 $S'=S\cos\theta$", r"$6=S\cdot\frac12$", r"$S=12$"]))
# 13 삼수선
s18b.append(item("서답 13", r"평면 $\alpha$ 밖의 점 $\mathrm P$ 에서 $\alpha$ 에 내린 수선의 발을 $\mathrm H$, $\mathrm H$ 에서 $\alpha$ 위의 직선 $l$ 에 내린 수선의 발을 $\mathrm Q$ 라 하자. $\overline{\mathrm{PH}}=4$, $\overline{\mathrm{HQ}}=3$ 일 때, 점 $\mathrm P$ 와 직선 $l$ 사이의 거리를 구하시오.", 5,
                [r"삼수선 정리: $\overline{\mathrm{PH}}\perp\alpha$, $\overline{\mathrm{HQ}}\perp l$ 이면 $\overline{\mathrm{PQ}}\perp l$", r"따라서 거리 $=\overline{\mathrm{PQ}}$", r"$\triangle\mathrm{PHQ}$ 는 직각삼각형 → $\sqrt{16+9}=5$"]))
G18.append(group("공간도형과 공간좌표 — 풀이 과정을 쓰고 답을 구하시오.", s18b, 3))
s18c = []
# 14 내적 → 크기
ab = R(19 - 4 - 9, 2)
s18c.append(item("서답 14", r"$|\vec a|=2$, $|\vec b|=3$, $|\vec a+\vec b|=\sqrt{19}$ 일 때, $|2\vec a-\vec b|^2$ 의 값을 구하시오.", 4 * 4 - 4 * ab + 9,
                [r"$|\vec a+\vec b|^2=4+2\vec a\cdot\vec b+9=19$ → $\vec a\cdot\vec b=3$", r"$|2\vec a-\vec b|^2=4|\vec a|^2-4\vec a\cdot\vec b+|\vec b|^2$", r"$=16-12+9=13$"], check=13))
# 15 정사영 길이 (벡터)
a15, b15 = Matrix([1, 2, 2]), Matrix([3, 0, 4])
pl = a15.dot(b15) / b15.norm()
s18c.append(item("서답 15", r"두 벡터 $\vec a=(1,\,2,\,2)$, $\vec b=(3,\,0,\,4)$ 에 대하여, $\vec a$ 를 $\vec b$ 방향의 직선 위로 정사영한 벡터의 크기를 구하시오.", pl,
                [r"정사영의 크기 $=|\vec a|\cos\theta=\dfrac{\vec a\cdot\vec b}{|\vec b|}$", r"$\vec a\cdot\vec b=3+0+8=11$, $|\vec b|=5$", r"$\frac{11}{5}$"], check=R(11, 5)))
# 16 직선과 xy평면 교점
tt = solve(3 + 2 * x, x)[0]
X16, Y16 = 1 + 2 * tt, 2 - tt
s18c.append(item("서답 16", r"점 $(1,\,2,\,3)$ 을 지나고 방향벡터가 $(2,\,-1,\,2)$ 인 직선이 $xy$ 평면과 만나는 점을 $(a,\,b,\,0)$ 이라 할 때, $a+b$ 의 값을 구하시오.", X16 + Y16,
                [r"$(x,y,z)=(1+2t,\,2-t,\,3+2t)$", r"$z=0$ → $t=-\frac32$", r"$a=-2$, $b=\frac72$ → $a+b=\frac32$"], check=R(3, 2)))
# 17 벡터 방정식 원
A17, B17 = Matrix([1, 0]), Matrix([5, 4])
s18c.append(item("서답 17", r"두 점 $\mathrm A(1,\,0)$, $\mathrm B(5,\,4)$ 에 대하여 $(\vec p-\vec a)\cdot(\vec p-\vec b)=0$ 을 만족시키는 점 $\mathrm P$ 가 나타내는 도형의 넓이가 $k\pi$ 일 때, $k$ 의 값을 구하시오. (단, $\vec a$, $\vec b$, $\vec p$ 는 점 $\mathrm A$, $\mathrm B$, $\mathrm P$ 의 위치벡터)", (B17 - A17).dot(B17 - A17) / 4,
                [r"$\overrightarrow{\mathrm{AP}}\perp\overrightarrow{\mathrm{BP}}$ → 선분 $\mathrm{AB}$ 가 지름인 원", r"$\overline{\mathrm{AB}}^2=16+16=32$", r"반지름$^2=\frac{32}{4}=8$ → $k=8$"], check=8))
# 18 중선 길이
s18c.append(item("서답 18", r"삼각형 $\mathrm{ABC}$ 에서 $\overline{\mathrm{AB}}=4$, $\overline{\mathrm{AC}}=6$, $\angle\mathrm A=60^\circ$ 이다. 변 $\mathrm{BC}$ 의 중점을 $\mathrm M$ 이라 할 때, $\overline{\mathrm{AM}}^2$ 의 값을 구하시오.", R(16 + 36 + 2 * 12, 4),
                [r"$\overrightarrow{\mathrm{AM}}=\frac12(\overrightarrow{\mathrm{AB}}+\overrightarrow{\mathrm{AC}})$", r"$\overrightarrow{\mathrm{AB}}\cdot\overrightarrow{\mathrm{AC}}=4\cdot6\cdot\cos60^\circ=12$", r"$|\overrightarrow{\mathrm{AM}}|^2=\frac14(16+2\cdot12+36)=19$"], check=19))
G18.append(group("벡터 — 풀이 과정을 쓰고 답을 구하시오.", s18c, 3))
unit("18", "서답형 대비 (풀이 과정 쓰기 18문항)", "이차곡선의 정의 · 접선 · 공간좌표 최단 거리 · 구의 단면 · 정사영 · 삼수선 · 내적 · 벡터방정식",
     r"""<h3>서답형 답안 틀</h3><ol class="steps-ol"><li>쓰는 <b>정의·공식</b>을 먼저 한 줄 (예: 「포물선의 정의에 의해 $\overline{\mathrm{PF}}=$ 준선까지의 거리」)</li><li>계산 한 줄씩</li><li>「따라서 …」 결론</li></ol>
<p class="muted">감점 포인트: 타원/쌍곡선 $c$ 계산 부호 · 쌍곡선 어느 가지인지 · 구의 단면에서 피타고라스 · 정사영 넓이 $\cos\theta$ 방향.</p>""", G18)
_all["18"] = units.pop()

# ───────────────────────────── 19 이차곡선 그림 문제 (그림: scripts/geo_figs19.py → assets/geometry/g19-*.svg)
s19 = []
def gi(it, f):
    it[4]["img"] = [f]
    return it
s19.append(gi(item("(1)", r"그림과 같이 타원 $\dfrac{x^2}{25}+\dfrac{y^2}{9}=1$ 의 두 초점 $\mathrm F$, $\mathrm F'$ 과 타원 위의 점 $\mathrm P$ 에 대하여, 삼각형 $\mathrm{PF'F}$ 의 둘레의 길이를 구하시오.", 10 + 2 * sqrt(25 - 9),
                   [r"$\overline{\mathrm{PF}}+\overline{\mathrm{PF'}}=2a=10$", r"$c^2=25-9=16$ → $\overline{\mathrm{FF'}}=8$", r"둘레 $18$"], check=18), "g19-1.svg"))
s19.append(gi(item("(2)", r"그림과 같이 포물선 $y^2=8x$ 의 초점 $\mathrm F$ 와 포물선 위의 점 $\mathrm P$ 에 대하여 $\overline{\mathrm{PF}}=5$ 이다. 점 $\mathrm P$ 에서 준선 $x=-2$ 에 내린 수선의 발을 $\mathrm H$ 라 할 때, $\overline{\mathrm{PH}}+(\text{점 P 의 } y\text{ 좌표})^2$ 의 값을 구하시오.", 5 + 8 * 3,
                   [r"정의: $\overline{\mathrm{PH}}=\overline{\mathrm{PF}}=5$", r"$\overline{\mathrm{PH}}=x+2=5$ → $x=3$", r"$y^2=8\cdot3=24$ → $5+24=29$"], check=29), "g19-2.svg"))
s19.append(gi(item("(3)", r"그림은 쌍곡선 $\dfrac{x^2}{16}-\dfrac{y^2}{9}=1$ 과 두 점근선이다. 기울기가 양수인 점근선의 기울기를 구하시오.", R(3, 4),
                   [r"$\dfrac{x^2}{a^2}-\dfrac{y^2}{b^2}=1$ 의 점근선: $y=\pm\dfrac bax$", r"$a=4$, $b=3$ → $\frac34$"]), "g19-3.svg"))
s19.append(gi(item("(4)", r"그림은 타원 $\dfrac{x^2}{9}+\dfrac{y^2}{25}=1$ 과 두 초점 $\mathrm F$, $\mathrm F'$ 이다. 선분 $\mathrm{FF'}$ 의 길이를 구하시오.", 2 * sqrt(25 - 9),
                   [r"분모가 큰 쪽이 $y^2$ → 초점이 $y$ 축 위", r"$c^2=25-9=16$ → 초점 $(0,\pm4)$", r"$\overline{\mathrm{FF'}}=8$"], check=8), "g19-4.svg"))
# 5 ∠F'PF = 90°
s5 = (R(10)**2 - 8**2) / 4
s19.append(gi(item("(5)", r"그림과 같이 타원 $\dfrac{x^2}{25}+\dfrac{y^2}{9}=1$ 위의 점 $\mathrm P$ 에 대하여 $\angle\mathrm{F'PF}=90^\circ$ 일 때, 삼각형 $\mathrm{PF'F}$ 의 넓이를 구하시오. (단, $\mathrm F$, $\mathrm F'$ 은 두 초점)", s5,
                   [r"$\overline{\mathrm{PF}}=p$, $\overline{\mathrm{PF'}}=q$: $p+q=10$, $p^2+q^2=\overline{\mathrm{FF'}}^2=64$", r"$2pq=100-64=36$ → $pq=18$", r"넓이 $=\frac12pq=9$ $(=b^2)$"], check=9), "g19-5.svg"))
# 6 쌍곡선 PF'=10
s19.append(gi(item("(6)", r"그림과 같이 쌍곡선 $\dfrac{x^2}{9}-\dfrac{y^2}{16}=1$ 의 두 초점 $\mathrm F(5,\,0)$, $\mathrm F'(-5,\,0)$ 과 오른쪽 가지 위의 점 $\mathrm P$ 에 대하여 $\overline{\mathrm{PF'}}=10$ 일 때, 삼각형 $\mathrm{PF'F}$ 의 둘레의 길이를 구하시오.", 10 + (10 - 6) + 10,
                   [r"$\overline{\mathrm{PF'}}-\overline{\mathrm{PF}}=2a=6$ → $\overline{\mathrm{PF}}=4$", r"$\overline{\mathrm{FF'}}=2c=10$", r"둘레 $10+4+10=24$"], check=24), "g19-6.svg"))
# 7 통경
yA = sqrt(8 * 2)
s19.append(gi(item("(7)", r"그림과 같이 포물선 $y^2=8x$ 의 초점 $\mathrm F$ 를 지나고 $x$ 축에 수직인 직선이 포물선과 만나는 두 점을 $\mathrm A$, $\mathrm B$ 라 할 때, 선분 $\mathrm{AB}$ 의 길이를 구하시오.", 2 * yA,
                   [r"$4p=8$ → $p=2$, 초점 $(2,0)$", r"$x=2$ 대입: $y^2=16$ → $y=\pm4$", r"$\overline{\mathrm{AB}}=8\ (=4p)$"], check=8), "g19-7.svg"))
# 8 접선과 삼각형
Tx = solve(Eq(2 * 0, 2 * (x + 1)), x)[0]
area8 = R(1, 2) * (1 - Tx) * 2
s19.append(gi(item("(8)", r"그림과 같이 포물선 $y^2=4x$ 위의 점 $\mathrm P(1,\,2)$ 에서의 접선이 $x$ 축과 만나는 점을 $\mathrm T$, 포물선의 초점을 $\mathrm F$ 라 할 때, 삼각형 $\mathrm{PTF}$ 의 넓이를 구하시오.", area8,
                   [r"접선: $y_1y=2p(x+x_1)$ → $2y=2(x+1)$ → $y=x+1$", r"$\mathrm T(-1,\,0)$, $\mathrm F(1,\,0)$", r"밑변 $2$, 높이 $2$ → 넓이 $2$"], check=2), "g19-8.svg"))
unit("19", "📐 이차곡선 그림 문제 (8문항)", "초점 삼각형 · 준선 · 점근선 · 세로 타원 · 직각 초점 삼각형 · 쌍곡선 가지 · 통경 · 접선",
     r"""<h3>그림 문제 체크</h3><ul><li>타원: $\overline{\mathrm{PF}}+\overline{\mathrm{PF'}}=2a$, 초점 삼각형 둘레 $=2a+2c$, 직각이면 넓이 $=b^2$</li>
<li>쌍곡선: 어느 가지 위인지 보고 $|\overline{\mathrm{PF'}}-\overline{\mathrm{PF}}|=2a$, 점근선 $y=\pm\frac bax$</li><li>포물선: 초점까지 거리 = 준선까지 거리, 통경 $=4p$</li></ul>""",
     [group("그림을 보고 답을 구하시오.", s19, 2)])
_all["19"] = units.pop()

# ───────────────────────────── 20 공간도형 그림 문제 (그림: scripts/geo_figs20.py → assets/geometry/g20-*.svg)
s20 = []
Vc = {k: Matrix(v) for k, v in {"A": (0, 0, 0), "B": (2, 0, 0), "C": (2, 2, 0), "D": (0, 2, 0), "E": (0, 0, 2), "F": (2, 0, 2), "G": (2, 2, 2), "H": (0, 2, 2)}.items()}
d2 = lambda p, q: (p - q).dot(p - q)
s20.append(gi(item("(1)", r"그림과 같이 한 모서리의 길이가 $2$ 인 정육면체 $\mathrm{ABCD\text-EFGH}$ 에서 대각선 $\mathrm{AG}$ 의 길이를 $l$ 이라 할 때, $l^2$ 의 값을 구하시오.", d2(Vc["A"], Vc["G"]),
                   [r"좌표: $\mathrm A(0,0,0)$, $\mathrm G(2,2,2)$", r"$l^2=2^2+2^2+2^2=12$ (한 모서리 $a$ → $l=\sqrt3a$)"], check=12), "g20-1.svg"))
u, w = Vc["F"] - Vc["A"], Vc["H"] - Vc["A"]
c2_ = u.dot(w) / (u.norm() * w.norm())
s20.append(gi(item("(2)", r"[그림] 한 모서리의 길이가 $2$ 인 정육면체에서 두 직선 $\mathrm{AF}$, $\mathrm{AH}$ 가 이루는 각의 크기를 $\theta$ 라 할 때, $\cos\theta$ 의 값을 구하시오.", c2_,
                   [r"$\overline{\mathrm{AF}}=\overline{\mathrm{FH}}=\overline{\mathrm{HA}}=2\sqrt2$ (면의 대각선)", r"삼각형 $\mathrm{AFH}$ 는 정삼각형 → $\theta=60^\circ$", r"$\cos\theta=\frac12$"], check=R(1, 2)), "g20-2.svg"))
s20.append(gi(item("(3)", r"[그림] 삼각형 $\mathrm{AFH}$ 를 평면 $\mathrm{ABCD}$ 위로 정사영한 도형의 넓이를 구하시오.", 2,
                   [r"$\mathrm F\to\mathrm B$, $\mathrm H\to\mathrm D$, $\mathrm A\to\mathrm A$ 로 정사영", r"삼각형 $\mathrm{ABD}$ 의 넓이 $=\frac12\cdot2\cdot2=2$"]), "g20-2.svg"))
M = Matrix([1, 1, 0])
s20.append(gi(item("(4)", r"그림과 같이 한 모서리의 길이가 $2$ 인 정육면체에서 선분 $\mathrm{BD}$ 의 중점을 $\mathrm M$ 이라 하자. 점 $\mathrm G$ 와 직선 $\mathrm{BD}$ 사이의 거리를 $d$ 라 할 때, $d^2$ 의 값을 구하시오.", d2(Vc["G"], M),
                   [r"$\overline{\mathrm{GC}}\perp$ 평면 $\mathrm{ABCD}$, $\overline{\mathrm{CM}}\perp\overline{\mathrm{BD}}$ → 삼수선 정리로 $\overline{\mathrm{GM}}\perp\overline{\mathrm{BD}}$", r"$\overline{\mathrm{CM}}=\sqrt2$, $\overline{\mathrm{GC}}=2$", r"$d^2=2+4=6$"], check=6), "g20-3.svg"))
# 이면각 BDG – ABCD
cosv = (Vc["C"] - M).norm() / (Vc["G"] - M).norm()
s20.append(gi(item("(5)", r"[(4)의 그림] 평면 $\mathrm{BDG}$ 와 평면 $\mathrm{ABCD}$ 가 이루는 각의 크기를 $\theta$ 라 할 때, $\cos^2\theta$ 의 값을 구하시오.", cosv**2,
                   [r"교선 $\mathrm{BD}$ 에 수직인 두 선분: $\overline{\mathrm{GM}}$, $\overline{\mathrm{CM}}$ → $\theta=\angle\mathrm{GMC}$", r"$\cos\theta=\dfrac{\overline{\mathrm{CM}}}{\overline{\mathrm{GM}}}=\dfrac{\sqrt2}{\sqrt6}$", r"$\cos^2\theta=\frac13$"], check=R(1, 3)), "g20-3.svg"))
s20.append(gi(item("(6)", r"그림과 같이 $\overline{\mathrm{AB}}=3$, $\overline{\mathrm{BC}}=4$, $\overline{\mathrm{BF}}=12$ 인 직육면체에서 대각선 $\mathrm{AG}$ 의 길이를 구하시오.", sqrt(9 + 16 + 144),
                   [r"$\overline{\mathrm{AC}}=\sqrt{3^2+4^2}=5$", r"$\overline{\mathrm{AG}}=\sqrt{5^2+12^2}=13$"], check=13), "g20-4.svg"))
h2 = 36 - (2 * sqrt(3))**2
s20.append(gi(item("(7)", r"그림과 같이 한 모서리의 길이가 $6$ 인 정사면체 $\mathrm{OABC}$ 에서 꼭짓점 $\mathrm O$ 에서 밑면에 내린 수선의 발을 $\mathrm G$ 라 할 때, $\overline{\mathrm{OG}}^2$ 의 값을 구하시오.", h2,
                   [r"$\mathrm G$ 는 정삼각형 $\mathrm{ABC}$ 의 무게중심 → $\overline{\mathrm{AG}}=\frac23\cdot\frac{\sqrt3}{2}\cdot6=2\sqrt3$", r"$\overline{\mathrm{OG}}^2=6^2-(2\sqrt3)^2=24$"], check=24), "g20-5.svg"))
# 정사면체 이면각: cos = (GM)/(OM), M = BC 중점: OM = 3√3, GM = √3
s20.append(gi(item("(8)", r"[(7)의 그림] 정사면체의 두 면 $\mathrm{OBC}$ 와 $\mathrm{ABC}$ 가 이루는 각의 크기를 $\theta$ 라 할 때, $\cos\theta$ 의 값을 구하시오.", sqrt(3) / (3 * sqrt(3)),
                   [r"$\mathrm{BC}$ 의 중점 $\mathrm M$: $\overline{\mathrm{OM}}\perp\mathrm{BC}$, $\overline{\mathrm{GM}}\perp\mathrm{BC}$", r"$\overline{\mathrm{OM}}=3\sqrt3$ (정삼각형의 높이), $\overline{\mathrm{GM}}=\frac13\cdot3\sqrt3=\sqrt3$", r"$\cos\theta=\dfrac{\sqrt3}{3\sqrt3}=\frac13$"], check=R(1, 3)), "g20-5.svg"))
unit("20", "📐 공간도형 그림 문제 (8문항)", "정육면체 대각선 · 꼬인 위치의 각 · 정사영 넓이 · 삼수선 · 이면각 · 직육면체 · 정사면체 높이와 이면각",
     r"""<h3>공간도형 그림 체크</h3><ul><li>정육면체 한 모서리 $a$: 면 대각선 $\sqrt2a$, 대각선 $\sqrt3a$</li><li>이면각은 <b>교선에 수직인 두 선분</b>이 이루는 각</li>
<li>삼수선: 평면 밖의 수선 + 평면 위 수선 → 비스듬한 선분도 수직</li><li>정사면체 한 모서리 $a$: 높이 $\sqrt{\frac23}a$, 두 면의 이면각 $\cos\theta=\frac13$</li></ul>""",
     [group("그림을 보고 답을 구하시오.", s20, 2)])
_all["20"] = units.pop()

# ── 21 2차 실전 모의 3 (선다형 20문항, 자체 제작 · 정답 위치 ①~⑤ 4개씩)
def ch21(label, q, v, opts, pos, steps, check=None):
    fl = [float(nsimplify(o)) for o in opts]
    assert fl == sorted(fl) and len(set(fl)) == 5, (label, fl)
    it = choice(label, q, v, opts, steps, check)
    assert it[2][0] == C5[pos], (label, it[2], pos)
    return it


u, w_ = Matrix([1, 0, 1]), Matrix([-1, 0, 1])          # 정육면체 AF, CH 방향
ta = Matrix([1, 2, 3]); tb = Matrix([1, -1, 1])
tt = solve(Eq((ta + k * tb).dot(tb), 0), k)[0]
t20 = solve(Eq((1 + 2 * m) + m + (2 - m), 7), m)[0]
g21 = [
    ch21("1", r"포물선 $y^2=-16x$ 의 준선의 방정식이 $x=k$ 일 때, $k$ 의 값은?", 4, [-4, -2, 2, 4, 8], 3,
         [r"$y^2=4px$ 꼴: $4p=-16$ → $p=-4$", r"초점 $(-4,0)$, 준선 $x=-p=4$"]),
    ch21("2", r"포물선 $x^2=4y$ 위의 점 P 와 초점 F, 점 $A(3,\,5)$ 에 대하여 $\overline{PA}+\overline{PF}$ 의 최솟값은?", 6, [4, 5, 6, 7, 8], 2,
         [r"$p=1$: 초점 $(0,1)$, 준선 $y=-1$", r"$\overline{PF}$ = (P 에서 준선까지 거리) 로 바꾸기", r"A 에서 준선에 내린 수선이 포물선과 만날 때 최소: $5-(-1)=6$"]),
    ch21("3", r"타원 $\dfrac{x^2}{16}+\dfrac{y^2}{7}=1$ 위의 점 P 와 두 초점 F, F' 으로 만든 삼각형 PFF' 의 둘레의 길이는?", 14, [8, 10, 12, 14, 16], 3,
         [r"$a=4$, $c^2=16-7=9$ → $c=3$", r"$\overline{PF}+\overline{PF'}=2a=8$, $\overline{FF'}=2c=6$", r"둘레 $8+6=14$"]),
    ch21("4", r"타원 $9x^2+4y^2=36$ 의 장축의 길이는?", 6, [4, 6, 8, 9, 12], 1,
         [r"$\dfrac{x^2}{4}+\dfrac{y^2}{9}=1$ → 세로로 긴 타원", r"장축 $2\cdot3=6$"]),
    ch21("5", r"타원 $\dfrac{(x-1)^2}{25}+\dfrac{(y+2)^2}{9}=1$ 의 두 초점 중 $x$ 좌표가 큰 점을 $(a,\,b)$ 라 할 때, $a+b$ 의 값은?", 3, [3, 4, 5, 6, 7], 0,
         [r"$\dfrac{x^2}{25}+\dfrac{y^2}{9}=1$ 의 초점 $(\pm4,\,0)$", r"$x$ 축으로 $1$, $y$ 축으로 $-2$ 평행이동 → $(5,\,-2)$", r"$a+b=3$"]),
    ch21("6", r"쌍곡선 $\dfrac{x^2}{9}-\dfrac{y^2}{7}=1$ 의 두 초점을 $F(4,\,0)$, $F'(-4,\,0)$ 이라 하자. 제1사분면 위의 점 P 에 대하여 $\overline{PF}=7$ 일 때, $\overline{PF'}$ 의 값은?", 13, [9, 10, 11, 12, 13], 4,
         [r"$c^2=9+7=16$ ✓, $2a=6$", r"P 는 오른쪽 가지 → $\overline{PF'}-\overline{PF}=6$", r"$\overline{PF'}=13$"]),
    ch21("7", r"두 초점이 $(\pm5,\,0)$ 이고 점근선이 $y=\pm\dfrac34x$ 인 쌍곡선의 주축의 길이는?", 8, [4, 6, 8, 10, 12], 2,
         [r"$\frac ba=\frac34$, $a^2+b^2=25$ → $a=4,\ b=3$", r"주축 $2a=8$"], check=2 * 4),
    ch21("8", r"쌍곡선 $\dfrac{x^2}{4}-\dfrac{y^2}{12}=-1$ 의 두 꼭짓점 사이의 거리는?", 4 * sqrt(3), [2 * sqrt(3), 4, 4 * sqrt(3), 8, 6 * sqrt(3)], 2,
         [r"$\dfrac{y^2}{12}-\dfrac{x^2}{4}=1$ → 꼭짓점 $(0,\,\pm2\sqrt3)$ ($y$ 축 위)", r"거리 $4\sqrt3$"]),
    ch21("9", r"포물선 $y^2=8x$ 에 접하고 기울기가 $2$ 인 직선의 $y$ 절편은?", 1, [R(1, 2), 1, 2, 3, 4], 1,
         [r"$y^2=4px$ 에 기울기 $m$ 인 접선: $y=mx+\dfrac pm$", r"$p=2,\ m=2$ → $y=2x+1$"]),
    ch21("10", r"타원 $\dfrac{x^2}{8}+\dfrac{y^2}{2}=1$ 위의 점 $(2,\,1)$ 에서의 접선의 $x$ 절편은?", 4, [2, 2 * sqrt(2), 3, 4, 8], 3,
         [r"접선: $\dfrac{2x}{8}+\dfrac{1\cdot y}{2}=1$ → $\dfrac x4+\dfrac y2=1$", r"$x$ 절편 $4$"]),
    ch21("11", r"쌍곡선 $x^2-y^2=1$ 에 접하고 기울기가 $2$ 인 두 직선 사이의 거리는?", 2 * sqrt(15) / 5, [2 * sqrt(15) / 5, sqrt(3), 2, sqrt(5), 2 * sqrt(3)], 0,
         [r"$\dfrac{x^2}{a^2}-\dfrac{y^2}{b^2}=1$ 의 접선: $y=mx\pm\sqrt{a^2m^2-b^2}$ → $y=2x\pm\sqrt3$", r"평행선 거리 $\dfrac{|\sqrt3-(-\sqrt3)|}{\sqrt{2^2+1}}=\dfrac{2\sqrt3}{\sqrt5}=\dfrac{2\sqrt{15}}{5}$"],
         check=2 * sqrt(3) / sqrt(5)),
    ch21("12", r"정육면체 ABCD-EFGH 에서 두 직선 AF, CH 가 이루는 각의 크기를 $\theta$ 라 할 때, $\cos\theta$ 의 값은?", 0, [0, R(1, 3), R(1, 2), sqrt(2) / 2, sqrt(3) / 2], 0,
         [r"좌표: A$(0,0,0)$, F$(1,0,1)$, C$(1,1,0)$, H$(0,1,1)$", r"$\overrightarrow{AF}=(1,0,1)$, $\overrightarrow{CH}=(-1,0,1)$ → 내적 $0$", r"꼬인 위치지만 수직 → $\cos\theta=0$"],
         check=u.dot(w_)),
    ch21("13", r"정사면체 ABCD 에서 평면 ABC 와 평면 BCD 가 이루는 각의 크기를 $\theta$ 라 할 때, $\cos\theta$ 의 값은?", R(1, 3), [R(1, 4), R(1, 3), sqrt(3) / 3, sqrt(2) / 2, sqrt(3) / 2], 1,
         [r"BC 의 중점 M: $\overline{AM}\perp\mathrm{BC}$, $\overline{DM}\perp\mathrm{BC}$ → $\theta=\angle\mathrm{AMD}$", r"A 에서 내린 수선의 발 = 삼각형 BCD 의 무게중심 G, $\overline{GM}=\frac13\overline{DM}=\frac13\overline{AM}$", r"$\cos\theta=\dfrac{\overline{GM}}{\overline{AM}}=\dfrac13$"]),
    ch21("14", r"반지름의 길이가 $2$ 인 원판을 이 원판과 $60^\circ$ 의 각을 이루는 평면에 정사영한 도형의 넓이는?", 2 * pi, [pi, sqrt(2) * pi, 2 * pi, 2 * sqrt(3) * pi, 4 * pi], 2,
         [r"원판 넓이 $4\pi$", r"정사영 넓이 $S\cos60^\circ=4\pi\cdot\frac12=2\pi$"]),
    ch21("15", r"평면 $\alpha$ 위에 $\angle C=90^\circ$, $\overline{AC}=\overline{BC}=4$ 인 직각이등변삼각형 ABC 가 있다. 점 P 에서 $\alpha$ 에 내린 수선의 발이 C 이고 $\overline{PC}=3$ 일 때, 점 P 와 직선 AB 사이의 거리는?", sqrt(17), [sqrt(13), sqrt(14), sqrt(15), 4, sqrt(17)], 4,
         [r"C 에서 AB 에 내린 수선의 발 M (AB 의 중점), $\overline{CM}=\dfrac{4}{\sqrt2}=2\sqrt2$", r"삼수선 정리: $\overline{PM}\perp\mathrm{AB}$", r"$\overline{PM}=\sqrt{3^2+(2\sqrt2)^2}=\sqrt{17}$"],
         check=sqrt(9 + 8)),
    ch21("16", r"점 $A(2,\,-1,\,3)$ 을 $xy$ 평면에 대하여 대칭이동한 점을 B, $yz$ 평면에 대하여 대칭이동한 점을 C 라 할 때, 선분 BC 의 길이는?", 2 * sqrt(13), [2 * sqrt(11), 2 * sqrt(13), 2 * sqrt(14), 2 * sqrt(15), 8], 1,
         [r"B$(2,\,-1,\,-3)$, C$(-2,\,-1,\,3)$", r"$\overline{BC}=\sqrt{16+0+36}=\sqrt{52}=2\sqrt{13}$"],
         check=(Matrix([2, -1, -3]) - Matrix([-2, -1, 3])).norm()),
    ch21("17", r"구 $(x-1)^2+(y-2)^2+(z-3)^2=25$ 와 $xy$ 평면이 만나서 생기는 원의 넓이는?", 16 * pi, [4 * pi, 9 * pi, 12 * pi, 16 * pi, 25 * pi], 3,
         [r"중심 $(1,2,3)$ 에서 $xy$ 평면까지 거리 $3$", r"단면 반지름 $\sqrt{25-9}=4$ → 넓이 $16\pi$"]),
    ch21("18", r"두 벡터 $\vec a,\ \vec b$ 에 대하여 $|\vec a|=3$, $|\vec b|=2$, $|\vec a-\vec b|=\sqrt7$ 일 때, $\vec a\cdot\vec b$ 의 값은?", 3, [3, 4, 5, 6, 7], 0,
         [r"$|\vec a-\vec b|^2=|\vec a|^2-2\vec a\cdot\vec b+|\vec b|^2$", r"$7=9-2\vec a\cdot\vec b+4$ → $\vec a\cdot\vec b=3$"],
         check=solve(Eq(9 - 2 * k + 4, 7), k)[0]),
    ch21("19", r"두 벡터 $\vec a=(1,\,2,\,3)$, $\vec b=(1,\,-1,\,1)$ 에 대하여 벡터 $\vec a+t\vec b$ 와 $\vec b$ 가 서로 수직일 때, 실수 $t$ 의 값은?", tt, [-2, R(-5, 3), R(-4, 3), -1, R(-2, 3)], 4,
         [r"$(\vec a+t\vec b)\cdot\vec b=\vec a\cdot\vec b+t|\vec b|^2=0$", r"$\vec a\cdot\vec b=1-2+3=2$, $|\vec b|^2=3$", r"$2+3t=0$ → $t=-\frac23$"]),
    ch21("20", r"점 $(1,\,0,\,2)$ 를 지나고 방향벡터가 $(2,\,1,\,-1)$ 인 직선이 평면 $x+y+z=7$ 과 만나는 점의 $x$ 좌표는?", 1 + 2 * t20, [1, 2, 3, 4, 5], 4,
         [r"직선 위의 점 $(1+2t,\ t,\ 2-t)$", r"대입: $(1+2t)+t+(2-t)=7$ → $t=2$", r"$x=1+4=5$"]),
]
from collections import Counter
assert sorted(Counter(it[2][0] for it in g21).values()) == [4, 4, 4, 4, 4]
assert on(x**2 / 8 + y**2 / 2 - 1, x=2, y=1)
unit("21", "📝 2차 실전 모의 3 (선다형 20문항)", "실제 시험처럼 20문항 · 정의 활용 최솟값 · 평행이동 초점 · 접선 거리 · 꼬인 위치 · 이면각 · 삼수선 · 구의 단면 · 벡터",
     r"""<h3>실전 모의 3 — 한 단계 더</h3><ul><li><b>40분</b> 안에 20문항. 앞 세트보다 조건을 한 번 더 바꾼 문제가 섞여 있어요.</li>
<li>포물선 최솟값: $\overline{PF}$ 를 <b>준선까지 거리</b>로 바꾸면 직선 거리 문제가 돼요.</li>
<li>쌍곡선 $|\overline{PF}-\overline{PF'}|=2a$ — <b>어느 가지</b>인지 먼저 정하기.</li>
<li>평행선 사이 거리 $\dfrac{|c_1-c_2|}{\sqrt{a^2+b^2}}$, 정사면체 이면각 $\cos\theta=\frac13$, 정사영 $S\cos\theta$.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g21, 2)])
_all["21"] = units.pop()

# ── 22 🔥 고난도 대비 (15문항) — 정의 활용 · 초점 삼각형 · 초점현 · 최솟값 · 정사영 · 구와 평면 · 벡터 크기 최솟값
_t = symbols("t", real=True)
# 1 타원 초점 거리 곱 최댓값
h1 = 25
# 2 타원 초점 삼각형 (직각)
s2 = symbols("s2", positive=True)
pq2 = (6**2 - 4 * 5) / 2                    # PF+PF'=6, PF²+PF'²=(2√5)²
# 3 쌍곡선 초점 삼각형 (직각)
pq3 = (36 - 16) / 2
# 4 초점현
xA = 3; xs4 = solve(Eq(3 * (x - 1)**2, 4 * x), x); xB = [v for v in xs4 if v != xA][0]
# 5 포물선 위 점과 (6,0) 최소 거리
d5 = sqrt(min(((x - 6)**2 + 8 * x).subs(x, v) for v in [2]))
assert diff((x - 6)**2 + 8 * x, x).subs(x, 2) == 0
# 7 준선 위 점에서 그은 두 접선
ms7 = solve(Eq(-m + 1 / m, 0), m)
pts7 = [(1 / v**2, 2 / v) for v in ms7]
d7 = sqrt((pts7[0][0] - pts7[1][0])**2 + (pts7[0][1] - pts7[1][1])**2)
# 9 구와 평면 — 원의 중심
tc = solve(Eq(9 * k, 6), k)[0]
c9 = Matrix([1, 2, 2]) * tc
# 10 |a+tb| 최솟값
f10 = 4 + 4 * _t + 4 * _t**2
m10 = sqrt(f10.subs(_t, solve(diff(f10, _t), _t)[0]))
# 12 점과 직선 거리
dir12 = Matrix([1, 2, -2]); A12 = Matrix([4, 2, 0])
P12 = Matrix([1 + _t, -1 + 2 * _t, -2 * _t])
t12 = solve((P12 - A12).dot(dir12), _t)[0]
d12 = (P12.subs(_t, t12) - A12).norm()
# 13 두 평면이 이루는 각
c13 = abs(Matrix([1, 1, 0]).dot(Matrix([0, 1, 1]))) / (sqrt(2) * sqrt(2))
# 14 삼각형 넓이
AB, AC = Matrix([-1, 2, 0]), Matrix([-1, 0, 2])
a14 = sqrt(AB.dot(AB) * AC.dot(AC) - AB.dot(AC)**2) / 2
g22 = [
    ch21("1", r"타원 $\dfrac{x^2}{25}+\dfrac{y^2}{16}=1$ 의 두 초점을 F, F' 이라 할 때, 타원 위의 점 P 에 대하여 $\overline{PF}\times\overline{PF'}$ 의 최댓값은?", h1, [25, 30, 32, 36, 40], 0,
         [r"$\overline{PF}+\overline{PF'}=2a=10$ (일정)", r"합이 일정하면 두 수가 같을 때 곱이 최대 (산술·기하 평균)", r"$\overline{PF}=\overline{PF'}=5$ 일 때 $25$ — 단축의 끝 $(0,\pm4)$ 에서 $\sqrt{9+16}=5$ ✓"]),
    ch21("2", r"타원 $\dfrac{x^2}{9}+\dfrac{y^2}{4}=1$ 의 두 초점 F, F' 과 타원 위의 점 P 에 대하여 $\angle\mathrm{FPF'}=90^\circ$ 일 때, 삼각형 PFF' 의 넓이는?", pq2 / 2, [2, 3, 4, 5, 6], 2,
         [r"$\overline{PF}+\overline{PF'}=6$, $c^2=9-4=5$ → $\overline{FF'}=2\sqrt5$", r"피타고라스: $\overline{PF}^2+\overline{PF'}^2=20$", r"$(\overline{PF}+\overline{PF'})^2=36$ → $2\overline{PF}\cdot\overline{PF'}=16$", r"넓이 $=\frac12\overline{PF}\cdot\overline{PF'}=4$ (공식 $b^2\tan\frac\theta2=4$ 와 같아요)"]),
    ch21("3", r"쌍곡선 $\dfrac{x^2}{4}-\dfrac{y^2}{5}=1$ 의 두 초점 F, F' 과 쌍곡선 위의 점 P 에 대하여 $\angle\mathrm{FPF'}=90^\circ$ 일 때, 삼각형 PFF' 의 넓이는?", pq3 / 2, [4, 5, 6, 8, 10], 1,
         [r"$|\overline{PF}-\overline{PF'}|=4$, $c^2=4+5=9$ → $\overline{FF'}=6$", r"$\overline{PF}^2+\overline{PF'}^2=36$", r"$(\overline{PF}-\overline{PF'})^2=16$ → $2\overline{PF}\cdot\overline{PF'}=20$", r"넓이 $=\frac12\overline{PF}\cdot\overline{PF'}=5$ (공식 $b^2\cot\frac\theta2=5$)"]),
    ch21("4", r"포물선 $y^2=4x$ 의 초점 F 를 지나는 직선이 포물선과 두 점 A, B 에서 만난다. $\overline{AF}=4$ 일 때, $\overline{BF}$ 의 값은?", xB + 1, [1, R(4, 3), R(3, 2), 2, R(5, 2)], 1,
         [r"초점 $(1,0)$, 준선 $x=-1$ → $\overline{AF}=x_A+1=4$ → A$(3,\,2\sqrt3)$", r"직선 AF: $y=\sqrt3(x-1)$ 를 대입: $3x^2-10x+3=0$ → $x_B=\frac13$", r"$\overline{BF}=\frac13+1=\frac43$ (확인: $\frac1{\overline{AF}}+\frac1{\overline{BF}}=\frac1p=1$)"],
         check=R(1, 3) + 1),
    ch21("5", r"포물선 $y^2=8x$ 위의 점 P 와 점 $A(6,\,0)$ 사이의 거리의 최솟값은?", d5, [2 * sqrt(3), 4, 3 * sqrt(2), 4 * sqrt(2), 6], 3,
         [r"P$(x,y)$: $\overline{PA}^2=(x-6)^2+y^2=(x-6)^2+8x=x^2-4x+36$", r"$x=2$ 에서 최소: $4-8+36=32$", r"최솟값 $\sqrt{32}=4\sqrt2$"]),
    ch21("6", r"타원 $\dfrac{x^2}{4}+y^2=1$ 에 접하고 기울기가 $1$ 인 두 직선 사이의 거리는?", sqrt(10), [sqrt(10), 2 * sqrt(3), 4, 3 * sqrt(2), 2 * sqrt(5)], 0,
         [r"접선 $y=mx\pm\sqrt{a^2m^2+b^2}=x\pm\sqrt5$", r"거리 $\dfrac{2\sqrt5}{\sqrt2}=\sqrt{10}$"], check=2 * sqrt(5) / sqrt(2)),
    ch21("7", r"점 $(-1,\,0)$ 에서 포물선 $y^2=4x$ 에 그은 두 접선의 접점을 각각 P, Q 라 할 때, 선분 PQ 의 길이는?", d7, [2, 2 * sqrt(2), 3, 4, 4 * sqrt(2)], 3,
         [r"기울기 $m$ 인 접선 $y=mx+\frac1m$ 이 $(-1,0)$ 을 지남: $-m+\frac1m=0$ → $m=\pm1$", r"접점 $\left(\frac{1}{m^2},\ \frac{2}{m}\right)=(1,\,\pm2)$", r"$\overline{PQ}=4$ (초점을 지나는 통경과 같아요 · 두 접선은 서로 수직)"]),
    ch21("8", r"한 모서리의 길이가 $6$ 인 정사면체 ABCD 에서 삼각형 ABC 를 평면 BCD 위로 정사영한 도형의 넓이를 $k\sqrt3$ 이라 할 때, $k$ 의 값은?", 3, [1, 2, 3, 4, 6], 2,
         [r"$\triangle\mathrm{ABC}=\frac{\sqrt3}{4}\cdot36=9\sqrt3$", r"두 면이 이루는 각 $\theta$: $\cos\theta=\frac13$", r"정사영 넓이 $9\sqrt3\cdot\frac13=3\sqrt3$ → $k=3$"],
         check=9 * sqrt(3) * R(1, 3) / sqrt(3)),
    ch21("9", r"구 $x^2+y^2+z^2=9$ 와 평면 $x+2y+2z=6$ 이 만나서 생기는 원의 중심을 $(a,\,b,\,c)$ 라 할 때, $a+b+c$ 의 값은?", sum(c9), [2, R(7, 3), R(8, 3), 3, R(10, 3)], 4,
         [r"원의 중심 = 구의 중심(원점)에서 평면에 내린 수선의 발", r"$(t,\,2t,\,2t)$ 를 대입: $9t=6$ → $t=\frac23$", r"중심 $\left(\frac23,\,\frac43,\,\frac43\right)$ → 합 $\frac{10}{3}$"]),
    ch21("10", r"$|\vec a|=|\vec b|=2$, $\vec a\cdot\vec b=2$ 일 때, 실수 $t$ 에 대하여 $|\vec a+t\vec b|$ 의 최솟값은?", m10, [1, sqrt(2), sqrt(3), 2, sqrt(5)], 2,
         [r"$|\vec a+t\vec b|^2=4+4t+4t^2=4\left(t+\frac12\right)^2+3$", r"$t=-\frac12$ 일 때 최솟값 $\sqrt3$"]),
    ch21("11", r"구 $(x-1)^2+(y-2)^2+(z-2)^2=4$ 위의 점 P 와 원점 O 에 대하여 $\overline{OP}$ 의 최댓값은?", 5, [1, 2, 3, 4, 5], 4,
         [r"중심 $(1,2,2)$ 와 원점 사이 거리 $3$", r"최댓값 = $3+$ 반지름 $2=5$"], check=Matrix([1, 2, 2]).norm() + 2),
    ch21("12", r"점 $A(4,\,2,\,0)$ 과 직선 $x-1=\dfrac{y+1}{2}=\dfrac{z}{-2}$ 사이의 거리는?", d12, [2, sqrt(5), sqrt(6), 3, 2 * sqrt(3)], 3,
         [r"직선 위의 점 $P(1+t,\,-1+2t,\,-2t)$", r"$\overrightarrow{AP}\cdot(1,2,-2)=0$ → $9t-9=0$ → $t=1$, $P(2,1,-2)$", r"$\overline{AP}=\sqrt{4+1+4}=3$"]),
    ch21("13", r"두 평면 $x+y=0$, $y+z=1$ 이 이루는 각의 크기를 $\theta$ 라 할 때, $\cos\theta$ 의 값은?", c13, [R(1, 3), R(1, 2), sqrt(2) / 2, sqrt(3) / 2, 1], 1,
         [r"법선벡터 $(1,1,0)$, $(0,1,1)$", r"$\cos\theta=\dfrac{|0+1+0|}{\sqrt2\cdot\sqrt2}=\frac12$ ($\theta=60^\circ$)"]),
    ch21("14", r"세 점 $A(1,\,0,\,0)$, $B(0,\,2,\,0)$, $C(0,\,0,\,2)$ 를 꼭짓점으로 하는 삼각형 ABC 의 넓이는?", a14, [sqrt(6), 2 * sqrt(2), 3, 2 * sqrt(3), 4], 0,
         [r"$\overrightarrow{AB}=(-1,2,0)$, $\overrightarrow{AC}=(-1,0,2)$: 크기 $\sqrt5$, 내적 $1$", r"넓이 $=\frac12\sqrt{|\overrightarrow{AB}|^2|\overrightarrow{AC}|^2-(\overrightarrow{AB}\cdot\overrightarrow{AC})^2}=\frac12\sqrt{24}=\sqrt6$"]),
    ch21("15", r"초점이 $(\pm5,\,0)$ 인 쌍곡선 $\dfrac{x^2}{a^2}-\dfrac{y^2}{b^2}=1$ 에서 한 초점과 한 점근선 사이의 거리가 $3$ 일 때, 주축의 길이는?", 8, [4, 5, 6, 7, 8], 4,
         [r"초점 $(c,0)$ 과 점근선 $bx-ay=0$ 사이 거리 $\dfrac{bc}{\sqrt{a^2+b^2}}=\dfrac{bc}{c}=b$", r"$b=3$, $a^2=25-9=16$ → $a=4$", r"주축 $2a=8$"],
         check=2 * sqrt(25 - 9)),
]
assert sorted(Counter(it[2][0] for it in g22).values()) == [3, 3, 3, 3, 3]
assert on(x**2 / 9 + y**2 / 4 - 1, x=0, y=2) and sqrt(5) > 2  # c>b → 직각 가능
unit("22", "🔥 고난도 대비 (15문항)", "초점 삼각형(직각) · 초점현 · 거리 최솟값 · 접선 두 개 · 정사면체 정사영 · 구와 평면 · 벡터 크기 최솟값 · 점과 직선",
     r"""<h3>🔥 고난도 — 이렇게 접근</h3><ul><li>초점 삼각형: <b>합(또는 차) 제곱</b>과 <b>피타고라스</b>를 같이 쓰면 $\overline{PF}\cdot\overline{PF'}$ 가 바로 나와요.</li>
<li>포물선 초점현: $\frac1{\overline{AF}}+\frac1{\overline{BF}}=\frac1p$ ($y^2=4px$).</li>
<li>최솟값: 거리 제곱을 한 변수 이차식으로 바꾸고 꼭짓점 찾기 · 벡터는 $|\vec a+t\vec b|^2$ 전개.</li>
<li>구와 평면: 원의 중심 = 구의 중심에서 내린 <b>수선의 발</b>, 반지름 $\sqrt{r^2-d^2}$.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g22, 3)])
_all["22"] = units.pop()

# ── 23 📝 2차 실전 모의 4 (선다형 20문항, 정답 위치 ①~⑤ 4개씩)
_A23, _B23 = Matrix([1, 2, -3]), Matrix([4, -1, 3])
_P23 = (2 * _A23 + _B23) / 3
_k23 = solve(Eq(1 + 4 + 9 - k, 9), k)[0]
_z23 = solve(Eq(4 + 1 + (z - 3)**2, 9), z)
_va, _vb = Matrix([2, 1, -2]), Matrix([1, 1, 0])
g23 = [
    ch21("1", r"포물선 $x^2=12y$ 의 초점과 준선 사이의 거리는?", 6, [3, 4, 6, 9, 12], 2,
         [r"$x^2=4py$ 꼴: $4p=12$ → $p=3$", r"초점 $(0,3)$, 준선 $y=-3$ → 거리 $2p=6$"]),
    ch21("2", r"포물선 $y^2=8x$ 위의 점 P 에서 초점까지의 거리가 $10$ 일 때, 점 P 의 $x$ 좌표는?", 8, [8, 10, 12, 14, 16], 0,
         [r"$p=2$: 준선 $x=-2$", r"(P 에서 초점까지) = (P 에서 준선까지) $=x+2=10$", r"$x=8$"], check=10 - 2),
    ch21("3", r"꼭짓점이 $(1,\,2)$ 이고 초점이 $(3,\,2)$ 인 포물선이 $x$ 축과 만나는 점의 $x$ 좌표는?", R(3, 2), [1, R(5, 4), R(3, 2), 2, R(5, 2)], 2,
         [r"$p=2$, 축은 $y=2$ → $(y-2)^2=8(x-1)$", r"$y=0$: $4=8(x-1)$ → $x=\frac32$"], check=solve(Eq(4, 8 * (x - 1)), x)[0]),
    ch21("4", r"타원 $\dfrac{x^2}{25}+\dfrac{y^2}{16}=1$ 의 두 초점 사이의 거리는?", 6, [3, 4, 5, 6, 10], 3,
         [r"$c^2=a^2-b^2=25-16=9$ → $c=3$", r"두 초점 $(\pm3,0)$ → 거리 $6$"]),
    ch21("5", r"두 초점이 $(0,\,\pm4)$ 이고 장축의 길이가 $10$ 인 타원의 단축의 길이는?", 6, [3, 6, 8, 9, 10], 1,
         [r"세로로 긴 타원: $a=5$ ($y$ 쪽), $c=4$", r"$b^2=25-16=9$ → $b=3$", r"단축 $2b=6$"]),
    ch21("6", r"타원 $\dfrac{x^2}{25}+\dfrac{y^2}{9}=1$ 의 두 초점을 F, F' 이라 하자. 타원 위의 점 P 에 대하여 $\angle\mathrm{FPF'}=90^\circ$ 일 때, 삼각형 PFF' 의 넓이는?", 9, [6, 8, 9, 12, 15], 2,
         [r"$\overline{PF}+\overline{PF'}=2a=10$, $\overline{FF'}=2c=8$", r"피타고라스: $\overline{PF}^2+\overline{PF'}^2=64$", r"$2\,\overline{PF}\cdot\overline{PF'}=100-64=36$ → 곱 $18$", r"넓이 $\frac12\times18=9$ ($=b^2$)"],
         check=R(1, 2) * (100 - 64) / 2),
    ch21("7", r"쌍곡선 $\dfrac{x^2}{16}-\dfrac{y^2}{9}=1$ 의 한 초점과 한 점근선 사이의 거리는?", 3, [2, 3, 4, 5, 6], 1,
         [r"$c^2=16+9=25$ → 초점 $(5,0)$", r"점근선 $3x-4y=0$", r"거리 $\dfrac{|15|}{\sqrt{9+16}}=3$ ($=b$)"], check=R(15, 5)),
    ch21("8", r"쌍곡선 $\dfrac{x^2}{9}-\dfrac{y^2}{16}=1$ 의 두 초점을 F, F' 이라 하자. 쌍곡선 위의 점 P 에 대하여 $\angle\mathrm{FPF'}=90^\circ$ 일 때, 삼각형 PFF' 의 넓이는?", 16, [8, 12, 16, 20, 24], 2,
         [r"$|\overline{PF}-\overline{PF'}|=2a=6$, $\overline{FF'}=2c=10$", r"$\overline{PF}^2+\overline{PF'}^2=100$", r"$2\,\overline{PF}\cdot\overline{PF'}=100-36=64$ → 곱 $32$", r"넓이 $16$ ($=b^2$)"],
         check=R(1, 2) * (100 - 36) / 2),
    ch21("9", r"포물선 $y^2=4x$ 위의 점 $(4,\,4)$ 에서의 접선의 기울기는?", R(1, 2), [R(1, 8), R(1, 6), R(1, 4), R(1, 3), R(1, 2)], 4,
         [r"$y_1y=2p(x+x_1)$, $p=1$: $4y=2(x+4)$", r"$y=\frac12x+2$ → 기울기 $\frac12$"], check=diff(2 * sqrt(x), x).subs(x, 4)),
    ch21("10", r"타원 $\dfrac{x^2}{4}+y^2=1$ 에 접하고 기울기가 $1$ 인 직선 중 $y$ 절편이 양수인 직선의 $y$ 절편은?", sqrt(5), [sqrt(5), sqrt(6), 3, 2 * sqrt(3), 4], 0,
         [r"접선 $y=mx\pm\sqrt{a^2m^2+b^2}$", r"$a^2=4,\ b^2=1,\ m=1$ → $y=x\pm\sqrt5$"]),
    ch21("11", r"쌍곡선 $\dfrac{x^2}{3}-y^2=1$ 위의 점 $(3,\,\sqrt2)$ 에서의 접선의 $y$ 절편은?", -sqrt(2) / 2, [-2, -sqrt(2), -1, -sqrt(2) / 2, 0], 3,
         [r"접선 $\dfrac{3x}{3}-\sqrt2y=1$ → $x-\sqrt2y=1$", r"$x=0$: $y=-\dfrac{1}{\sqrt2}=-\dfrac{\sqrt2}{2}$"], check=-1 / sqrt(2)),
    ch21("12", r"길이가 $10$ 인 선분 AB 를 평면 $\alpha$ 위에 정사영한 선분의 길이가 $8$ 이다. 직선 AB 와 평면 $\alpha$ 가 이루는 각의 크기를 $\theta$ 라 할 때, $\sin\theta$ 의 값은?", R(3, 5), [R(1, 2), R(3, 5), R(2, 3), R(3, 4), R(4, 5)], 1,
         [r"$\cos\theta=\dfrac{8}{10}=\dfrac45$", r"$\sin\theta=\sqrt{1-\frac{16}{25}}=\dfrac35$ ($\cos$ 값 $\frac45$ 는 함정)"]),
    ch21("13", r"평면 $\alpha$ 위에 한 변의 길이가 $6$ 인 정삼각형 ABC 가 있다. 점 P 에서 $\alpha$ 에 내린 수선의 발이 A 이고 $\overline{PA}=3$ 일 때, 점 P 와 직선 BC 사이의 거리는?", 6, [4, 3 * sqrt(2), 5, 2 * sqrt(7), 6], 4,
         [r"BC 의 중점 M: $\overline{AM}\perp\mathrm{BC}$, $\overline{AM}=3\sqrt3$", r"삼수선 정리 → $\overline{PM}\perp\mathrm{BC}$", r"$\overline{PM}=\sqrt{9+27}=6$"], check=sqrt(9 + 27)),
    ch21("14", r"두 점 $A(1,\,2,\,-3)$, $B(4,\,-1,\,3)$ 에 대하여 선분 AB 를 $1:2$ 로 내분하는 점의 좌표를 $(a,\,b,\,c)$ 라 할 때, $a+b+c$ 의 값은?", 2, [2, 3, 4, 5, 6], 0,
         [r"$\left(\dfrac{1\cdot4+2\cdot1}{3},\ \dfrac{1\cdot(-1)+2\cdot2}{3},\ \dfrac{1\cdot3+2\cdot(-3)}{3}\right)=(2,\,1,\,-1)$", r"합 $2$ ($2:1$ 로 하면 $4$ — 함정)"], check=sum(_P23)),
    ch21("15", r"구 $x^2+y^2+z^2-2x+4y-6z+k=0$ 의 반지름의 길이가 $3$ 일 때, 상수 $k$ 의 값은?", 5, [2, 3, 4, 5, 6], 3,
         [r"$(x-1)^2+(y+2)^2+(z-3)^2=14-k$", r"$14-k=9$ → $k=5$"], check=_k23),
    ch21("16", r"구 $(x-2)^2+(y+1)^2+(z-3)^2=9$ 가 $z$ 축과 만나는 두 점 사이의 거리는?", 4, [1, 2, 2 * sqrt(2), 2 * sqrt(3), 4], 4,
         [r"$z$ 축 위의 점 $(0,\,0,\,z)$ 대입: $4+1+(z-3)^2=9$", r"$(z-3)^2=4$ → $z=1,\ 5$ → 거리 $4$"], check=max(_z23) - min(_z23)),
    ch21("17", r"구 $x^2+y^2+z^2=25$ 와 평면 $z=3$ 이 만나서 생기는 원의 둘레의 길이는?", 8 * pi, [8 * pi, 9 * pi, 10 * pi, 16 * pi, 25 * pi], 0,
         [r"단면 반지름 $\sqrt{25-9}=4$", r"둘레 $2\pi\cdot4=8\pi$ (넓이 $16\pi$ 와 구별)"]),
    ch21("18", r"두 벡터 $\vec a,\ \vec b$ 에 대하여 $|\vec a|=2$, $|\vec b|=3$, $\vec a\cdot\vec b=3$ 일 때, $|2\vec a-\vec b|$ 의 값은?", sqrt(13), [sqrt(7), 3, 2 * sqrt(3), sqrt(13), 5], 3,
         [r"$|2\vec a-\vec b|^2=4|\vec a|^2-4\vec a\cdot\vec b+|\vec b|^2$", r"$=16-12+9=13$ → $\sqrt{13}$"], check=sqrt(4 * 4 - 4 * 3 + 9)),
    ch21("19", r"두 벡터 $\vec a=(2,\,1,\,-2)$, $\vec b=(1,\,1,\,0)$ 이 이루는 각의 크기를 $\theta$ 라 할 때, $\cos\theta$ 의 값은?", sqrt(2) / 2, [R(1, 2), sqrt(2) / 2, sqrt(3) / 2, 1, sqrt(2)], 1,
         [r"$\vec a\cdot\vec b=2+1+0=3$, $|\vec a|=3$, $|\vec b|=\sqrt2$", r"$\cos\theta=\dfrac{3}{3\sqrt2}=\dfrac{\sqrt2}{2}$ → $\theta=45^\circ$"],
         check=_va.dot(_vb) / (_va.norm() * _vb.norm())),
    ch21("20", r"점 $(1,\,2,\,3)$ 과 평면 $2x-y+2z=3$ 사이의 거리는?", 1, [R(1, 9), R(1, 3), R(1, 2), R(2, 3), 1], 4,
         [r"$\dfrac{|2\cdot1-2+2\cdot3-3|}{\sqrt{4+1+4}}=\dfrac{3}{3}=1$"], check=R(abs(2 - 2 + 6 - 3), 3)),
]
assert on(x**2 / 3 - y**2 - 1, x=3, y=sqrt(2)) and on(y**2 - 4 * x, x=4, y=4)
assert sorted(Counter(it[2][0] for it in g23).values()) == [4, 4, 4, 4, 4]
unit("23", "📝 2차 실전 모의 4 (선다형 20문항)", "실제 시험처럼 20문항 · 초점 거리 · 초점 삼각형 넓이 · 초점과 점근선 · 접선 · 정사영 각 · 삼수선 · 내분점 · 구 · 벡터 · 점과 평면 거리",
     r"""<h3>실전 모의 4 — 자주 틀리는 곳</h3><ul><li>초점 삼각형에서 $\angle P=90^\circ$ 이면 넓이는 타원·쌍곡선 모두 <b>$b^2$</b> (식을 세워 확인).</li>
<li>쌍곡선의 초점과 점근선 사이 거리 = $b$.</li><li>정사영 각: $\cos\theta=\dfrac{\text{정사영 길이}}{\text{원래 길이}}$ — $\sin$ 을 물으면 한 번 더.</li>
<li>내분점 $m:n$ → $\dfrac{mB+nA}{m+n}$ (순서 주의). 원은 둘레 · 넓이 구별.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g23, 2)])
_all["23"] = units.pop()

# ── 24 🔥 고난도 대비 2 (15문항, 정답 위치 ①~⑤ 3개씩)
import math as _m
_th = [i * 2 * _m.pi / 20000 for i in range(20000)]
# 1 타원 위 P: PA+PF 최댓값 (A 내부, F 오른쪽 초점)
_v1 = max(_m.hypot(5 * _m.cos(s) - 1, 4 * _m.sin(s) - 3) + _m.hypot(5 * _m.cos(s) - 3, 4 * _m.sin(s)) for s in _th)
assert abs(_v1 - 15) < 1e-3 and R(1, 25) + R(9, 16) < 1
# 2 쌍곡선 오른쪽 가지 위 P: PA+PF' 최솟값
_v2 = min(_m.hypot(3 * _m.cosh(s) - 5, 4 * _m.sinh(s) - 8) + _m.hypot(3 * _m.cosh(s) + 5, 4 * _m.sinh(s)) for s in [i / 2000 - 4 for i in range(16001)])
assert abs(_v2 - 14) < 1e-3
# 3 y^2=8x, PF=6 → 삼각형 OPF 넓이
_y3 = sqrt(8 * 4); a3 = R(1, 2) * 2 * _y3
# 4 y^2=4x, 초점 지나고 기울기 1인 현의 길이
_xs4 = solve(Eq((x - 1)**2, 4 * x), x); L4 = sum(_xs4) + 2
# 5 x^2/8+y^2/2=1 위 (2,1) 의 접선과 두 축으로 둘러싸인 넓이
assert on(x**2 / 8 + y**2 / 2 - 1, x=2, y=1)
_tl5 = 2 * x / 8 + y * 1 / 2 - 1
a5 = R(1, 2) * solve(_tl5.subs(y, 0), x)[0] * solve(_tl5.subs(x, 0), y)[0]
# 6 x^2 - y^2/3 = 1 위 (2,3) 의 접선과 두 점근선으로 둘러싸인 삼각형 넓이
assert on(x**2 - y**2 / 3 - 1, x=2, y=3)
_p6 = [solve(Eq(2 * x - s * sqrt(3) * x, 1), x)[0] for s in (1, -1)]
_q6 = [(px, s * sqrt(3) * px) for px, s in zip(_p6, (1, -1))]
a6 = simplify(abs(_q6[0][0] * _q6[1][1] - _q6[1][0] * _q6[0][1]) / 2)
# 7 정육면체 대각선 AG 와 밑면 ABCD 가 이루는 각
_AG = Matrix([2, 2, 2]); c7 = Matrix([2, 2, 0]).norm() / _AG.norm()
# 8 삼수선: PH=3, HQ=4 (Q 는 l 위 수선의 발), AB=6, Q 는 AB 중점 → 삼각형 PAB 넓이
_PQ8 = sqrt(3**2 + 4**2); a8 = R(1, 2) * 6 * _PQ8
# 9 구 (x-1)^2+(y-2)^2+(z-3)^2=r^2: xy평면 단면 16π → yz평면 단면 넓이
_r9 = 16 + 3**2; a9 = (_r9 - 1**2) * pi
# 10 |a|=3, |b|=2, |a-b|=√7 → |2a-3b|
_ab10 = (9 + 4 - 7) / R(2); v10 = sqrt(4 * 9 + 9 * 4 - 12 * _ab10)
# 11 PA+2PB+3PC=0, 삼각형 ABC 넓이 24 → 삼각형 PAB 넓이
_A11, _B11, _C11 = Matrix([0, 0]), Matrix([8, 0]), Matrix([0, 6])
_P11 = (_A11 + 2 * _B11 + 3 * _C11) / 6
assert (_A11 - _P11) + 2 * (_B11 - _P11) + 3 * (_C11 - _P11) == Matrix([0, 0])
_ar = lambda p, q, r: abs((q - p)[0] * (r - p)[1] - (q - p)[1] * (r - p)[0]) / 2
assert _ar(_A11, _B11, _C11) == 24
a11 = _ar(_P11, _A11, _B11)
# 12 평면 x+y+z=3 위의 점 X 에 대하여 PX+XQ 최솟값, P(1,2,3), Q(3,2,1)
_P12, _Q12, _n12 = Matrix([1, 2, 3]), Matrix([3, 2, 1]), Matrix([1, 1, 1])
_s12 = solve(Eq((_P12 + k * _n12).dot(_n12), 3), k)[0]
_Pr12 = _P12 + 2 * _s12 * _n12
v12 = (_Pr12 - _Q12).norm()
# 13 직선 x=y=z 와 평면 x+y=0 이 이루는 각 θ → cos θ
_s13 = abs(Matrix([1, 1, 1]).dot(Matrix([1, 1, 0]))) / (sqrt(3) * sqrt(2)); c13b = sqrt(1 - _s13**2)
# 14 구 (x-1)^2+(y+1)^2+(z-2)^2=9 위 (3,1,3) 의 접평면과 원점 사이 거리
assert (3 - 1)**2 + (1 + 1)**2 + (3 - 2)**2 == 9
_n14 = Matrix([2, 2, 1]); _d14 = _n14.dot(Matrix([3, 1, 3]))
v14 = abs(_d14) / _n14.norm()
# 15 타원 x^2/12 + y^2/4 = 1 위의 점 (x, y) 에서 x+2y 의 최댓값
_v15 = max(sqrt(12).evalf() * _m.cos(s) + 2 * 2 * _m.sin(s) for s in _th)
assert abs(_v15 - 2 * _m.sqrt(7)) < 1e-6

g24 = [
    ch21("1", r"타원 $\dfrac{x^2}{25}+\dfrac{y^2}{16}=1$ 의 한 초점을 $F(3,\,0)$, 점 $A(1,\,3)$ 이라 하자. 타원 위의 점 P 에 대하여 $\overline{PA}+\overline{PF}$ 의 최댓값은?", 15, [12, 13, 14, 15, 16], 3,
         [r"다른 초점 $F'(-3,\,0)$: $\overline{PF}=2a-\overline{PF'}=10-\overline{PF'}$", r"$\overline{PA}+\overline{PF}=10+(\overline{PA}-\overline{PF'})\le10+\overline{AF'}$ (삼각형 부등식)", r"$\overline{AF'}=\sqrt{16+9}=5$ → 최댓값 $15$ (P 가 직선 $F'A$ 의 연장선 위)"]),
    ch21("2", r"쌍곡선 $\dfrac{x^2}{9}-\dfrac{y^2}{16}=1$ 의 두 초점을 $F(5,\,0)$, $F'(-5,\,0)$ 이라 하자. 오른쪽 가지 위의 점 P 와 점 $A(5,\,8)$ 에 대하여 $\overline{PA}+\overline{PF'}$ 의 최솟값은?", 14, [14, 15, 16, 17, 18], 0,
         [r"오른쪽 가지: $\overline{PF'}-\overline{PF}=2a=6$ → $\overline{PF'}=\overline{PF}+6$", r"$\overline{PA}+\overline{PF'}=\overline{PA}+\overline{PF}+6\ge\overline{AF}+6$", r"$\overline{AF}=8$ → 최솟값 $14$ (선분 AF 가 오른쪽 가지와 만나는 점)"]),
    ch21("3", r"포물선 $y^2=8x$ 의 초점을 F, 원점을 O 라 하자. 포물선 위의 점 P 에 대하여 $\overline{PF}=6$ 일 때, 삼각형 OPF 의 넓이는?", a3, [2 * sqrt(2), 4, 4 * sqrt(2), 6, 8], 2,
         [r"$4p=8$ → 초점 $(2,0)$, 준선 $x=-2$", r"$\overline{PF}=x+2=6$ → $x=4$, $y^2=32$ → $|y|=4\sqrt2$", r"넓이 $=\frac12\cdot\overline{OF}\cdot|y|=\frac12\cdot2\cdot4\sqrt2=4\sqrt2$"]),
    ch21("4", r"포물선 $y^2=4x$ 의 초점을 지나고 기울기가 $1$ 인 직선이 포물선과 만나는 두 점을 A, B 라 할 때, 선분 AB 의 길이는?", L4, [4, 5, 6, 7, 8], 4,
         [r"초점 $(1,0)$, 직선 $y=x-1$ 대입: $x^2-6x+1=0$ → $x_A+x_B=6$", r"$\overline{AB}=\overline{AF}+\overline{BF}=(x_A+1)+(x_B+1)=8$"]),
    ch21("5", r"타원 $\dfrac{x^2}{8}+\dfrac{y^2}{2}=1$ 위의 점 $(2,\,1)$ 에서의 접선과 $x$ 축, $y$ 축으로 둘러싸인 삼각형의 넓이는?", a5, [2, 4, 5, 6, 8], 1,
         [r"접선 $\dfrac{2x}{8}+\dfrac{1\cdot y}{2}=1$ → $\dfrac x4+\dfrac y2=1$", r"절편 $(4,0)$, $(0,2)$ → 넓이 $\frac12\cdot4\cdot2=4$"]),
    ch21("6", r"쌍곡선 $x^2-\dfrac{y^2}{3}=1$ 위의 점 $(2,\,3)$ 에서의 접선과 두 점근선으로 둘러싸인 삼각형의 넓이는?", a6, [1, sqrt(2), sqrt(3), 2, sqrt(5)], 2,
         [r"접선 $2x-\dfrac{3y}{3}=1$ → $y=2x-1$, 점근선 $y=\pm\sqrt3x$", r"교점 $(2+\sqrt3,\ 3+2\sqrt3)$, $(2-\sqrt3,\ 3-2\sqrt3)$", r"넓이 $\frac12|x_1y_2-x_2y_1|=\sqrt3$ (언제나 $ab$ 와 같아요)"]),
    ch21("7", r"한 모서리의 길이가 $2$ 인 정육면체 ABCD-EFGH 에서 대각선 AG 와 평면 ABCD 가 이루는 각의 크기를 $\theta$ 라 할 때, $\cos\theta$ 의 값은?", c7, [R(1, 3), sqrt(3) / 3, R(2, 3), sqrt(2) / 2, sqrt(6) / 3], 4,
         [r"AG 의 평면 ABCD 위로의 정사영 = AC", r"$\overline{AC}=2\sqrt2$, $\overline{AG}=2\sqrt3$", r"$\cos\theta=\dfrac{2\sqrt2}{2\sqrt3}=\dfrac{\sqrt6}{3}$"]),
    ch21("8", r"평면 $\alpha$ 밖의 점 P 에서 $\alpha$ 에 내린 수선의 발을 H, H 에서 $\alpha$ 위의 직선 $l$ 에 내린 수선의 발을 Q 라 하자. $\overline{PH}=3$, $\overline{HQ}=4$ 이고 직선 $l$ 위의 두 점 A, B 가 $\overline{QA}=\overline{QB}=3$ 일 때, 삼각형 PAB 의 넓이는?", a8, [15, 18, 20, 24, 30], 0,
         [r"삼수선 정리: $\overline{PH}\perp\alpha$, $\overline{HQ}\perp l$ → $\overline{PQ}\perp l$", r"$\overline{PQ}=\sqrt{9+16}=5$ = 삼각형 PAB 의 높이", r"넓이 $=\frac12\cdot6\cdot5=15$"]),
    ch21("9", r"구 $(x-1)^2+(y-2)^2+(z-3)^2=r^2$ 과 $xy$ 평면이 만나서 생기는 원의 넓이가 $16\pi$ 일 때, 이 구와 $yz$ 평면이 만나서 생기는 원의 넓이는?", a9, [16 * pi, 20 * pi, 21 * pi, 24 * pi, 25 * pi], 3,
         [r"$xy$ 평면까지 거리 $=|z|=3$ → $r^2-9=16$ → $r^2=25$", r"$yz$ 평면까지 거리 $=|x|=1$ → 반지름$^2=25-1=24$", r"넓이 $24\pi$"]),
    ch21("10", r"$|\vec a|=3$, $|\vec b|=2$, $|\vec a-\vec b|=\sqrt7$ 일 때, $|2\vec a-3\vec b|$ 의 값은?", v10, [5, 6, 7, 2 * sqrt(13), 8], 1,
         [r"$|\vec a-\vec b|^2=9+4-2\vec a\cdot\vec b=7$ → $\vec a\cdot\vec b=3$", r"$|2\vec a-3\vec b|^2=4\cdot9+9\cdot4-12\cdot3=36$", r"$|2\vec a-3\vec b|=6$"]),
    ch21("11", r"넓이가 $24$ 인 삼각형 ABC 와 점 P 가 $\overrightarrow{PA}+2\overrightarrow{PB}+3\overrightarrow{PC}=\vec0$ 을 만족시킬 때, 삼각형 PAB 의 넓이는?", a11, [4, 6, 8, 10, 12], 4,
         [r"$\vec p=\dfrac{\vec a+2\vec b+3\vec c}{6}$ (위치벡터)", r"넓이 비 $\triangle\mathrm{PBC}:\triangle\mathrm{PCA}:\triangle\mathrm{PAB}=1:2:3$ (계수 순서대로 마주 보는 삼각형)", r"$\triangle\mathrm{PAB}=24\cdot\frac36=12$"]),
    ch21("12", r"두 점 $P(1,\,2,\,3)$, $Q(3,\,2,\,1)$ 과 평면 $x+y+z=3$ 위의 점 X 에 대하여 $\overline{PX}+\overline{XQ}$ 의 최솟값은?", v12, [4, 2 * sqrt(5), 3 * sqrt(3), 4 * sqrt(2), 6], 1,
         [r"P, Q 모두 $x+y+z>3$ 쪽 (같은 쪽) → P 를 평면에 대칭이동", r"P 에서 내린 수선의 발 $(0,1,2)$ → 대칭점 $P'(-1,\,0,\,1)$", r"최솟값 $\overline{P'Q}=\sqrt{16+4+0}=2\sqrt5$"]),
    ch21("13", r"직선 $x=y=z$ 와 평면 $x+y=0$ 이 이루는 각의 크기를 $\theta$ 라 할 때, $\cos\theta$ 의 값은?", c13b, [R(1, 6), R(1, 3), R(1, 2), sqrt(3) / 3, sqrt(2) / 2], 3,
         [r"방향벡터 $(1,1,1)$, 법선벡터 $(1,1,0)$", r"직선과 평면: $\sin\theta=\dfrac{|1+1+0|}{\sqrt3\sqrt2}=\dfrac{\sqrt6}{3}$ (법선과 이루는 각의 여각)", r"$\cos\theta=\sqrt{1-\frac69}=\dfrac{\sqrt3}{3}$"]),
    ch21("14", r"구 $(x-1)^2+(y+1)^2+(z-2)^2=9$ 위의 점 $(3,\,1,\,3)$ 에서 이 구에 접하는 평면과 원점 사이의 거리는?", v14, [R(11, 3), 4, R(13, 3), R(14, 3), 5], 0,
         [r"법선벡터 = 중심 → 접점: $(2,\,2,\,1)$", r"접평면 $2(x-3)+2(y-1)+(z-3)=0$ → $2x+2y+z=11$", r"원점까지 거리 $\dfrac{11}{\sqrt{4+4+1}}=\dfrac{11}{3}$"]),
    ch21("15", r"타원 $\dfrac{x^2}{12}+\dfrac{y^2}{4}=1$ 위의 점 $(x,\,y)$ 에 대하여 $x+2y$ 의 최댓값은?", 2 * sqrt(7), [4, 2 * sqrt(5), 2 * sqrt(7), 6, 4 * sqrt(3)], 2,
         [r"$x+2y=k$ 가 타원에 접할 때 최대: $y=-\frac12x+\frac k2$", r"접선 조건 $\left(\frac k2\right)^2=a^2m^2+b^2=12\cdot\frac14+4=7$", r"$k=2\sqrt7$ (최댓값)"]),
]
assert sorted(Counter(it[2][0] for it in g24).values()) == [3, 3, 3, 3, 3]
assert all(g24[i][2][0] != g24[i + 1][2][0] for i in range(len(g24) - 1))
unit("24", "🔥 고난도 대비 2 (15문항)", "초점 거리 최대 · 최소 · 초점현 · 접선과 넓이 · 점근선 삼각형 · 정육면체 각 · 삼수선 넓이 · 구의 단면 · 벡터 크기 · 넓이 비 · 대칭이동 최솟값 · 접평면",
     r"""<h3>🔥 고난도 2 — 이렇게 접근</h3><ul><li>거리 합 최대 · 최소: 한 초점 거리를 <b>다른 초점</b>으로 바꾼 뒤(타원 $2a-$, 쌍곡선 $\pm2a$) 삼각형 부등식.</li>
<li>쌍곡선 접선과 두 점근선이 만드는 삼각형 넓이 = $ab$ (항상 일정).</li>
<li>$\overrightarrow{PA}+m\overrightarrow{PB}+n\overrightarrow{PC}=\vec0$ → 넓이 비 $\triangle\mathrm{PBC}:\triangle\mathrm{PCA}:\triangle\mathrm{PAB}=1:m:n$.</li>
<li>평면 위 점까지 거리 합 최소: 같은 쪽이면 <b>대칭점</b>, 다른 쪽이면 그냥 선분.</li>
<li>직선과 평면이 이루는 각: 법선과의 각으로 $\sin\theta$ 가 먼저 나와요.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g24, 3)])
_all["24"] = units.pop()

# ── 25 📝 2차 실전 모의 5 (선다형 20문항, 정답 위치 ①~⑤ 4개씩 · 같은 번호 연속 없음)
P25 = [1, 3, 0, 4, 2, 0, 3, 1, 4, 2, 4, 1, 3, 0, 2, 3, 0, 2, 4, 1]
assert all(P25[i] != P25[i + 1] for i in range(19))


def ar25(v, step, pos):
    v, step = nsimplify(v), nsimplify(step)
    return [v + step * (i - pos) for i in range(5)]


_A25, _B25 = Matrix([1, -1, 2]), Matrix([7, 5, -4])
_M25 = (2 * _B25 + _A25) / 3
_k25 = solve(Eq(1 + 4 + 9 - k, 9), k)[0]
_a25, _b25 = Matrix([1, 1, 0]), Matrix([1, 0, 1])
_cos25 = _a25.dot(_b25) / (_a25.norm() * _b25.norm())
_k19 = solve(Eq(Matrix([1, 2, k]).dot(Matrix([3, -1, 2])), 0), k)[0]
g25 = [
    ch21("1", r"포물선 $y^2=12x$ 위의 점 P 에서 초점까지의 거리가 $7$ 일 때, 점 P 의 $x$ 좌표는?", 4, ar25(4, 1, P25[0]), P25[0],
         [r"$4p=12$ → $p=3$, 준선 $x=-3$", r"(P 에서 초점) = (P 에서 준선) $=x+3=7$", r"$x=4$"], check=7 - 3),
    ch21("2", r"포물선 $x^2=-8y$ 의 초점의 좌표가 $(0,\,k)$ 일 때, $k$ 의 값은?", -2, ar25(-2, 1, P25[1]), P25[1],
         [r"$x^2=4py$ 꼴: $4p=-8$ → $p=-2$", r"초점 $(0,\,-2)$ — 아래로 열린 포물선"]),
    ch21("3", r"타원 $\dfrac{x^2}{9}+\dfrac{y^2}{5}=1$ 의 두 초점 사이의 거리는?", 4, [4, 5, 6, 8, 10], P25[2],
         [r"$c^2=a^2-b^2=9-5=4$ → $c=2$", r"두 초점 $(\pm2,\,0)$ → 거리 $4$"], check=2 * sqrt(9 - 5)),
    ch21("4", r"타원 $\dfrac{x^2}{a^2}+\dfrac{y^2}{16}=1$ 의 한 초점이 $(3,\,0)$ 일 때, 이 타원의 장축의 길이는? (단, $a>4$)", 10, ar25(10, 1, P25[3]), P25[3],
         [r"$c^2=a^2-16=9$ → $a^2=25$", r"장축 $2a=10$ (단축 $2b=8$ 과 헷갈리지 않기)"], check=2 * sqrt(16 + 9)),
    ch21("5", r"타원 $\dfrac{x^2}{25}+\dfrac{y^2}{9}=1$ 의 두 초점을 F, F' 이라 하자. 타원 위의 점 P 에 대하여 $\overline{\mathrm{PF}}=3$ 일 때, $\overline{\mathrm{PF'}}$ 의 값은?", 7, ar25(7, 1, P25[4]), P25[4],
         [r"타원의 정의: $\overline{PF}+\overline{PF'}=2a=10$", r"$\overline{PF'}=10-3=7$"], check=10 - 3),
    ch21("6", r"쌍곡선 $\dfrac{x^2}{4}-\dfrac{y^2}{12}=1$ 의 점근선 가운데 기울기가 양수인 직선의 기울기는?", sqrt(3), [sqrt(3), 2, sqrt(5), sqrt(6), 3], P25[5],
         [r"점근선 $y=\pm\dfrac ba x$", r"$a=2,\ b=2\sqrt3$ → 기울기 $\sqrt3$"], check=2 * sqrt(3) / 2),
    ch21("7", r"쌍곡선 $\dfrac{x^2}{9}-\dfrac{y^2}{16}=1$ 의 두 초점을 $\mathrm F(5,\,0)$, $\mathrm{F'}(-5,\,0)$ 이라 하자. 제1사분면 위의 점 P 가 쌍곡선 위에 있고 $\overline{\mathrm{PF}}=10$ 일 때, $\overline{\mathrm{PF'}}$ 의 값은?", 16, ar25(16, 2, P25[6]), P25[6],
         [r"제1사분면 → 오른쪽 가지 → F 에 더 가까움", r"$\overline{PF'}-\overline{PF}=2a=6$", r"$\overline{PF'}=16$ ($4$ 는 왼쪽 가지일 때)"], check=10 + 6),
    ch21("8", r"두 초점이 $(\pm5,\,0)$ 이고 주축의 길이가 $6$ 인 쌍곡선의 점근선 가운데 기울기가 양수인 직선의 기울기는?", R(4, 3), [1, R(4, 3), R(3, 2), R(5, 3), 2], P25[7],
         [r"$a=3,\ c=5$ → $b^2=25-9=16$", r"점근선 기울기 $\dfrac ba=\dfrac43$"], check=sqrt(25 - 9) / 3),
    ch21("9", r"포물선 $y^2=8x$ 위의 점 $(2,\,4)$ 에서의 접선의 $y$ 절편은?", 2, ar25(2, 1, P25[8]), P25[8],
         [r"$p=2$: 접선 $y_1y=2p(x+x_1)$ → $4y=4(x+2)$", r"$y=x+2$ → $y$ 절편 $2$"], check=4 - diff(2 * sqrt(2 * x), x).subs(x, 2) * 2),
    ch21("10", r"타원 $\dfrac{x^2}{8}+\dfrac{y^2}{2}=1$ 위의 점 $(2,\,1)$ 에서의 접선의 $x$ 절편은?", 4, ar25(4, 1, P25[9]), P25[9],
         [r"접선 $\dfrac{x_1x}{8}+\dfrac{y_1y}{2}=1$ → $\dfrac{2x}{8}+\dfrac y2=1$", r"$y=0$: $\dfrac x4=1$ → $x=4$"], check=solve(Eq(2 * x / 8, 1), x)[0]),
    ch21("11", r"포물선 $y^2=8x$ 에 접하고 기울기가 $2$ 인 직선의 $y$ 절편은?", 1, ar25(1, R(1, 4), P25[10]), P25[10],
         [r"기울기 $m$ 인 접선: $y=mx+\dfrac pm$ ($p=2$)", r"$y=2x+1$ → $y$ 절편 $1$"], check=R(2, 2)),
    ch21("12", r"좌표공간의 두 점 $\mathrm A(1,\,2,\,3)$, $\mathrm B(4,\,-2,\,3)$ 사이의 거리는?", 5, [4, 5, 6, 7, 8], P25[11],
         [r"$\sqrt{3^2+(-4)^2+0^2}=5$"], check=(Matrix([4, -2, 3]) - Matrix([1, 2, 3])).norm()),
    ch21("13", r"두 점 $\mathrm A(1,\,-1,\,2)$, $\mathrm B(7,\,5,\,-4)$ 에 대하여 선분 AB 를 $2:1$ 로 내분하는 점의 좌표를 $(a,\,b,\,c)$ 라 할 때, $a+b+c$ 의 값은?", 6, ar25(6, 1, P25[12]), P25[12],
         [r"$\left(\dfrac{2\cdot7+1}{3},\ \dfrac{2\cdot5-1}{3},\ \dfrac{2\cdot(-4)+2}{3}\right)=(5,\,3,\,-2)$", r"$5+3-2=6$"], check=sum(_M25)),
    ch21("14", r"구 $x^2+y^2+z^2-2x+4y-6z+k=0$ 의 반지름의 길이가 $3$ 일 때, 상수 $k$ 의 값은?", 5, ar25(5, 1, P25[13]), P25[13],
         [r"$(x-1)^2+(y+2)^2+(z-3)^2=14-k$", r"$14-k=9$ → $k=5$"], check=_k25),
    ch21("15", r"좌표공간의 점 $(3,\,4,\,5)$ 와 $x$ 축 사이의 거리는?", sqrt(41), [5, sqrt(34), sqrt(41), 7, sqrt(50)], P25[14],
         [r"$x$ 축 위의 가장 가까운 점 $(3,\,0,\,0)$", r"거리 $\sqrt{4^2+5^2}=\sqrt{41}$ ($y,\,z$ 좌표만 씀)"], check=sqrt(16 + 25)),
    ch21("16", r"넓이가 $10$ 인 평면도형을 이 도형이 놓인 평면과 $30^\circ$ 의 각을 이루는 평면 위로 정사영한 도형의 넓이는?", 5 * sqrt(3), [5, 6, 5 * sqrt(2), 5 * sqrt(3), 10], P25[15],
         [r"정사영 넓이 $S'=S\cos\theta$", r"$10\cos30^\circ=10\times\dfrac{\sqrt3}2=5\sqrt3$"], check=10 * cos(pi / 6)),
    ch21("17", r"두 평면벡터 $\vec a=(2,\,-1)$, $\vec b=(1,\,3)$ 에 대하여 $\vec a\cdot\vec b$ 의 값은?", -1, ar25(-1, 1, P25[16]), P25[16],
         [r"$2\times1+(-1)\times3=-1$"], check=Matrix([2, -1]).dot(Matrix([1, 3]))),
    ch21("18", r"$|\vec a|=2$, $|\vec b|=3$, $\vec a\cdot\vec b=3$ 일 때, $|\vec a-\vec b|$ 의 값은?", sqrt(7), [sqrt(5), sqrt(6), sqrt(7), 2 * sqrt(2), 3], P25[17],
         [r"$|\vec a-\vec b|^2=|\vec a|^2-2\vec a\cdot\vec b+|\vec b|^2=4-6+9=7$", r"$|\vec a-\vec b|=\sqrt7$"], check=sqrt(4 - 6 + 9)),
    ch21("19", r"두 공간벡터 $\vec a=(1,\,2,\,k)$, $\vec b=(3,\,-1,\,2)$ 가 서로 수직일 때, $k$ 의 값은?", _k19, ar25(_k19, R(1, 2), P25[18]), P25[18],
         [r"수직 ⇔ $\vec a\cdot\vec b=0$", r"$3-2+2k=0$ → $k=-\dfrac12$"]),
    ch21("20", r"두 공간벡터 $\vec a=(1,\,1,\,0)$, $\vec b=(1,\,0,\,1)$ 가 이루는 각의 크기를 $\theta$ 라 할 때, $\cos\theta$ 의 값은?", R(1, 2), [R(1, 3), R(1, 2), R(2, 3), R(3, 4), 1], P25[19],
         [r"$\vec a\cdot\vec b=1$, $|\vec a|=|\vec b|=\sqrt2$", r"$\cos\theta=\dfrac{1}{\sqrt2\cdot\sqrt2}=\dfrac12$ ($\theta=60^\circ$)"], check=_cos25),
]
assert sorted(Counter(it[2][0] for it in g25).values()) == [4, 4, 4, 4, 4]
assert all(g25[i][2][0] != g25[i + 1][2][0] for i in range(len(g25) - 1))
unit("25", "📝 2차 실전 모의 5 (선다형 20문항)", "포물선 정의 · 초점 · 타원 초점 거리 · 장축 · 정의 · 점근선 · 쌍곡선 가지 · 접선 3 · 두 점 거리 · 내분점 · 구 · 축까지 거리 · 정사영 · 내적 · 벡터 크기 · 수직 · 이루는 각",
     r"""<h3>실전 모의 5 — 40분</h3><ul><li>정의로 바꾸기: 포물선 (초점 거리 = 준선 거리) · 타원 (합 $2a$) · 쌍곡선 (차 $2a$, <b>어느 가지</b>인지 먼저).</li>
<li>접선: 점이 주어지면 $x_1x,\ y_1y$ 꼴, 기울기가 주어지면 $y=mx+\frac pm$ · $y=mx\pm\sqrt{a^2m^2+b^2}$.</li>
<li>공간: 축까지 거리는 <b>나머지 두 좌표</b>로 · 정사영 넓이 $S\cos\theta$.</li>
<li>벡터 크기는 제곱해서 내적으로: $|\vec a-\vec b|^2=|\vec a|^2-2\vec a\cdot\vec b+|\vec b|^2$.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g25, 2)])
_all["25"] = units.pop()

# ── 26 📝 2차 실전 모의 6 (선다형 20문항, 정답 위치 ①~⑤ 4개씩 · 같은 번호 연속 없음)
P26 = [2, 4, 1, 3, 0, 2, 0, 4, 3, 1, 4, 2, 0, 3, 1, 0, 2, 4, 1, 3]
assert all(P26[i] != P26[i + 1] for i in range(19))
_a26 = solve(Eq((6 - 2)**2, 8 * (k - 1)), k)[0]
_m26 = (Matrix([1, 2, 3]) + Matrix([3, 6, -1])) / 2
_g26 = (Matrix([1, 2, 3]) + Matrix([4, -1, 2]) + Matrix([1, 5, -2])) / 3
_ab26 = (19 - 9 - 4) / R(2)
_k26 = solve(Eq(Matrix([1, k, 2]).dot(Matrix([k, 3, -1])), 0), k)[0]
g26 = [
    ch21("1", r"포물선 $y^2=-12x$ 의 준선의 방정식이 $x=k$ 일 때, 상수 $k$ 의 값은?", 3, ar25(3, 1, P26[0]), P26[0],
         [r"$y^2=4px$ 꼴: $4p=-12$ → $p=-3$ (왼쪽으로 열림)", r"초점 $(-3,\,0)$, 준선 $x=3$"], check=12 / R(4)),
    ch21("2", r"포물선 $x^2=8y$ 위의 점 P 에서 준선까지의 거리가 $6$ 일 때, 점 P 의 $y$ 좌표는?", 4, ar25(4, 1, P26[1]), P26[1],
         [r"$4p=8$ → $p=2$, 준선 $y=-2$", r"준선까지 거리 $=y+2=6$ → $y=4$"], check=6 - 2),
    ch21("3", r"꼭짓점이 $(1,\,2)$ 이고 초점이 $(3,\,2)$ 인 포물선이 점 $(a,\,6)$ 을 지날 때, $a$ 의 값은?", _a26, ar25(_a26, 1, P26[2]), P26[2],
         [r"꼭짓점에서 초점까지 $p=2$ (오른쪽) → $(y-2)^2=8(x-1)$", r"$(6-2)^2=16=8(a-1)$ → $a=3$"]),
    ch21("4", r"타원 $\dfrac{x^2}{16}+\dfrac{y^2}{7}=1$ 의 두 초점을 F, F' 이라 하자. 타원 위의 점 P (단, P 는 $x$ 축 위에 있지 않음)에 대하여 삼각형 $\mathrm{PFF'}$ 의 둘레의 길이는?", 14, ar25(14, 1, P26[3]), P26[3],
         [r"$a=4$, $c^2=16-7=9$ → $c=3$", r"둘레 $=(\overline{PF}+\overline{PF'})+\overline{FF'}=2a+2c=8+6=14$"], check=2 * 4 + 2 * sqrt(16 - 7)),
    ch21("5", r"두 초점이 $(0,\,4)$, $(0,\,-4)$ 이고 장축의 길이가 $10$ 인 타원의 단축의 길이는?", 6, ar25(6, 1, P26[4]), P26[4],
         [r"초점이 $y$ 축 위 → 장축도 $y$ 축 방향, 반장축 $5$", r"$b^2=5^2-4^2=9$ → $b=3$", r"단축 $2b=6$"], check=2 * sqrt(25 - 16)),
    ch21("6", r"타원 $\dfrac{x^2}{9}+\dfrac{y^2}{4}=1$ 과 직선 $y=x+k$ 가 접할 때, 양수 $k$ 의 값은?", sqrt(13), [sqrt(11), sqrt(12), sqrt(13), sqrt(14), sqrt(15)], P26[5],
         [r"기울기 $m$ 인 접선: $y=mx\pm\sqrt{a^2m^2+b^2}$", r"$k=\sqrt{9\cdot1+4}=\sqrt{13}$"],
         check=[s_ for s_ in solve(Eq(Poly(expand(4 * x**2 + 9 * (x + k)**2 - 36), x).discriminant(), 0), k) if s_ > 0][0]),
    ch21("7", r"쌍곡선 $\dfrac{x^2}{16}-\dfrac{y^2}{9}=1$ 의 두 초점 사이의 거리는?", 10, ar25(10, 1, P26[6]), P26[6],
         [r"쌍곡선은 $c^2=a^2+b^2=25$ (타원과 부호 반대)", r"$c=5$ → 거리 $2c=10$"], check=2 * sqrt(16 + 9)),
    ch21("8", r"쌍곡선 $x^2-\dfrac{y^2}{3}=1$ 위의 점 $(2,\,3)$ 에서의 접선의 기울기는?", 2, ar25(2, 1, P26[7]), P26[7],
         [r"접선 $x_1x-\dfrac{y_1y}{3}=1$ → $2x-y=1$", r"$y=2x-1$ → 기울기 $2$"], check=solve(Eq(2 * x - y, 1), y)[0].coeff(x)),
    ch21("9", r"꼭짓점이 $(\pm1,\,0)$ 이고 점근선이 $y=\pm2x$ 인 쌍곡선의 초점 가운데 $x$ 좌표가 양수인 점의 $x$ 좌표는?", sqrt(5), [sqrt(2), sqrt(3), 2, sqrt(5), sqrt(6)], P26[8],
         [r"$a=1$, 점근선 기울기 $\dfrac ba=2$ → $b=2$", r"$c^2=a^2+b^2=5$ → $c=\sqrt5$"], check=sqrt(1 + 4)),
    ch21("10", r"포물선 $y^2=4x$ 의 초점을 지나는 직선이 포물선과 두 점 A, B 에서 만난다. 두 점 A, B 의 $x$ 좌표의 합이 $6$ 일 때, 선분 AB 의 길이는?", 8, ar25(8, 1, P26[9]), P26[9],
         [r"$p=1$, 준선 $x=-1$", r"$\overline{AF}=x_A+1$, $\overline{BF}=x_B+1$ (정의)", r"$\overline{AB}=\overline{AF}+\overline{BF}=6+2=8$"], check=6 + 2 * 1),
    ch21("11", r"점 $\mathrm A(2,\,-3,\,4)$ 를 $xy$ 평면에 대하여 대칭이동한 점을 B, $x$ 축에 대하여 대칭이동한 점을 C 라 할 때, 선분 BC 의 길이는?", 6, ar25(6, 1, P26[10]), P26[10],
         [r"$xy$ 평면 대칭: $z$ 부호만 → $\mathrm B(2,\,-3,\,-4)$", r"$x$ 축 대칭: $y,\,z$ 부호 → $\mathrm C(2,\,3,\,-4)$", r"$\overline{BC}=|3-(-3)|=6$"],
         check=(Matrix([2, 3, -4]) - Matrix([2, -3, -4])).norm()),
    ch21("12", r"두 점 $\mathrm A(1,\,2,\,3)$, $\mathrm B(3,\,6,\,-1)$ 에 대하여 선분 AB 의 중점과 원점 사이의 거리는?", sqrt(21), [sqrt(17), sqrt(19), sqrt(21), sqrt(23), 5], P26[11],
         [r"중점 $(2,\,4,\,1)$", r"거리 $\sqrt{4+16+1}=\sqrt{21}$"], check=_m26.norm()),
    ch21("13", r"구 $(x-1)^2+(y+2)^2+(z-3)^2=25$ 와 $xy$ 평면이 만나서 생기는 원의 반지름의 길이는?", 4, ar25(4, 1, P26[12]), P26[12],
         [r"중심 $(1,\,-2,\,3)$ 에서 $xy$ 평면까지 거리 $=|z|=3$", r"단면 반지름 $\sqrt{5^2-3^2}=4$"], check=sqrt(25 - 9)),
    ch21("14", r"세 점 $\mathrm A(1,\,2,\,3)$, $\mathrm B(4,\,-1,\,2)$, $\mathrm C(1,\,5,\,-2)$ 를 꼭짓점으로 하는 삼각형의 무게중심의 좌표를 $(a,\,b,\,c)$ 라 할 때, $a+b+c$ 의 값은?", 5, ar25(5, 1, P26[13]), P26[13],
         [r"무게중심 $=\left(\dfrac{1+4+1}3,\ \dfrac{2-1+5}3,\ \dfrac{3+2-2}3\right)=(2,\,2,\,1)$", r"$a+b+c=5$"], check=sum(_g26)),
    ch21("15", r"길이가 $8$ 인 선분 AB 와 평면 $\alpha$ 가 이루는 각의 크기가 $60^\circ$ 일 때, 선분 AB 의 평면 $\alpha$ 위로의 정사영의 길이는?", 4, [2, 4, 4 * sqrt(2), 4 * sqrt(3), 8], P26[14],
         [r"정사영의 길이 $=\overline{AB}\cos\theta$", r"$8\cos60^\circ=8\times\dfrac12=4$"], check=8 * cos(pi / 3)),
    ch21("16", r"평면 $\alpha$ 밖의 점 P 에서 $\alpha$ 에 내린 수선의 발을 H, $\alpha$ 위의 직선 $l$ 에 내린 수선의 발을 Q 라 하자. $\overline{\mathrm{PH}}=3$, $\overline{\mathrm{HQ}}=4$ 일 때, $\overline{\mathrm{PQ}}$ 의 값은?", 5, ar25(5, 1, P26[15]), P26[15],
         [r"삼수선의 정리: $\overline{PH}\perp\alpha$, $\overline{PQ}\perp l$ 이면 $\overline{HQ}\perp l$", r"삼각형 PHQ 는 $\angle\mathrm{PHQ}=90^\circ$ 인 직각삼각형", r"$\overline{PQ}=\sqrt{3^2+4^2}=5$"], check=sqrt(9 + 16)),
    ch21("17", r"두 평면벡터 $\vec a=(2,\,1)$, $\vec b=(-1,\,3)$ 에 대하여 $|2\vec a-\vec b|$ 의 값은?", sqrt(26), [sqrt(22), sqrt(24), sqrt(26), sqrt(28), sqrt(30)], P26[16],
         [r"$2\vec a-\vec b=(4+1,\ 2-3)=(5,\,-1)$", r"크기 $\sqrt{25+1}=\sqrt{26}$"], check=(2 * Matrix([2, 1]) - Matrix([-1, 3])).norm()),
    ch21("18", r"$|\vec a|=3$, $|\vec b|=2$, $|\vec a+\vec b|=\sqrt{19}$ 일 때, 두 벡터 $\vec a,\,\vec b$ 가 이루는 각의 크기를 $\theta$ 라 하자. $\cos\theta$ 의 값은?", R(1, 2), [R(-1, 2), R(-1, 6), R(1, 6), R(1, 3), R(1, 2)], P26[17],
         [r"$|\vec a+\vec b|^2=9+2\vec a\cdot\vec b+4=19$ → $\vec a\cdot\vec b=3$", r"$\cos\theta=\dfrac{3}{3\times2}=\dfrac12$ ($\theta=60^\circ$)"], check=_ab26 / 6),
    ch21("19", r"두 공간벡터 $\vec a=(1,\,k,\,2)$, $\vec b=(k,\,3,\,-1)$ 이 서로 수직일 때, $k$ 의 값은?", _k26, ar25(_k26, R(1, 2), P26[18]), P26[18],
         [r"수직 ⇔ $\vec a\cdot\vec b=0$", r"$k+3k-2=0$ → $k=\dfrac12$"]),
    ch21("20", r"점 $(1,\,2)$ 를 지나고 방향벡터가 $\vec u=(3,\,4)$ 인 직선과 원점 사이의 거리는?", R(2, 5), [R(1, 10), R(1, 5), R(3, 10), R(2, 5), R(1, 2)], P26[19],
         [r"직선: $\dfrac{x-1}3=\dfrac{y-2}4$ → $4x-3y+2=0$", r"원점까지 거리 $\dfrac{|2|}{\sqrt{4^2+3^2}}=\dfrac25$"], check=R(2) / sqrt(16 + 9)),
]
assert sorted(Counter(it[2][0] for it in g26).values()) == [4, 4, 4, 4, 4]
assert all(g26[i][2][0] != g26[i + 1][2][0] for i in range(len(g26) - 1))
unit("26", "📝 2차 실전 모의 6 (선다형 20문항)", "준선 · 포물선 거리 · 평행이동 포물선 · 초점 삼각형 둘레 · 세로 타원 · 기울기 접선 · 쌍곡선 초점 · 접선 · 점근선 → 초점 · 초점현 · 대칭이동 · 중점 · 구의 단면 · 무게중심 · 정사영 길이 · 삼수선 · 벡터 크기 · 사잇각 · 수직 · 점과 직선 거리",
     r"""<h3>실전 모의 6 — 40분</h3><ul><li>포물선 거리는 <b>준선까지 거리</b>로 바꾸기 — 초점현 길이 $=x_A+x_B+2p$.</li>
<li>타원 초점 삼각형 둘레 $=2a+2c$, 쌍곡선은 $c^2=a^2+b^2$ (타원 $c^2=a^2-b^2$ 와 반대).</li>
<li>대칭이동: 평면 대칭은 <b>한 좌표</b>, 축 대칭은 <b>두 좌표</b>의 부호를 바꿔요.</li>
<li>삼수선은 직각삼각형 PHQ 로, 벡터 크기는 제곱해서 내적으로.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g26, 2)])
_all["26"] = units.pop()

# ── 27 📝 2차 실전 모의 7 (선다형 20문항, 정답 위치 ①~⑤ 4개씩 · 오답 보기마다 ⚠ 함정 설명)
import random as _random27
_spec27 = []


def c27(n, q, v, steps, step=None, pool=None, traps=(), check=None):
    """traps: [(값, 왜 틀리는지)] — 보기에 반드시 넣고 풀이 끝 ⚠ 줄로 설명. 나머지 보기는 step 간격 또는 pool 에서 가까운 값"""
    if check is not None:
        chk(check, v)
    _spec27.append((n, q, nsimplify(v), steps, step, pool, [(nsimplify(tv), why) for tv, why in traps]))


def _place27(specs):
    rnd = _random27.Random(27)
    need = []
    for n, q, v, steps, step, pool, tr in specs:
        lo = sum(1 for tv, _ in tr if float(tv) < float(v))
        hi = len(tr) - lo
        if pool is not None:
            plo = sum(1 for c in pool if float(nsimplify(c)) < float(v))
            phi = sum(1 for c in pool if float(nsimplify(c)) > float(v))
            need.append([p for p in range(5) if lo <= p <= max(lo, plo) and hi <= 4 - p <= max(hi, phi)])
        else:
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


def _opts27(v, step, pool, p, tr):
    fv = float(v)
    lo = [tv for tv, _ in tr if float(tv) < fv]
    hi = [tv for tv, _ in tr if float(tv) > fv]
    if pool is not None:
        cands = sorted({nsimplify(c) for c in pool} - {v} - {tv for tv, _ in tr}, key=lambda c: abs(float(c) - fv))
        below = [c for c in cands if float(c) < fv]
        above = [c for c in cands if float(c) > fv]
    else:
        st = nsimplify(step)
        below = [v - st * k for k in range(1, 12)]
        above = [v + st * k for k in range(1, 12)]
    for c in below:
        if len(lo) >= p:
            break
        if all(abs(float(c) - float(o)) > 1e-9 for o in lo):
            lo.append(c)
    for c in above:
        if len(hi) >= 4 - p:
            break
        if all(abs(float(c) - float(o)) > 1e-9 for o in hi):
            hi.append(c)
    vals = sorted(lo, key=float) + [v] + sorted(hi, key=float)
    fl = [float(o) for o in vals]
    assert len(vals) == 5 and fl == sorted(fl) and len(set(fl)) == 5 and vals.index(v) == p, (v, vals, p)
    return vals


# 1 포물선 정의 (준선까지 = x + p)
c27(1, r"포물선 $y^2=16x$ 위의 점 P 에서 초점까지의 거리가 $9$ 일 때, 점 P 의 $x$ 좌표는?", 5,
    [r"$4p=16$ → $p=4$, 초점 $(4,\,0)$, 준선 $x=-4$", r"(초점까지 거리) = (준선까지 거리) $=x+4=9$", r"$x=5$"], step=1,
    traps=[(13, r"준선까지 거리를 $x-4$ 로 잘못 세면 $x=13$")], check=9 - 4)
# 2 평행이동한 포물선의 초점
c27(2, r"포물선 $(x-2)^2=8(y+1)$ 의 초점의 좌표를 $(a,\,b)$ 라 할 때, $a+b$ 의 값은?", 3,
    [r"$x^2=8y$ ($p=2$, 초점 $(0,\,2)$) 를 $x$ 축으로 $2$, $y$ 축으로 $-1$ 만큼 평행이동", r"초점 $(0+2,\ 2-1)=(2,\,1)$", r"$a+b=3$"], step=1,
    traps=[(2, r"평행이동을 빼먹고 $x^2=8y$ 의 초점 $(0,\,2)$ 를 쓰면 $2$")], check=2 + (-1 + 2))
# 3 타원 4x²+9y²=36 의 초점 사이 거리
c27(3, r"타원 $4x^2+9y^2=36$ 의 두 초점 사이의 거리는?", 2 * sqrt(5),
    [r"양변을 $36$ 으로 나누면 $\dfrac{x^2}{9}+\dfrac{y^2}{4}=1$", r"$c^2=a^2-b^2=9-4=5$ → $c=\sqrt5$", r"두 초점 사이 거리 $2c=2\sqrt5$"],
    pool=[2, 2 * sqrt(3), 4, 2 * sqrt(6), 6, sqrt(5)],
    traps=[(2 * sqrt(13), r"쌍곡선처럼 $c^2=a^2+b^2=13$ 으로 계산"), (sqrt(5), r"$c$ 만 구하고 $2$ 배를 안 함")], check=2 * sqrt(9 - 4))
# 4 타원 정의 — 거리의 비
c27(4, r"타원 $\dfrac{x^2}{36}+\dfrac{y^2}{20}=1$ 의 두 초점을 F, F' 이라 하자. 타원 위의 점 P 에 대하여 $\overline{\mathrm{PF}}:\overline{\mathrm{PF'}}=1:2$ 일 때, $\overline{\mathrm{PF'}}$ 의 값은?", 8,
    [r"타원의 정의: $\overline{PF}+\overline{PF'}=2a=12$", r"$1:2$ 로 나누면 $\overline{PF}=4$, $\overline{PF'}=8$"], step=1,
    traps=[(4, r"$\overline{PF}$ 를 답으로 고른 것"), (12, r"$2a=12$ 를 그대로 쓴 것")], check=12 * R(2, 3))
# 5 쌍곡선 주축 + 점근선 → 초점 거리
c27(5, r"주축의 길이가 $4$ 이고 점근선이 $y=\pm\dfrac32x$ 인 쌍곡선 $\dfrac{x^2}{a^2}-\dfrac{y^2}{b^2}=1$ 의 두 초점 사이의 거리는?", 2 * sqrt(13),
    [r"주축 $2a=4$ → $a=2$, 점근선 기울기 $\dfrac ba=\dfrac32$ → $b=3$", r"쌍곡선: $c^2=a^2+b^2=13$", r"두 초점 사이 거리 $2c=2\sqrt{13}$"],
    pool=[6, 2 * sqrt(10), 2 * sqrt(11), 4 * sqrt(3), 8],
    traps=[(sqrt(13), r"$c$ 만 구하고 $2$ 배를 안 함"), (2 * sqrt(5), r"타원처럼 $|a^2-b^2|=5$ 로 계산")], check=2 * sqrt(4 + 9))
# 6 쌍곡선 정의 — 어느 가지인지
c27(6, r"쌍곡선 $\dfrac{x^2}{16}-\dfrac{y^2}{9}=1$ 의 두 초점을 $\mathrm F(5,\,0)$, $\mathrm{F'}(-5,\,0)$ 이라 하자. 제2사분면 위의 점 P 가 쌍곡선 위에 있고 $\overline{\mathrm{PF}}=13$ 일 때, $\overline{\mathrm{PF'}}$ 의 값은?", 5,
    [r"제2사분면 → 왼쪽 가지 → F' 에 더 가까움", r"$\overline{PF}-\overline{PF'}=2a=8$", r"$\overline{PF'}=13-8=5$"], step=1,
    traps=[(21, r"오른쪽 가지로 착각해 $13+8$")], check=13 - 8)
# 7 포물선 접선의 x절편
c27(7, r"포물선 $y^2=4x$ 위의 점 $(4,\,4)$ 에서의 접선이 $x$ 축과 만나는 점의 $x$ 좌표는?", -4,
    [r"$p=1$: 접선 $y_1y=2p(x+x_1)$ → $4y=2(x+4)$", r"$y=0$ 이면 $x=-4$", r"(포물선 $y^2=4px$ 위의 점 $(x_1,\,y_1)$ 의 접선은 $x$ 축과 $x=-x_1$ 에서 만남)"], step=1,
    traps=[(4, r"부호를 놓쳐 접점의 $x$ 좌표 $4$ 를 쓴 것")], check=-4)
# 8 쌍곡선의 기울기 접선
c27(8, r"쌍곡선 $\dfrac{x^2}{4}-y^2=1$ 에 접하고 기울기가 $1$ 인 직선 $y=x+k$ 에 대하여 양수 $k$ 의 값은?", sqrt(3),
    [r"쌍곡선의 기울기 $m$ 접선: $y=mx\pm\sqrt{a^2m^2-b^2}$", r"$k=\sqrt{4\cdot1-1}=\sqrt3$"],
    pool=[1, sqrt(2), 2, sqrt(6)],
    traps=[(sqrt(5), r"타원 공식 $\sqrt{a^2m^2+b^2}$ 를 쓰면 $\sqrt5$")],
    check=[s_ for s_ in solve(Eq(Poly(expand(x**2 - 4 * (x + k)**2 - 4), x).discriminant(), 0), k) if s_ > 0][0])
# 9 대칭이동 두 번
_B27, _C27 = Matrix([-2, 3, -1]), Matrix([-2, -3, 1])
c27(9, r"점 $\mathrm A(2,\,3,\,-1)$ 을 $yz$ 평면에 대하여 대칭이동한 점을 B, 원점에 대하여 대칭이동한 점을 C 라 할 때, 선분 BC 의 길이는?", 2 * sqrt(10),
    [r"$yz$ 평면 대칭: $x$ 부호만 → $\mathrm B(-2,\,3,\,-1)$", r"원점 대칭: 세 부호 모두 → $\mathrm C(-2,\,-3,\,1)$", r"$\overline{BC}=\sqrt{0^2+6^2+2^2}=2\sqrt{10}$"],
    pool=[6, 2 * sqrt(11), 4 * sqrt(3), 2 * sqrt(13), sqrt(38)],
    traps=[(4, r"A 와 B 사이 거리 ($x$ 좌표 부호만 다름) — 묻는 건 B 와 C"), (2 * sqrt(14), r"B 대신 A 와 C 사이 거리를 구한 것")],
    check=(_B27 - _C27).norm())
# 10 내분점과 원점 사이 거리
_P27 = (2 * Matrix([-1, 2, 3]) + Matrix([5, -4, 0])) / 3
c27(10, r"두 점 $\mathrm A(-1,\,2,\,3)$, $\mathrm B(5,\,-4,\,0)$ 에 대하여 선분 AB 를 $1:2$ 로 내분하는 점을 P 라 할 때, 선분 OP 의 길이는? (단, O 는 원점)", sqrt(5),
    [r"$1:2$ 내분점 $=\dfrac{1\cdot\mathrm B+2\cdot\mathrm A}{3}=\left(\dfrac{5-2}3,\ \dfrac{-4+4}3,\ \dfrac{0+6}3\right)=(1,\,0,\,2)$", r"$\overline{OP}=\sqrt{1+0+4}=\sqrt5$"],
    pool=[2, sqrt(6), sqrt(7), 2 * sqrt(2), 3],
    traps=[(sqrt(14), r"비를 거꾸로 $(2\mathrm B+\mathrm A)/3=(3,\,-2,\,1)$ 로 두면 $\sqrt{14}$")], check=_P27.norm())
# 11 구와 yz 평면의 단면 넓이
c27(11, r"구 $x^2+y^2+z^2-4x+2y-6z+5=0$ 과 $yz$ 평면이 만나서 생기는 원의 넓이는?", 5 * pi,
    [r"$(x-2)^2+(y+1)^2+(z-3)^2=9$ → 중심 $(2,\,-1,\,3)$, 반지름 $3$", r"중심에서 $yz$ 평면까지 거리 $=|x|=2$", r"단면 반지름$^2=9-4=5$ → 넓이 $5\pi$"],
    pool=[4 * pi, 6 * pi, 7 * pi, 3 * pi],
    traps=[(9 * pi, r"거리를 빼지 않고 구의 반지름 $3$ 으로 계산"), (8 * pi, r"$y$ 좌표 $|-1|$ 를 거리로 쓰면 ($xz$ 평면 단면) $8\pi$")], check=pi * (9 - 4))
# 12 x 축에 접하는 구
c27(12, r"중심이 $(a,\,-3,\,4)$ 이고 $x$ 축에 접하는 구의 반지름의 길이는? (단, $a$ 는 상수)", 5,
    [r"$x$ 축 위의 가장 가까운 점 $(a,\,0,\,0)$", r"중심에서 $x$ 축까지 거리 $=\sqrt{(-3)^2+4^2}=5$ ($y,\,z$ 좌표만 씀)", r"접하면 반지름 $=5$"], step=1,
    traps=[(3, r"$xz$ 평면까지 거리 $|y|=3$"), (4, r"$xy$ 평면까지 거리 $|z|=4$")], check=sqrt(9 + 16))
# 13 정삼각형의 정사영 넓이
c27(13, r"한 변의 길이가 $4$ 인 정삼각형 ABC 가 평면 $\alpha$ 와 $45^\circ$ 의 각을 이룰 때, 삼각형 ABC 의 평면 $\alpha$ 위로의 정사영의 넓이는?", 2 * sqrt(6),
    [r"정삼각형 넓이 $\dfrac{\sqrt3}4\times4^2=4\sqrt3$", r"정사영 넓이 $=S\cos\theta=4\sqrt3\times\dfrac{\sqrt2}2=2\sqrt6$"],
    pool=[2 * sqrt(3), 4, 3 * sqrt(2), 2 * sqrt(5), 6],
    traps=[(4 * sqrt(3), r"$\cos45^\circ$ 를 곱하지 않은 원래 넓이")], check=4 * sqrt(3) * cos(pi / 4))
# 14 삼수선 — 삼각형 넓이
c27(14, r"평면 $\alpha$ 밖의 점 P 에서 $\alpha$ 에 내린 수선의 발을 H, H 에서 $\alpha$ 위의 직선 $l$ 에 내린 수선의 발을 Q 라 하자. 직선 $l$ 위의 점 R 에 대하여 $\overline{\mathrm{PH}}=2$, $\overline{\mathrm{HQ}}=2\sqrt3$, $\overline{\mathrm{QR}}=3$ 일 때, 삼각형 PQR 의 넓이는?", 6,
    [r"삼수선의 정리: $\overline{PH}\perp\alpha$, $\overline{HQ}\perp l$ 이면 $\overline{PQ}\perp l$", r"$\overline{PQ}=\sqrt{2^2+(2\sqrt3)^2}=4$", r"$\angle\mathrm{PQR}=90^\circ$ → 넓이 $\dfrac12\times4\times3=6$"], step=1,
    traps=[(3, r"높이를 $\overline{PH}=2$ 로 쓰면 $3$")], check=R(1, 2) * sqrt(4 + 12) * 3)
# 15 수직 조건 (a + t b) ⊥ b
_a15, _b15 = Matrix([3, -1]), Matrix([1, 2])
_t15 = solve(Eq((_a15 + k * _b15).dot(_b15), 0), k)[0]
c27(15, r"두 평면벡터 $\vec a=(3,\,-1)$, $\vec b=(1,\,2)$ 에 대하여 벡터 $\vec a+t\vec b$ 가 벡터 $\vec b$ 와 수직일 때, 실수 $t$ 의 값은?", _t15,
    [r"$(\vec a+t\vec b)\cdot\vec b=\vec a\cdot\vec b+t|\vec b|^2=0$", r"$\vec a\cdot\vec b=3-2=1$, $|\vec b|^2=5$", r"$1+5t=0$ → $t=-\dfrac15$"], step=R(1, 5),
    traps=[(-10, r"$\vec a$ 와 수직으로 잘못 놓으면 $|\vec a|^2+t\,\vec a\cdot\vec b=10+t=0$")])
# 16 사잇각 120° 일 때 크기
c27(16, r"$|\vec a|=2$, $|\vec b|=3$ 이고 두 벡터 $\vec a,\,\vec b$ 가 이루는 각의 크기가 $120^\circ$ 일 때, $|2\vec a+\vec b|$ 의 값은?", sqrt(13),
    [r"$\vec a\cdot\vec b=2\times3\times\cos120^\circ=-3$", r"$|2\vec a+\vec b|^2=4|\vec a|^2+4\vec a\cdot\vec b+|\vec b|^2=16-12+9=13$", r"$|2\vec a+\vec b|=\sqrt{13}$"],
    pool=[3, sqrt(11), 2 * sqrt(3), sqrt(14), sqrt(15)],
    traps=[(sqrt(37), r"$\cos120^\circ$ 를 $+\frac12$ 로 쓰면 $16+12+9=37$"), (7, r"$|2\vec a|+|\vec b|=4+3$ 처럼 크기를 그냥 더한 것")], check=sqrt(16 - 12 + 9))
# 17 공간벡터 사잇각 45° → k
_k17 = [s_ for s_ in solve(Eq(2 * (1 + 2 * k)**2, 9 * (2 + k**2)), k) if 1 + 2 * s_ > 0]
assert _k17 == [4]
c27(17, r"두 공간벡터 $\vec a=(2,\,-1,\,2)$, $\vec b=(1,\,1,\,k)$ 가 이루는 각의 크기가 $45^\circ$ 일 때, 실수 $k$ 의 값은?", 4,
    [r"$\cos45^\circ=\dfrac{\vec a\cdot\vec b}{|\vec a||\vec b|}=\dfrac{1+2k}{3\sqrt{2+k^2}}=\dfrac{1}{\sqrt2}$", r"제곱: $2(1+2k)^2=9(2+k^2)$ → $k^2-8k+16=0$", r"$(k-4)^2=0$ → $k=4$ ($1+2k>0$ 확인)"], step=1,
    check=_k17[0])
# 18 법선벡터로 주어진 직선의 y절편
c27(18, r"점 $(1,\,-2)$ 를 지나고 벡터 $\vec n=(2,\,3)$ 에 수직인 직선의 $y$ 절편은?", R(-4, 3),
    [r"$\vec n$ 은 법선벡터: $2(x-1)+3(y+2)=0$", r"$2x+3y+4=0$ → $x=0$ 이면 $y=-\dfrac43$"], step=R(1, 3),
    traps=[(R(-7, 2), r"$\vec n$ 을 방향벡터로 착각해 $y=\frac32(x-1)-2$ 로 두면 $-\frac72$")], check=solve(Eq(2 * (0 - 1) + 3 * (y + 2), 0), y)[0])
# 19 점과 평면 사이의 거리
c27(19, r"점 $(1,\,2,\,3)$ 과 평면 $2x-y+2z=3$ 사이의 거리는?", 1,
    [r"점과 평면 거리 $\dfrac{|ax_1+by_1+cz_1-d|}{\sqrt{a^2+b^2+c^2}}$", r"$\dfrac{|2-2+6-3|}{\sqrt{4+1+4}}=\dfrac33=1$"], step=1,
    traps=[(R(1, 3), r"분모에 제곱근을 안 씌우고 $9$ 로 나누면 $\frac13$"), (3, r"분모로 나누지 않고 $|2-2+6-3|=3$")], check=R(3, 3))
# 20 두 직선이 이루는 각
_u20, _v20 = Matrix([2, 1, -2]), Matrix([2, 2, 1])
c27(20, r"두 직선 $\dfrac{x-1}{2}=y+1=\dfrac{z}{-2}$, $\dfrac x2=\dfrac{y-2}{2}=z+3$ 이 이루는 예각의 크기를 $\theta$ 라 할 때, $\cos\theta$ 의 값은?", R(4, 9),
    [r"방향벡터 $\vec u=(2,\,1,\,-2)$, $\vec v=(2,\,2,\,1)$ — 분모가 방향벡터 ($y+1=\frac{y+1}1$)", r"$\vec u\cdot\vec v=4+2-2=4$, $|\vec u|=|\vec v|=3$", r"$\cos\theta=\dfrac{|4|}{3\times3}=\dfrac49$"],
    pool=[R(1, 9), R(2, 9), R(1, 3), R(5, 9), R(2, 3), R(7, 9)],
    traps=[(R(4, 3), r"크기 하나($3$)로만 나누면 $\frac43$ — $\cos$ 는 $1$ 보다 클 수 없음")], check=abs(_u20.dot(_v20)) / (_u20.norm() * _v20.norm()))

_pos27 = _place27(_spec27)
assert sorted(Counter(_pos27).values()) == [4, 4, 4, 4, 4] and all(_pos27[i] != _pos27[i + 1] for i in range(19))
g27 = []
for (n, q, v, steps, step, pool, tr), p in zip(_spec27, _pos27):
    vals = _opts27(v, step, pool, p, tr)
    extra = [f"⚠ 함정 {C5[vals.index(tv)]} {D(tv)}: {why}" for tv, why in tr]
    g27.append(choice(str(n), q, v, vals, steps + [f"✔ 정답 {C5[p]} {D(v)}"] + extra))
unit("27", "📝 2차 실전 모의 7 (선다형 20문항)", "포물선 정의 · 평행이동 초점 · 타원 초점 거리 · 정의(비) · 쌍곡선 점근선 → 초점 · 가지 판단 · 접선 $x$ 절편 · 기울기 접선 · 대칭이동 · 내분점 · 구의 단면 넓이 · 축에 접하는 구 · 정사영 넓이 · 삼수선 넓이 · 수직 조건 · 사잇각 크기 · 공간 사잇각 · 법선벡터 직선 · 점과 평면 거리 · 두 직선 각",
     r"""<h3>실전 모의 7 — 40분</h3><ul><li>풀이마다 <b>⚠ 함정</b> 줄에 오답 보기가 왜 나오는지 적었어요. 틀린 번호가 함정 줄에 있으면 그 실수를 고치면 돼요.</li>
<li>타원 $c^2=a^2-b^2$ · 쌍곡선 $c^2=a^2+b^2$, 기울기 접선도 타원 $+b^2$ · 쌍곡선 $-b^2$.</li>
<li>쌍곡선 정의는 <b>어느 가지</b>(어느 초점에 가까운지)부터. 평면 대칭은 한 좌표, 축 대칭은 두 좌표, 원점 대칭은 세 좌표 부호.</li>
<li>구가 <b>평면</b>에 접하면 그 좌표 하나, <b>축</b>에 접하면 나머지 두 좌표로 거리.</li>
<li>직선의 분모는 방향벡터, $ax+by+c=0$ 의 계수는 법선벡터.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g27, 2)])
_all["27"] = units.pop()

# ── 28 📝 2차 실전 모의 8 (선다형 20문항) — c27 과 같은 방식 (함정 값을 보기에 넣고 _place27 로 ①~⑤ 4개씩)
_spec28 = []


def c28(n, q, v, steps, step=None, pool=None, traps=(), check=None):
    if check is not None:
        chk(check, v)
    _spec28.append((n, q, nsimplify(v), steps, step, pool, [(nsimplify(tv), why) for tv, why in traps]))


# 1 포물선 초점과 준선 사이 거리
c28(1, r"포물선 $x^2=-12y$ 의 초점과 준선 사이의 거리는?", 6,
    [r"$x^2=4py$ 꼴: $4p=-12$ → $p=-3$", r"초점 $(0,\,-3)$, 준선 $y=3$", r"거리 $=|{-3}-3|=6$"], step=1,
    traps=[(12, r"$4p=-12$ 의 $12$ 를 그대로 쓴 것 — 초점에서 준선까지는 $2|p|$")], check=2 * 3)
# 2 포물선 정의 → 원점까지 거리
c28(2, r"포물선 $y^2=8x$ 위의 점 P 와 초점 F 에 대하여 $\overline{\mathrm{PF}}=10$ 일 때, 선분 OP 의 길이는? (단, O 는 원점)", 8 * sqrt(2),
    [r"$4p=8$ → $p=2$, 준선 $x=-2$", r"$\overline{PF}=x+2=10$ → $x=8$, $y^2=64$", r"$\overline{OP}=\sqrt{64+64}=8\sqrt2$"],
    pool=[8, 4 * sqrt(6), 6 * sqrt(2), 4 * sqrt(5), 4 * sqrt(10), 12, 6 * sqrt(5), 14],
    traps=[(10, r"$\overline{PF}$ 와 $\overline{OP}$ 를 같다고 본 것 — 초점은 원점이 아님")], check=sqrt(64 + 64))
# 3 타원 — 삼각형 PFF' 의 둘레
c28(3, r"타원 $\dfrac{x^2}{25}+\dfrac{y^2}{16}=1$ 의 두 초점을 F, F' 이라 하자. 타원 위의 점 P 에 대하여 삼각형 PFF' 의 둘레의 길이는? (단, P 는 $x$ 축 위의 점이 아니다.)", 16,
    [r"$\overline{PF}+\overline{PF'}=2a=10$", r"$c^2=25-16=9$ → $\overline{FF'}=2c=6$", r"둘레 $=10+6=16$"], step=1,
    traps=[(10, r"두 초점 사이 거리 $\overline{FF'}$ 를 빼먹은 것")], check=10 + 6)
# 4 장축이 y 축 위에 있는 타원
c28(4, r"타원 $9x^2+4y^2=36$ 의 장축의 길이는?", 6,
    [r"$36$ 으로 나누면 $\dfrac{x^2}{4}+\dfrac{y^2}{9}=1$", r"분모가 큰 쪽은 $y^2$ → 장축은 $y$ 축 위, 길이 $2\times3=6$"], step=1,
    traps=[(4, r"앞에 있는 $x^2$ 의 분모를 $a^2$ 로 보면 $2\times2=4$ (그건 단축)"), (3, r"반 길이 $3$ 만 쓴 것")], check=2 * 3)
# 5 쌍곡선 점근선의 기울기
c28(5, r"쌍곡선 $\dfrac{x^2}{9}-\dfrac{y^2}{16}=1$ 의 점근선 중 기울기가 양수인 직선의 기울기는?", R(4, 3),
    [r"$\dfrac{x^2}{a^2}-\dfrac{y^2}{b^2}=1$ 의 점근선 $y=\pm\dfrac bax$", r"$a=3,\ b=4$ → 기울기 $\dfrac43$"], step=R(1, 3),
    traps=[(R(3, 4), r"$\frac ab$ 로 거꾸로 쓴 것")], check=R(4, 3))
# 6 초점 · 점근선 → 주축의 길이
c28(6, r"두 초점이 $(5,\,0)$, $(-5,\,0)$ 이고 점근선이 $y=\pm\dfrac34x$ 인 쌍곡선의 주축의 길이는?", 8,
    [r"$\dfrac ba=\dfrac34$ → $a=4t,\ b=3t$", r"$c^2=a^2+b^2=25t^2=25$ → $t=1$, $a=4$", r"주축 $2a=8$"], step=1,
    traps=[(6, r"$b=3$ 을 $a$ 로 착각"), (10, r"두 초점 사이 거리 $2c$ 를 쓴 것")], check=2 * 4)
# 7 타원 위의 점에서의 접선 y 절편
c28(7, r"타원 $\dfrac{x^2}{8}+\dfrac{y^2}{2}=1$ 위의 점 $(2,\,1)$ 에서의 접선의 $y$ 절편은?", 2,
    [r"접선 $\dfrac{x_1x}{8}+\dfrac{y_1y}{2}=1$ → $\dfrac{2x}{8}+\dfrac{y}{2}=1$", r"$x=0$ 이면 $y=2$"], step=1,
    traps=[(1, r"접점의 $y$ 좌표 $1$ 을 고른 것"), (4, r"$x$ 절편 ($y=0$ 이면 $x=4$) 을 구한 것")], check=2)
# 8 포물선의 기울기 접선
c28(8, r"포물선 $y^2=12x$ 에 접하고 기울기가 $2$ 인 직선의 $y$ 절편은?", R(3, 2),
    [r"$y^2=4px$ 의 기울기 $m$ 접선: $y=mx+\dfrac pm$", r"$p=3,\ m=2$ → $y$ 절편 $\dfrac32$", r"(확인: $y=2x+k$ 를 대입한 $4x^2+(4k-12)x+k^2=0$ 의 판별식 $=0$ → $k=\frac32$)"], step=R(1, 2),
    traps=[(6, r"$pm=6$ 으로 곱한 것")],
    check=solve(Eq(Poly(expand((2 * x + k)**2 - 12 * x), x).discriminant(), 0), k)[0])
# 9 xy 평면 대칭점 사이 거리
c28(9, r"점 $\mathrm A(1,\,-2,\,3)$ 을 $xy$ 평면에 대하여 대칭이동한 점을 B 라 할 때, 선분 AB 의 길이는?", 6,
    [r"$xy$ 평면 대칭: $z$ 부호만 → $\mathrm B(1,\,-2,\,-3)$", r"$\overline{AB}=|3-(-3)|=6$"], step=1,
    traps=[(3, r"$xy$ 평면까지 거리 $|z|=3$ 만 쓴 것"), (4, r"$y$ 좌표를 바꿔 ($xz$ 평면 대칭) $|{-2}-2|=4$")], check=6)
# 10 외분점
_Q28 = (2 * Matrix([4, -1, 2]) - Matrix([1, 2, -1])) / (2 - 1)
c28(10, r"두 점 $\mathrm A(1,\,2,\,-1)$, $\mathrm B(4,\,-1,\,2)$ 에 대하여 선분 AB 를 $2:1$ 로 외분하는 점의 좌표를 $(a,\,b,\,c)$ 라 할 때, $a+b+c$ 의 값은?", 8,
    [r"$m:n$ 외분점 $=\dfrac{m\mathrm B-n\mathrm A}{m-n}=\dfrac{2\mathrm B-\mathrm A}{1}$", r"$=(8-1,\ -2-2,\ 4+1)=(7,\,-4,\,5)$", r"$a+b+c=8$"], step=1,
    traps=[(4, r"내분점 $\frac{2\mathrm B+\mathrm A}{3}=(3,\,0,\,1)$ 을 구한 것")], check=sum(_Q28))
# 11 지름의 양 끝점 → 구에서 가장 높은 점
c28(11, r"두 점 $\mathrm A(1,\,0,\,3)$, $\mathrm B(3,\,4,\,-1)$ 을 지름의 양 끝점으로 하는 구 위의 점 중에서 $z$ 좌표가 가장 큰 점의 $z$ 좌표는?", 4,
    [r"중심 = AB 의 중점 $(2,\,2,\,1)$", r"반지름 $=\dfrac12\overline{AB}=\dfrac12\sqrt{4+16+16}=3$", r"가장 높은 점 $z=1+3=4$"], step=1,
    traps=[(3, r"반지름만 구한 것"), (-2, r"가장 낮은 점 $1-3$")], check=1 + sqrt(4 + 16 + 16) / 2)
# 12 xy 평면 단면 → 구의 반지름
c28(12, r"중심이 $(1,\,-2,\,3)$ 인 구가 $xy$ 평면과 만나서 생기는 원의 반지름의 길이가 $4$ 일 때, 이 구의 반지름의 길이는?", 5,
    [r"중심에서 $xy$ 평면까지 거리 $=|z|=3$", r"(구의 반지름)$^2=4^2+3^2=25$ → $5$"], step=1,
    traps=[(4, r"단면 원의 반지름을 그대로 쓴 것"), (sqrt(7), r"$16-9$ 로 빼서 계산")], check=sqrt(16 + 9))
# 13 선분의 정사영 길이
c28(13, r"길이가 $6$ 인 선분 AB 가 평면 $\alpha$ 와 이루는 각의 크기가 $60^\circ$ 일 때, 선분 AB 의 평면 $\alpha$ 위로의 정사영의 길이는?", 3,
    [r"정사영 길이 $=\overline{AB}\cos\theta$", r"$6\cos60^\circ=6\times\dfrac12=3$"],
    pool=[2, 2 * sqrt(3), 4, 2 * sqrt(2), sqrt(3), 2 * sqrt(5), 5, 4 * sqrt(2)],
    traps=[(3 * sqrt(3), r"$\cos$ 대신 $\sin60^\circ$ 를 곱한 것"), (6, r"원래 길이")], check=6 * cos(pi / 3))
# 14 정사영 넓이 → 두 평면이 이루는 각
c28(14, r"평면 $\alpha$ 위의 넓이가 $8$ 인 도형의 평면 $\beta$ 위로의 정사영의 넓이가 $4\sqrt2$ 일 때, 두 평면 $\alpha,\,\beta$ 가 이루는 각의 크기 $\theta$ 에 대하여 $\cos\theta$ 의 값은?", sqrt(2) / 2,
    [r"(정사영 넓이) $=S\cos\theta$", r"$4\sqrt2=8\cos\theta$ → $\cos\theta=\dfrac{\sqrt2}{2}$ ($\theta=45^\circ$)"],
    pool=[R(1, 2), sqrt(3) / 2, R(1, 3), R(2, 3), sqrt(3) / 3, 1, 2 * sqrt(2) / 3, sqrt(6) / 3],
    traps=[(sqrt(2), r"$\frac{8}{4\sqrt2}$ 로 거꾸로 나눈 것 — $\cos\theta\le1$")], check=4 * sqrt(2) / 8)
# 15 삼수선 — 점과 직선 사이 거리
c28(15, r"평면 $\alpha$ 밖의 점 P 에서 $\alpha$ 에 내린 수선의 발을 H 라 하자. $\overline{\mathrm{PH}}=4$ 이고, 점 H 와 $\alpha$ 위의 직선 $l$ 사이의 거리가 $3$ 일 때, 점 P 와 직선 $l$ 사이의 거리는?", 5,
    [r"H 에서 $l$ 에 내린 수선의 발을 Q 라 하면 삼수선의 정리로 $\overline{PQ}\perp l$", r"$\overline{PQ}=\sqrt{\overline{PH}^2+\overline{HQ}^2}=\sqrt{16+9}=5$"], step=1,
    traps=[(7, r"두 거리를 그냥 더한 것"), (sqrt(7), r"$16-9$ 로 뺀 것")], check=sqrt(16 + 9))
# 16 평면벡터의 크기
c28(16, r"두 평면벡터 $\vec a=(2,\,-1)$, $\vec b=(-1,\,3)$ 에 대하여 $|2\vec a+\vec b|$ 의 값은?", sqrt(10),
    [r"$2\vec a+\vec b=(4-1,\ -2+3)=(3,\,1)$", r"$|2\vec a+\vec b|=\sqrt{9+1}=\sqrt{10}$"],
    pool=[3, 2 * sqrt(2), sqrt(11), 2 * sqrt(3), sqrt(13), 2, sqrt(6), sqrt(7)],
    traps=[(5 * sqrt(2), r"$2\vec a-\vec b=(5,\,-5)$ 를 계산한 것")], check=Matrix([3, 1]).norm())
# 17 공간벡터 사잇각의 cos
_a17, _b17 = Matrix([1, 2, -2]), Matrix([3, 0, 4])
c28(17, r"두 공간벡터 $\vec a=(1,\,2,\,-2)$, $\vec b=(3,\,0,\,4)$ 가 이루는 각의 크기를 $\theta$ 라 할 때, $\cos\theta$ 의 값은?", R(-1, 3),
    [r"$\vec a\cdot\vec b=3+0-8=-5$", r"$|\vec a|=3$, $|\vec b|=5$", r"$\cos\theta=\dfrac{-5}{15}=-\dfrac13$ (둔각)"],
    pool=[R(-2, 3), R(-1, 2), R(-1, 5), 0, R(1, 5), R(1, 2)],
    traps=[(R(1, 3), r"벡터 사잇각은 $0\sim180^\circ$ — 절댓값을 씌우면 안 됨 (직선끼리일 때만 절댓값)"), (R(11, 15), r"$-8$ 을 $+8$ 로 계산")],
    check=_a17.dot(_b17) / (_a17.norm() * _b17.norm()))
# 18 수직 조건
_k18 = solve(Eq(Matrix([k, 2, -1]).dot(Matrix([2, k - 3, 4])), 0), k)[0]
c28(18, r"두 공간벡터 $\vec a=(k,\,2,\,-1)$, $\vec b=(2,\,k-3,\,4)$ 가 서로 수직일 때, 실수 $k$ 의 값은?", R(5, 2),
    [r"$\vec a\cdot\vec b=2k+2(k-3)-4=0$", r"$4k-10=0$ → $k=\dfrac52$"], step=R(1, 2),
    traps=[(R(3, 2), r"마지막 성분의 곱 $(-1)\times4$ 를 빼먹은 것")], check=_k18)
# 19 두 점을 지나는 직선과 xy 평면의 교점
_t19 = solve(Eq(3 - 4 * k, 0), k)[0]
c28(19, r"두 점 $\mathrm A(1,\,2,\,3)$, $\mathrm B(3,\,1,\,-1)$ 을 지나는 직선이 $xy$ 평면과 만나는 점의 좌표를 $(a,\,b,\,0)$ 이라 할 때, $a+b$ 의 값은?", R(15, 4),
    [r"방향벡터 $\overrightarrow{AB}=(2,\,-1,\,-4)$ → $(x,\,y,\,z)=(1+2t,\ 2-t,\ 3-4t)$", r"$z=0$ → $t=\dfrac34$", r"$a=\dfrac52,\ b=\dfrac54$ → $a+b=\dfrac{15}4$"], step=R(1, 4),
    traps=[(R(9, 4), r"$3+4t=0$ 처럼 부호를 바꿔 $t=-\frac34$ 로 둔 것")], check=(1 + 2 * _t19) + (2 - _t19))
# 20 평면이 x 축과 만나는 점
c28(20, r"점 $(1,\,-1,\,2)$ 를 지나고 벡터 $\vec n=(2,\,1,\,-2)$ 에 수직인 평면이 $x$ 축과 만나는 점의 $x$ 좌표는?", R(-3, 2),
    [r"평면: $2(x-1)+(y+1)-2(z-2)=0$ → $2x+y-2z+3=0$", r"$x$ 축 ($y=z=0$): $2x+3=0$ → $x=-\dfrac32$"], step=R(1, 2),
    traps=[(R(3, 2), r"상수항 부호를 바꿔 $2x+y-2z-3=0$ 으로 둔 것")], check=solve(Eq(2 * x + 3, 0), x)[0])

_pos28 = _place27(_spec28)
assert sorted(Counter(_pos28).values()) == [4, 4, 4, 4, 4] and all(_pos28[i] != _pos28[i + 1] for i in range(19))
g28 = []
for (n, q, v, steps, step, pool, tr), p in zip(_spec28, _pos28):
    vals = _opts27(v, step, pool, p, tr)
    extra = [f"⚠ 함정 {C5[vals.index(tv)]} {D(tv)}: {why}" for tv, why in tr]
    g28.append(choice(str(n), q, v, vals, steps + [f"✔ 정답 {C5[p]} {D(v)}"] + extra))
unit("28", "📝 2차 실전 모의 8 (선다형 20문항)", "포물선 초점 · 준선 · 정의 · 타원 둘레 · 장축 · 쌍곡선 점근선 · 주축 · 타원 접선 · 포물선 기울기 접선 · 대칭이동 · 외분점 · 구 (지름 · 단면) · 정사영 길이 · 넓이 → 각 · 삼수선 · 벡터 크기 · 사잇각 · 수직 · 직선과 평면의 교점 · 평면의 방정식",
     r"""<h3>실전 모의 8 — 40분</h3><ul><li>풀이마다 <b>⚠ 함정</b> 줄에 오답 보기가 왜 나오는지 적었어요.</li>
<li>포물선: 꼭짓점 → 초점 $|p|$, 초점 → 준선 $2|p|$. 타원은 분모가 <b>큰 쪽</b>이 장축.</li>
<li>쌍곡선 점근선 $y=\pm\frac bax$ — 분모 순서 그대로 $b/a$.</li>
<li>외분점은 $\frac{m\mathrm B-n\mathrm A}{m-n}$, 정사영은 $\cos$ (길이 · 넓이 모두).</li>
<li>벡터 사잇각은 $\cos$ 가 음수일 수 있어요(둔각). 절댓값은 <b>직선</b>이 이루는 각일 때만.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g28, 2)])
_all["28"] = units.pop()

# ── 29 📝 2차 실전 모의 9 (선다형 20문항) — c27 과 같은 방식 (함정 값을 보기에 넣고 _place27 로 ①~⑤ 4개씩)
_spec29 = []


def c29(n, q, v, steps, step=None, pool=None, traps=(), check=None):
    if check is not None:
        chk(check, v)
    _spec29.append((n, q, nsimplify(v), steps, step, pool, [(nsimplify(tv), why) for tv, why in traps]))


# 1 평행이동한 포물선의 초점
c29(1, r"포물선 $(y-1)^2=8(x+2)$ 의 초점의 좌표를 $(a,\,b)$ 라 할 때, $a+b$ 의 값은?", 1,
    [r"$y^2=8x$ ($p=2$, 초점 $(2,\,0)$) 를 $x$ 축으로 $-2$, $y$ 축으로 $1$ 만큼 평행이동", r"초점 $(2-2,\ 0+1)=(0,\,1)$", r"$a+b=1$"], step=1,
    traps=[(2, r"평행이동을 빼먹고 $y^2=8x$ 의 초점 $(2,\,0)$ 을 쓴 것"), (3, r"이동 방향을 반대로 해서 $(4,\,-1)$ 로 계산한 것")], check=(2 - 2) + (0 + 1))
# 2 포물선의 정의 → y 축까지 거리
c29(2, r"포물선 $x^2=12y$ 위의 점 P 에서 초점까지의 거리가 $7$ 일 때, 점 P 에서 $y$ 축까지의 거리는?", 4 * sqrt(3),
    [r"$4p=12$ → $p=3$, 초점 $(0,\,3)$, 준선 $y=-3$", r"(초점까지) = (준선까지) $=y+3=7$ → $y=4$", r"$x^2=48$ → $y$ 축까지 거리 $|x|=4\sqrt3$"],
    pool=[4 * sqrt(2), 6, 5, 2 * sqrt(6), 2 * sqrt(15), 8, 3 * sqrt(3), 2 * sqrt(10)],
    traps=[(4, r"점 P 의 $y$ 좌표 $4$ 에서 멈춘 것 — 묻는 건 $y$ 축까지, 즉 $|x|$"), (7, r"초점까지 거리를 그대로 쓴 것")], check=sqrt(12 * 4))
# 3 타원의 정의
c29(3, r"타원 $\dfrac{x^2}{36}+\dfrac{y^2}{20}=1$ 의 두 초점을 F, F' 이라 하자. 타원 위의 점 P 에 대하여 $\overline{\mathrm{PF}}=4$ 일 때, $\overline{\mathrm{PF'}}$ 의 값은?", 8,
    [r"$a^2=36$ → $a=6$", r"$\overline{PF}+\overline{PF'}=2a=12$", r"$\overline{PF'}=12-4=8$"], step=1,
    traps=[(2, r"$2a$ 대신 $a=6$ 에서 뺀 것"), (4, r"두 거리가 같다고 본 것 — P 가 단축의 끝점일 때만 같음")], check=12 - 4)
# 4 초점 · 장축 → 단축
c29(4, r"두 초점이 $(0,\,4)$, $(0,\,-4)$ 이고 장축의 길이가 $10$ 인 타원의 단축의 길이는?", 6,
    [r"초점이 $y$ 축 위 → $\dfrac{x^2}{b^2}+\dfrac{y^2}{a^2}=1$, $2a=10$ → $a=5$", r"$c=4$, $b^2=a^2-c^2=9$ → $b=3$", r"단축 $2b=6$"], step=1,
    traps=[(3, r"$b=3$ 에서 멈춘 것 — 단축의 길이는 $2b$"), (8, r"두 초점 사이 거리 $2c$")], check=2 * sqrt(25 - 16))
# 5 쌍곡선의 정의
c29(5, r"쌍곡선 $\dfrac{x^2}{9}-\dfrac{y^2}{16}=1$ 의 두 초점을 F$(5,\,0)$, F'$(-5,\,0)$ 이라 하자. 쌍곡선 위의 제1사분면의 점 P 에 대하여 $\overline{\mathrm{PF}}=4$ 일 때, $\overline{\mathrm{PF'}}$ 의 값은?", 10,
    [r"$a=3$ → $|\overline{PF'}-\overline{PF}|=2a=6$", r"P 는 오른쪽 가지 → F' 에서 더 멂: $\overline{PF'}=\overline{PF}+6$", r"$\overline{PF'}=10$"], step=1,
    traps=[(7, r"$2a$ 대신 $a=3$ 을 더한 것"), (14, r"$2c=10$ 을 더한 것")], check=4 + 6)
# 6 점근선 · 꼭짓점 → 두 초점 사이 거리
c29(6, r"쌍곡선 $\dfrac{x^2}{a^2}-\dfrac{y^2}{b^2}=1$ 의 꼭짓점이 $(\pm1,\,0)$ 이고 점근선이 $y=\pm2x$ 일 때, 두 초점 사이의 거리는? (단, $a>0,\ b>0$)", 2 * sqrt(5),
    [r"꼭짓점 → $a=1$, 점근선 $\dfrac ba=2$ → $b=2$", r"쌍곡선 $c^2=a^2+b^2=5$ → $c=\sqrt5$", r"두 초점 사이 거리 $2c=2\sqrt5$"],
    pool=[4, 2 * sqrt(6), 3 * sqrt(2), 5, sqrt(15), 3, sqrt(22)],
    traps=[(2 * sqrt(3), r"타원처럼 $c^2=b^2-a^2=3$ 으로 계산한 것"), (2, r"주축의 길이 $2a$")], check=2 * sqrt(1 + 4))
# 7 기울기가 주어진 타원의 접선
c29(7, r"타원 $\dfrac{x^2}{4}+y^2=1$ 에 접하고 기울기가 $1$ 인 직선 $y=x+n$ 에 대하여 양수 $n$ 의 값은?", sqrt(5),
    [r"타원 $\dfrac{x^2}{a^2}+\dfrac{y^2}{b^2}=1$ 의 기울기 $m$ 접선: $y=mx\pm\sqrt{a^2m^2+b^2}$", r"$n=\sqrt{4\times1+1}=\sqrt5$",
     r"(확인: $\frac{x^2}4+(x+n)^2=1$ → $5x^2+8nx+4n^2-4=0$ 의 판별식 $=0$ → $n^2=5$)"],
    pool=[2, sqrt(6), sqrt(7), 2 * sqrt(2), 3, sqrt(2)],
    traps=[(sqrt(3), r"쌍곡선 공식 $\sqrt{a^2m^2-b^2}$ 를 쓴 것"), (5, r"$n^2=5$ 에서 제곱근을 빼먹은 것")],
    check=solve(Eq(Poly(expand(5 * x**2 + 8 * k * x + 4 * k**2 - 4), x).discriminant(), 0), k)[1])
# 8 쌍곡선 위의 점에서의 접선
c29(8, r"쌍곡선 $\dfrac{x^2}{8}-\dfrac{y^2}{4}=1$ 위의 점 $(4,\,2)$ 에서의 접선의 $x$ 절편은?", 2,
    [r"접선 $\dfrac{x_1x}{8}-\dfrac{y_1y}{4}=1$ → $\dfrac{4x}{8}-\dfrac{2y}{4}=1$ → $x-y=2$", r"$y=0$ → $x=2$"], step=1,
    traps=[(-2, r"$y$ 절편 ($x=0$ 이면 $y=-2$) 을 구한 것"), (4, r"접점의 $x$ 좌표")], check=2)
# 9 포물선 위의 점에서의 접선
c29(9, r"포물선 $y^2=8x$ 위의 점 $(2,\,4)$ 에서의 접선이 $x$ 축과 만나는 점의 $x$ 좌표는?", -2,
    [r"$y^2=4px$ ($p=2$) 위의 점 $(x_1,\,y_1)$ 에서의 접선: $y_1y=2p(x+x_1)$", r"$4y=4(x+2)$ → $y=x+2$", r"$y=0$ → $x=-2$"], step=1,
    traps=[(2, r"$x+x_1$ 을 $x-x_1$ 로 써서 부호가 바뀐 것 (또는 $y$ 절편 $2$)")], check=-2)
# 10 y 축 위의 점 — 두 점에서 같은 거리
_y10 = symbols("y10")
c29(10, r"두 점 $\mathrm A(2,\,-1,\,3)$, $\mathrm B(4,\,1,\,2)$ 에서 같은 거리에 있는 $y$ 축 위의 점의 $y$ 좌표는?", R(7, 4),
    [r"P$(0,\,y,\,0)$: $\overline{PA}^2=4+(y+1)^2+9$, $\overline{PB}^2=16+(y-1)^2+4$", r"$y^2+2y+14=y^2-2y+21$ → $4y=7$", r"$y=\dfrac74$"], step=R(1, 4),
    traps=[(R(-7, 4), r"$(y+1)^2$ 과 $(y-1)^2$ 를 바꿔 부호가 틀린 것")],
    check=solve(Eq(4 + (_y10 + 1)**2 + 9, 16 + (_y10 - 1)**2 + 4), _y10)[0])
# 11 삼각형의 무게중심
_G11 = (Matrix([1, 2, 3]) + Matrix([-2, 4, 1]) + Matrix([4, -3, 2])) / 3
c29(11, r"세 점 $\mathrm A(1,\,2,\,3)$, $\mathrm B(-2,\,4,\,1)$, $\mathrm C(4,\,-3,\,2)$ 를 꼭짓점으로 하는 삼각형 ABC 의 무게중심의 좌표를 $(a,\,b,\,c)$ 라 할 때, $a+b+c$ 의 값은?", 4,
    [r"무게중심 $=\left(\dfrac{1-2+4}3,\ \dfrac{2+4-3}3,\ \dfrac{3+1+2}3\right)=(1,\,1,\,2)$", r"$a+b+c=4$"], step=1,
    traps=[(12, r"$3$ 으로 나누지 않고 좌표를 더하기만 한 것")], check=sum(_G11))
# 12 구의 방정식 — 반지름 조건
c29(12, r"방정식 $x^2+y^2+z^2-4x+6y-2z+k=0$ 이 나타내는 도형이 반지름의 길이가 $4$ 인 구일 때, 상수 $k$ 의 값은?", -2,
    [r"완전제곱: $(x-2)^2+(y+3)^2+(z-1)^2=14-k$", r"$14-k=4^2=16$ → $k=-2$"], step=1,
    traps=[(10, r"반지름 $4$ 를 제곱하지 않고 $14-k=4$ 로 둔 것"), (2, r"$14-k=16$ 에서 부호를 틀린 것")],
    check=solve(Eq(14 - k, 16), k)[0])
# 13 구가 yz 평면에 접하고 xy 평면과 만나는 원
c29(13, r"중심이 $(3,\,-2,\,a)$ 인 구가 $yz$ 평면에 접하고, $xy$ 평면과 만나서 생기는 원의 넓이가 $5\pi$ 일 때, 양수 $a$ 의 값은?", 2,
    [r"$yz$ 평면에 접함 → 반지름 $=|x$ 좌표$|=3$", r"$xy$ 평면까지 거리 $|a|$, 단면 원의 반지름$^2=9-a^2=5$", r"$a^2=4$ → $a=2$"],
    pool=[1, sqrt(2), sqrt(3), 3, sqrt(6), sqrt(5), 2 * sqrt(2)],
    traps=[(sqrt(14), r"$9+5$ 로 더한 것 — 단면 원은 반지름$^2$ − 거리$^2$")], check=sqrt(9 - 5))
# 14 정사영의 넓이
c29(14, r"한 변의 길이가 $4$ 인 정삼각형이 평면 $\alpha$ 와 이루는 각의 크기가 $30^\circ$ 일 때, 이 정삼각형의 평면 $\alpha$ 위로의 정사영의 넓이는?", 6,
    [r"정삼각형 넓이 $=\dfrac{\sqrt3}4\times4^2=4\sqrt3$", r"정사영 넓이 $=S\cos30^\circ=4\sqrt3\times\dfrac{\sqrt3}2=6$"],
    pool=[4, 5, 3 * sqrt(3), 2 * sqrt(6), 7, 4 * sqrt(2), 8],
    traps=[(2 * sqrt(3), r"$\cos$ 대신 $\sin30^\circ$ 를 곱한 것"), (4 * sqrt(3), r"원래 넓이")], check=4 * sqrt(3) * cos(pi / 6))
# 15 삼수선 → 두 평면이 이루는 각
c29(15, r"평면 $\alpha$ 밖의 점 P 에서 $\alpha$ 에 내린 수선의 발을 H, H 에서 $\alpha$ 위의 직선 $l$ 에 내린 수선의 발을 Q 라 하자. $\overline{\mathrm{PH}}=2\sqrt3$, $\overline{\mathrm{HQ}}=2$ 일 때, 점 P 와 직선 $l$ 을 포함하는 평면과 평면 $\alpha$ 가 이루는 각의 크기를 $\theta$ 라 하자. $\cos\theta$ 의 값은?", R(1, 2),
    [r"삼수선의 정리: $\overline{PQ}\perp l$, $\overline{HQ}\perp l$ → $\theta=\angle\mathrm{PQH}$", r"$\overline{PQ}=\sqrt{12+4}=4$", r"$\cos\theta=\dfrac{\overline{HQ}}{\overline{PQ}}=\dfrac24=\dfrac12$"],
    pool=[R(1, 3), R(1, 4), sqrt(2) / 2, R(2, 3), R(3, 4), R(1, 5), R(4, 5)],
    traps=[(sqrt(3) / 2, r"$\frac{\overline{PH}}{\overline{PQ}}$ — 그건 $\sin\theta$"), (sqrt(3) / 3, r"$\frac{\overline{HQ}}{\overline{PH}}$ — 그건 $\frac{1}{\tan\theta}$")],
    check=2 / sqrt(12 + 4))
# 16 크기 조건 → 내적
c29(16, r"두 벡터 $\vec a,\ \vec b$ 에 대하여 $|\vec a|=3$, $|\vec b|=2$, $|\vec a-\vec b|=\sqrt7$ 일 때, $\vec a\cdot\vec b$ 의 값은?", 3,
    [r"$|\vec a-\vec b|^2=|\vec a|^2-2\vec a\cdot\vec b+|\vec b|^2$", r"$7=9-2\vec a\cdot\vec b+4$ → $\vec a\cdot\vec b=3$"], step=1,
    traps=[(-3, r"$-2\vec a\cdot\vec b$ 를 $+2\vec a\cdot\vec b$ 로 쓴 것"), (6, r"$2\vec a\cdot\vec b=6$ 에서 $2$ 로 나누지 않은 것")],
    check=solve(Eq(9 - 2 * k + 4, 7), k)[0])
# 17 사잇각이 주어진 벡터의 크기
c29(17, r"두 벡터 $\vec a,\ \vec b$ 에 대하여 $|\vec a|=2$, $|\vec b|=3$ 이고 두 벡터가 이루는 각의 크기가 $60^\circ$ 일 때, $|2\vec a-\vec b|$ 의 값은?", sqrt(13),
    [r"$\vec a\cdot\vec b=2\times3\times\cos60^\circ=3$", r"$|2\vec a-\vec b|^2=4|\vec a|^2-4\vec a\cdot\vec b+|\vec b|^2=16-12+9=13$", r"$|2\vec a-\vec b|=\sqrt{13}$"],
    pool=[sqrt(11), 2 * sqrt(3), sqrt(14), sqrt(15), 4, sqrt(10), 3],
    traps=[(1, r"$2|\vec a|-|\vec b|=4-3$ 처럼 크기끼리 뺀 것"), (sqrt(37), r"$-4\vec a\cdot\vec b$ 를 $+$ 로 계산한 것")],
    check=sqrt(16 - 4 * 3 + 9))
# 18 두 직선이 이루는 각
_u18, _v18 = Matrix([1, -1, 0]), Matrix([-1, 0, 1])
c29(18, r"방향벡터가 각각 $\vec u=(1,\,-1,\,0)$, $\vec v=(-1,\,0,\,1)$ 인 두 직선이 이루는 각의 크기를 $\theta$ $(0^\circ\le\theta\le90^\circ)$ 라 할 때, $\cos\theta$ 의 값은?", R(1, 2),
    [r"$\vec u\cdot\vec v=-1+0+0=-1$, $|\vec u|=|\vec v|=\sqrt2$", r"직선끼리의 각은 절댓값: $\cos\theta=\dfrac{|\vec u\cdot\vec v|}{|\vec u||\vec v|}=\dfrac12$ ($\theta=60^\circ$)"],
    pool=[sqrt(2) / 2, sqrt(3) / 2, R(1, 3), R(2, 3), 0, R(1, 4), R(1, 5)],
    traps=[(R(-1, 2), r"두 벡터가 이루는 각($120^\circ$)의 $\cos$ — 직선끼리는 $90^\circ$ 이하라 절댓값")],
    check=abs(_u18.dot(_v18)) / (_u18.norm() * _v18.norm()))
# 19 방향벡터로 나타낸 직선과 x 축의 교점
c29(19, r"점 $(1,\,2)$ 를 지나고 벡터 $\vec u=(3,\,-1)$ 에 평행한 직선이 $x$ 축과 만나는 점의 $x$ 좌표는?", 7,
    [r"직선: $\dfrac{x-1}{3}=\dfrac{y-2}{-1}$", r"$y=0$ → $\dfrac{x-1}3=2$ → $x=7$"], step=1,
    traps=[(-5, r"$\frac{0-2}{-1}=2$ 를 $-2$ 로 계산한 것"), (R(1, 3), r"$\vec u$ 를 법선벡터로 보고 $3(x-1)-(y-2)=0$ 으로 세운 것")],
    check=solve(Eq((x - 1) / 3, (0 - 2) / -1), x)[0])
# 20 원의 벡터방정식 (지름의 양 끝)
_A20, _B20 = Matrix([1, 0]), Matrix([5, 4])
c29(20, r"두 점 $\mathrm A(1,\,0)$, $\mathrm B(5,\,4)$ 에 대하여 $(\vec p-\vec a)\cdot(\vec p-\vec b)=0$ 을 만족시키는 점 P 가 나타내는 도형의 반지름의 길이는? (단, $\vec a,\,\vec b,\,\vec p$ 는 각각 점 A, B, P 의 위치벡터)", 2 * sqrt(2),
    [r"$\overrightarrow{AP}\perp\overrightarrow{BP}$ → 선분 AB 를 지름으로 하는 원", r"$\overline{AB}=\sqrt{16+16}=4\sqrt2$", r"반지름 $=2\sqrt2$"],
    pool=[2, sqrt(6), 3, sqrt(10), 2 * sqrt(3), sqrt(5), sqrt(7), sqrt(11)],
    traps=[(4 * sqrt(2), r"지름의 길이 $\overline{AB}$ 를 쓴 것"), (8, r"반지름의 제곱 $8$ 을 답으로 쓴 것")], check=(_B20 - _A20).norm() / 2)

_pos29 = _place27(_spec29)
assert sorted(Counter(_pos29).values()) == [4, 4, 4, 4, 4] and all(_pos29[i] != _pos29[i + 1] for i in range(19))
g29 = []
for (n, q, v, steps, step, pool, tr), p in zip(_spec29, _pos29):
    vals = _opts27(v, step, pool, p, tr)
    extra = [f"⚠ 함정 {C5[vals.index(tv)]} {D(tv)}: {why}" for tv, why in tr]
    g29.append(choice(str(n), q, v, vals, steps + [f"✔ 정답 {C5[p]} {D(v)}"] + extra))
unit("29", "📝 2차 실전 모의 9 (선다형 20문항)", "평행이동 포물선 초점 · 포물선 · 타원 · 쌍곡선의 정의 · 단축 · 두 초점 사이 거리 · 타원 · 쌍곡선 · 포물선 접선 · 같은 거리의 점 · 무게중심 · 구의 방정식 · 구와 좌표평면 · 정사영 넓이 · 삼수선과 이면각 · 내적 · 벡터 크기 · 두 직선의 각 · 직선 · 원의 벡터방정식",
     r"""<h3>실전 모의 9 — 40분</h3><ul><li>풀이마다 <b>⚠ 함정</b> 줄에 오답 보기가 왜 나오는지 적었어요.</li>
<li>정의 문제: 타원은 거리의 <b>합</b> $2a$, 쌍곡선은 거리의 <b>차</b> $2a$ — $a$ 가 아니라 $2a$.</li>
<li>$c^2$: 타원 $a^2-b^2$, 쌍곡선 $a^2+b^2$. 기울기 접선도 타원 $+b^2$, 쌍곡선 $-b^2$.</li>
<li>구: 반지름은 <b>제곱</b>해서 비교, 단면 원은 (반지름$^2$ − 거리$^2$).</li>
<li>삼수선: 이면각은 $\angle\mathrm{PQH}$, $\cos$ 는 (밑변 HQ) ÷ (빗변 PQ).</li>
<li>두 <b>직선</b>이 이루는 각은 $\cos$ 에 절댓값, 두 <b>벡터</b>는 그대로.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g29, 2)])
_all["29"] = units.pop()


# ── 30 📝 2차 실전 모의 10 (선다형 20문항) — c27 과 같은 방식 (함정 값을 보기에 넣고 _place27 로 ①~⑤ 4개씩)
_spec30 = []


def c30(n, q, v, steps, step=None, pool=None, traps=(), check=None):
    if check is not None:
        chk(check, v)
    _spec30.append((n, q, nsimplify(v), steps, step, pool, [(nsimplify(tv), why) for tv, why in traps]))


# 1 포물선 위의 점과 초점 사이 거리 (준선까지 거리)
c30(1, r"포물선 $y^2=-12x$ 의 초점을 F 라 하자. 이 포물선 위의 점 P 의 $x$ 좌표가 $-5$ 일 때, $\overline{\mathrm{PF}}$ 의 값은?", 8,
    [r"$y^2=4px$ 에서 $4p=-12$ → $p=-3$: 초점 $(-3,\,0)$, 준선 $x=3$", r"포물선의 정의: $\overline{\mathrm{PF}}=$ (P 에서 준선까지 거리) $=3-(-5)=8$"], step=1,
    traps=[(2, r"초점의 $x$ 좌표 $-3$ 과 $-5$ 의 차만 구한 것 — 거리는 준선까지"), (5, r"$x$ 좌표의 절댓값을 그대로 쓴 것")],
    check=3 - (-5))
# 2 평행이동한 포물선의 준선
c30(2, r"포물선 $(x+1)^2=8(y-2)$ 의 준선의 방정식이 $y=k$ 일 때, 상수 $k$ 의 값은?", 0,
    [r"$x^2=8y$ ($p=2$, 준선 $y=-2$) 를 $x$ 축으로 $-1$, $y$ 축으로 $2$ 만큼 평행이동", r"준선도 $y$ 축 방향으로 $2$ 만큼: $y=-2+2=0$"], step=1,
    traps=[(4, r"초점 $(-1,\,4)$ 의 $y$ 좌표를 쓴 것"), (-2, r"평행이동 전의 준선 $y=-2$ 를 그대로 쓴 것")],
    check=-2 + 2)
# 3 타원의 두 초점 사이 거리
c30(3, r"타원 $4x^2+9y^2=36$ 의 두 초점 사이의 거리는?", 2 * sqrt(5),
    [r"양변을 $36$ 으로 나누면 $\dfrac{x^2}{9}+\dfrac{y^2}{4}=1$", r"타원: $c^2=a^2-b^2=9-4=5$ → $c=\sqrt5$", r"두 초점 사이 거리 $=2c=2\sqrt5$"],
    pool=[4, 2 * sqrt(3), 3 * sqrt(2), 5, 2 * sqrt(6), 6, 2 * sqrt(2)],
    traps=[(sqrt(5), r"$c$ 만 구하고 $2$ 배 하지 않은 것"), (2 * sqrt(13), r"쌍곡선처럼 $c^2=a^2+b^2=13$ 으로 계산한 것")],
    check=2 * sqrt(9 - 4))
# 4 타원 + 두 초점 → 삼각형 둘레
c30(4, r"타원 $\dfrac{x^2}{25}+\dfrac{y^2}{16}=1$ 의 두 초점을 F, F' 이라 하자. 타원 위의 점 P 에 대하여 삼각형 PFF' 의 둘레의 길이는? (단, 점 P 는 $x$ 축 위에 있지 않다.)", 16,
    [r"$a=5,\ b=4$ → $c=\sqrt{25-16}=3$", r"$\overline{\mathrm{PF}}+\overline{\mathrm{PF'}}=2a=10$, $\overline{\mathrm{FF'}}=2c=6$", r"둘레 $=10+6=16$"], step=1,
    traps=[(11, r"거리의 합을 $2a$ 가 아니라 $a=5$ 로 쓴 것"), (13, r"$\overline{\mathrm{FF'}}$ 을 $2c$ 가 아니라 $c=3$ 으로 쓴 것")],
    check=2 * 5 + 2 * 3)
# 5 타원 위의 점과 두 초점 → 장축의 길이
c30(5, r"두 초점이 F$(2,\,0)$, F'$(-2,\,0)$ 이고 점 $(2,\,3)$ 을 지나는 타원의 장축의 길이는?", 8,
    [r"P$(2,\,3)$: $\overline{\mathrm{PF}}=3$, $\overline{\mathrm{PF'}}=\sqrt{4^2+3^2}=5$", r"장축의 길이 $=\overline{\mathrm{PF}}+\overline{\mathrm{PF'}}=2a=8$"], step=1,
    traps=[(4, r"$a$ 를 장축의 길이로 쓴 것 — 장축은 $2a$"), (2, r"거리의 차 $5-3$ 을 쓴 것 — 차는 쌍곡선")],
    check=3 + sqrt(16 + 9))
# 6 쌍곡선의 점근선
c30(6, r"쌍곡선 $\dfrac{x^2}{16}-\dfrac{y^2}{9}=1$ 의 두 점근선 가운데 기울기가 양수인 것의 기울기는?", R(3, 4),
    [r"$\dfrac{x^2}{a^2}-\dfrac{y^2}{b^2}=1$ 의 점근선: $y=\pm\dfrac ba x$", r"$a=4,\ b=3$ → 기울기 $\dfrac34$"],
    pool=[R(1, 2), R(2, 3), 1, R(3, 5), R(4, 5), R(5, 4), R(5, 3)],
    traps=[(R(4, 3), r"$\frac ab$ 로 거꾸로 쓴 것"), (R(9, 16), r"제곱근을 씌우지 않고 $\frac{b^2}{a^2}$ 를 쓴 것")],
    check=R(3, 4))
# 7 쌍곡선 (초점이 y 축) b^2
c30(7, r"두 초점이 $(0,\,5)$, $(0,\,-5)$ 이고 주축의 길이가 $6$ 인 쌍곡선 $\dfrac{y^2}{a^2}-\dfrac{x^2}{b^2}=1$ 에서 $b^2$ 의 값은? (단, $a>0,\ b>0$)", 16,
    [r"주축의 길이 $2a=6$ → $a=3$, $c=5$", r"쌍곡선: $c^2=a^2+b^2$ → $b^2=25-9=16$"], step=1,
    traps=[(34, r"타원처럼 $b^2=c^2+a^2$ … 로 더한 것"), (9, r"$a^2$ 를 답한 것")],
    check=25 - 9)
# 8 쌍곡선의 정의 (오른쪽 가지)
c30(8, r"쌍곡선 $\dfrac{x^2}{4}-\dfrac{y^2}{12}=1$ 의 두 초점을 F$(4,\,0)$, F'$(-4,\,0)$ 이라 하자. 쌍곡선 위의 점 P 에 대하여 $\overline{\mathrm{PF'}}=10$ 이고 점 P 의 $x$ 좌표가 양수일 때, $\overline{\mathrm{PF}}$ 의 값은?", 6,
    [r"$a=2$ → 거리의 차 $=2a=4$", r"P 가 오른쪽 가지 → F 에 더 가까움: $\overline{\mathrm{PF'}}-\overline{\mathrm{PF}}=4$", r"$\overline{\mathrm{PF}}=10-4=6$"], step=1,
    traps=[(8, r"거리의 차를 $2a$ 가 아니라 $a=2$ 로 쓴 것"), (14, r"P 가 왼쪽 가지인 것처럼 $10+4$ 로 한 것")],
    check=10 - 2 * 2)
# 9 타원 위의 점에서의 접선의 y 절편
c30(9, r"타원 $\dfrac{x^2}{8}+\dfrac{y^2}{2}=1$ 위의 점 $(2,\,1)$ 에서의 접선의 $y$ 절편은?", 2,
    [r"점 $(x_1,\,y_1)$ 에서의 접선: $\dfrac{x_1x}{8}+\dfrac{y_1y}{2}=1$", r"$\dfrac{2x}8+\dfrac y2=1$ → $x=0$ 이면 $y=2$"], step=1,
    traps=[(4, r"$x$ 절편 $4$ 를 답한 것"), (-2, r"접선을 $\frac{x}{4}-\frac y2=1$ 로 부호를 틀린 것")],
    check=solve(Eq(2 * 0 / 8 + 1 * y / 2, 1), y)[0])
# 10 포물선에 접하고 기울기가 주어진 직선
c30(10, r"포물선 $y^2=8x$ 에 접하고 기울기가 $2$ 인 직선의 $y$ 절편은?", 1,
    [r"$y^2=4px$ 에서 $p=2$, 기울기 $m$ 인 접선: $y=mx+\dfrac pm$", r"$y=2x+\dfrac22=2x+1$ → $y$ 절편 $1$", r"확인: $(2x+1)^2=8x$ → $4x^2-4x+1=0$ → 중근"], step=1,
    traps=[(4, r"$4p=8$ 을 그대로 $p$ 자리에 넣어 $\frac82$ 로 한 것"), (2, r"$\frac pm$ 대신 $p$ 를 쓴 것")],
    check=solve(Eq(expand((2 * x + k)**2 - 8 * x).coeff(x, 1)**2 - 4 * 4 * k**2, 0), k)[0])
# 11 공간좌표에서 내분점
_A11, _B11 = Matrix([1, -2, 3]), Matrix([7, 4, 0])
_P11 = (2 * _B11 + _A11) / 3
c30(11, r"두 점 $\mathrm A(1,\,-2,\,3)$, $\mathrm B(7,\,4,\,0)$ 에 대하여 선분 AB 를 $2:1$ 로 내분하는 점의 좌표를 $(a,\,b,\,c)$ 라 할 때, $a+b+c$ 의 값은?", 8,
    [r"내분점 $=\dfrac{2\mathrm B+1\mathrm A}{3}$", r"$\left(\dfrac{14+1}3,\ \dfrac{8-2}3,\ \dfrac{0+3}3\right)=(5,\,2,\,1)$", r"$a+b+c=8$"], step=1,
    traps=[(5, r"$1:2$ 로 내분해 $(3,\,0,\,2)$ 를 구한 것"), (R(13, 2), r"중점 $\left(4,\,1,\,\frac32\right)$ 을 구한 것")],
    check=sum(_P11))
# 12 대칭이동한 두 점 사이 거리
_Q12, _R12 = Matrix([2, -3, -4]), Matrix([-2, -3, -4])
c30(12, r"점 P$(2,\,-3,\,4)$ 를 $xy$ 평면에 대하여 대칭이동한 점을 Q, $y$ 축에 대하여 대칭이동한 점을 R 이라 할 때, 선분 QR 의 길이는?", 4,
    [r"$xy$ 평면 대칭: $z$ 부호만 → Q$(2,\,-3,\,-4)$", r"$y$ 축 대칭: $y$ 는 그대로, $x,\ z$ 부호 → R$(-2,\,-3,\,-4)$", r"$\overline{\mathrm{QR}}=|2-(-2)|=4$"], step=1,
    traps=[(10, r"$y$ 축 대칭을 $y$ 부호만 바꾸는 것으로 보고 R$(2,\,3,\,4)$ 로 한 것")],
    check=(_Q12 - _R12).norm())
# 13 구가 y 축과 만나는 두 점 사이 거리
c30(13, r"구 $(x-1)^2+(y+2)^2+(z-3)^2=25$ 가 $y$ 축과 만나는 두 점 사이의 거리는?", 2 * sqrt(15),
    [r"$y$ 축 위의 점: $x=0,\ z=0$", r"$1+(y+2)^2+9=25$ → $(y+2)^2=15$ → $y=-2\pm\sqrt{15}$", r"거리 $=2\sqrt{15}$"],
    pool=[2 * sqrt(14), 2 * sqrt(13), 8, 6, 2 * sqrt(10), 7, 3 * sqrt(5)],
    traps=[(sqrt(15), r"$2$ 배 하지 않은 것(한 점까지의 거리)"), (4 * sqrt(6), r"$z$ 좌표의 $(0-3)^2=9$ 를 빼먹은 것")],
    check=2 * sqrt(25 - 1 - 9))
# 14 선분의 정사영 길이
c30(14, r"길이가 $6$ 인 선분 AB 와 평면 $\alpha$ 가 이루는 각의 크기가 $60^\circ$ 일 때, 선분 AB 의 평면 $\alpha$ 위로의 정사영의 길이는?", 3,
    [r"정사영의 길이 $=\overline{\mathrm{AB}}\cos\theta$", r"$6\cos60^\circ=6\times\dfrac12=3$"],
    pool=[2, 2 * sqrt(2), sqrt(6), 2 * sqrt(3), 4, 3 * sqrt(2), 5],
    traps=[(3 * sqrt(3), r"$\cos$ 대신 $\sin60^\circ$ 를 곱한 것"), (6, r"원래 길이")],
    check=6 * cos(pi / 3))
# 15 삼수선 — 점과 직선 사이 거리
c30(15, r"평면 $\alpha$ 밖의 점 P 에서 $\alpha$ 에 내린 수선의 발을 H, H 에서 $\alpha$ 위의 직선 $l$ 에 내린 수선의 발을 Q 라 하자. $\overline{\mathrm{PH}}=4$, $\overline{\mathrm{HQ}}=3$ 일 때, 점 P 와 직선 $l$ 사이의 거리는?", 5,
    [r"삼수선의 정리: $\overline{\mathrm{PH}}\perp\alpha$, $\overline{\mathrm{HQ}}\perp l$ → $\overline{\mathrm{PQ}}\perp l$", r"점 P 와 $l$ 사이 거리 $=\overline{\mathrm{PQ}}=\sqrt{4^2+3^2}=5$"],
    pool=[4, 2 * sqrt(5), 3 * sqrt(2), 6, sqrt(26), 2 * sqrt(6), 4 * sqrt(2)],
    traps=[(7, r"$\overline{\mathrm{PH}}+\overline{\mathrm{HQ}}$ 로 더한 것"), (sqrt(7), r"$\sqrt{4^2-3^2}$ 로 뺀 것 — PQ 는 빗변")],
    check=sqrt(16 + 9))
# 16 두 공간벡터가 수직일 조건
c30(16, r"두 벡터 $\vec a=(2,\,-1,\,k)$, $\vec b=(k,\,3,\,1)$ 이 서로 수직일 때, 실수 $k$ 의 값은?", 1,
    [r"수직 ↔ $\vec a\cdot\vec b=0$", r"$2k-3+k=0$ → $3k=3$ → $k=1$"], step=1,
    traps=[(-1, r"$-1\times3$ 의 부호를 놓쳐 $3k+3=0$ 으로 한 것"), (3, r"$3k=3$ 에서 $3$ 으로 나누지 않은 것")],
    check=solve(Eq(2 * k - 3 + k, 0), k)[0])
# 17 크기 조건 → 두 벡터가 이루는 각
c30(17, r"두 벡터 $\vec a,\ \vec b$ 에 대하여 $|\vec a|=2$, $|\vec b|=4$, $|\vec a+\vec b|=2\sqrt7$ 이다. 두 벡터 $\vec a,\ \vec b$ 가 이루는 각의 크기를 $\theta^\circ$ 라 할 때, $\theta$ 의 값은? (단, $0\le\theta\le180$)", 60,
    [r"$|\vec a+\vec b|^2=|\vec a|^2+2\vec a\cdot\vec b+|\vec b|^2$ → $28=4+2\vec a\cdot\vec b+16$", r"$\vec a\cdot\vec b=4$", r"$\cos\theta=\dfrac{4}{2\times4}=\dfrac12$ → $\theta=60$"],
    pool=[30, 45, 90, 135, 150],
    traps=[(120, r"$+2\vec a\cdot\vec b$ 를 $-$ 로 써서 $\vec a\cdot\vec b=-4$ 가 된 것")],
    check=60)
# 18 무게중심의 위치벡터 크기
c30(18, r"세 점 $\mathrm A(1,\,2)$, $\mathrm B(3,\,-1)$, $\mathrm C(5,\,5)$ 에 대하여 삼각형 ABC 의 무게중심을 G 라 할 때, $|\overrightarrow{\mathrm{OG}}|$ 의 값은? (단, O 는 원점)", sqrt(13),
    [r"$\overrightarrow{\mathrm{OG}}=\dfrac{\overrightarrow{\mathrm{OA}}+\overrightarrow{\mathrm{OB}}+\overrightarrow{\mathrm{OC}}}{3}=\left(\dfrac93,\,\dfrac63\right)=(3,\,2)$", r"$|\overrightarrow{\mathrm{OG}}|=\sqrt{9+4}=\sqrt{13}$"],
    pool=[3, sqrt(10), 2 * sqrt(3), sqrt(14), sqrt(15), 4, sqrt(11)],
    traps=[(3 * sqrt(13), r"세 위치벡터를 더하기만 하고 $3$ 으로 나누지 않은 것")],
    check=sqrt(3**2 + 2**2))
# 19 법선벡터로 나타낸 직선과 원점 사이 거리
c30(19, r"점 $\mathrm A(2,\,1)$ 을 지나고 벡터 $\vec n=(3,\,4)$ 에 수직인 직선과 원점 사이의 거리는?", 2,
    [r"법선벡터 $(3,\,4)$: $3(x-2)+4(y-1)=0$ → $3x+4y-10=0$", r"거리 $=\dfrac{|-10|}{\sqrt{3^2+4^2}}=\dfrac{10}5=2$"], step=1,
    traps=[(10, r"$\sqrt{3^2+4^2}$ 로 나누지 않은 것"), (R(2, 5), r"$5$ 로 나눈 뒤 다시 $5$ 로 나눈 것(분모를 $25$ 로 쓴 것)")],
    check=R(10) / sqrt(9 + 16))
# 20 원의 벡터방정식 → 원점에서 가장 먼 거리
c30(20, r"점 C$(3,\,4)$ 의 위치벡터를 $\vec c$ 라 할 때, $|\vec p-\vec c|=5$ 를 만족시키는 점 P 에 대하여 $|\vec p|$ 의 최댓값은? (단, $\vec p$ 는 점 P 의 위치벡터)", 10,
    [r"$|\vec p-\vec c|=5$ → 중심 C, 반지름 $5$ 인 원", r"$|\overrightarrow{\mathrm{OC}}|=5$ → 원점은 원 위의 점", r"최댓값 $=|\overrightarrow{\mathrm{OC}}|+5=10$ (지름의 반대쪽 끝)"], step=1,
    traps=[(5, r"반지름만 쓴 것"), (0, r"최솟값 $5-5=0$ 을 쓴 것")],
    check=sqrt(9 + 16) + 5)

_pos30 = _place27(_spec30)
assert sorted(Counter(_pos30).values()) == [4, 4, 4, 4, 4] and all(_pos30[i] != _pos30[i + 1] for i in range(19))
g30 = []
for (n, q, v, steps, step, pool, tr), p in zip(_spec30, _pos30):
    vals = _opts27(v, step, pool, p, tr)
    extra = [f"⚠ 함정 {C5[vals.index(tv)]} {D(tv)}: {why}" for tv, why in tr]
    g30.append(choice(str(n), q, v, vals, steps + [f"✔ 정답 {C5[p]} {D(v)}"] + extra))
unit("30", "📝 2차 실전 모의 10 (선다형 20문항)", "포물선 정의 · 평행이동 준선 · 타원 초점 거리 · 타원 둘레 · 타원 장축 · 점근선 · 쌍곡선 b² · 쌍곡선 정의 · 타원 접선 · 포물선 기울기 접선 · 공간 내분점 · 대칭이동 · 구와 y축 · 정사영 길이 · 삼수선 · 수직 조건 · 사잇각 · 무게중심 · 법선벡터 직선 · 원의 벡터방정식",
     r"""<h3>실전 모의 10 — 40분</h3><ul><li>풀이마다 <b>⚠ 함정</b> 줄에 오답 보기가 왜 나오는지 적었어요.</li>
<li>포물선 위의 점과 초점 사이 거리 = <b>준선까지의 거리</b>.</li>
<li>평행이동하면 초점 · 꼭짓점 · 준선이 <b>모두</b> 같이 움직여요.</li>
<li>점근선 기울기 $\pm\frac ba$ (분모가 $x^2$ 쪽 $a$), 쌍곡선 정의는 오른쪽 가지면 $\overline{\mathrm{PF'}}-\overline{\mathrm{PF}}=2a$.</li>
<li>대칭이동: $xy$ 평면 → $z$ 부호, $y$ 축 → $x,\ z$ 부호(축 이름의 좌표만 그대로).</li>
<li>삼수선의 결론: 점과 직선 사이 거리 $=\overline{\mathrm{PQ}}=\sqrt{\overline{\mathrm{PH}}^2+\overline{\mathrm{HQ}}^2}$.</li></ul>""",
     [group("가장 알맞은 것을 고르시오.", g30, 2)])
_all["30"] = units.pop()


ORDER = ["T1", "T2", "T3", "T4", "1", "2", "3", "4", "T5", "T6", "T7", "5", "6", "7", "T8", "T9", "T10", "T11", "8", "9", "10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20", "21", "22", "23", "24", "25", "26", "27", "28", "29", "30"]
assert sorted(ORDER) == sorted(_all)
units = [_all[i] for i in ORDER]

GUIDE = r"""
<h3>무엇이 나오나</h3>
<p>2학기 2차: <b>선다형 20문제 (100점)</b>. 범위는 <b>Ⅰ. 이차곡선 ~ Ⅲ. 벡터 (p.10-179)</b>, 교과서 전체예요.</p>
<p>세 덩어리: <b>이차곡선</b>(1~4단원) → <b>공간도형과 공간좌표</b>(5~7단원) → <b>벡터</b>(8~10단원).</p>
<h3>이렇게 공부하세요</h3>
<ol class="steps-ol">
<li>단원 「개념」의 공식표를 손으로 한 번 써 보기 — 이차곡선은 공식이 비슷해서 <b>표로 비교</b>해야 안 헷갈려요.</li>
<li>★ 문제로 공식 확인 → ★★ 문제로 정의(거리의 합·차, 준선) 쓰는 연습.</li>
<li>마지막에 「2차 실전 모의」로 섞어서 풀기.</li></ol>
<h3>자주 하는 실수</h3>
<ul><li>타원 $c^2=a^2-b^2$ ↔ 쌍곡선 $c^2=a^2+b^2$.</li><li>초점이 $x$ 축/$y$ 축 중 어디 있는지 (분모 크기, 우변 부호).</li><li>$|\vec a+\vec b|$ 를 $|\vec a|+|\vec b|$ 로 계산하기.</li></ul>
<p class="muted">📘 단원은 천재 교과서(전인태)의 「중단원 확인하기」 · 「대단원 평가하기」 문제예요. 학교 시험에 교과서 문제가 많이 나오니 📘 부터 풀어요. 나머지 단원은 교육과정 기준 연습 문제예요.</p>"""

out = ["// 기하 — Ⅰ. 이차곡선 ~ Ⅲ. 벡터 (2학년 2학기 2차 시험범위)",
       "// 이 파일은 scripts/gen-geometry.py 가 만들어요:  python3 scripts/gen-geometry.py > data/geometry.js",
       "// 교과서 문제(📘 T1~T11) + 교육과정 기준 연습 문제예요. 정답은 sympy 로 다시 확인했어요.",
       "STORY.addSubject({",
       '  id: "geometry", mathInput: true, name: "기하", icon: "△", color: "#0f9d8a",',
       '  desc: "이차곡선 · 공간도형과 공간좌표 · 벡터 (2차 범위)",',
       "  units: " + json.dumps(units, ensure_ascii=False, indent=1) + ",",
       "});",
       "STORY.addGuide(\"geometry\", { how: " + json.dumps(GUIDE, ensure_ascii=False) + " });", ""]
print("\n".join(out))
