# 10월 고2 학평(2025·2026) 지문 정리 — 문제지 · 해설 PDF 에서 뽑은 글(pdfplumber 로 단 나눠 뽑음)을 읽어
# 문항별 [영어 지문, 우리말 해석, 정답]으로 나누고, 문장 단위로 짝지어 scripts/eng_mock10_<연도>.json 을 만들어요.
# 사용: python3 scripts/eng_mock10.py <연도> <문제지.txt> <해설.txt>
import re, sys, json, os
CIRC = "①②③④⑤"


def clean_lines(txt):
    out = []
    for ln in txt.split("\n"):
        s = ln.strip()
        if not s or s.startswith("<<<PAGE") or re.fullmatch(r"\d{1,2}", s) or re.fullmatch(r"(\d+ )?영어( 영역)?( \d+)?|영역( \d+)?", s):
            continue
        if re.fullmatch(r"\d+\s*/?\s*\d*", s):
            continue
        out.append(s)
    return out


def blocks(lines, pat):
    cur, res = None, {}
    for s in lines:
        m = re.match(pat, s)
        if m and 18 <= int(m.group(1)) <= 45 and int(m.group(1)) not in res:
            cur = int(m.group(1)); res[cur] = [s[m.end():].strip()]
        elif cur:
            res[cur].append(s)
    return res


def join(ls):
    t = ""
    for s in ls:
        if t.endswith("-") and not t.endswith(" -"):
            t = t + s
        elif t.endswith("­"):  # soft hyphen
            t = t[:-1] + s
        else:
            t = (t + " " + s) if t else s
    return t.replace("­", "-")


if __name__ == "__main__" and sys.argv[1] != "build":
    y, qf, sf = sys.argv[1:4]
    q = blocks(clean_lines(open(qf, encoding="utf8").read()), r"^(\d{2})\.(?:\s|$)")
    s = blocks(clean_lines(open(sf, encoding="utf8").read()), r"^(\d{2})\. \[출제의도\]")
    key = {}
    for m in re.finditer(r"(\d{1,2}) ([①②③④⑤])", open(sf, encoding="utf8").read()[:3000]):
        key.setdefault(int(m.group(1)), CIRC.index(m.group(2)) + 1)
    json.dump({"q": {k: v for k, v in q.items()}, "s": {k: v for k, v in s.items()}, "key": key}, open(f"/tmp/claude-0/en/m/raw{y}.json", "w"), ensure_ascii=False, indent=0)


# ───────────────────────── 2단계: raw → 팩 json
# 어법 · 어휘 문항(29 · 30 · 42)의 밑줄 자리는 「고르기」로, 빈칸(31~34 · 40)은 정답으로 채워 「고르기」로 만들어요.
# (밑줄 표시, 정답, 오답, 태그, 설명) — 틀린 밑줄은 해설의 고친 말이 정답이에요.
FIX = {
  "2026": {
    29: [("①in which", "in which", "which", "관계사·명사절", "뒤 절이 완전(a hurdle has to be jumped) → 전치사 + 관계대명사 in which"),
         ("②become", "become", "becomes", "병렬·도치·어순", "From only ~ figs가 앞으로 나가 'will + 주어 + 동사원형' 도치 → will ... become"),
         ("③is", "is", "are", "수일치", "which가 앞 절 전체(아기 개코원숭이의 4분의 1이 죽는 것)를 받으므로 단수 → is"),
         ("④those", "those", "that", "수일치", "앞의 Infant mortality rates(복수)를 대신 → those"),
         ("⑤them", "whom", "them", "관계사·명사절", "29번 정답 ⑤. 두 절이 접속사 없이 콤마로 이어지므로 대명사 them은 안 돼요 → a quarter of whom (관계대명사)")],
    30: [("①fail", "fail", "succeed", "어휘", "비언어 신호가 말과 안 맞으면 말로 조종하려는 시도는 '실패'할 가능성이 커요."),
         ("②more", "more", "less", "어휘", "사람들은 비언어 메시지를 언어 메시지 '보다 더' 믿어요."),
         ("③believe", "believe", "doubt", "어휘", "눈을 피하고 억지웃음을 지으면 말을 덜 '믿게' 돼요."),
         ("④smiling", "sour", "smiling", "어휘", "30번 정답 ④. 해설: 방긋 웃는(→언짢은). 일을 떠맡아 즐거웠다는 말을 믿지 못하려면 표정이 언짢아야 해요 (sour는 예시 단어)."),
         ("⑤replacing", "replacing", "ignoring", "어휘", "여러분이 없는 동안 여러분을 '대신하는' 일")],
    42: [("(a)dependent", "dependent", "independent", "어휘", "재미있는 활동만이 행복의 길이라 믿으면 그 활동에 '의존'하게 돼요."),
         ("(b)troubling", "troubling", "comforting", "어휘", "한가한 시간은 악마의 작업장 → '문제를 일으키는' 생각과 행동"),
         ("(c)removing", "providing", "removing", "어휘", "42번 정답 ③. 해설: 제거한다(→제공한다). 무료함은 환경을 이해할 기회를 '제공'해요."),
         ("(d)unavailable", "unavailable", "available", "어휘", "위험한 상황에서는 무료함이라는 사치를 누릴 수 '없어요'."),
         ("(e)constructive", "constructive", "destructive", "어휘", "무료함은 개인 발달과 '건설적인' 사유의 기회")],
    40: [("(A)", "simultaneously", "sequentially", "빈칸", "40번 정답 ④. 순차적이 아니라 병렬로(in parallel) → simultaneously"),
         ("(B)", "enabling", "preventing", "빈칸", "인지 부하 감소와 빠른 반응을 '가능하게' 함 → enabling")],
  },
  "2025": {
    29: [("①its", "its", "their", "수일치", "a cell(단수)을 가리키는 소유격 → its"),
         ("②disrupting", "disrupting", "disrupt", "to부정사·동명사", "전치사 by 뒤 → 동명사 disrupting"),
         ("③whether", "whether", "what", "관계사·명사절", "뒤 절이 완전 + '~인지 아닌지' → whether (가주어 it의 진주어)"),
         ("④lead", "lead", "leads", "수일치", "주어 changes(복수) → lead"),
         ("⑤give", "giving", "give", "분사", "29번 정답 ⑤. 문장의 동사(change)가 이미 있으므로 분사구문 giving")],
    30: [("①outweighs", "outweighs", "underlies", "어휘", "자유주의 문화에서는 기회의 공정한 평등이 가족의 온전함보다 '중대하다'."),
         ("②essential", "essential", "optional", "어휘", "유교 문화에서 가족 안에서 사는 것은 삶의 '본질적인' 방식"),
         ("③possesses", "possesses", "lacks", "어휘", "가족은 포기해서는 안 되는 내재적 가치를 '지닌다'."),
         ("④restrictions", "restrictions", "rewards", "어휘", "자유주의 문화는 가족의 역할에 '제약'을 늘려 평등을 추구"),
         ("⑤rejecting", "tolerating", "rejecting", "어휘", "30번 정답 ⑤. 해설: 거부하며(→용인하며). 유교 문화는 기본권만 보장되면 가족에서 생기는 불평등을 '용인'해요.")],
    42: [("(a)reverse", "reverse", "keep", "어휘", "손을 내리면 근육이 역할을 '뒤바꾼다'(이두근 이완, 삼두근 수축)."),
         ("(b)paradoxical", "paradoxical", "simple", "어휘", "움직임은 근육이 하는 일만큼 하지 않는 일에도 달려 있음 → '역설적'"),
         ("(c)inborn", "inborn", "learned", "어휘", "유전 대 환경 — 차이가 '타고난' 것인가, 하는 일에 달린 것인가"),
         ("(d)few", "few", "many", "어휘", "근육에 관해서는 진짜 양극인 반대 개념이 '거의 없다'."),
         ("(e)exclude", "require", "exclude", "어휘", "42번 정답 ⑤. 해설: 배제한다(→필요로 한다). 반대 개념들이 실은 서로를 '필요로' 해요.")],
    40: [("(A)", "stable", "variable", "빈칸", "40번 정답 ④. 인간은 시간을 '안정적인(stable)' 상품으로 봐 왔어요."),
         ("(B)", "eliminate", "highlight", "빈칸", "인간이 만든 시간과 자연의 시간 사이의 격차를 '없앨' 수 있다고 믿음 → eliminate")],
  },
}
# 빈칸 고르기 설명
BLANK_WHY = {"2025": {31: "31번 정답 ③. 정량화는 ‘결정하지 않는 듯 결정’하고 권위에 대한 신뢰를 쌓는 사회적 기술 → 국가 권위(state authority)를 만든다.", 32: "32번 정답 ②. 인체를 칸막이처럼 나눠 연구하고, 1890년에 이미 지식이 너무 방대했다 → 오늘날 무엇이든 전체를 아는 전문가는 없다.", 33: "33번 정답 ①. 열린 시야로 감시 · 통제, 신하들은 늘 관찰당한다고 느껴 복종 → 유리는 권력 관계의 조용한 집행자.", 34: "34번 정답 ②. 침묵의 나선: 자기 의견이 대중적이라고 느낄 때 표현한다 → 다른 사람들이 같은 의견이라고 느낄 때."}, "2026": {31: "31번 정답 ②. 행동 대부분은 오래전 정해진 설정대로 자동으로 돌아가고, 덕분에 의식(선장)은 꼭 필요한 문제에만 나선다 → automation.", 32: "32번 정답 ①. 소셜 네트워크로 판결에 압력을 넣으면 해롭고, 정의는 광장에서 이뤄지면 안 된다 → 대중의 압력에 영향받지 않게.", 33: "33번 정답 ②. 가소성: 발달은 전 생애에 걸쳐 계속된다 → 모든 단계가 적응과 변화의 여지를 준다.", 34: "34번 정답 ④. 모든 것이 연결돼 지구 반대편 오류에도 취약하고 상호 의존성이 복합 실패의 온상 → 상호 연결성이 작은 실패의 영향을 즉시 퍼뜨린다."}}
# 2025 해설의 줄바꿈 띄어쓰기 중 통계로 못 맞춘 것
KO_FIX = {"2025": [("곳에도닿지", "곳에도 닿지"), ("경쟁속에서", "경쟁 속에서"), ("범주들과분류", "범주들과 분류"), ("위한국가의", "위한 국가의"),
                   ("아마도다른", "아마도 다른"), ("나머지다른", "나머지 다른"), ("즉가시성", "즉 가시성"), ("쪼 그라들게", "쪼그라들게"),
                   ("익숙한서술", "익숙한 서술"), ("물리적원리", "물리적 원리"), ("따라달라질", "따라 달라질"), ("아주작은", "아주 작은"),
                   ("가진나방", "가진 나방"), ("다른적극적", "다른 적극적"), ("직접적으로의존", "직접적으로 의존"), ("정신속에", "정신 속에"),
                   ("밀리세컨드씩점점", "밀리세컨드씩 점점"), ("시간사이의", "시간 사이의"), ("’ 의", "’의"), ("한 쪽", "한쪽")]}
TYPE = {18: "목적", 19: "심경 변화", 20: "주장", 21: "함축 의미", 22: "요지", 23: "주제", 24: "제목", 25: "도표", 26: "내용 일치",
        29: "어법", 30: "어휘", 31: "빈칸", 32: "빈칸", 33: "빈칸", 34: "빈칸", 35: "무관한 문장", 36: "글의 순서", 37: "글의 순서",
        38: "문장 삽입", 39: "문장 삽입", 40: "요약", 41: "장문(제목 · 어휘)", 43: "장문(순서 · 지칭 · 내용)"}
SKIP = {27, 28}  # 안내문
# 학교 시험범위(교과서 연계 심화): 2025년 10월 29~40번, 2026년 10월 18~24 · 29~42번
RANGE = {"2025": list(range(29, 41)), "2026": list(range(18, 25)) + list(range(29, 42))}
# 빈칸 자리 (문제지에서 빈칸 밑줄은 글자로 안 뽑혀요): (빈칸 앞뒤 글, 빈칸 넣은 글 — {B} 가 빈칸)
BLANK = {
  "2025": {31: ("to create :", "to create {B}:"), 32: ("Today, .", "Today, {B}."), 33: ("with glass .", "with glass {B}."), 34: ("things when .", "things when {B}.")},
  "2026": {31: ("The is precisely", "The {B} is precisely"), 32: ("in a way that is .", "in a way that is {B}."), 33: ("phase of life .", "phase of life {B}."), 34: ("vulnerabilities because .", "vulnerabilities because {B}.")},
}


def is_ko(s):
    return len(re.findall(r"[가-힣]", s)) > len(re.findall(r"[A-Za-z]", s))


def choices(ls):
    t = " ".join(ls)
    parts = re.split(r"([①②③④⑤])", t)
    out = {}
    for i in range(1, len(parts) - 1, 2):
        out[CIRC.index(parts[i]) + 1] = parts[i + 1].strip()
    return out


def split_q(ls):
    """문항 블록 → (발문, 영어 본문 줄, 선택지 줄)"""
    stem, body, ch, foot = [], [], [], False
    for i, s in enumerate(ls):
        nxt = ls[i + 1] if i + 1 < len(ls) else ""
        if re.match(r"^\[\d\d[~∼]\d\d\]", s) or s.startswith("※"):
            break
        if s.startswith("*"):
            foot = True; continue
        if not ch and s.startswith("①") and ("②" in s or nxt.startswith("②")):
            ch.append(s); continue
        if ch:
            ch.append(s); continue
        if not body and (re.search(r"[가-힣]", s) or s == "[3점]"):
            stem.append(s); continue
        if foot:
            body.append("¶" + s); foot = False; continue
        body.append(s)
    return " ".join(stem), body, ch


def set_text(ls):
    """[41~42] · [43~45] 머리 뒤의 지문"""
    for i, s in enumerate(ls):
        if re.match(r"^\[(41|43)[~∼]", s):
            out = []
            for t in ls[i + 1:]:
                if t.startswith("*"):
                    continue
                out.append(t)
            return out
    return []


def ko_text(ls, y, after=None):
    take, out, seen = after is None, [], False
    for s in ls:
        if after and after in s:
            take = True; continue
        if not take:
            continue
        if s.startswith("[해설]") or re.match(r"^4[13][~∼]4[25] 장문", s):
            break
        if not seen and not s.startswith("[해석]"):
            continue
        if s.startswith("[해석]"):
            seen = True
            s = s[4:].strip()
            if not s:
                continue
        out.append(s)
    return out


BIG = None


def ko_join(ls, y):
    """2025 해설은 글자 단위로 줄이 바뀌어요(단어 중간에서 끊김). 띄어쓰기가 바른 글에서 센 통계로 줄 사이 띄어쓰기를 정해요."""
    if y != "2025":
        return " ".join(ls)
    t = ls[0] if ls else ""
    for s in ls[1:]:
        a, b = t[-1:], s[:1]
        if re.match(r"[가-힣]", a) and re.match(r"[가-힣]", b):
            inside, across = BIG.get(a + b, 0), BIG.get(a + " " + b, 0)
            if inside + across >= 3 and max(inside, across) >= 2 * min(inside, across):
                sp = across > inside
            else:
                f = (BIG.get(a + " ", 0) + 1) / (BIG.get("A:" + a, 0) + 2)
                i = (BIG.get(" " + b, 0) + 1) / (BIG.get("B:" + b, 0) + 2)
                sp = f * i > (1 - f) * (1 - i)
            t += (" " if sp else "") + s
        elif re.match(r"[A-Za-z0-9)]", a) and b in "은는을를의에이가과와도로":
            t += s
        else:
            t += " " + s
    return t


def bigrams(texts):
    from collections import Counter
    c = Counter()
    for t in texts:
        for ln in t.split("\n"):
            for i in range(len(ln) - 1):
                c[ln[i:i + 2]] += 1
                c["A:" + ln[i]] += 1
                c["B:" + ln[i + 1]] += 1
            for i in range(len(ln) - 2):
                if ln[i + 1] == " ":
                    c[ln[i:i + 3]] += 1
    return c


def corpus():
    """띄어쓰기 통계용 — 바르게 띄어 쓴 우리말(공부장 팩의 해석 + 2026 해설)"""
    out = []
    pk = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "공부", "packs")
    for f in ("bisang-eng2-l1-2.json", "mock-2025-09-g2.json", "mock-2026-09-g2.json"):
        try:
            p = json.load(open(os.path.join(pk, f), encoding="utf8"))
            out += [l["ko"] for u in p["units"] for l in u.get("lines", [])]
        except FileNotFoundError:
            pass
    try:
        r = json.load(open("/tmp/claude-0/en/m/raw2026.json", encoding="utf8"))
        out += [" ".join(v) for v in r["s"].values()]
    except FileNotFoundError:
        pass
    return out


ABBR = r"(?<!U\.S\.)(?<!\bi\.e\.)(?<!\be\.g\.)(?<!\bMr\.)(?<!\bMrs\.)(?<!\bMs\.)(?<!\bDr\.)(?<!\bSt\.)(?<!\bvs\.)"


def en_sents(t):
    t = re.sub(r"\s+", " ", t).strip()
    ps = re.split(ABBR + r"(?<=[.?!])([”’\"]?)\s+(?=[A-Z“‘\"(])", t)
    out = []
    for i in range(0, len(ps), 2):
        s = ps[i] + (ps[i + 1] if i + 1 < len(ps) else "")
        if out and len(s) < 2:
            out[-1] += s
        else:
            out.append(s.strip())
    return [s for s in out if s]


def ko_sents(t):
    t = re.sub(r"\s+", " ", t).strip()
    ps = re.split(r"(?<=[.?!])([”’\"]?\)?)\s+", t)
    out = []
    for i in range(0, len(ps), 2):
        s = (ps[i] + (ps[i + 1] if i + 1 < len(ps) else "")).strip()
        if s:
            out.append(s)
    return out


def align(E, K):
    import math
    le = [len(re.sub(r"\[([^|\]]+)\|[^\]]*\]", r"\1", e)) for e in E]
    lk = [len(k) for k in K]
    r = sum(lk) / max(1, sum(le))
    INF = 1e18
    n, m = len(E), len(K)
    D = [[INF] * (m + 1) for _ in range(n + 1)]
    B = [[None] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0
    moves = [(1, 1, 0), (1, 2, 1.5), (2, 1, 1.5), (2, 2, 3), (1, 3, 3), (3, 1, 3)]
    for i in range(n + 1):
        for j in range(m + 1):
            if D[i][j] >= INF:
                continue
            for di, dj, pen in moves:
                if i + di <= n and j + dj <= m:
                    a, b = sum(le[i:i + di]) * r, sum(lk[j:j + dj])
                    c = D[i][j] + abs(a - b) / math.sqrt(a + b + 1) + pen
                    if c < D[i + di][j + dj]:
                        D[i + di][j + dj] = c; B[i + di][j + dj] = (di, dj)
    i, j, out = n, m, []
    if D[n][m] >= INF:
        return [(" ".join(E), " ".join(K))]
    while i or j:
        di, dj = B[i][j]
        out.append((" ".join(E[i - di:i]), " ".join(K[j - dj:j])))
        i, j = i - di, j - dj
    return out[::-1]


def strip_marks(t):
    parts = re.split(r"(\[[^\[\]]*\|[^\[\]]*\])", t)
    return "".join(x if i % 2 else _strip(x) for i, x in enumerate(parts)).strip()


def _strip(t):
    t = re.sub(r"\(\s*[①②③④⑤]\s*\)\s*", "", t)
    t = re.sub(r"\(([a-e])\)(?=\w)", "", t)
    t = re.sub(r"[①②③④⑤](?=\S)", "", t)
    return re.sub(r"\s+", " ", t)


def build(y):
    global BIG
    raw = json.load(open(f"/tmp/claude-0/en/m/raw{y}.json", encoding="utf8"))
    Q = {int(k): v for k, v in raw["q"].items()}
    S = {int(k): v for k, v in raw["s"].items()}
    key = {int(k): v for k, v in raw["key"].items()}
    BIG = bigrams(corpus())
    fixes = FIX[y]
    units = []
    for n in range(18, 46):
        if n in SKIP or n in (42, 44, 45) or n not in RANGE[y]:
            continue
        stem, body, ch = split_q(Q[n])
        ans = key[n]
        cs = choices(ch)
        summary = None
        if n == 41:
            body, stem = set_text(Q[40]), "[41~42] 장문"
            cs = choices(split_q(Q[41])[2])
        if n == 43:
            body, stem = set_text(Q[42]), "[43~45] 장문"
            cs = choices(split_q(Q[43])[2])
        body = [s for s in body if s != "[3점]"]
        if n == 40:
            k = [i for i, s in enumerate(body) if s.startswith("¶")][0]
            summary = [s.lstrip("¶") for s in body[k:] if not re.fullmatch(r"\(A\)\s*\(B\)(\s*\(A\)\s*\(B\))?", s)]
            body = body[:k]
        body = [s.lstrip("¶") for s in body]
        text = join([s.replace("[3점]", "").strip() for s in body]).replace("[3점]", "")
        text = text.replace("―", "―").replace("­", "-")
        if n in (36, 37, 43):
            parts = re.split(r"\((A|B|C|D)\)", text)
            intro, seg = parts[0].strip(), {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}
            order = re.findall(r"\((A|B|C|D)\)", cs[ans])
            if n == 43:
                text = " ".join([seg["A"]] + [seg[o] for o in order])
            else:
                text = " ".join([intro] + [seg[o] for o in order])
        if n in (38, 39):
            k = next(i for i, s in enumerate(body) if re.search(r"[.!?][”’]?$", s))
            given, rest = join(body[:k + 1]), join(body[k + 1:])
            text = re.sub(r"\(\s*%s\s*\)" % CIRC[ans - 1], given + " ", rest)
        if n in (31, 32, 33, 34):
            right = cs[ans]
            wrong = cs[ans % 5 + 1]
            old, new = BLANK[y][n]
            assert old in text, (y, n, old)
            why = BLANK_WHY.get(y, {}).get(n) or "%d번 정답 %s" % (n, CIRC[ans - 1])
            text = text.replace(old, new.replace("{B}", "[%s|%s|빈칸|%s]" % (right, wrong, why)), 1)
        for mk, right, wrong, tag, why in ([] if n == 40 else fixes.get(n if n != 41 else 42, [])):
            assert mk in text, (y, n, mk)
            text = text.replace(mk, "[%s|%s|%s|%s]" % (right, wrong, tag, why), 1)
        text = strip_marks(text.replace("[3점]", ""))
        if n == 41:
            kol = ko_text(S[40], y, after="41~42")
        elif n == 43:
            kol = ko_text(S[42], y, after="43")
            kol = [s for s in kol if not re.fullmatch(r"\([A-D]\)", s)]
        else:
            kol = ko_text(S[n], y)
        ko = ko_join(kol, y)
        ko = re.sub(r"\(([a-e])\)", "", ko)
        ko = re.sub(r"\(([A-D])\)\s*", "", ko)
        for a, b in KO_FIX.get(y, []):
            ko = ko.replace(a, b)
        ko = ko.replace("\u00ad", "-")
        E = en_sents(text)
        if summary:
            st = join(summary)
            for mk, right, wrong, tag, why in fixes[40]:
                st = st.replace(mk, "[%s|%s|%s|%s]" % (right, wrong, tag, why), 1)
            E.append("〔요약〕 " + re.sub(r"\s+", " ", st).strip())
        K = ko_sents(ko)
        pairs = fix_pairs(y, n, align(E, K))
        typ = TYPE.get(n, "")
        cor = cs.get(ans, "")
        units.append({"n": n, "type": typ, "stem": stem, "ans": ans, "choice": cor, "pairs": pairs})
    return units


def fix_pairs(y, n, pairs):
    """정렬이 어긋난 곳 손보기 (2025 33번 해석 한 문장, 2026 31번 영어 두 문장이 한 줄)"""
    pairs = [list(p) for p in pairs]
    if y == "2025" and n == 33 and pairs[6][1].startswith("그것은 전략적이었다. "):
        pairs[5][1] = pairs[5][1].rstrip() + " 그것은 전략적이었다."
        pairs[6][1] = pairs[6][1][len("그것은 전략적이었다. "):]
    a = "In one light it is a triumph of engineering. "
    if y == "2026" and n == 31 and pairs[2][0].startswith(a):
        k0, _, kx = pairs[0][1].rpartition(" 이것이 꼭")
        pairs[:3] = [[pairs[0][0], k0.strip()], [pairs[1][0], "이것이 꼭" + kx], [a.strip(), pairs[1][1]], [pairs[2][0][len(a):], pairs[2][1]]]
    return pairs


if __name__ == "__main__" and len(sys.argv) == 3 and sys.argv[1] == "build":
    y = sys.argv[2]
    us = build(y)
    json.dump(us, open(f"/tmp/claude-0/en/m/built{y}.json", "w"), ensure_ascii=False, indent=1)
    json.dump(us, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"eng_mock10_{y}.json"), "w"), ensure_ascii=False, indent=0)
    for u in us:
        print(f"\n### {u['n']} {u['type']} 정답 {CIRC[u['ans']-1]} {u['choice'][:60]}")
        for e, k in u["pairs"]:
            print("  E:", e[:150]); print("  K:", k[:90])
