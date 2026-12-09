# 영어 본문 해설 원고 형식 — engnotes_*.py 가 씀
def L(role, chunks, words="", tip="", gram=()):
    """role: 문장 역할, chunks: "영어 = 뜻 | 영어 = 뜻", words: "단어=뜻; 단어=뜻", gram: [(개념, 공식, 설명)]"""
    cs = []
    for part in chunks.split(" | "):
        en, _, ko = part.partition(" = ")
        assert en and ko, (role, part)
        cs.append([en.strip(), ko.strip()])
    ws = []
    for w in [x.strip() for x in words.split(";") if x.strip()]:
        a, _, b = w.partition("=")
        assert a and b, w
        ws.append([a.strip(), b.strip()])
    out = {"role": role, "chunks": cs}
    if ws:
        out["words"] = ws
    if tip:
        out["tip"] = tip
    out["_gram"] = [{"t": t, "p": p, "b": b} for t, p, b in gram]
    return out
