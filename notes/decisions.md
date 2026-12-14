# 판단 기록 — 올리는 동안 사람이 정한 것

한 줄에 판단 하나. 까닭과, 하네스(`harness/CONTRACT.md`)의 규칙과 어긋나는 점을 함께 적는다.

| 날짜 | 판단 | 까닭 | 하네스와 어긋나는 점 |
|---|---|---|---|
| 2026-12-14 | 예제 데이터 fixture(`bakerydemo/base/fixtures/bakerydemo.json`)를 Wagtail 8.1 형식으로 고친다(A안). 바꾼 것은 모델 이름과 필드 형식뿐이다: `wagtailsearch.*` → `wagtailsearchpromotions.*` 6곳, `permission_type` → `permission` 6곳, 페이지 31개에 `"locale": 1`. 페이지 · 이미지 · 글 · 태그 내용은 그대로다 | 2.16 형식 그대로면 8.1에서 테스트 DB에 적재되지 않아 테스트가 0개 돈다(`Invalid model identifier: wagtailsearch.query`). fixture는 테스트도 기대값도 아닌 예제 데이터라, 판을 따라 형식만 바꾸는 것이 맞다 | CONTRACT 「4. 변경 범위」가 `bakerydemo/base/fixtures/**`를 「고치지 않을 파일」로 적었다. 이번 한 번 사람이 허락했다 |
| 2026-12-14 | 「bread」 검색 결과에서 Bagel을 기대값에서 뺀다(A안: 8.1의 정상 동작을 받아들인다). `tests/expected/search.json`의 「Bread Bagel」 줄 하나와 `tests/test_search.py`의 빵 결과 수(2 → 1)를 고친다 | 원본은 Bagel 페이지(id 39)에 "bread"가 없는데도, id가 같은 이미지 「Rye Bread」(id 39)의 색인과 겹쳐 잘못 걸렸다(원본 버그). 8.1 검색은 객체 종류를 구분해 Bagel을 걸러낸다. 원본 버그를 되살리려면 테스트 값에 맞춘 분기가 필요해 하지 않는다. 유저가 보는 결과가 달라진다: 빵 결과 2개 → 1개(Black bread) | CLAUDE.md 「테스트와 기대값은 고치지 않는다」 · CONTRACT D5. 기준점 태그 `baseline`의 기대값과 이 한 줄이 다르다 |
