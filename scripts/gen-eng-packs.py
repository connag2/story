# 영어 공부장 팩 만들기 (2학기 2차): python3 scripts/gen-eng-packs.py
#  - 비상 영어Ⅱ 3·4과  → 공부/packs/bisang-eng2-l3-4.json  (scripts/eng_l3.py, eng_l4.py)
#  - 10월 고2 학평 2025 · 2026 → 공부/packs/mock-20xx-10-g2.json (scripts/eng_mock10.py 가 만든 scripts/eng_mock10_*.json)
#  그리고 packs/index.json 과 「고2 영어 공부장.html」 안의 embedded-packs 에 넣어요.
import json, re, os, sys, hashlib
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
PK = os.path.join(ROOT, "공부", "packs")
HTML = os.path.join(ROOT, "공부", "고2 영어 공부장.html")

SLOT = re.compile(r"\[([^\[\]|]+)\|([^\[\]|]+)\|([^\[\]|]+)\|([^\[\]]+)\]")


def h(s):
    return int(hashlib.md5(s.encode()).hexdigest(), 16)


def line(marked, ko):
    cs = []

    def rep(m):
        right, wrong, tag, why = (x.strip() for x in m.groups())
        opts = [right, wrong]
        if h(marked + right) % 2:
            opts.reverse()
        cs.append({"o": opts, "a": opts.index(right), "tag": tag, "why": why})
        return "{%d}" % (len(cs) - 1)

    en = SLOT.sub(rep, marked)
    assert "[" not in en and "|" not in en, en
    out = {"en": en, "ko": ko}
    if cs:
        out["c"] = cs
    return out


def filled(l):
    return re.sub(r"\{(\d+)\}", lambda m: l["c"][int(m.group(1))]["o"][l["c"][int(m.group(1))]["a"]], l["en"])


def textbook():
    import eng_l3, eng_l4
    units = []
    for mod in (eng_l3, eng_l4):
        for uid, title, topic, topicKo, rows in mod.SECTIONS:
            lines = [line(en, ko) for en, ko in rows]
            units.append({"id": uid, "title": title, "topic": topic, "topicKo": topicKo, "lines": lines,
                          "write": [{"ko": l["ko"], "en": filled(l), "cond": "", "kw": ""} for l in lines if len(filled(l).split()) >= 5]})
            sh = make_sheet(units[-1])
            if sh:
                units[-1]["sheet"] = sh
    return {"schema": "study-pack@1", "id": "bisang-eng2-l3-4", "title": "비상(홍민표) 영어II 3·4과", "short": "비상 3·4과",
            "scope": "3과 Harmonize · 4과 Criticize 본문 (2학기 2차)", "tags": ["교과서", "2학기 2차"],
            "sources": ["비상(홍민표) 영어Ⅱ 3·4과 본문", "해석 · 어법 고르기는 공부방에서 만든 것"],
            "stages": {"write": "영작", "sheet": "서술형"}, "units": units}


CIRC = "①②③④⑤"
MOCK = {"2025": ("mock-2025-10-g2", "2025 10월 고2 모의고사", "25년 10월", "29~40번"),
        "2026": ("mock-2026-10-g2", "2026 10월 고2 모의고사", "26년 10월", "18~24 · 29~42번")}


CIRCN = "❶❷❸❹❺❻❼❽❾❿⓫⓬⓭⓮⓯⓰⓱⓲⓳⓴"
STOP = set("because however although through without between something themselves therefore whether another important different".split())


def make_sheet(u):
    """지문 문장으로 서술형 워크시트(실전) 만들기 — 공부방 자체 문항: 해석 · 어법 고르기 · 빈칸(첫 글자) · 영작"""
    ls = [l for l in u["lines"] if not l["en"].startswith("(요약문)")]
    if len(ls) < 3:
        return None
    ls = ls[:20]
    full = [filled(l) for l in ls]
    S, Q = [], []
    used = set()
    # 영작: 8~16단어 문장 중 가장 짧은 것
    cand = sorted([i for i, t in enumerate(full) if 8 <= len(t.split()) <= 16], key=lambda i: len(full[i]))
    wi = cand[0] if cand else None
    # 해석: 가장 긴 문장
    ti = max(range(len(full)), key=lambda i: len(full[i].split()))
    # 빈칸: 해석·영작 아닌 문장에서 긴 단어 1개씩, 최대 3문장
    bl = {}
    for i, t in enumerate(full):
        if i in (wi, ti) or len(bl) >= 3:
            continue
        ws = [w for w in re.findall(r"[A-Za-z]{7,}", t) if w.lower() not in STOP and w[0].islower()]
        if ws:
            bl[i] = max(ws, key=len)
    for i, l in enumerate(ls):
        mk = CIRCN[i]
        t = full[i]
        if i == wi:
            t = "[서술] " + l["ko"]
        elif i in bl:
            w = bl[i]
            t = re.sub(r"(?<![A-Za-z])" + w + r"(?![A-Za-z])", "[빈칸] " + w[0] + "____", t, count=1)
        elif l.get("c"):
            # 첫 고르기 자리를 [정답/오답] 으로 보여 줌
            c0 = l["c"][0]
            t2 = re.sub(r"\{(\d+)\}", lambda m: ("[" + "/".join(l["c"][0]["o"]) + "]") if m.group(1) == "0" else l["c"][int(m.group(1))]["o"][l["c"][int(m.group(1))]["a"]], l["en"])
            t = t2
        S.append({"k": mk, "t": t})
    n = 1
    Q.append({"n": n, "ref": CIRCN[ti], "type": "해석", "cells": [full[ti]], "a": ls[ti]["ko"]}); n += 1
    for i, w in bl.items():
        Q.append({"n": n, "ref": CIRCN[i], "type": "빈칸", "cells": ["문맥에 맞는 낱말 (첫 글자 힌트)", w[0] + "____"], "a": w}); n += 1
    for i, l in enumerate(ls):
        if i in bl or i == wi or not l.get("c"):
            continue
        c0 = l["c"][0]
        right = c0["o"][c0["a"]]
        Q.append({"n": n, "ref": CIRCN[i], "type": "어법", "cells": [f"{c0['tag']} — 알맞은 것은?", "[" + "/".join(c0["o"]) + "]"], "a": right}); n += 1
        if n > 9:
            break
    if wi is not None:
        words = full[wi].rstrip(".!?").split()
        Q.append({"n": n, "ref": CIRCN[wi], "type": "서술", "cells": ["우리말과 같도록 영작하시오.", f"* 단어 수: {len(words)}개 · 첫 단어: {words[0]}"], "a": full[wi]}); n += 1
    return {"given": "", "pre": "공부방이 지문 문장으로 만든 서술형 연습이에요 (해석 · 빈칸 · 어법 · 영작).", "s": S, "q": Q}


def mocks():
    """scripts/eng_mock10.py 가 만든 문항별 [영어, 우리말] 짝 → 팩"""
    out = []
    for y, (pid, title, short, scope) in MOCK.items():
        f = os.path.join(HERE, f"eng_mock10_{y}.json")
        if not os.path.exists(f):
            continue
        units = []
        for u in json.load(open(f, encoding="utf8")):
            lines = []
            for en, ko in u["pairs"]:
                en, ko = re.sub(r"[\ue000-\uf8ff]", "", en), re.sub(r"[\ue000-\uf8ff]", "", ko)
                if en.startswith("〔요약〕"):
                    en, ko = "(요약문) " + en[len("〔요약〕"):].strip(), "(요약문) " + ko.strip()
                en, ko = re.sub(r"\s{2,}", " ", en), re.sub(r"\s{2,}", " ", ko)
                en = re.sub(r"\s+(?=[,.;:])", "", en)
                lines.append(line(en, ko))
            ans = CIRC[u["ans"] - 1]
            eng = u["choice"] and not re.search(r"[가-힣]", u["choice"]) and "(" not in u["choice"]
            units.append({"id": str(u["n"]), "title": f"{u['n']}번 · {u['type']}",
                          "topic": u["choice"] if eng and u["type"] in ("주제", "제목", "장문(제목 · 어휘)") else "",
                          "topicKo": f"정답 {ans}" + (f" {u['choice']}" if u["choice"] else ""), "lines": lines})
            sh = make_sheet(units[-1])
            if sh:
                units[-1]["sheet"] = sh
        out.append({"schema": "study-pack@1", "id": pid, "title": title, "short": short, "scope": scope,
                    "tags": ["모의고사", "고2", "2학기 2차"],
                    "sources": ["10월 고2 전국연합학력평가 영어 문제지 · 정답과 해설 (원문 · 해석)", "어법 · 어휘 고르기와 빈칸은 공부방에서 만든 것"],
                    "stages": {"sheet": "서술형"}, "units": units})
    return out


def add_gram(packs):
    """scripts/gen-eng-notes.py 가 만든 eng_gram.json 의 어법 개념을 문장 notes 로"""
    f = os.path.join(HERE, "eng_gram.json")
    if not os.path.exists(f):
        return
    g = json.load(open(f, encoding="utf8"))
    for p in packs:
        for u in p["units"]:
            gs = g.get(f"{p['id']}|{u['id']}")
            if not gs:
                continue
            assert len(gs) == len(u["lines"]), (p["id"], u["id"])
            for l, x in zip(u["lines"], gs):
                if x:
                    l["notes"] = x


def main():
    packs = [textbook()] + mocks()
    add_gram(packs)
    for p in packs:
        n = sum(len(u["lines"]) for u in p["units"])
        c = sum(len(l.get("c", [])) for u in p["units"] for l in u["lines"])
        print(f"{p['id']}: {len(p['units'])}개 지문 · {n}문장 · 고르기 {c}개", file=sys.stderr)
        json.dump(p, open(os.path.join(PK, p["id"] + ".json"), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    # index.json — 2학기 2차 자료를 앞에
    idx = json.load(open(os.path.join(PK, "index.json"), encoding="utf8"))
    new_ids = [p["id"] for p in packs]
    old = [x for x in idx["packs"] if x["id"] not in new_ids]
    idx["packs"] = [{"id": p["id"], "file": f"packs/{p['id']}.json", "title": p["title"], "short": p["short"], "scope": p["scope"]} for p in packs] + old
    with open(os.path.join(PK, "index.json"), "w", encoding="utf8") as fo:
        fo.write('{"schema":"study-pack-index@1","packs":[\n' + ",\n".join(" " + json.dumps(x, ensure_ascii=False) for x in idx["packs"]) + "\n]}\n")
    # 공부장 html 안의 embedded-packs
    s = open(HTML, encoding="utf8").read()
    a = s.index('<script type="application/json" id="embedded-packs">') + len('<script type="application/json" id="embedded-packs">')
    b = s.index("</script>", a)
    emb = json.loads(s[a:b])
    emb["packs"] = packs + [p for p in emb["packs"] if p["id"] not in new_ids]
    js = json.dumps(emb, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    open(HTML, "w", encoding="utf8").write(s[:a] + js + s[b:])
    print("ok", [p["id"] for p in emb["packs"]], file=sys.stderr)


if __name__ == "__main__":
    main()
