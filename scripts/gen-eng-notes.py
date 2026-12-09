# 영어 본문 해설 만들기: python3 scripts/gen-eng-notes.py
#  scripts/engnotes_*.py (원고) → data/english-notes-*.js (본문 해설 화면 #/eng)
#  그리고 원고의 어법 개념(gram)을 공부장 팩 문장의 notes(「교재 문법 설명」)로 넣어요 → 그다음 gen-eng-packs.py 가 html 에 다시 넣어요.
import json, os, sys, glob, importlib
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)


def js_obj(notes):
    out = {}
    for uid, n in notes.items():
        lines = [{k: v for k, v in l.items() if k != "_gram"} for l in n["lines"]]
        out[uid] = {"gist": n["gist"], "flow": n["flow"], "tips": n["tips"], "lines": lines}
    return out


def main():
    gram = {}  # (pack, uid) -> [notes per line]
    for f in sorted(glob.glob(os.path.join(HERE, "engnotes_*.py"))):
        name = os.path.basename(f)[:-3]
        if name == "engnotes_fmt":
            continue
        m = importlib.import_module(name)
        body = json.dumps(js_obj(m.NOTES), ensure_ascii=False, indent=1)
        with open(os.path.join(ROOT, m.OUT), "w", encoding="utf8") as fo:
            fo.write(f"// {m.HEAD}\n// 이 파일은 scripts/gen-eng-notes.py 가 scripts/{name}.py 로 만들어요.\nSTORY.addEnglishNotes({json.dumps(m.PACK)}, {body});\n")
        for uid, n in m.NOTES.items():
            gram[(m.PACK, uid)] = [l["_gram"] for l in n["lines"]]
        print("ok", m.OUT, len(m.NOTES), "지문", file=sys.stderr)
    json.dump({f"{p}|{u}": g for (p, u), g in gram.items()}, open(os.path.join(HERE, "eng_gram.json"), "w", encoding="utf8"), ensure_ascii=False)


if __name__ == "__main__":
    main()
