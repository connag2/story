// 영어Ⅱ — 다른 과목과 같은 공부방 단원(data/english-2.js, scripts/gen-english-units.mjs) + 보조 도구 「고2 영어 공부장」(공부/ 폴더, #/book/english)
// 비상(홍민표) 영어Ⅱ 1~4과, 2025·2026 9월 · 10월 고2 모의고사 자료는 공부장의 packs/ 에 들어 있어요 (3·4과 · 10월은 scripts/gen-eng-packs.py).
STORY.addSubject({
  id: "english",
  name: "영어Ⅱ",
  icon: "Aa",
  color: "#e0742b",
  desc: "비상(홍민표) Unit 3 · 4 본문 · 10월 학평 25 · 26 — 요지 · 해석 · 어법 · 흐름 · 빈칸",
  book: "공부/고2 영어 공부장.html",
  bookNote: "본문 · 고르기 · 영작 · 서술형 워크시트 (1~4과 · 9월 · 10월 모의)",
  exam: {
    count: "선다형 22문항 (90점) + 서답형 2문항 (10점)",
    range: ["Unit 1-2 (p.10-59) → 공부장의 '비상 1·2과'", "교과서 연계 심화 자료"],
  },
  units: [],
});

// 영어 본문 해설 (data/english-notes-*.js) — 화면은 js/english.js (#/eng)
//   STORY.addEnglishNotes(팩id, { 단원id: { topic?, gist, flow: [], tips: [], lines: [{ role, chunks: [[영어, 뜻]], words: [[단어, 뜻]], tip }] } })
STORY.engNotes = {};
STORY.addEnglishNotes = function (pid, map) { STORY.engNotes[pid] = Object.assign(STORY.engNotes[pid] || {}, map); };
