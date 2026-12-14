# 기능 중심 테스트 — 올리기 전 기준선 (원본 2022, legacy-start)

- 지키는 것은 「옳은 동작」이 아니라 「지금 동작」이다. 원본의 특이점(버그처럼 보이는 것)도 그대로 지키고 표시만 했다(아래 「원본의 특이점」).
- 기대값은 원본(태그 `legacy-start`의 코드와 `.venv`: Wagtail 2.16.3 · Django 4.0.10 · Python 3.10)이 테스트 DB에서 실제로 낸 출력이다(2026-12-14). 계산한 값이 아니다. `tests/expected/*.json`에 이번에 한 번 썼다. 파일마다 `_source`에 출처를 적었다.
- 테스트 DB에는 원본 서버와 같은 예제 데이터(`bakerydemo/base/fixtures/bakerydemo.json`)를 `load_initial_data`와 같은 순서(기본 사이트 · 기본 페이지 삭제 → `loaddata` → `update_index`)로 넣는다. 실제 DB `bakerydemodb`를 읽기 전용으로 견주니 페이지 31개(id · slug · 제목 · 게시 · 메뉴 표시)와 이미지 37개(id · 제목)가 fixture와 같았다. 실제 DB는 건드리지 않았다(SHA-256이 `harness/CONTRACT.md`의 값과 같다).
- 매장 영업 상태는 시각을 고정해서 본다: 월요일 2026-12-14 10:00과 일요일 2026-12-13 10:00(서버 시각 UTC). `datetime.now()`와 `timezone.now()`를 모두 고정한다(`tests/base.py`).
- 확인은 유저가 보는 글 · 순서 · 링크 · 응답의 이름과 값으로만 한다(`tests/dom.py` · `tests/observe.py`). 쓰는 것은 `<title>` · `<nav aria-label=…>` · `<footer>` · `<main>` · 제목 · 링크 · 글이다. CSS 클래스와 태그 구조는 보지 않는다. wagtail 모듈은 가져오지 않고 `apps.get_model`만 쓴다(올리면서 임포트 경로가 바뀌어도 테스트 쪽은 같다).
- ★ = `notes/problems.md`의 「깨질 수 있는 기능」에 든 기능이다. 아직 사람이 고른 P번호가 없으므로(고름 칸이 모두 ☐) 후보 P번호를 함께 적었다.

## 위치와 이름 규칙

CLAUDE.md에 위치 · 이름 규칙이 없어 `manage.py test`가 저장소 루트에서 바로 찾는 `tests/test_<기능>.py`에 두었다(입력에서 정해 주지 않았다). 테스트 이름은 `test_<keep.md 줄 순서 번호>_<내용>`이고, 테스트 위 주석에 keep.md의 기능 줄을 그대로 적었다.

## 기능 ↔ 테스트 표 (keep.md 34줄 = 테스트 34개)

| # | 기능(keep.md의 말) | 테스트 | ★ (후보 P) | 기대값 출처 | 통과 조건 | ★이면 잡으려는 실수 |
|---|---|---|---|---|---|---|
| 1 | 홈을 연다 → 제목과 「Learn more about Wagtail」 링크 | `test_menu.MenuTests.test_01_home_title_and_learn_more_link` | P10 | menu.json `home` | h1 · 링크 글자와 주소가 같다 | `self`/`page` 변수가 비어 제목이 빠짐 |
| 2 | 위 메뉴 → 여섯 화면 | `test_02_top_menu_same_on_every_screen_and_leads_to_six_screens` | ★ P10 · P9 | menu.json `menu_links` | 12개 화면의 메뉴 글자 · 주소가 같고 여섯 주소가 200 | 메뉴가 비거나 `self`가 사라져 한 화면에서만 빠짐 |
| 3 | 375px ☰ 단추 → 메뉴 여섯 줄 | `test_03_narrow_screen_menu_button_points_at_six_lines` | | menu.json `mobile_menu` | 단추 이름과, 단추가 가리키는 메뉴의 여섯 줄이 같다 | |
| 4 | 탭 제목 | `test_04_browser_tab_title` | ★ P10 | menu.json `tab_titles` | 12개 화면의 탭 제목이 같다 | `self.title`이 비어 제목만 빠짐 |
| 5 | 빵 부스러기 | `test_05_breadcrumbs` | | menu.json `breadcrumbs` | 12개 화면의 글자 · 링크가 같다 | |
| 6 | 바닥글 링크 아이콘 3 · Copyright | `test_06_footer_links_and_copyright` | P9 | menu.json `footer` | 12개 화면의 링크 주소 · 글이 같다 | head · 바닥글 로드 실패 |
| 7 | 홈 홍보 구역 · 추천 구역 셋(4 · 3 · 6) | `test_07_home_promo_and_featured_sections` | P14 | menu.json `home` | 구역 제목 · 항목 제목 · 개수가 같다 | 추천 구역이 빠지거나 개수가 달라짐 |
| 8 | 없는 주소 → 404 | `test_08_unknown_address_is_404` | | menu.json `not_found` | 404 · 「Page not found」 | |
| 9 | 블로그 글 순서 | `test_blog.BlogTests.test_09_post_order` | ★ P11 · P6 | blog.json `index` | 여섯 글 · 순서 · 링크가 같다 | 정렬이 달라짐 |
| 10 | 태그 단추 8개 | `test_10_tag_buttons` | ★ P11 | blog.json `index.tags` | 여덟 이름 · 주소가 같다 | taggit · modelcluster 판 차이로 태그가 빠짐 |
| 11 | yeast → 세 글 | `test_11_tag_yeast_keeps_three_posts` | ★ P11 | blog.json `tag_yeast` | 세 글 · 순서가 같고, 단추 주소로도 같다 | `@route` 정규식이 안 맞아 404 |
| 12 | 목록 항목: 제목 · 소개 · 게시일 · 저자 | `test_12_list_item_title_intro_date_author` | ★ P6 | blog.json `index.posts` | 여섯 항목의 글이 같다 | 저자 · 날짜 형식 변화 |
| 13 | 글 하나: 제목 · 부제 · 저자 · 게시일 · 본문 | `test_13_post_page` | ★ P6 · P10 | blog.json `post_icelandic_baking` | 탭 제목 · h1 · 본문 전체 글이 같다 | StreamField 본문 변환 실패 · 본문 일부 유실 |
| 14 | 「Viewing all blog posts by yeast」 | `test_14_tag_page_heading` | ★ P11 | blog.json `tag_yeast` | 문구 · h1 · 단추 줄이 같다 | |
| 15 | 없는 태그 → 목록 + 메시지 | `test_15_unknown_tag_redirects_with_message` | ★ P11 | blog.json `tag_nothing` | 302 → `/blog/`, 메시지가 같다 | 메시지 프레임워크 · 리다이렉트 변화 |
| 16 | 빵 11개 | `test_breads.BreadTests.test_16_eleven_breads` | | breads.json `index` | 열한 개 항목이 같다 | |
| 17 | 빵 원산지 · 종류 | `test_17_origin_and_type` | ★ P4 · P6 | breads.json `details` | 열한 빵 모두 원산지 · 종류가 같다 | `ParentalManyToManyField` · 관계 변환 |
| 18 | 최근 게시 순 + 쪽 번호 | `test_18_order_and_pagination` | | breads.json `index` | 순서 · 「previous 1 (current) next」가 같다 | |
| 19 | 매장 6곳 | `test_locations.LocationTests.test_19_six_locations` | | locations.json `index` | 주소 여섯 개가 같다 | |
| 20 | 영업 상태 · 요일별 시간 · 주소 | `test_20_status_hours_address` | ★ P6 · P10 | locations.json `details` · `status_text` | 여섯 곳 × 두 시각에서 상태 문구 · 시간 · 주소가 같다 | 시각 처리 변화(시간대) · 영업시간 관계 유실 |
| 21 | 이름순 · 「Map」 링크 | `test_21_order_and_map_links` | | locations.json `index` | 여섯 이름 순서 · Map 링크 주소가 같다 | |
| 22 | 지도가 들어 있다 | `test_22_map_on_location_page` | | locations.json `details` | 지도 스크립트 · 중심 좌표 · 지도 칸이 같다 | |
| 23 | `bread` 검색 | `test_search.SearchTests.test_23_search_bread` | ★ P8 | search.json `bread` | 문구 · 결과가 같다(올린 뒤: 다섯 줄. Bagel 줄은 8.1에서 뺌, `notes/decisions.md`) | `Query` 임포트로 500 · 검색 백엔드가 결과를 바꿈 |
| 24 | 문의 보내기 → 감사 화면 | `test_contact.ContactTests.test_24_send_message_shows_thanks` | ★ P12 | contact.json | 입력 칸 · 감사 문구 · 저장된 제출 · 알림 메일이 같다 | 폼 저장 형식 변화(JSON) · 감사 화면 빠짐 |
| 25 | 갤러리 소개 문구 · 그림 목록 | `test_gallery_about.GalleryAboutTests.test_25_gallery_intro_and_images` | P14 | gallery_about.json `gallery` | 소개 문구 · 그림 11개가 같다 | 이미지 렌디션 실패 |
| 26 | 소개 → 제목 About | `test_26_about_title` | | gallery_about.json `about` | h1 · 탭 제목이 같다 | |
| 27 | 갤러리 그림 이름 | `test_27_gallery_image_names` | P14 | gallery_about.json `gallery` | 열한 이름 · 순서가 같다 | |
| 28 | 소개 본문 | `test_28_about_body` | ★ P6 | gallery_about.json `about` | 본문 전체 글이 같다 | StreamField 변환 |
| 29 | `/api/v2/pages/` total 30 · 항목 이름과 값 | `test_api.ApiTests.test_29_pages_listing` | ★ P13 | api.json `pages` · `pages_fields_all` | 기본 · `?fields=*` 둘 다 20개 항목의 이름과 값이 같다 | 응답 값 변화(주소 · 시각 · 로케일) · 필드 이름 변화 |
| 30 | 첫 항목 id 60 … | `test_30_first_item` | ★ P13 | api.json `pages.items[0]` | id · type · slug · title이 같다 | 정렬 변화 |
| 31 | images 37 · documents 0 | `test_31_images_and_documents_counts` | ★ P13 · P14 | api.json `images` · `documents` | 개수 · 첫 쪽 id · 처음 두 항목이 같다 | 이미지 API 값 변화 |
| 32 | 상세 · `type=blog.BlogPage` 6 | `test_32_detail_and_type_filter` | ★ P13 | api.json `detail_60` · `blog_type` | 상세 전체 · 목록 개수 · 첫 항목이 같다 | 상세 meta 필드 변화 |
| 33 | sitemap 200 · 주소 30 | `test_33_sitemap` | | api.json `sitemap` | 주소 30개가 같다 | 8.1은 모든 로케일이 들어가 개수가 늘 수 있다 |
| 34 | 페이지 31 · 이미지 37 | `test_data.DataTests.test_34_page_and_image_counts` | ★ P7 | data.json | 페이지 31 · 이미지 37 | 마이그레이션 중 데이터 유실 |

테스트가 없는 기능: 없다. 다만 화면으로만 확인되는 것(375px에서 ☰ 단추가 실제로 펼쳐지는 동작 · 지도가 그려지는 모양 · 이미지가 눈으로 같은지)은 자동 테스트가 없다 — 사람이 직접 확인한다(CONTRACT 「완료 기준」 아래 줄).

## 완료 상태(P번호별) 중 화면 · API · 저장된 수로 보이는 것과 테스트

| P | 완료 상태 | 보는 테스트 |
|---|---|---|
| P6 · P7 | 본문 · 같은 순서의 글 · 페이지 31 · 이미지 37 | 9 · 12 · 13 · 28 · 34 |
| P8 | `bread` 검색이 같은 결과 | 23 |
| P10 | 메뉴 · 제목이 올리기 전과 같다 | 1 · 2 · 4 · 13 · 20 |
| P11 | 태그 단추 8개 · 태그를 누르면 그 글만 | 10 · 11 · 14 · 15 |
| P12 | 감사 화면 · 제출 저장 | 24 |
| P13 | `/api/v2/pages/` 항목 이름과 값 | 29 · 30 · 32 |
| P14 | 이미지 목록 · 그림 11개 | 25 · 27 (이미지가 눈으로 같은지는 사람이 본다) |
| P1~P5 · P9 | 서버가 뜬다 · 임포트 | 모든 테스트가 돌려면 앱이 떠야 하므로 간접으로만 본다 |

## 실행 (원본 환경 `.venv`, `manage.py test`)

```
Found 34 test(s).
System check identified no issues (0 silenced).
Ran 34 tests in 24.642s
OK
```

실행한 테스트는 34개다(0개가 아니다).

## 올린 뒤 실행 (`.venv312`: Python 3.12.16 · Wagtail 8.1.1 · Django 6.1.4, 2026-12-14)

```
Found 34 test(s).
System check identified no issues (0 silenced).
Ran 34 tests in 6.709s
OK
```

원본(`.venv`)과 다른 점은 둘뿐이다. 둘 다 `notes/decisions.md`에 적었다.
- 예제 데이터 fixture를 8.1 형식으로 바꿨다(모델 이름 · 필드 형식만, 내용은 그대로).
- 「bread」 검색에서 Bagel이 빠진다(원본의 오검색을 8.1이 바로잡음). `tests/expected/search.json` 한 줄과 `tests/test_search.py`의 빵 결과 수(2 → 1)가 바뀌었다.
나머지 기대값 33개 영역은 원본 출력 그대로 통과한다.

## 비교표 (원본 기대값 ↔ 지금 코드) — 올리기 전 기준선

지금 코드는 `legacy-start`와 같다(`git diff legacy-start`에 앱 코드 · requirements가 없다). 그래서 이 표는 기준선이 서는지를 보여 준다.

| 영역 | 원본 기대값 | 지금 코드가 낸 값 | 같은지 | 뜻 |
|---|---|---|---|---|
| 메뉴 · 틀 | menu.json | 테스트 1~8 통과 | 같다 | 기준선 성립 |
| 블로그 | blog.json | 테스트 9~15 통과 | 같다 | 기준선 성립 |
| 빵 | breads.json | 테스트 16~18 통과 | 같다 | 기준선 성립 |
| 매장 | locations.json(시각 2개 고정) | 테스트 19~22 통과 | 같다 | 시각 고정이 먹는다(일요일 10시에 Vik만 열림) |
| 검색 | search.json | 테스트 23 통과 | 같다 | 기준선 성립 |
| 문의 | contact.json | 테스트 24 통과 | 같다 | 기준선 성립 |
| 갤러리 · 소개 | gallery_about.json | 테스트 25~28 통과 | 같다 | 기준선 성립 |
| API | api.json | 테스트 29~33 통과 | 같다 | 기준선 성립 |
| 데이터 | data.json(31 · 37) | 테스트 34 통과 | 같다 | 실제 DB 숫자(31 · 37)와도 같다 |

## 원본의 특이점 (그대로 지킨다 — 고치지 않는다)

| 특이점 | 어디서 | 지키는 테스트 |
|---|---|---|
| 태그 단추 주소 끝에 `/`가 없다(`/blog/tags/yeast`) | blog.json | 10 · 11 |
| 태그 화면의 h1이 빈 글자이고 태그 단추 줄이 없다 | blog.json | 14 |
| 태그 화면 · 검색 화면에는 탭 제목에 화면 제목이 붙지 않고 빵 부스러기도 없다 | menu.json | 4 · 5 |
| 블로그 목록의 탭 제목이 SEO 제목(「Wagtail Bakeries Blog」)이다 | menu.json | 4 |
| 빵 목록이 「최근 게시 순」이지만 이름 역순이다. 쪽 번호에 보조 글자 「(current)」 | breads.json | 18 |
| 매장 이름과 주소(slug)가 다르다(Hof → `/locations/new-york/`, Selfoss → `/locations/wellington/`, Vik → `/locations/london/`) | locations.json | 21 |
| Reykjavik · Selfoss의 「Map」 링크 주소에 공백이 들어 있다 | locations.json | 21 |
| 영업 상태가 서버 시각(시간대 없음)으로 정해진다 | locations.json | 20 |
| API 주소의 호스트가 요청 호스트가 아니라 사이트 설정(127.0.0.1:8000)이다. 목록은 20개씩 | api.json | 29 |

## 사람이 판단할 것

1. **(해결됨 — decisions.md)** **keep.md 검색 줄과 원본 출력이 말이 다르다.** keep.md: 「빵(Bread · Bagel Bread · Black bread)과 블로그 글」. 원본 출력: 빵 둘(「Bread Bagel」 · 「Bread Black bread」 = 앞 글자 Bread + 링크 Bagel · Black bread)과 블로그 글 넷(Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread). 기대값은 원본 출력을 썼다. keep.md의 줄을 고칠지 정해 주세요.
2. **keep.md에 없는 기능(problems.md의 「깨질 수 있는 기능」에는 있다).** 기대값이 없어 테스트를 만들지 않았다.
   - 빵 본문 · 매장 본문 · 홈 본문(StreamField, P6): keep.md에는 블로그 글 본문(13)과 소개 본문(28)만 있다.
   - 이미지가 모두 뜨는지(깨진 이미지 0, P14): 갤러리 `<img>` 개수까지만 본다. 이미지 주소를 실제로 열지는 않는다.
   - 매장 검색(request.md 「맞는 글 · 빵 · 매장」): keep.md에는 `bread` 한 줄뿐이다.
   - 검색어 기록(`wagtailsearch_query`, P8) · 관리자 화면(P4 · P5 · P12의 「Forms」).
3. **갤러리 그림 이름 줄은 생략 표기다**(「Breads 1 … Yeast · Bedouins」). 원본은 뒤에 Ølandshvedebrød · Soda Bread · Sandwich Bread가 더 있어 11개다. 기대값은 열한 개 전부다.
4. **테스트를 돌리면 `bakerydemo/media/images/`에 이미지 렌디션 파일이 쌓인다**(56개 → 641개, git이 무시한다). 실제 DB는 그대로다. 지워도 화면을 열면 다시 생긴다. 지우거나 다른 폴더로 돌릴지 정해 주세요.
5. **`.claude/settings.json`이 내가 건드리지 않은 채 바뀌어 있었다**(`tests/expected/` 쓰기가 deny → ask). 이번 기대값 쓰기에 쓰인 것으로 보이며, 끝났으니 다시 deny로 돌릴지 정해 주세요(`.claude/`는 묻고 고치는 곳이라 내가 고치지 않았다).
