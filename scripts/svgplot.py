# 작은 SVG 그래프 그리기 도우미 (matplotlib 없이) — 공부방이 직접 그린 문제 그림
# 사용: P = Plot(xmin,xmax,ymin,ymax); P.curve(f); P.fill(f,g,a,b); P.text(...); P.save(path)
import math

W, H, PAD = 360, 260, 24


class Plot:
    def __init__(self, x0, x1, y0, y1, w=W, h=H, ticks_x=(), ticks_y=(), axes=True, xlab="x", ylab="y"):
        self.x0, self.x1, self.y0, self.y1, self.w, self.h = x0, x1, y0, y1, w, h
        self.el = []
        self.fills = []
        if axes:
            ox, oy = self.X(0 if x0 <= 0 <= x1 else x0), self.Y(0 if y0 <= 0 <= y1 else y0)
            self.el.append(f'<line x1="{PAD/2}" y1="{oy:.1f}" x2="{w-PAD/2}" y2="{oy:.1f}" class="ax" marker-end="url(#ar)"/>')
            self.el.append(f'<line x1="{ox:.1f}" y1="{h-PAD/2}" x2="{ox:.1f}" y2="{PAD/2}" class="ax" marker-end="url(#ar)"/>')
            self.el.append(f'<text x="{w-PAD/2-2}" y="{oy+14:.1f}" class="lb i">{xlab}</text>')
            self.el.append(f'<text x="{ox+6:.1f}" y="{PAD/2+8}" class="lb i">{ylab}</text>')
            self.el.append(f'<text x="{ox-12:.1f}" y="{oy+14:.1f}" class="lb">O</text>')
            for tx in ticks_x:
                v, s = tx if isinstance(tx, tuple) else (tx, str(tx))
                X = self.X(v)
                self.el.append(f'<line x1="{X:.1f}" y1="{oy-3:.1f}" x2="{X:.1f}" y2="{oy+3:.1f}" class="ax"/>')
                self.el.append(f'<text x="{X:.1f}" y="{oy+15:.1f}" class="lb c">{s}</text>')
            for ty in ticks_y:
                v, s = ty if isinstance(ty, tuple) else (ty, str(ty))
                Y = self.Y(v)
                self.el.append(f'<line x1="{ox-3:.1f}" y1="{Y:.1f}" x2="{ox+3:.1f}" y2="{Y:.1f}" class="ax"/>')
                self.el.append(f'<text x="{ox-6:.1f}" y="{Y+4:.1f}" class="lb r">{s}</text>')

    def X(self, x):
        return PAD + (x - self.x0) / (self.x1 - self.x0) * (self.w - 2 * PAD)

    def Y(self, y):
        return self.h - PAD - (y - self.y0) / (self.y1 - self.y0) * (self.h - 2 * PAD)

    def _pts(self, f, a, b, n=240):
        pts = []
        for i in range(n + 1):
            x = a + (b - a) * i / n
            y = f(x)
            if y is None:
                continue
            y = max(self.y0 - 5 * (self.y1 - self.y0), min(self.y1 + 5 * (self.y1 - self.y0), y))
            pts.append((self.X(x), self.Y(y)))
        return pts

    def curve(self, f, a=None, b=None, cls="c1", label=None, at=None):
        a = self.x0 if a is None else a
        b = self.x1 if b is None else b
        pts = self._pts(f, a, b)
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.el.append(f'<path d="{d}" class="{cls}" clip-path="url(#cl)"/>')
        if label:
            lx = at if at is not None else b - (b - a) * 0.08
            right = lx > self.x0 + (self.x1 - self.x0) * 0.72
            self.text(lx, f(lx), label, dx=-6 if right else 6, dy=-6, cls="lb i " + cls + "t" + (" r" if right else ""))

    def poly(self, pts, cls="c1"):
        d = "M" + " L".join(f"{self.X(x):.1f},{self.Y(y):.1f}" for x, y in pts)
        self.el.append(f'<path d="{d}" class="{cls}"/>')

    def fill(self, f, g, a, b, cls="f1", label=None):
        top = self._pts(f, a, b, 120)
        bot = self._pts(g, a, b, 120)[::-1]
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in top + bot) + " Z"
        self.fills.append(f'<path d="{d}" class="{cls}"/>')
        if label:
            m = (a + b) / 2
            self.text(m, (f(m) + g(m)) / 2, label, cls="lb c b")

    def dash(self, x0, y0, x1, y1):
        self.el.append(f'<line x1="{self.X(x0):.1f}" y1="{self.Y(y0):.1f}" x2="{self.X(x1):.1f}" y2="{self.Y(y1):.1f}" class="ds"/>')

    def dot(self, x, y, open_=False):
        self.el.append(f'<circle cx="{self.X(x):.1f}" cy="{self.Y(y):.1f}" r="3" class="{"od" if open_ else "dt"}"/>')

    def text(self, x, y, s, dx=0, dy=0, cls="lb"):
        self.el.append(f'<text x="{self.X(x)+dx:.1f}" y="{self.Y(y)+dy:.1f}" class="{cls}">{s}</text>')

    def raw(self, s):
        self.el.append(s)

    def svg(self):
        style = """<style>
.ax{stroke:#333;stroke-width:1.2;fill:none}.c1{stroke:#d9480f;stroke-width:2.2;fill:none}.c2{stroke:#1971c2;stroke-width:2.2;fill:none}
.c3{stroke:#2b8a3e;stroke-width:2.2;fill:none}.f1{fill:#ffa94d;opacity:.35}.f2{fill:#74c0fc;opacity:.4}.f3{fill:#8ce99a;opacity:.4}
.ds{stroke:#666;stroke-width:1;stroke-dasharray:4 3}.dt{fill:#222}.od{fill:#fff;stroke:#222;stroke-width:1.4}
.lb{font:13px 'Times New Roman',serif;fill:#222}.i{font-style:italic}.c{text-anchor:middle}.r{text-anchor:end}.b{font-weight:bold;font-style:italic}
.c1t{fill:#d9480f}.c2t{fill:#1971c2}.c3t{fill:#2b8a3e}</style>"""
        defs = (f'<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6" fill="#333"/></marker>'
                f'<clipPath id="cl"><rect x="0" y="{PAD/2}" width="{self.w}" height="{self.h-PAD}"/></clipPath></defs>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}">'
                + style + defs + f'<rect width="{self.w}" height="{self.h}" fill="#fff"/>' + "".join(self.fills) + "".join(self.el) + "</svg>")

    def save(self, path):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(self.svg())
