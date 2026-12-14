# 지킬 기능 체크리스트 — bakerydemo (올린 뒤에도 그대로여야 한다)

한 줄 = 기능 하나, 「유저가 하는 일 → 보이는 결과」. 원본 서버(2022, 포트 8040)에서 화면으로 확인한 줄만 적었다.
요청(`notes/request.md`)의 「유지할 기능」 여덟 가지가 모두 들어 있다.

## 메뉴
- 홈 `/`을 연다 → 제목 「Welcome to the Wagtail Bakery!」와 「Learn more about Wagtail」 링크가 보인다
- 위 메뉴를 누른다 → Breads · Locations · Blog · Gallery · Contact Us · About 여섯 화면으로 간다(모든 화면에 같은 메뉴)
- 좁은 화면(폭 375px)에서 ☰ 단추를 누른다 → 접혀 있던 메뉴 여섯 줄이 펼쳐진다
- 브라우저 탭 제목이 「Wagtail demo bakery」 뒤에 화면 제목을 붙인다(홈 → 「Wagtail demo bakery Home」)
- 홈이 아닌 화면을 연다 → 위에 빵 부스러기(예: 블로그 → Home › Blog)가 보인다
- 모든 화면 아래에 링크 아이콘 세 개(GitHub · Twitter · wagtail.org)와 「Copyright The Wagtail Bakery, 2019. All rights reserved.」 문구가 보인다
- 홈을 연다 → 「Our most excellent bread」 홍보 구역과 추천 구역 셋(Breads 4개 · Locations 3곳 · Blog 6개)이 보인다
- 없는 주소를 연다 → 404 응답이 온다

## 블로그
- 블로그 `/blog/`를 연다 → 글이 The Great Icelandic Baking Show · Desserts with Benefits · Bread and Circuses · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread · Tracking Wild Yeast 순서로 보인다
- 블로그에서 태그 단추 여덟 개(baking · dessert · fermentation · fire · grain · sandwich · soda · yeast)가 보인다
- 태그 yeast를 누른다(`/blog/tags/yeast/`) → Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda 세 글만 남는다
- 블로그 목록의 글마다 제목 · 소개 · 게시일 · 저자가 보인다(예: The Great Icelandic Baking Show … March 21, 2019 by Lightnin' Hopkins)
- 글 하나를 연다(예: `/blog/icelandic-baking/`) → 제목 · 부제 · 저자 · 게시일 · 본문이 보인다
- 태그 화면 위에 「Viewing all blog posts by yeast」가 보인다
- 없는 태그(`/blog/tags/nothing/`)를 연다 → 블로그 목록으로 돌아가고 「There are no blog posts tagged with "nothing"」 메시지가 보인다

## 빵
- 빵 목록 `/breads/`를 연다 → 빵 11개가 보인다
- 빵 하나를 연다(예: `/breads/bolani/`) → 원산지와 종류가 보인다(Origin Afghanistan · Type Flatbread)
- 빵 목록은 최근 게시 순이다(Bolani · Black bread · Bhakri · Bazin · Bammy · Baguette · Bagel · Arepa · Appam · Anpan · Anadama), 아래에 쪽 번호 「previous 1 next」가 보인다

## 매장
- 매장 목록 `/locations/`를 연다 → 매장 6곳이 보인다
- 매장 하나를 연다(예: `/locations/akranes/`) → 영업 상태 문구(「This location is currently open」 등)와 요일별 영업시간(MON 9 a.m. - 6 p.m. … SUN Closed)과 주소가 보인다
- 매장 목록은 이름순(Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik)이고, 매장마다 「Map」 링크가 있다
- 매장 하나를 연다 → 지도가 들어 있다

## 검색
- `bread`로 검색한다(`/search/?q=bread`) → 「You searched for “bread”」 아래 빵(앞 글자 「Bread」 + Bagel · Black bread)과 블로그 글(Blog post: …) 4개가 나온다
  - 정정(2026-12-14): 처음 「Bread · Bagel Bread · Black bread」로 적은 것은 화면 글자를 잘못 나눈 것이다. 원본의 빵 결과는 Bagel · Black bread 둘이다. Bagel은 원본의 오검색이라 8.1에서는 Black bread 하나만 나온다(`notes/decisions.md`)

## 문의
- 문의 `/contact-us/`에서 제목 · 이름 · 이메일 · 내용을 채워 보낸다 → 「Thanks! We've received your message and will get back to you shortly.」 화면이 뜬다

## 갤러리 · 소개
- 갤러리 `/gallery/`를 연다 → 「Some of our best-baked images, from around the world.」와 그림 목록이 보인다
- 소개 `/about/`를 연다 → 제목 About 화면이 뜬다
- 갤러리 그림마다 이름(Breads 1 · Breads 2 … Yeast · Bedouins)이 붙는다
- 소개 화면에 「Welcome to the Wagtail Demo Site!」로 시작하는 본문이 보인다

## 외부 연동 API
- `/api/v2/pages/`를 연다 → JSON의 `meta.total_count`가 30이고, 항목마다 `id` · `meta`(type · detail_url · html_url · slug · first_published_at · locale) · `title`이 있다
- 첫 항목은 `id` 60 · type `base.HomePage` · slug `home` · title 「Welcome to the Wagtail Bakery!」다
- `/api/v2/images/` → `total_count` 37, `/api/v2/documents/` → `total_count` 0
- `/api/v2/pages/60/`(상세) → 항목 `id` · `meta` · `title`, `/api/v2/pages/?type=blog.BlogPage` → `total_count` 6
- `/sitemap.xml` → 200, 주소 30개

## 데이터
- DB `bakerydemodb`의 페이지 31개 · 이미지 37개가 그대로 있다(셋업 점검 기준)
