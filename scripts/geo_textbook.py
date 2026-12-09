# 천재 기하(전인태) 교과서 「중단원 확인하기」 · 「대단원 평가하기」 문제 (2026-12-09 교과서 뷰어로 직접 읽음)
# gen-geometry.py 가 import 해서 units 앞쪽(교과서 순서)에 넣어요. 답은 sympy 로 다시 계산해서 assert.
import re
from sympy import sqrt, Rational as R, nsimplify, simplify, latex, symbols, solve, Matrix, acos, pi

C5 = "①②③④⑤"


def _py(s):
    s = s.replace("π", "*pi")
    s = re.sub(r"(\d|\))√", r"\1*√", s)
    s = re.sub(r"√(\d+)", r"sqrt(\1)", s)
    s = s.replace("√(", "sqrt(")
    return s


def num(label, q, ans, val, steps):
    """ans: 앱 입력 형식 (예: "2√3", "√15/3", "-7/3"), val: sympy 값"""
    got = eval(_py(ans), {"sqrt": sqrt, "pi": pi})
    assert simplify(nsimplify(got) - nsimplify(val)) == 0, (q, ans, val)
    return [label, q, "$" + latex(nsimplify(val)) + "$", [ans], {"steps": steps}]


def selfq(label, q, a_html, steps):
    return [label, q, a_html, None, {"steps": steps}]


def ch(label, q, right_idx, opts, steps, val=None):
    if val is not None:
        o = opts[right_idx].strip("$")
    cs = [f"{C5[i]} {o}" for i, o in enumerate(opts)]
    r = cs[right_idx]
    return [label, q, r, r, {"type": "choice", "choices": cs, "steps": steps}]


def grp(src, q, items, stars=1):
    return {"stars": stars, "src": src, "q": q, "items": items}


TB = "천재 기하 교과서"
U = []


def tunit(uid, title, sub, concept, groups):
    U.append({"id": uid, "title": title, "sub": sub, "concept": concept, "groups": groups})


# ───────── Ⅰ-1 포물선 (p.24-25)
s = f"{TB} p.24-25 중단원 확인하기"
t = symbols("t", real=True)
# 13번 검산
a13 = sqrt(16 - R(16, 9))
assert a13 == 8 * sqrt(2) / 3
xs = solve(2 * t**2 + 5 * t + 2, t)
assert R(-1, 2) in xs
g = [
    selfq("01", r"초점이 $\mathrm F(3,\,0)$, 준선이 $x=-3$ 인 포물선의 방정식을 구하시오.", r"$y^2=12x$", [r"$p=3$ → $y^2=4px=12x$"]),
    selfq("02", r"포물선 $(x+2)^2=y+1$ 의 초점의 좌표와 준선의 방정식을 구하시오.", r"초점 $\left(-2,\,-\frac34\right)$, 준선 $y=-\frac54$",
          [r"$x^2=y$ ($4p=1$, $p=\frac14$) 를 $x$ 축으로 $-2$, $y$ 축으로 $-1$ 평행이동", r"초점 $(0,\frac14)$ → $(-2,-\frac34)$, 준선 $y=-\frac14$ → $y=-\frac54$"]),
    selfq("03", r"포물선 $y^2=x$ 에 접하고 기울기가 $2$ 인 직선의 방정식을 구하시오.", r"$y=2x+\frac18$", [r"$y^2=4px$ 의 기울기 $m$ 접선: $y=mx+\dfrac pm$", r"$p=\frac14$, $m=2$ → $y=2x+\frac18$"]),
    selfq("04", r"포물선 $y^2=8x$ 위의 점 $(2,\,4)$ 에서의 접선의 방정식을 구하시오.", r"$y=x+2$", [r"접점 $(x_1,y_1)$: $y_1y=2p(x+x_1)$, $p=2$", r"$4y=4(x+2)$ → $y=x+2$"]),
    num("05", r"두 포물선 $y^2=-4x$, $x^2=8y$ 의 초점을 각각 A, B 라 할 때, 삼각형 OAB 의 넓이 (O 는 원점)", "1", 1,
        [r"A$(-1,0)$, B$(0,2)$", r"$\frac12\times1\times2=1$"]),
    num("06", r"포물선 $y^2=4px$ 의 초점 F 를 지나는 직선이 포물선과 만나는 점을 A, B, 두 점에서 준선 $l$ 에 내린 수선의 발을 C, D 라 하자. $\overline{AB}=12$, $\overline{CD}=11$ 일 때, 사각형 ACDB 의 둘레의 길이", "35", 35,
        [r"포물선의 정의: $\overline{AC}=\overline{AF}$, $\overline{BD}=\overline{BF}$", r"$\overline{AC}+\overline{BD}=\overline{AB}=12$", r"둘레 $=12+12+11=35$"]),
    num("07", r"포물선 $y^2-4x-6y+5=0$ 의 초점이 $(a,\,b)$, 준선이 $x=c$ 일 때 $a+b+c$", "1", 1,
        [r"$(y-3)^2=4(x+1)$: $y^2=4x$ 를 $(-1,\,3)$ 만큼 평행이동", r"초점 $(0,3)$, 준선 $x=-2$", r"$0+3-2=1$"]),
    selfq("08", r"포물선 $y^2=-4x$ 에 접하고 직선 $3x+2y=1$ 에 수직인 직선의 방정식을 구하시오.", r"$y=\frac23x-\frac32$",
          [r"$3x+2y=1$ 의 기울기 $-\frac32$ → 수직이면 기울기 $\frac23$", r"$p=-1$: $y=mx+\dfrac pm=\frac23x-\frac32$"]),
    selfq("09", r"포물선 $y^2=8x$ 위의 제1사분면의 점 A 에서 초점 F 까지의 거리가 $6$ 일 때, 점 A 의 좌표를 구하시오.", r"$(4,\,4\sqrt2)$",
          [r"$p=2$, 준선 $x=-2$ → $x+2=6$, $x=4$", r"$y^2=32$ → $y=4\sqrt2$"]),
    num("10", r"포물선 $x^2=8y$ 의 초점을 F, 포물선 위의 점 P$(4,\,2)$ 에서의 접선이 $x$ 축과 만나는 점을 Q 라 할 때, 삼각형 PFQ 의 넓이", "4", 4,
        [r"접선: $4x=4(y+2)$ → $y=x-2$, Q$(2,0)$", r"F$(0,2)$, P$(4,2)$: 밑변 $4$, 높이 $2$ → $4$"]),
    selfq("11", r"점 $(2,\,3)$ 을 지나고 포물선 $y^2=4x$ 에 접하는 직선의 방정식을 모두 구하시오.", r"$y=x+1$, $y=\frac12x+2$",
          [r"접선 $y=mx+\dfrac1m$ 이 $(2,3)$ 을 지남: $3=2m+\dfrac1m$", r"$2m^2-3m+1=0$ → $m=1,\ \frac12$"]),
    num("12", r"포물선 $y^2=4x$ 위의 점과 직선 $y=x+3$ 사이의 거리의 최솟값", "√2", sqrt(2),
        [r"기울기 $1$ 인 접선: $y=x+1$", r"평행한 두 직선 사이 거리 $\dfrac{|3-1|}{\sqrt2}=\sqrt2$"]),
    selfq("13", r"양수 $a$ 에 대하여 포물선 $(y-a)^2=\frac43x$ 의 초점을 $\mathrm F_1$, 포물선 $y^2=-4x$ 의 초점을 $\mathrm F_2$ 라 하고, 선분 $\mathrm F_1\mathrm F_2$ 가 포물선 $y^2=-4x$ 와 만나는 점을 P 라 하자. $\overline{\mathrm F_1\mathrm F_2}=4$ 일 때 점 P 의 좌표를 구하시오.",
          r"$\left(-\frac12,\,\sqrt2\right)$",
          [r"$\mathrm F_1\left(\frac13,\,a\right)$, $\mathrm F_2(-1,0)$: $\left(\frac43\right)^2+a^2=16$ → $a=\frac{8\sqrt2}3$", r"직선 $\mathrm F_1\mathrm F_2$: $y=2\sqrt2(x+1)$", r"$8(x+1)^2=-4x$ → $2x^2+5x+2=0$ → $x=-\frac12$ (선분 위)", r"$y=\sqrt2$"]),
    selfq("14", r"포물선 $x^2=4y$ 와 두 점 A$(2,\,4)$, F$(0,\,1)$ 이 있다. 포물선 위의 점 P 에 대하여 $\overline{PF}+\overline{PA}$ 가 최소가 되는 점 P 의 좌표를 구하시오.", r"$(2,\,1)$ (최솟값 $5$)",
          [r"$\overline{PF}$ = P 에서 준선 $y=-1$ 까지 거리", r"A 에서 준선에 내린 수선 위에 P 가 있을 때 최소 → $x=2$, $y=1$"]),
]
tunit("T1", "📘 포물선 (교과서 확인하기)", "Ⅰ-1 · 교과서 p.24-25",
      r"""<h3>교과서 문제 포인트</h3><ul><li>$y^2=4px$: 초점 $(p,0)$, 준선 $x=-p$. 평행이동 꼴은 완전제곱식.</li>
<li>접선: 접점 $y_1y=2p(x+x_1)$ · 기울기 $m$: $y=mx+\dfrac pm$.</li>
<li><b>초점까지 거리 = 준선까지 거리</b> (6번 · 9번 · 14번).</li></ul>""",
      [grp(s, "다음 물음에 답하시오.", g, 2)])

# ───────── Ⅰ-2 타원 (p.40-41)
s = f"{TB} p.40-41 중단원 확인하기"
assert 4 / R(7) + R(9, 21) == 1
g = [
    selfq("01", r"두 초점 F$(6,0)$, F'$(-6,0)$ 에 이르는 거리의 합이 $20$ 인 타원의 방정식을 구하시오.", r"$\dfrac{x^2}{100}+\dfrac{y^2}{64}=1$", [r"$a=10$, $c=6$ → $b^2=100-36=64$"]),
    selfq("02", r"타원 $25x^2+9y^2=225$ 의 초점의 좌표와 장축, 단축의 길이를 구하시오.", r"초점 $(0,\,\pm4)$, 장축 $10$, 단축 $6$", [r"$\dfrac{x^2}9+\dfrac{y^2}{25}=1$ → 장축은 $y$ 축", r"$c^2=25-9=16$"]),
    selfq("03", r"타원 $\dfrac{x^2}9+\dfrac{y^2}4=1$ 에 접하고 기울기가 $2$ 인 직선의 방정식을 모두 구하시오.", r"$y=2x\pm2\sqrt{10}$", [r"$y=mx\pm\sqrt{a^2m^2+b^2}=2x\pm\sqrt{36+4}$"]),
    selfq("04", r"타원 $4x^2+y^2=8$ 위의 점 $(-1,\,2)$ 에서의 접선의 방정식을 구하시오.", r"$y=2x+4$", [r"$4x_1x+y_1y=8$ → $-4x+2y=8$"]),
    selfq("05", r"두 초점의 좌표가 $(0,1)$, $(0,-1)$ 이고 단축의 길이가 $4$ 인 타원의 방정식을 구하시오.", r"$\dfrac{x^2}4+\dfrac{y^2}5=1$", [r"단축 $2b=4$ → $b^2=4$", r"$a^2=b^2+c^2=5$ (장축이 $y$ 축)"]),
    num("06", r"타원 $\dfrac{x^2}{25}+\dfrac{y^2}{16}=1$ 과 두 초점이 일치하고 점 $(0,\,\sqrt7)$ 을 지나는 타원의 장축의 길이", "8", 8,
        [r"초점 $(\pm3,0)$", r"$(0,\sqrt7)$ 은 단축의 끝 → $b^2=7$, $a^2=7+9=16$", r"장축 $2a=8$"]),
    num("07", r"타원 $\dfrac{x^2}{100}+\dfrac{y^2}{64}=1$ 의 두 초점 F, F' 과 타원 위의 점 P 에 대하여 삼각형 PF'F 의 둘레의 길이", "32", 32, [r"$2a+2c=20+12=32$"]),
    num("08", r"타원 $3x^2-12x+4y^2+16y+4=0$ 을 $x$ 축으로 $a$, $y$ 축으로 $b$ 만큼 평행이동하면 타원 $3x^2+4y^2=c$ 와 일치한다. $a+b+c$", "24", 24,
        [r"$3(x-2)^2+4(y+2)^2=24$", r"이 타원을 $(-2,\,2)$ 만큼 옮기면 $3x^2+4y^2=24$ → $a=-2$, $b=2$, $c=24$"]),
    num("09", r"타원 $4x^2+y^2=20$ 에 접하고 기울기가 $4$ 인 두 직선이 $y$ 축과 만나는 점을 A, B 라 할 때 $\overline{AB}$", "20", 20,
        [r"$\dfrac{x^2}5+\dfrac{y^2}{20}=1$: $y=4x\pm\sqrt{5\cdot16+20}=4x\pm10$", r"$y$ 절편 $\pm10$ → $20$"]),
    num("10", r"타원 $\dfrac{x^2}{a^2}+\dfrac{y^2}{b^2}=1$ 위의 점 $(-2,\,3)$ 에서의 접선의 $y$ 절편이 $7$ 일 때 $a^2+b^2$", "28", 28,
        [r"접선 $-\dfrac{2x}{a^2}+\dfrac{3y}{b^2}=1$ → $y$ 절편 $\dfrac{b^2}3=7$, $b^2=21$", r"$\dfrac4{a^2}+\dfrac9{21}=1$ → $a^2=7$"]),
    selfq("11", r"타원 $x^2+6y^2=49$ 위의 점 P 에서의 접선이 직선 $5x+12y=25$ 와 평행할 때, 점 P 의 좌표를 모두 구하시오.", r"$(5,\,2)$, $(-5,\,-2)$",
          [r"접선 $x_1x+6y_1y=49$ 의 기울기 $-\dfrac{x_1}{6y_1}=-\dfrac5{12}$ → $x_1=\frac52y_1$", r"대입: $\frac{25}4y_1^2+6y_1^2=49$ → $y_1=\pm2$"]),
    num("12", r"장축 $60\,\mathrm m$, 단축 $30\,\mathrm m$ 인 타원 모양 땅에 내접하는 직사각형 잔디밭의 최대 넓이 ($\mathrm m^2$)", "900", 900,
        [r"$a=30$, $b=15$, 꼭짓점 $(a\cos\theta,\,b\sin\theta)$", r"넓이 $4ab\sin\theta\cos\theta=2ab\sin2\theta\le2ab=900$"]),
    num("13", r"타원 $\dfrac{x^2}5+\dfrac{y^2}4=1$ 위의 점 P 와 직선 $x-y+5=0$ 사이의 거리의 최댓값", "4√2", 4 * sqrt(2),
        [r"기울기 $1$ 접선: $y=x\pm3$", r"멀리 있는 접선 $y=x-3$ 과 $y=x+5$ 사이 거리 $\dfrac8{\sqrt2}=4\sqrt2$"]),
    selfq("14", r"점 $(1,\,a)$ 에서 타원 $9x^2+4y^2=36$ 에 그은 두 접선이 서로 수직일 때, 실수 $a$ 의 값을 모두 구하시오.", r"$a=\pm2\sqrt3$",
          [r"두 접선이 수직인 점의 자취: $x^2+y^2=a^2+b^2=4+9=13$", r"$1+a^2=13$"]),
    num("15", r"두 초점이 F$(c,0)$, F'$(-c,0)$ 이고 장축의 길이가 $12$ 인 타원과, 초점이 F 이고 꼭짓점이 원점인 포물선이 제1사분면에서 만나는 점을 P 라 하자. $\overline{PF}=5$ 일 때 타원의 단축의 길이 (P 의 $x$ 좌표는 $c$ 보다 큼)", "8√2", 8 * sqrt(2),
        [r"$\overline{PF'}=12-5=7$", r"포물선 준선 $x=-c$ 는 F' 을 지남 → P$(5-c,\,y)$, $\overline{PF'}^2=25+y^2=49$ → $y^2=24$", r"$y^2=4c(5-c)=24$ → $c=2$ ($5-c>c$)", r"$b^2=36-4=32$ → 단축 $8\sqrt2$"]),
]
tunit("T2", "📘 타원 (교과서 확인하기)", "Ⅰ-2 · 교과서 p.40-41",
      r"""<h3>교과서 문제 포인트</h3><ul><li>두 초점까지 거리의 합 $=2a$, $c^2=a^2-b^2$.</li>
<li>접선: 접점 $\dfrac{x_1x}{a^2}+\dfrac{y_1y}{b^2}=1$ · 기울기 $m$: $y=mx\pm\sqrt{a^2m^2+b^2}$.</li>
<li>수직인 두 접선이 만나는 점의 자취 $x^2+y^2=a^2+b^2$ (14번).</li></ul>""",
      [grp(s, "다음 물음에 답하시오.", g, 2)])

# ───────── Ⅰ-3 쌍곡선 (p.60-61)
s = f"{TB} p.60-61 중단원 확인하기"
g = [
    selfq("01", r"두 초점 F$(\sqrt5,0)$, F'$(-\sqrt5,0)$ 에 이르는 거리의 차가 $2$ 인 쌍곡선의 방정식을 구하시오.", r"$x^2-\dfrac{y^2}4=1$", [r"$a=1$, $b^2=5-1=4$"]),
    selfq("02", r"쌍곡선 $9x^2-25y^2=225$ 의 초점, 꼭짓점, 주축의 길이, 점근선을 구하시오.", r"초점 $(\pm\sqrt{34},0)$, 꼭짓점 $(\pm5,0)$, 주축 $10$, 점근선 $y=\pm\frac35x$",
          [r"$\dfrac{x^2}{25}-\dfrac{y^2}9=1$, $c^2=25+9=34$"]),
    selfq("03", r"쌍곡선 $x^2-y^2=12$ 에 접하고 기울기가 $2$ 인 직선의 방정식을 모두 구하시오.", r"$y=2x\pm6$", [r"$y=mx\pm\sqrt{a^2m^2-b^2}=2x\pm\sqrt{48-12}$"]),
    selfq("04", r"쌍곡선 $x^2-2y^2=-6$ 위의 점 $(2,\,\sqrt5)$ 에서의 접선의 방정식을 구하시오.", r"$x-\sqrt5y=-3$", [r"$x_1x-2y_1y=-6$ → $2x-2\sqrt5y=-6$"]),
    selfq("05", r"두 직선 $y=\pm x$ 를 점근선으로 하고 한 꼭짓점이 $(\sqrt3,\,0)$ 인 쌍곡선의 초점을 모두 구하시오.", r"$(\pm\sqrt6,\,0)$", [r"$a=b=\sqrt3$ → $c^2=6$"]),
    num("06", r"쌍곡선 $3x^2-2y^2-6x=-15$ 의 두 초점 사이의 거리", "2√10", 2 * sqrt(10),
        [r"$3(x-1)^2-2y^2=-12$ → $\dfrac{y^2}6-\dfrac{(x-1)^2}4=1$", r"$c^2=10$ → $2\sqrt{10}$"]),
    num("07", r"쌍곡선 $x^2-\dfrac{y^2}3=1$ 의 두 초점 F, F' 과 쌍곡선 위의 점 P 에 대하여 $\overline{PF'}=2\overline{PF}$ 일 때, 삼각형 PF'F 의 둘레의 길이", "10", 10,
        [r"$\overline{PF'}-\overline{PF}=2a=2$ → $\overline{PF}=2$, $\overline{PF'}=4$", r"$\overline{FF'}=2c=4$ → $10$"]),
    num("08", r"쌍곡선 $\dfrac{x^2}{a^2}-\dfrac{y^2}{b^2}=1$ 위의 점 $(-1,\,1)$ 에서의 접선의 기울기가 $-4$ 일 때, 두 초점 사이의 거리", "√15", sqrt(15),
        [r"접선 $-\dfrac x{a^2}-\dfrac y{b^2}=1$ 의 기울기 $-\dfrac{b^2}{a^2}=-4$", r"$\dfrac1{a^2}-\dfrac1{4a^2}=1$ → $a^2=\frac34$, $b^2=3$", r"$c^2=\frac{15}4$ → $2c=\sqrt{15}$"]),
    num("09", r"타원 $ax^2+16y^2=16a$ 와 쌍곡선 $bx^2-4y^2=4b$ 의 두 초점 F$(c,0)$, F'$(-c,0)$ 이 일치하고, 제1사분면에서 만나는 점을 P 라 할 때 $\overline{PF'}^2-\overline{PF}^2$", "32", 32,
        [r"타원 $\dfrac{x^2}{16}+\dfrac{y^2}a=1$: 합 $8$ · 쌍곡선 $\dfrac{x^2}4-\dfrac{y^2}b=1$: 차 $4$", r"$(\overline{PF'}+\overline{PF})(\overline{PF'}-\overline{PF})=8\times4$"]),
    num("10", r"점 A$(0,\,2)$ 에서 쌍곡선 $2x^2-3y^2=6$ 에 그은 두 접선이 $x$ 축과 만나는 점을 B, C 라 할 때 삼각형 ABC 의 넓이", "2√2", 2 * sqrt(2),
        [r"$y=mx+2$, $2=\pm\sqrt{3m^2-2}$ → $m=\pm\sqrt2$", r"B, C $=(\mp\sqrt2,0)$, $\overline{BC}=2\sqrt2$, 높이 $2$"]),
    num("11", r"두 초점이 F, F' 인 쌍곡선 $x^2-y^2=1$ 과 선분 FF' 을 지름으로 하는 원이 제1사분면에서 만나는 점을 P 라 할 때 $\overline{PF}$ (F 의 $x$ 좌표는 양수)", "√3-1", sqrt(3) - 1,
        [r"원 $x^2+y^2=2$ 와 연립: $x^2=\frac32$, $y^2=\frac12$", r"$\overline{PF}^2=(\sqrt{3/2}-\sqrt2)^2+\frac12=4-2\sqrt3$ → $\sqrt3-1$"]),
    num("12", r"두 초점 F$(c,0)$, F'$(-c,0)$ 인 쌍곡선과 $y$ 축 위의 점 A 가 있다. 선분 AF 가 쌍곡선과 만나는 점을 P 라 하자. 직선 AF 는 한 점근선과 평행하고 $\overline{AF}:\overline{OF}=5:3$, $\overline{PF}=5$ 일 때 주축의 길이", "45/4", R(45, 4),
        [r"$\overline{OA}:\overline{OF}=4:3$ → 점근선 기울기 $\frac ba=\frac43$, $c=5k$, $a=3k$", r"P$(c-3,\,4)$, $\overline{PF'}=5+2a$", r"$(2c-3)^2+16=(5+2a)^2$ → $64k^2=120k$ → $k=\frac{15}8$", r"$2a=6k=\frac{45}4$"]),
    selfq("13", r"쌍곡선 $\dfrac{(x-m)^2}{16}-\dfrac{(y-n)^2}{20}=-1$ 의 두 점근선의 교점이 $(3,\,2)$ 일 때 초점의 좌표를 모두 구하시오.", r"$(3,\,8)$, $(3,\,-4)$",
          [r"중심 $(m,n)=(3,2)$", r"$c^2=16+20=36$, 우변 $-1$ → 초점이 세로 방향", r"$(3,\,2\pm6)$"]),
]
tunit("T3", "📘 쌍곡선 (교과서 확인하기)", "Ⅰ-3 · 교과서 p.60-61",
      r"""<h3>교과서 문제 포인트</h3><ul><li>두 초점까지 거리의 차 $=2a$, $c^2=a^2+b^2$. 우변이 $-1$ 이면 초점이 $y$ 축 방향.</li>
<li>접선: 기울기 $m$: $y=mx\pm\sqrt{a^2m^2-b^2}$.</li>
<li>점근선의 교점 = 중심. 점근선 기울기 $\pm\dfrac ba$.</li></ul>""",
      [grp(s, "다음 물음에 답하시오.", g, 2)])

# ───────── Ⅰ 대단원 평가 (p.66-67)
s = f"{TB} p.66-67 대단원 평가하기"
g = [
    ch("01", r"포물선 $y^2=-4x$ 위의 점 $(-4,\,4)$ 에서 초점에 이르는 거리는?", 2, ["3", "4", "5", "6", "7"], [r"준선 $x=1$ 까지 거리 $=1-(-4)=5$"]),
    num("02", r"포물선 $y^2-4x-4y+16=0$ 은 포물선 $y^2=4px$ 를 $x$ 축으로 $m$, $y$ 축으로 $n$ 만큼 평행이동한 것이다. $p+m+n$", "6", 6, [r"$(y-2)^2=4(x-3)$ → $p=1$, $m=3$, $n=2$"]),
    num("03", r"타원 $16x^2+25y^2-96x-100y-156=0$ 의 두 초점이 F$(a,2)$, F'$(b,2)$ ($a>b$) 일 때 $a^2-b^2$", "36", 36,
        [r"$\dfrac{(x-3)^2}{25}+\dfrac{(y-2)^2}{16}=1$, $c=3$", r"초점 $(6,2)$, $(0,2)$ → $36-0$"]),
    ch("04", r"쌍곡선 $x^2-y^2-2kx=0$ 위의 점 P 에서 두 초점에 이르는 거리의 차가 $4$ 일 때, 양수 $k$ 의 값은?", 3, ["$1$", r"$\sqrt2$", r"$\sqrt3$", "$2$", r"$\sqrt5$"], [r"$(x-k)^2-y^2=k^2$ → $a=k$", r"$2a=4$ → $k=2$"]),
    ch("05", r"두 초점이 $(6,0)$, $(-6,0)$ 이고 두 점근선이 서로 수직인 쌍곡선의 주축의 길이는?", 4, [r"$2\sqrt2$", r"$3\sqrt2$", r"$4\sqrt2$", r"$5\sqrt2$", r"$6\sqrt2$"], [r"수직 → $a=b$, $c^2=2a^2=36$", r"$a=3\sqrt2$ → $6\sqrt2$"]),
    num("06", r"점 A$(5,0)$ 에서 타원 $\dfrac{x^2}{16}+\dfrac{y^2}9=1$ 에 그은 두 접선이 $y$ 축과 만나는 점을 B, C 라 할 때 $\overline{BC}$", "10", 10,
        [r"$y=m(x-5)$, $(-5m)^2=16m^2+9$ → $m=\pm1$", r"$y$ 절편 $\mp5$ → $10$"]),
    ch("07", r"직선 $y=x$ 를 $y$ 축의 방향으로 $k$ 만큼 평행이동한 직선이 쌍곡선 $x^2-2y^2=1$ 에 접할 때, 양수 $k$ 의 값은?", 4,
       [r"$\frac{\sqrt2}4$", r"$\frac{\sqrt6}6$", r"$\frac{\sqrt5}5$", r"$\frac{\sqrt3}3$", r"$\frac{\sqrt2}2$"], [r"$x^2-\dfrac{y^2}{1/2}=1$: $k^2=1-\frac12$"]),
    ch("08", r"점 $(a,\,0)$ 에서 포물선 $y^2=-8x$ 에 그은 두 접선이 서로 수직일 때, 상수 $a$ 의 값은? ($a>\frac12$)", 1,
       [r"$\frac32$", "$2$", r"$\frac52$", "$3$", r"$\frac72$"], [r"수직인 두 접선의 교점은 준선 위", r"$y^2=-8x$ 의 준선 $x=2$"]),
    num("09", r"두 초점이 F, F' 인 쌍곡선 $\dfrac{x^2}9-\dfrac{y^2}{16}=1$ 의 초점 F 를 지나는 직선이 쌍곡선과 두 점 A, B 에서 만난다. $\overline{AB}=12$ 일 때 $\overline{F'A}+\overline{F'B}$", "24", 24,
        [r"$\overline{F'A}-\overline{FA}=6$, $\overline{F'B}-\overline{FB}=6$", r"더하면 $12+\overline{AB}=24$"]),
    ch("10", r"타원 $\dfrac{x^2}3+\dfrac{y^2}2=1$ 위의 제1사분면의 점 P 에서 $x$ 축에 내린 수선의 발을 H, 점 P 에서의 접선이 $x$ 축과 만나는 점을 Q 라 할 때 $\overline{OH}\times\overline{OQ}$ 의 값은?", 1,
       [r"$2\sqrt2$", "$3$", r"$2\sqrt3$", "$4$", r"$3\sqrt2$"], [r"접선 $\dfrac{x_1x}3+\dfrac{y_1y}2=1$ → Q$\left(\dfrac3{x_1},0\right)$", r"$x_1\times\dfrac3{x_1}=3$"]),
    selfq("11", r"(서술형) 포물선 $y^2=4x$ 의 초점을 F, 포물선 위의 점 P 에서 준선에 내린 수선의 발을 H 라 하자. 삼각형 PHF 가 정삼각형일 때 점 P 의 좌표를 모두 구하시오.", r"$(3,\,\pm2\sqrt3)$",
          [r"$\overline{PH}=\overline{PF}$ 는 항상 성립 → $\overline{HF}=\overline{PH}$ 이면 됨", r"P$(t^2,2t)$: $(t^2+1)^2=4+4t^2$ → $t^2=3$"]),
    num("12", r"(서술형) 타원 $\dfrac{x^2}{a^2}+\dfrac{y^2}2=1$ 의 한 초점이 포물선 $y^2=4x$ 의 초점과 일치한다. 두 곡선이 제1사분면에서 만나는 점을 A, 타원의 두 초점을 F, F' 이라 할 때 삼각형 AF'F 의 둘레의 길이", "2√3+2", 2 * sqrt(3) + 2,
        [r"초점 $(1,0)$ → $a^2=2+1=3$", r"둘레 $=2a+2c=2\sqrt3+2$"]),
    num("13", r"(서술형) 두 초점이 타원 $\dfrac{x^2}{16}+\dfrac{y^2}4=1$ 의 두 초점과 일치하고, 점근선 하나가 $x$ 축의 양의 방향과 이루는 각이 $60^\circ$ 인 쌍곡선의 주축의 길이", "2√3", 2 * sqrt(3),
        [r"$c^2=16-4=12$", r"$\frac ba=\tan60^\circ=\sqrt3$ → $c^2=4a^2$ → $a=\sqrt3$"]),
]
tunit("T4", "📘 Ⅰ. 이차곡선 대단원 평가 (교과서)", "Ⅰ 대단원 평가하기 · 교과서 p.66-67",
      r"""<h3>대단원 체크</h3><ul><li>포물선은 준선, 타원은 합 $2a$, 쌍곡선은 차 $2a$.</li><li>수직인 두 접선의 교점: 포물선 → 준선, 타원 → $x^2+y^2=a^2+b^2$.</li><li>타원 위 점 P 의 접선: $\overline{OH}\cdot\overline{OQ}=a^2$ (10번).</li></ul>""",
      [grp(s, "다음 물음에 답하시오.", g, 2)])

# ───────── Ⅱ-1 공간도형 (p.88-89)
s = f"{TB} p.88-89 중단원 확인하기"
n11 = Matrix([2, 2, 2]).cross(Matrix([2, 0, 1]))
assert simplify(abs(n11[2]) / n11.norm() - sqrt(6) / 3) == 0
g = [
    selfq("01", r"정팔면체 ABCDEF (위 꼭짓점 A, 아래 꼭짓점 F, 가운데 B, C, D, E) 에서 모서리 AB 와 평행한 모서리의 개수와 꼬인 위치에 있는 모서리의 개수를 구하시오.", r"평행 $1$개 (FD), 꼬인 위치 $4$개",
          [r"A 또는 B 를 지나는 모서리 6개는 AB 와 만남", r"FD 는 평행, 나머지 CD, DE, CF, EF 는 꼬인 위치"]),
    num("02", r"평면 $\alpha$ 밖의 점 P 에서 $\alpha$ 에 내린 수선의 발을 O, O 에서 $\alpha$ 위의 직선 $l$ 에 내린 수선의 발을 A 라 하자. $\overline{PA}=5$, $\overline{PO}=4$, $l$ 위의 점 B 에 대하여 $\overline{AB}=4$ 일 때 $\overline{OB}$", "5", 5,
        [r"$\overline{OA}=\sqrt{25-16}=3$", r"$\overline{OA}\perp l$ → $\overline{OB}=\sqrt{9+16}=5$"]),
    num("03", r"선분 AB 의 평면 $\alpha$ 위로의 정사영이 A'B' 이다. $\overline{AB}=3$ 이고 직선 AB 와 평면 $\alpha$ 가 이루는 각이 $60^\circ$ 일 때 $\overline{A'B'}$", "3/2", R(3, 2), [r"$3\cos60^\circ=\frac32$"]),
    selfq("04", r"공간에서 직선과 평면에 대한 설명으로 옳은 것을 모두 고르시오.<br>ㄱ. 두 직선은 한 평면을 결정한다.<br>ㄴ. 평면 $\alpha$ 위의 두 직선 $m$, $n$ 에 수직인 직선 $l$ 은 평면 $\alpha$ 에 수직이다.<br>ㄷ. 직선 $l$ 과 평면 $\alpha$ 가 평행하면, $\alpha$ 와 만나고 $l$ 을 포함하는 평면 $\beta$ 와 $\alpha$ 의 교선 $m$ 은 $l$ 과 평행하다.", "ㄷ",
          [r"ㄱ: 꼬인 위치의 두 직선은 평면을 결정하지 못함", r"ㄴ: $m$, $n$ 이 평행하면 성립하지 않음 (만나는 두 직선이어야 함)", r"ㄷ: 옳음"]),
    num("05", r"평면 $\alpha$ 밖의 점 P 에서 $\alpha$ 에 내린 수선의 발을 O, O 에서 $\alpha$ 위의 직선 AB 에 내린 수선의 발을 Q 라 하자. $\overline{PO}=4$, $\overline{OQ}=3$, $\overline{AQ}=2\sqrt6$ 일 때 $\overline{AP}$", "7", 7,
        [r"삼수선의 정리: $\overline{PQ}\perp\overline{AB}$, $\overline{PQ}=5$", r"$\overline{AP}=\sqrt{24+25}=7$"]),
    num("06", r"$\overline{AD}=3$, $\overline{AE}=2$, $\overline{CD}=2$ 인 직육면체 ABCD-EFGH 에서 직선 AC 와 직선 DG 가 이루는 각을 $\theta$ 라 할 때 $\cos\theta$", "√26/13", sqrt(26) / 13,
        [r"$\overrightarrow{AC}=(-3,2,0)$, $\overrightarrow{DG}=(0,2,-2)$ 로 놓기", r"$\cos\theta=\dfrac4{\sqrt{13}\sqrt8}=\dfrac{\sqrt{26}}{13}$"]),
    num("07", r"사면체 OABC 에서 $\overline{OA}=\overline{OB}=3$, $\overline{OC}=4$, $\overline{AB}=\overline{BC}=\overline{CA}=4$ 이다. 평면 OAB 와 평면 ABC 가 이루는 각을 $\theta$ 라 할 때 $\cos\theta$", "√15/60", sqrt(15) / 60,
        [r"AB 의 중점 M: $\overline{OM}=\sqrt5$, $\overline{CM}=2\sqrt3$, 둘 다 AB 에 수직", r"코사인법칙 $\cos\theta=\dfrac{5+12-16}{2\sqrt5\cdot2\sqrt3}=\dfrac{\sqrt{15}}{60}$"]),
    num("08", r"사면체 ABCD 에서 $\overline{AD}=\overline{BD}=\overline{CD}=1$, $\overline{AD}\perp\overline{BD}$, $\overline{BD}\perp\overline{CD}$, $\overline{CD}\perp\overline{AD}$ 일 때, 삼각형 BCD 의 평면 ABC 위로의 정사영의 넓이", "√3/6", sqrt(3) / 6,
        [r"△ABC 의 평면 BCD 위로의 정사영이 △BCD → $\cos\theta=\dfrac{1/2}{\sqrt3/2}=\dfrac1{\sqrt3}$", r"$\dfrac12\times\dfrac1{\sqrt3}=\dfrac{\sqrt3}6$"]),
    num("09", r"밑면이 한 변의 길이가 $2\,\mathrm m$ 인 정사각형이고 각 옆면과 밑면이 이루는 각이 $60^\circ$ 인 사각뿔 모양 텐트의 옆넓이 ($\mathrm m^2$)", "8", 8,
        [r"옆면 4개의 정사영 = 밑면 $4$", r"옆넓이 $\times\cos60^\circ=4$ → $8$"]),
    num("10", r"한 모서리의 길이가 $3$ 인 정육면체의 한 꼭짓점 O 에서 나가는 세 모서리 위에 $\overline{OA}=1$, $\overline{OB}=2$, $\overline{OC}=3$ 인 점 A, B, C 를 잡을 때 삼각형 ABC 의 넓이", "7/2", R(7, 2),
        [r"$S^2=S_{xy}^2+S_{yz}^2+S_{zx}^2=1^2+3^2+\left(\frac32\right)^2$", r"$S=\sqrt{\frac{49}4}=\frac72$"]),
    num("11", r"한 모서리의 길이가 $2$ 인 정육면체 ABCD-EFGH 에서 선분 BF 의 중점을 K 라 하자. 평면 CEK 와 평면 EFGH 가 이루는 각을 $\theta$ 라 할 때 $\cos\theta$", "√6/3", sqrt(6) / 3,
        [r"△CEK 의 정사영 = △GEF (넓이 $2$)", r"△CEK: $\overline{CE}=2\sqrt3$, $\overline{EK}=\overline{CK}=\sqrt5$ → 넓이 $\sqrt6$", r"$\cos\theta=\dfrac2{\sqrt6}=\dfrac{\sqrt6}3$"]),
]
tunit("T5", "📘 공간도형 (교과서 확인하기)", "Ⅱ-1 · 교과서 p.88-89",
      r"""<h3>교과서 문제 포인트</h3><ul><li><b>삼수선의 정리</b>: $\overline{PO}\perp\alpha$, $\overline{OH}\perp l$ → $\overline{PH}\perp l$ (2번 · 5번).</li>
<li>정사영의 길이 · 넓이 $=\cos\theta$ 배. 거꾸로 $\cos\theta=\dfrac{S'}{S}$ (8번 · 9번 · 11번).</li>
<li>이면각: 교선에 수직인 두 선분으로 코사인법칙 (7번).</li></ul>""",
      [grp(s, "다음 물음에 답하시오.", g, 2)])

# ───────── Ⅱ-2 공간좌표 (p.106-107)
s = f"{TB} p.106-107 중단원 확인하기"
g = [
    num("01", r"두 점 A$(6,3,2)$, B$(4,-3,-1)$ 사이의 거리", "7", 7, [r"$\sqrt{4+36+9}=7$"]),
    num("01-2", r"두 점 A$(1,-2,3)$, B$(3,-1,0)$ 사이의 거리", "√14", sqrt(14), [r"$\sqrt{4+1+9}$"]),
    selfq("02", r"두 점 A$(1,-2,-3)$, B$(-4,3,7)$ 에 대하여 선분 AB 를 $2:1$ 로 내분하는 점의 좌표를 구하시오.", r"$\left(-\frac73,\,\frac43,\,\frac{11}3\right)$", [r"$\left(\dfrac{2(-4)+1}3,\,\dfrac{2\cdot3-2}3,\,\dfrac{2\cdot7-3}3\right)$"]),
    selfq("03", r"(1) 중심 $(-1,3,-2)$, 반지름 $2$ 인 구 (2) 중심 $(2,-2,1)$ 이고 원점을 지나는 구의 방정식을 구하시오.", r"(1) $(x+1)^2+(y-3)^2+(z+2)^2=4$ (2) $(x-2)^2+(y+2)^2+(z-1)^2=9$", [r"(2) 반지름$^2=4+4+1=9$"]),
    selfq("04", r"점 A$(2,-4,3)$ 을 $xy$ 평면에 대하여 대칭이동한 점을 B, B 를 $z$ 축에 대하여 대칭이동한 점을 C 라 할 때 C 의 좌표를 구하시오.", r"$(-2,\,4,\,-3)$", [r"B$(2,-4,-3)$", r"$z$ 축 대칭: $x$, $y$ 부호 바꿈"]),
    selfq("05", r"두 점 A$(-2,a,-1)$, B$(2,0,a+1)$ 사이의 거리가 $\sqrt{26}$ 일 때, $a$ 의 값을 모두 구하시오.", r"$a=1$ 또는 $a=-3$", [r"$16+a^2+(a+2)^2=26$ → $a^2+2a-3=0$"]),
    num("06", r"점 P 는 $xy$ 평면, 점 Q 는 $yz$ 평면 위에 있고 $\overline{OP}=\overline{OQ}=4$ 이다. 반직선 OP 가 $x$ 축의 양의 방향과 $60^\circ$, 반직선 OQ 가 $y$ 축의 양의 방향과 $30^\circ$ 를 이룰 때 $\overline{PQ}$", "2√2", 2 * sqrt(2),
        [r"P$(2,\,2\sqrt3,\,0)$, Q$(0,\,2\sqrt3,\,2)$", r"$\sqrt{4+0+4}=2\sqrt2$"]),
    num("07", r"두 점 A$(a,b,-1)$, B$(-1,4,c)$ 에 대하여 선분 AB 를 $1:2$ 로 내분하는 점이 $x$ 축 위에, $2:1$ 로 내분하는 점이 $yz$ 평면 위에 있을 때 $a+b+c$", "2", 2,
        [r"$1:2$ 내분점 $\left(\cdot,\,\dfrac{2b+4}3,\,\dfrac{c-2}3\right)$ → $b=-2$, $c=2$", r"$2:1$ 내분점의 $x$ 좌표 $\dfrac{a-2}3=0$ → $a=2$"]),
    selfq("08", r"평행사변형 ABCD 의 세 꼭짓점이 A$(4,-5,-1)$, B$(0,2,3)$, C$(-2,4,5)$ 일 때 삼각형 BCD 의 무게중심의 좌표를 구하시오.", r"$(0,\,1,\,3)$", [r"D $=$ A $+$ C $-$ B $=(2,-3,1)$", r"$\left(\frac{0-2+2}3,\frac{2+4-3}3,\frac{3+5+1}3\right)$"]),
    selfq("09", r"세 점 A$(2,1,4)$, B$(1,3,2)$, C$(-1,5,4)$ 를 꼭짓점으로 하는 삼각형 ABC 에서 $\angle A$ 의 이등분선이 변 BC 와 만나는 점 D 의 좌표를 구하시오.", r"$\left(\frac14,\,\frac{15}4,\,\frac{11}4\right)$",
          [r"$\overline{AB}=3$, $\overline{AC}=5$ → D 는 BC 를 $3:5$ 로 내분", r"$\dfrac{5\mathrm B+3\mathrm C}8$"]),
    num("10", r"구 $x^2+y^2+z^2-6x+2y-4z+10=0$ 위의 점 P 와 원점 O 사이의 거리의 최댓값과 최솟값의 합", "2√14", 2 * sqrt(14),
        [r"$(x-3)^2+(y+1)^2+(z-2)^2=4$: 중심까지 $\sqrt{14}$, 반지름 $2$", r"$(\sqrt{14}+2)+(\sqrt{14}-2)$"]),
    num("11", r"두 점 $(2,1,3)$, $(4,3,-3)$ 을 지름의 양 끝점으로 하는 구가 $xy$ 평면과 만나서 생기는 도형의 넓이가 $k\pi$ 일 때 $k$", "11", 11,
        [r"중심 $(3,2,0)$, 반지름 $\sqrt{11}$ → 중심이 $xy$ 평면 위", r"넓이 $11\pi$"]),
    num("12", r"두 점 A$(1,2,3)$, B$(3,1,2)$ 와 $yz$ 평면 위의 점 P, $xy$ 평면 위의 점 Q 에 대하여 $\overline{AP}+\overline{PQ}+\overline{QB}$ 의 최솟값", "√42", sqrt(42),
        [r"A 를 $yz$ 평면에 대칭: $(-1,2,3)$, B 를 $xy$ 평면에 대칭: $(3,1,-2)$", r"$\sqrt{16+1+25}=\sqrt{42}$"]),
    num("13", r"$z$ 축 위의 점 $(0,0,5)$ 를 중심으로 하고 반지름이 $3$ 인 구 위의 점 P 중 $\overline{OP}=4$ 인 점 P 가 나타내는 도형의 둘레의 길이가 $k\pi$ 일 때 $k$", "24/5", R(24, 5),
        [r"$\overline{OC}=5$, $\overline{CP}=3$, $\overline{OP}=4$ → $\angle P=90^\circ$", r"원의 반지름 $\dfrac{3\cdot4}5=\dfrac{12}5$ → 둘레 $\dfrac{24}5\pi$"]),
    num("14", r"점 $(1,-2,-1)$ 을 지나고 $xy$ 평면, $yz$ 평면, $zx$ 평면에 동시에 접하는 두 구의 중심 사이의 거리", "2√3", 2 * sqrt(3),
        [r"중심 $(r,-r,-r)$: $(r-1)^2+(r-2)^2+(r-1)^2=r^2$ → $r=1,\,3$", r"$(1,-1,-1)$, $(3,-3,-3)$ 사이 거리 $2\sqrt3$"]),
]
tunit("T6", "📘 공간좌표 (교과서 확인하기)", "Ⅱ-2 · 교과서 p.106-107",
      r"""<h3>교과서 문제 포인트</h3><ul><li>거리 · 내분점 · 무게중심은 좌표평면과 똑같이 $z$ 만 추가.</li>
<li>대칭이동: $xy$ 평면 → $z$ 부호, $z$ 축 → $x$, $y$ 부호.</li>
<li>꺾인 거리의 최솟값은 <b>대칭이동</b> (12번). 좌표평면에 접하는 구는 중심 $(\pm r,\pm r,\pm r)$ (14번).</li></ul>""",
      [grp(s, "다음 물음에 답하시오.", g, 2)])

# ───────── Ⅱ 대단원 평가 (p.112-113)
s = f"{TB} p.112-113 대단원 평가하기"
g = [
    selfq("01", r"서로 다른 세 직선 $l$, $m$, $n$ 과 서로 다른 세 평면 $\alpha$, $\beta$, $\gamma$ 에 대하여 옳은 것을 모두 고르시오.<br>ㄱ. $l\perp n$, $m\perp n$ 이면 $l\parallel m$<br>ㄴ. $\alpha\parallel\beta$, $\beta\parallel\gamma$ 이면 $\alpha\parallel\gamma$<br>ㄷ. $l\parallel\alpha$, $l\parallel\beta$ 이면 $\alpha\parallel\beta$<br>ㄹ. $l\perp\alpha$, $m\parallel\alpha$ 이면 $l\perp m$", "ㄴ, ㄹ",
          [r"ㄱ: 공간에서는 꼬인 위치일 수도 있음", r"ㄷ: 두 평면이 만나고 교선이 $l$ 과 평행할 수도 있음"]),
    ch("02", r"평면 $\alpha$ 위에 세 변의 길이가 $3$, $4$, $5$ 인 삼각형 ABC 가 있다. 두 평면 $\alpha$, $\beta$ 가 이루는 각이 $30^\circ$ 일 때, 삼각형 ABC 의 평면 $\beta$ 위로의 정사영의 넓이는?", 1,
       [r"$3\sqrt2$", r"$3\sqrt3$", r"$4\sqrt2$", r"$4\sqrt3$", r"$5\sqrt2$"], [r"넓이 $6\times\cos30^\circ=3\sqrt3$"]),
    num("03", r"점 A$(1,-1,2)$ 에서 $xy$ 평면에 내린 수선의 발을 H, A 를 $z$ 축에 대하여 대칭이동한 점을 B 라 할 때 $\overline{BH}$", "2√3", 2 * sqrt(3), [r"H$(1,-1,0)$, B$(-1,1,2)$", r"$\sqrt{4+4+4}$"]),
    num("04", r"점 A$(a,b,c)$ 를 $x$ 축에 대하여 대칭이동한 점을 B, $xy$ 평면에 대하여 대칭이동한 점을 C 라 하자. 삼각형 ABC 의 무게중심이 $(-3,1,2)$ 일 때 $a+b+c$", "-6", -6,
        [r"B$(a,-b,-c)$, C$(a,b,-c)$", r"무게중심 $\left(a,\,\dfrac b3,\,-\dfrac c3\right)$ → $a=-3$, $b=3$, $c=-6$"]),
    ch("05", r"두 구 $x^2+y^2+z^2+2y-6z-3=0$, $x^2+y^2+z^2-4x-6y-2z=0$ 의 중심을 각각 $C_1$, $C_2$ 라 할 때, 선분 $C_1C_2$ 를 지름으로 하는 구의 반지름의 길이는?", 3,
       [r"$\sqrt3$", "$2$", r"$\sqrt5$", r"$\sqrt6$", r"$\sqrt7$"], [r"$C_1(0,-1,3)$, $C_2(2,3,1)$", r"$\overline{C_1C_2}=\sqrt{24}=2\sqrt6$ → 반지름 $\sqrt6$"]),
    num("06", r"두 점 A$(a,b,c)$, B$(3,2,-8)$ 에 대하여 선분 AB 를 $2:3$ 으로 내분하는 점 P, $3:2$ 로 내분하는 점 Q 가 있다. 선분 PQ 의 중점이 $(-2,3,1)$ 일 때 $a+b+c$", "7", 7,
        [r"PQ 의 중점 = AB 의 중점", r"A $=2(-2,3,1)-(3,2,-8)=(-7,4,10)$"]),
    ch("07", r"평면 $\alpha$ 위에 선분 AB 가 있고, $\alpha$ 밖의 점 P 에서 $\alpha$ 에 내린 수선의 발을 Q 라 하자. $\angle PAQ=30^\circ$, $\angle QAB=60^\circ$ 일 때 $\angle PAB=\theta$ 에 대하여 $\cos\theta$ 의 값은?", 3,
       [r"$\frac14$", r"$\frac{\sqrt2}4$", r"$\frac12$", r"$\frac{\sqrt3}4$", r"$\frac34$"], [r"$\cos\theta=\cos30^\circ\cos60^\circ=\dfrac{\sqrt3}4$"]),
    ch("08", r"한 변의 길이가 $6$ 인 정사면체 OABC 에서 모서리 OA 를 $1:2$ 로 내분하는 점을 P, 모서리 OB, OC 를 $2:1$ 로 내분하는 점을 Q, R 이라 할 때, 삼각형 PQR 의 평면 ABC 위로의 정사영의 넓이는?", 3,
       [r"$\frac{4\sqrt3}3$", r"$\frac{4\sqrt6}3$", r"$\frac{8\sqrt2}3$", r"$\frac{8\sqrt3}3$", r"$\frac{8\sqrt6}3$"],
       [r"O 의 정사영 = △ABC 의 무게중심 G, $\overline{GA}=2\sqrt3$", r"P', Q', R' 은 G 에서 GA, GB, GC 의 $\frac13$, $\frac23$, $\frac23$ 지점", r"넓이 $=\frac12\sin120^\circ\cdot12\left(\frac29+\frac49+\frac29\right)=\dfrac{8\sqrt3}3$"]),
    selfq("11", r"(서술형) $xy$ 평면 위의 원 $(x-3)^2+(y+4)^2=1$ 위를 움직이는 점 P 와 점 A$(0,0,8)$ 에 대하여 선분 AP 의 길이의 최댓값과 최솟값을 구하시오.", r"최댓값 $10$, 최솟값 $4\sqrt5$",
          [r"원점에서 P 까지 거리: $5\pm1$", r"$\overline{AP}=\sqrt{64+\overline{OP}^2}$ → $\sqrt{100}$, $\sqrt{80}$"]),
    num("12", r"(서술형) 중심이 C$(1,2,3)$ 인 구가 $z$ 축과 만나는 두 점 사이의 거리가 $4$ 일 때 구의 반지름의 길이", "3", 3,
        [r"C 에서 $z$ 축까지 거리 $\sqrt{1+4}=\sqrt5$", r"$r^2=5+2^2=9$"]),
]
tunit("T7", "📘 Ⅱ. 공간도형과 공간좌표 대단원 평가 (교과서)", "Ⅱ 대단원 평가하기 · 교과서 p.112-113",
      r"""<h3>대단원 체크</h3><ul><li>평면에서 되는 성질이 공간에서는 안 될 수 있음 (꼬인 위치).</li><li>$\cos\angle PAB=\cos\angle PAQ\cdot\cos\angle QAB$ (Q 는 P 의 정사영, 7번).</li><li>PQ 의 중점 = AB 의 중점 (대칭인 내분점, 6번).</li></ul>""",
      [grp(s, "다음 물음에 답하시오.", g, 2)])

# ───────── Ⅲ-1 벡터의 연산 (p.130-131)
s = f"{TB} p.130-131 중단원 확인하기"
g = [
    num("01", r"$\overline{AB}=3$, $\overline{BC}=4$ 인 직사각형 ABCD 에서 $|\overrightarrow{AC}|$", "5", 5, [r"대각선 $\sqrt{9+16}$"]),
    selfq("04", r"다음을 간단히 하시오. (1) $3(\vec a-2\vec b)+2(-\vec a+2\vec b)$ (2) $\frac34(2\vec a-3\vec b+\vec c)-\frac34(2\vec a+\vec b-3\vec c)$", r"(1) $\vec a-2\vec b$ (2) $-3\vec b+3\vec c$", [r"(2) $\frac34(-4\vec b+4\vec c)$"]),
    num("05", r"한 변의 길이가 $1$ 인 정육각형 ABCDEF 에서 $|\overrightarrow{BF}|$", "√3", sqrt(3), [r"BF 는 짧은 대각선 → $\sqrt3$"]),
    selfq("06", r"정육각형 ABCDEF 의 세 대각선 AD, BE, CF 의 교점을 O, $\overrightarrow{OA}=\vec a$, $\overrightarrow{OC}=\vec b$ 라 할 때 (1) $\overrightarrow{AC}$ (2) $\overrightarrow{BE}$ 를 $\vec a$, $\vec b$ 로 나타내시오.", r"(1) $\vec b-\vec a$ (2) $-2\vec a-2\vec b$",
          [r"$\overrightarrow{OB}=\vec a+\vec b$ (마름모 OABC)", r"$\overrightarrow{BE}=2\overrightarrow{BO}=-2(\vec a+\vec b)$"]),
    selfq("07", r"정사면체 OABC 에서 $\overrightarrow{OA}=\vec a$, $\overrightarrow{OB}=\vec b$, $\overrightarrow{OC}=\vec c$ 라 할 때 $\overrightarrow{AC}+\overrightarrow{AB}$ 를 나타내시오.", r"$\vec b+\vec c-2\vec a$", [r"$(\vec c-\vec a)+(\vec b-\vec a)$"]),
    num("08", r"서로 평행하지 않고 영벡터가 아닌 두 벡터 $\vec a$, $\vec b$ 에 대하여 $\vec p=\vec a-2\vec b$, $\vec q=3\vec a+\vec b$, $\vec r=-\vec a+k\vec b$ 일 때, $\vec p+\vec q$ 와 $-\vec q+\vec r$ 이 서로 평행하도록 하는 $k$", "2", 2,
        [r"$\vec p+\vec q=4\vec a-\vec b$, $-\vec q+\vec r=-4\vec a+(k-1)\vec b$", r"$\dfrac{-4}4=\dfrac{k-1}{-1}$ → $k=2$"]),
    num("09", r"삼각형 ABC 의 무게중심 G 에 대하여 $\overrightarrow{AG}=k\overrightarrow{AB}+l\overrightarrow{AC}$ 일 때 $k+l$", "2/3", R(2, 3), [r"$\overrightarrow{AG}=\frac13\overrightarrow{AB}+\frac13\overrightarrow{AC}$"]),
    num("10", r"한 모서리의 길이가 $2$ 인 정팔면체 (위 A, 아래 F) 에서 $|\overrightarrow{AB}+\overrightarrow{AE}+\overrightarrow{BC}|$", "2√2", 2 * sqrt(2),
        [r"$\overrightarrow{AB}+\overrightarrow{BC}=\overrightarrow{AC}$, $\overrightarrow{AC}+\overrightarrow{AE}=\overrightarrow{AF}$ (C, E 는 마주 보는 꼭짓점)", r"$\overline{AF}=2\sqrt2$"]),
    selfq("11", r"사각형 ABCD 와 내부의 점 O 에 대하여 $\overrightarrow{AO}+\overrightarrow{CO}=\overrightarrow{BO}+\overrightarrow{DO}$ 일 때, 사각형 ABCD 는 어떤 사각형인가?", "평행사변형",
          [r"$\overrightarrow{AO}-\overrightarrow{BO}=\overrightarrow{DO}-\overrightarrow{CO}$ → $\overrightarrow{AB}=\overrightarrow{DC}$"]),
    num("12", r"삼각형 OAB 에서 $\overrightarrow{OA}=\vec a$, $\overrightarrow{OB}=\vec b$, $\overrightarrow{OC}=k\vec a-3\vec b$ 인 점 C 가 직선 AB 위에 있을 때 $k$", "4", 4, [r"계수의 합 $=1$: $k-3=1$"]),
    selfq("13", r"삼각형 ABC 에서 두 변 AB, BC 를 $1:2$ 로 내분하는 점을 각각 P, Q 라 하자. $\overrightarrow{AB}=\vec a$, $\overrightarrow{AC}=\vec b$ 일 때 $\overrightarrow{PQ}$ 를 나타내시오.", r"$\frac13\vec a+\frac13\vec b$",
          [r"$\overrightarrow{AQ}=\frac23\vec a+\frac13\vec b$, $\overrightarrow{AP}=\frac13\vec a$"]),
    selfq("14", r"정사면체 OABC 에서 두 모서리 OA, BC 의 중점을 M, N, $\overrightarrow{OA}=\vec a$, $\overrightarrow{OB}=\vec b$, $\overrightarrow{OC}=\vec c$ 라 할 때 $\overrightarrow{MN}$ 을 나타내시오.", r"$-\frac12\vec a+\frac12\vec b+\frac12\vec c$", [r"$\overrightarrow{ON}-\overrightarrow{OM}$"]),
    num("15", r"O 지점의 물체를 세 힘 $\overrightarrow{OA}$, $\overrightarrow{OB}$, $\overrightarrow{OC}$ 가 잡아당긴다. $|\overrightarrow{OA}|=2$, $|\overrightarrow{OB}|=4$, $\angle AOB=120^\circ$ 이고 물체가 움직이지 않을 때 $|\overrightarrow{OC}|$", "2√3", 2 * sqrt(3),
        [r"$\overrightarrow{OC}=-(\overrightarrow{OA}+\overrightarrow{OB})$", r"$|\overrightarrow{OA}+\overrightarrow{OB}|^2=4+16-8=12$"]),
]
tunit("T8", "📘 벡터의 연산 (교과서 확인하기)", "Ⅲ-1 · 교과서 p.130-131",
      r"""<h3>교과서 문제 포인트</h3><ul><li>정육각형: 중심 O 로 쪼개면 $\overrightarrow{OB}=\vec a+\vec b$.</li>
<li>세 점이 한 직선 위: $\overrightarrow{OC}=s\vec a+t\vec b$ 에서 $s+t=1$ (12번).</li>
<li>힘의 평형: 세 벡터의 합 $=\vec0$ (15번).</li></ul>""",
      [grp(s, "다음 물음에 답하시오.", g, 2)])

# ───────── Ⅲ-2 벡터의 성분과 내적 (p.152-153)
s = f"{TB} p.152-153 중단원 확인하기"
g = [
    selfq("01", r"두 점 A, B 의 위치벡터가 $\vec a$, $\vec b$ 일 때 선분 AB 를 $2:3$ 으로 내분하는 점의 위치벡터", r"$\dfrac{3\vec a+2\vec b}5$", [r"$\dfrac{m\vec b+n\vec a}{m+n}$"]),
    num("02", r"A$(2,-1,5)$, B$(-2,3,3)$ 일 때 $|\overrightarrow{AB}|$", "6", 6, [r"$\overrightarrow{AB}=(-4,4,-2)$"]),
    num("03", r"$\vec a=(1,-4,2)$, $\vec b=(-6,-2,3)$ 일 때 $\vec a\cdot\vec b$", "8", 8, [r"$-6+8+6$"]),
    num("04", r"$\vec a=(1,-1,0)$, $\vec b=(2,-1,1)$ 가 이루는 각의 크기 (도)", "30", 30, [r"$\cos\theta=\dfrac3{\sqrt2\sqrt6}=\dfrac{\sqrt3}2$"]),
    selfq("05", r"$\vec a=(3,-1)$, $\vec b=(1,2)$, $\vec c=(-2,5)$ 일 때 $3(\vec a-2\vec b)+2(\vec c-2\vec a)$ 를 성분으로 나타내시오.", r"$(-13,\,-1)$", [r"$-\vec a-6\vec b+2\vec c$"]),
    selfq("06", r"세 점 A$(-4,3)$, B$(-2,3)$, C$(1,-2)$ 에 대하여 $\overrightarrow{AB}=\overrightarrow{CD}$ 인 점 D 의 좌표", r"$(3,\,-2)$", [r"$\overrightarrow{AB}=(2,0)$"]),
    num("07", r"$\vec a=(1,2,-1)$, $\vec b=(1,-1,-2)$ 일 때 $(\vec a+\vec b)\cdot(\vec a-\vec b)$", "0", 0, [r"$|\vec a|^2-|\vec b|^2=6-6$"]),
    num("08", r"$\vec a=(1,0,1)$, $\vec b=(0,-1,-1)$ 일 때 $\vec a-2\vec b$ 와 $-2\vec a-3\vec b$ 가 이루는 각의 크기 (도)", "60", 60,
        [r"$(1,2,3)$, $(-2,3,1)$: 내적 $7$, 크기 각각 $\sqrt{14}$", r"$\cos\theta=\frac12$"]),
    selfq("09", r"삼각형 AOB 에서 $\overrightarrow{OA}=\vec a$, $\overrightarrow{OB}=\vec b$, 선분 AB 를 $2:1$ 로 내분하는 점을 P, 선분 OP 를 $3:1$ 로 내분하는 점을 Q 라 할 때 $\overrightarrow{AQ}$", r"$-\frac34\vec a+\frac12\vec b$", [r"$\overrightarrow{OQ}=\frac34\cdot\dfrac{\vec a+2\vec b}3=\dfrac{\vec a+2\vec b}4$"]),
    num("10", r"$\vec a=(-2,0)$, $\vec b=(2,3)$ 일 때 $2\vec a+\vec b$, $k\vec a+4\vec b$ 가 서로 수직이 되는 $k$", "-5", -5, [r"$(-2,3)\cdot(8-2k,\,12)=4k-16+36=0$"]),
    num("11", r"$|\vec a|=2$, $|\vec b|=3$, $|3\vec a-\vec b|=3\sqrt3$ 일 때 두 벡터가 이루는 각 (도)", "60", 60, [r"$36-6\vec a\cdot\vec b+9=27$ → $\vec a\cdot\vec b=3$", r"$\cos\theta=\frac36$"]),
    num("13", r"$\vec a=(1,1,0)$, $\vec b=(2,-1,2)$ 와 실수 $k$ 에 대하여 $|\vec a+k\vec b|$ 의 최솟값", "√17/3", sqrt(17) / 3, [r"$|\vec a+k\vec b|^2=9k^2+2k+2$", r"$k=-\frac19$ 일 때 $\frac{17}9$"]),
    num("14", r"한 변의 길이가 $2$ 인 정육각형 ABCDEF 에서 $|\overrightarrow{AC}+\overrightarrow{AD}|$", "2√13", 2 * sqrt(13), [r"$|\overrightarrow{AC}|=2\sqrt3$, $|\overrightarrow{AD}|=4$, 사잇각 $30^\circ$", r"$12+16+2\cdot2\sqrt3\cdot4\cdot\frac{\sqrt3}2=52$"]),
    num("15", r"한 모서리의 길이가 $1$ 인 정사면체 OABC 에서 두 모서리 AB, BC 의 중점을 M, N 이라 할 때 $\overrightarrow{OM}\cdot\overrightarrow{ON}$", "5/8", R(5, 8),
        [r"$\frac14(\vec a+\vec b)\cdot(\vec b+\vec c)=\frac14\left(\frac12+\frac12+1+\frac12\right)$"]),
]
tunit("T9", "📘 벡터의 성분과 내적 (교과서 확인하기)", "Ⅲ-2 · 교과서 p.152-153",
      r"""<h3>교과서 문제 포인트</h3><ul><li>$\vec a\cdot\vec b=|\vec a||\vec b|\cos\theta=a_1b_1+a_2b_2+a_3b_3$.</li>
<li>크기 조건은 <b>제곱해서 내적</b>으로 (11번 · 13번).</li>
<li>수직 ⇔ 내적 $0$, 정사면체 두 모서리 내적 $=\frac12$ (15번).</li></ul>""",
      [grp(s, "다음 물음에 답하시오.", g, 2)])

# ───────── Ⅲ-3 도형의 방정식 (p.172-173)
s = f"{TB} p.172-173 중단원 확인하기"
g = [
    selfq("01", r"(1) 점 $(-1,2)$ 를 지나고 방향벡터가 $(2,3)$ 인 직선 (2) 두 점 A$(2,1,5)$, B$(0,2,1)$ 을 지나는 직선의 방정식", r"(1) $\dfrac{x+1}2=\dfrac{y-2}3$ (2) $\dfrac{x-2}{-2}=y-1=\dfrac{z-5}{-4}$", [r"방향벡터 $\overrightarrow{AB}=(-2,1,-4)$"]),
    num("02", r"두 직선 $\dfrac{x+2}{-1}=\dfrac{y+1}3=\dfrac z{-2}$, $\dfrac{x-1}{-3}=\dfrac{y-2}2=z+4$ 가 이루는 각 (도)", "60", 60, [r"$(-1,3,-2)\cdot(-3,2,1)=7$, 크기 $\sqrt{14}$ 씩", r"$\cos\theta=\frac12$"]),
    selfq("03", r"(1) 점 $(1,2,4)$ 를 지나고 법선벡터가 $(3,-1,2)$ 인 평면 (2) 점 $(4,-3,1)$ 을 지나고 $y$ 축에 수직인 평면의 방정식", r"(1) $3x-y+2z-9=0$ (2) $y=-3$", [r"$3(x-1)-(y-2)+2(z-4)=0$"]),
    num("04", r"점 $(1,3,2)$ 와 평면 $3x-2y-z-2=0$ 사이의 거리", "5√14/14", 5 * sqrt(14) / 14, [r"$\dfrac{|3-6-2-2|}{\sqrt{14}}$"]),
    num("05", r"점 $(1,-3)$ 을 지나고 직선 $x+3=\dfrac{2-y}4$ 에 평행한 직선이 점 $(k,5)$ 를 지날 때 $k$", "-1", -1, [r"방향벡터 $(1,-4)$: $x-1=\dfrac{y+3}{-4}$", r"$k-1=-2$"]),
    selfq("06", r"두 점 A$(2,-3,6)$, B$(-3,7,-4)$ 를 지나는 직선이 $xy$ 평면과 만나는 점의 좌표", r"$(-1,\,3,\,0)$", [r"$(2-5t,\,-3+10t,\,6-10t)$, $z=0$ → $t=\frac35$"]),
    num("07", r"두 직선 $\dfrac{x+2}a=\dfrac{y-1}{a-6}$, $\dfrac{x-3}2=\dfrac{y+5}3$ 이 평행할 때 $a$", "-12", -12, [r"$\dfrac a2=\dfrac{a-6}3$"]),
    num("08", r"$a>\frac12$ 일 때 두 직선 $x+3=\dfrac ya=z-1$, $\dfrac{x-4}a=y+1=2-z$ 가 이루는 각이 $60^\circ$ 가 되는 $a$", "2", 2,
        [r"$(1,a,1)\cdot(a,1,-1)=2a-1$, 크기 $\sqrt{a^2+2}$ 씩", r"$\dfrac{2a-1}{a^2+2}=\frac12$ → $(a-2)^2=0$"]),
    selfq("09", r"점 $(2,3,-1)$ 에서 평면 $x-3y+2z-5=0$ 에 내린 수선의 발의 좌표", r"$(3,\,0,\,1)$", [r"$(2+t,\,3-3t,\,-1+2t)$ 대입 → $14t-14=0$"]),
    num("10", r"직선 $\dfrac{x+3}2=4-y=z+1$ 과 평면 $x+y+az+3=0$ 이 이루는 각이 $30^\circ$ 일 때 $a$", "2", 2,
        [r"$\sin30^\circ=\dfrac{|2-1+a|}{\sqrt6\sqrt{a^2+2}}$", r"$2a^2-8a+8=0$"]),
    num("11", r"두 점 A$(5,-2,3)$, B$(-5,2,-3)$ 에 대하여 $\overrightarrow{AP}\cdot\overrightarrow{BP}=0$ 인 점 P 가 나타내는 도형과 직선 $x=\dfrac{y-1}{-2}=\dfrac{z-1}2$ 가 만나는 두 점을 C, D 라 할 때 $\overline{CD}$", "12", 12,
        [r"AB 를 지름으로 하는 구 $x^2+y^2+z^2=38$", r"$(t,1-2t,1+2t)$: $9t^2+2=38$ → $t=\pm2$", r"C$(2,-3,5)$, D$(-2,5,-3)$"]),
    num("12", r"점 A$(2,-4,1)$ 에 대하여 $|\overrightarrow{AP}|=5$ 인 점 P 가 나타내는 도형과 평면 $2x-y-2z+6=0$ 이 만나서 생기는 원의 넓이가 $k\pi$ 일 때 $k$", "9", 9, [r"중심과 평면 거리 $\dfrac{12}3=4$", r"반지름 $\sqrt{25-16}=3$"]),
    selfq("13", r"점 A$(1,-1,5)$ 에서 직선 $x-2=\dfrac{y-1}3=1-z$ 에 내린 수선의 발의 좌표", r"$(1,\,-2,\,2)$", [r"H$(2+t,\,1+3t,\,1-t)$, $\overrightarrow{AH}\cdot(1,3,-1)=11+11t=0$"]),
    num("14", r"점 A$(1,0,-2)$ 에 대하여 $|\overrightarrow{AP}|=1$ 인 점 P 와 평면 $x-2y+3z-9=0$ 사이의 거리의 최댓값과 최솟값의 곱", "13", 13, [r"중심 거리 $\dfrac{14}{\sqrt{14}}=\sqrt{14}$", r"$(\sqrt{14}+1)(\sqrt{14}-1)$"]),
    selfq("15", r"평면 거울 위의 점 B$(2,4,-1)$ 에 점 A$(1,3,-1)$ 을 지난 빛이 입사해 반사되어 점 C$(2,1,-4)$ 를 지난다. (1) $|\overrightarrow{BA}|=|k\overrightarrow{BC}|$ 인 양수 $k$ (2) 거울을 나타내는 평면의 방정식",
          r"(1) $k=\frac13$ (2) $x+2y+z-9=0$",
          [r"$|\overrightarrow{BA}|=\sqrt2$, $|\overrightarrow{BC}|=3\sqrt2$", r"법선벡터 $\overrightarrow{BA}+\frac13\overrightarrow{BC}=(-1,-2,-1)$, 점 B 를 지남"]),
]
tunit("T10", "📘 도형의 방정식 — 직선 · 평면 · 구 (교과서 확인하기)", "Ⅲ-3 · 교과서 p.172-173",
      r"""<h3>교과서 문제 포인트</h3><ul><li>직선: $\dfrac{x-x_1}{u_1}=\dfrac{y-y_1}{u_2}=\dfrac{z-z_1}{u_3}$ (방향벡터).</li>
<li>평면: $a(x-x_1)+b(y-y_1)+c(z-z_1)=0$ (법선벡터). 점과 평면 거리 $\dfrac{|ax_1+by_1+cz_1+d|}{\sqrt{a^2+b^2+c^2}}$.</li>
<li>직선과 평면이 이루는 각은 $\sin$ (10번). $\overrightarrow{AP}\cdot\overrightarrow{BP}=0$ → AB 가 지름인 구 (11번).</li></ul>""",
      [grp(s, "다음 물음에 답하시오.", g, 2)])

# ───────── Ⅲ 대단원 평가 (p.178-179)
s = f"{TB} p.178-179 대단원 평가하기"
g = [
    ch("01", r"정팔면체 ABCDEF (위 A, 아래 F) 에서 벡터 $\overrightarrow{AC}$ 와 크기가 같고 방향이 반대인 것은?", 3, [r"$\overrightarrow{AB}$", r"$\overrightarrow{DE}$", r"$\overrightarrow{EA}$", r"$\overrightarrow{FE}$", r"$\overrightarrow{FD}$"],
       [r"$\overrightarrow{CA}$ 와 같은 벡터를 찾기: C 와 E 가 마주 보므로 $\overrightarrow{FE}=\overrightarrow{CA}$"]),
    ch("02", r"서로 다른 세 점 A, B, C 에 대하여 옳지 <b>않은</b> 것은?", 4,
       [r"$\overrightarrow{AB}+\overrightarrow{BC}=\overrightarrow{AC}$", r"$\overrightarrow{AB}+\overrightarrow{BA}=\vec0$", r"$\overrightarrow{CB}+\overrightarrow{AC}=\overrightarrow{AB}$", r"$\overrightarrow{AC}-\overrightarrow{AB}=\overrightarrow{BC}$", r"$\overrightarrow{BC}-\overrightarrow{CA}=\overrightarrow{AB}$"],
       [r"$\overrightarrow{BC}-\overrightarrow{CA}=\overrightarrow{BC}+\overrightarrow{AC}\ne\overrightarrow{AB}$"]),
    num("03", r"$\vec a=(1,k,2)$, $\vec b=(2-k,3,1)$ 에 대하여 $\vec a\cdot\vec b=10$ 일 때 $k$", "3", 3, [r"$2-k+3k+2=10$"]),
    ch("04", r"$\vec a=(x+6,\,6,\,2y-5)$, $\vec b=(2,4,-2)$ 가 서로 평행할 때 $x+y$ 의 값은?", 0, ["$-2$", "$-1$", "$0$", "$1$", "$2$"], [r"$\dfrac{x+6}2=\dfrac64=\dfrac{2y-5}{-2}$ → $x=-3$, $y=1$"]),
    ch("05", r"직사각형 OABC 에서 선분 CB 를 $3:2$ 로 내분하는 점을 P 라 할 때, $\overrightarrow{OP}=m\overrightarrow{OA}+n\overrightarrow{OC}$ 이면 $m+n$ 은?", 2,
       [r"$\frac65$", r"$\frac75$", r"$\frac85$", r"$\frac95$", "$2$"], [r"$\overrightarrow{OP}=\overrightarrow{OC}+\frac35\overrightarrow{OA}$"]),
    selfq("06", r"정육각형 ABCDEF 에서 $\overrightarrow{AB}=\vec a$, $\overrightarrow{AC}=\vec b$ 일 때 $\overrightarrow{AE}$ 를 나타내시오.", r"$-3\vec a+2\vec b$",
          [r"중심 O: $\overrightarrow{AO}=\overrightarrow{BC}=\vec b-\vec a$", r"$\overrightarrow{OE}=-\overrightarrow{OB}=\vec b-2\vec a$", r"합: $2\vec b-3\vec a$"]),
    num("07", r"$|\vec a|=2|\vec b|$ 이고 $\vec a+\vec b$ 와 $2\vec a-5\vec b$ 가 수직일 때 두 벡터가 이루는 각 (도)", "60", 60,
        [r"$2|\vec a|^2-3\vec a\cdot\vec b-5|\vec b|^2=0$ → $\vec a\cdot\vec b=|\vec b|^2$", r"$\cos\theta=\dfrac{|\vec b|^2}{2|\vec b|^2}=\frac12$"]),
    num("08", r"점 $(-4,1,3)$ 을 지나고 직선 $\dfrac{x+1}{-2}=\dfrac y6=\dfrac{z-2}3$ 에 평행한 직선이 $xy$ 평면, $yz$ 평면과 만나는 점을 A, B 라 할 때 $\overline{AB}$", "7", 7,
        [r"$(-4-2t,\,1+6t,\,3+3t)$", r"A ($t=-1$): $(-2,-5,0)$, B ($t=-2$): $(0,-11,-3)$", r"$\sqrt{4+36+9}=7$"]),
    num("09", r"점 $(3,2,-1)$ 에서 평면 $2x+ay+bz+c=0$ 에 내린 수선의 발이 $(1,3,-4)$ 일 때 $a+b+c$", "15", 15,
        [r"법선 $(-2,1,-3)\parallel(2,a,b)$ → $a=-1$, $b=3$", r"$(1,3,-4)$ 대입: $2-3-12+c=0$ → $c=13$"]),
    selfq("10", r"평면 $x+2y-2z-5=0$ 에 평행하고 구 $(x-1)^2+(y+2)^2+z^2=4$ 에 접하는 평면의 방정식을 모두 구하시오.", r"$x+2y-2z+9=0$, $x+2y-2z-3=0$", [r"$\dfrac{|1-4+d|}3=2$"]),
    ch("11", r"두 점 A$(1,2,1)$, B$(3,0,2)$ 와 점 P 의 위치벡터를 $\vec a$, $\vec b$, $\vec p$ 라 하자. $|\vec p|^2-2\vec p\cdot\vec a+|\vec a|^2=|\vec b-\vec a|^2$ 을 만족시키는 점 P 가 나타내는 도형의 겉넓이는?", 2,
       [r"$4\pi$", r"$16\pi$", r"$36\pi$", r"$64\pi$", r"$100\pi$"], [r"$|\vec p-\vec a|=|\vec b-\vec a|=3$ → 반지름 $3$ 인 구", r"$4\pi\cdot9$"]),
    num("12", r"(서술형) 삼각형 ABC 내부의 점 O 에 대하여 $3\overrightarrow{OA}+5\overrightarrow{OB}+4\overrightarrow{OC}=\vec0$ 이다. 삼각형 ABC 의 넓이가 $36$ 일 때 삼각형 AOC 의 넓이", "15", 15,
        [r"넓이비 △OBC : △OCA : △OAB $=3:5:4$", r"$36\times\frac5{12}=15$"]),
    num("13", r"(서술형) 직선 $x-2=\dfrac{y-1}2=z-a$ 와 구 $(x-2)^2+(y-1)^2+z^2=5$ 가 서로 다른 두 점에서 만나도록 하는 정수 $a$ 의 개수", "5", 5,
        [r"$(2+t,\,1+2t,\,a+t)$ 대입: $6t^2+2at+a^2-5=0$", r"판별식 $>0$: $a^2<6$ → $a=-2,\dots,2$"]),
]
tunit("T11", "📘 Ⅲ. 벡터 대단원 평가 (교과서)", "Ⅲ 대단원 평가하기 · 교과서 p.178-179",
      r"""<h3>대단원 체크</h3><ul><li>$p\overrightarrow{OA}+q\overrightarrow{OB}+r\overrightarrow{OC}=\vec0$ → 넓이비 △OBC : △OCA : △OAB $=p:q:r$ (12번).</li><li>$|\vec p-\vec a|=r$ 은 구 (11번). 직선과 구: 대입해서 판별식 (13번).</li></ul>""",
      [grp(s, "다음 물음에 답하시오.", g, 2)])
