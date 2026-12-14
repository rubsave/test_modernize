# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 기능과, 「올렸다」고 말할 수 있는 조건, 고쳐도 되는 파일의 목록이다.
- 요청: `notes/request.md` · 지킬 기능 원문: `notes/keep.md` · 문제 목록: `notes/problems.md`(P1~P14, 무엇을 올릴지는 사람이 「고름」 칸에서 고른다) · 규칙: `CLAUDE.md`
- **기대값은 2022 원본(64a1021)이 실제로 낸 출력이다.** 업무 규칙으로 계산한 값이 아니다. `tests/expected/`에 있고 고치지 않는다. 지금 올린 쪽 화면 값을 베끼지 않는다.
- 이 문서는 올리기 전에 쓴 것이다. 올리기 시작한 뒤에는 「원본 기준 값」 · 「변경 범위」를 고치지 않는다. 고칠 일이 생기면 멈추고 사람에게 알린다.

## 1. 목표

| 항목 | 지금(원본) | 목표 |
|---|---|---|
| Wagtail | 2.16.3 | 8.1.x |
| Django | 4.0.10 | 6.0 이상(8.1이 허용하는 6.x) |
| Python | 3.10.22 | 3.12.x |

- 지킬 것은 「2. 유지할 기능」이다. 문제는 `notes/problems.md`의 P1~P14다.
- 원본 환경(`.venv`)은 비교 기준이다. 올리는 작업은 별도 환경에서 한다(「4. 변경 범위」).

## 2. 유지할 기능

원문은 `notes/keep.md`의 줄이다(원본 서버 2022에서 화면으로 확인한 34줄). 줄마다 테스트가 하나 이상 있어야 하고, 테스트가 맞다고 보는 값은 `tests/expected/`의 원본 출력이다. 번호(K1~K9)는 이 문서에서 묶은 것이다.

| 번호 | 유지할 기능 (`notes/request.md`의 말) | keep.md 절 · 줄 수 | 기대값(원본 출력) | 통과 조건 |
|---|---|---|---|---|
| K1 | 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 | 「메뉴」 · 8 | `tests/expected/`(아직 없음) | 줄마다 같은 글자 · 같은 개수. 없는 주소는 404 |
| K2 | 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | 「블로그」 · 7 | 같음 | 글 순서 · 태그 8개 · yeast 3글 · 없는 태그 메시지가 같다 |
| K3 | 빵: 빵마다 원산지와 종류가 보인다 | 「빵」 · 3 | 같음 | 빵 11개 · 순서 · 원산지와 종류가 같다 |
| K4 | 매장: 영업시간과 영업 상태 문구가 보인다 | 「매장」 · 4 | 같음 | 6곳 · 요일별 시간이 같다. 상태 문구는 시각에 따라 바뀌므로(`locations/models.py`의 `is_open`이 서버 시각을 쓴다) 시각을 고정해 견준다(**추측**: 기대값 시각은 기대값 파일에 적혀 있어야 한다) |
| K5 | 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 | 「검색」 · 1 | 같음 | `bread` 결과가 같다(빵 3개 + 블로그 글) |
| K6 | 문의: 문의를 보내면 감사 화면이 뜬다 | 「문의」 · 1 | 같음 | 감사 문구가 같다. 저장된 제출이 보인다 |
| K7 | 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 | 「외부 연동 API」 · 5 | 같음 | `total_count` · 항목 이름 · 값(`?fields=*` 포함)이 같다 |
| K8 | 데이터: DB의 페이지와 이미지가 그대로다 | 「데이터」 · 1 | 아래 「원본 기준 값」 | 페이지 31 · 이미지 37 |
| K9 | 갤러리 · 소개(keep.md에만 있는 줄, 요청의 여덟 가지 밖) | 「갤러리 · 소개」 · 4 | 같음 | 문구 · 그림 이름이 같다 |

## 3. 완료 기준

「올렸다」는 말이 아니라 아래 출력으로 확인한다. 하나라도 빠지면 완료가 아니다.

| 번호 | 기준 | 확인 방법(출력) |
|---|---|---|
| D1 | 목표 판이다 | 올린 환경의 `pip list`(`kituv.py pip list -p <새 환경>`)에 Wagtail 8.1.x · Django 6.x, Python 3.12.x가 보인다 |
| D2 | 설정이 돌아간다 | `manage.py check`가 오류 0건 |
| D3 | 모델과 마이그레이션이 일치한다 | `manage.py makemigrations --check --dry-run`이 「No changes detected」 |
| D4 | 유지할 기능이 그대로다 | `manage.py test`에서 실행한 테스트가 keep.md의 34줄을 모두 덮는다(줄마다 1개 이상). 실패 0 · 오류 0. **0개 실행도 「OK」로 나오므로 실행한 개수를 함께 적는다** |
| D5 | 기대값을 건드리지 않았다 | 기준 커밋부터의 `git diff`에 `tests/expected/`가 없다 |
| D6 | 데이터가 그대로다 | 올린 환경에서 센 페이지 31 · 이미지 37, 아래 「원본 기준 값」과 비교 |
| D7 | API 응답이 그대로다 | 올리기 **전에** 저장한 응답과 올린 뒤 응답을 견준 결과(`/api/v2/pages/` · `?fields=*` 한 쌍) |
| D8 | 고른 문제가 풀렸다 | `notes/problems.md`에서 사람이 고른 P번호의 「완료 상태」를 하나씩 확인한 결과. 고른 P번호는 아직 없다(고름 칸이 모두 ☐) |
| D9 | 범위를 지켰다 | `git diff <기준>`의 바뀐 파일이 「4. 변경 범위」의 고칠 파일 안에만 있다 |
| D10 | 커밋에 올릴 것만 있다 | 커밋 전 `git status --short`에 환경 · DB · 복사본 · 캐시가 없다(「4. 변경 범위」 마지막 표) |

- 화면으로만 확인되는 것(☰ 단추 · 이미지 모양 · 관리자 화면 · 지도)은 「사람이 직접 확인」으로 따로 적는다. 자동 출력이 없으면 완료라고 하지 않는다.
- 문의 확인(K6)과 검색 확인(K5)은 DB에 쓴다(`wagtailsearch_query` · 폼 제출). 실제 DB(`bakerydemodb`)가 아니라 테스트 DB나 복사본에서 한다.

## 원본 기준 값 (올리기 전, 읽기 전용으로 측정 — 2026-12-14)

`bakerydemodb`를 읽기 전용으로 열어 센 값이다. 이 DB는 셋업(09:48) 뒤인 같은 날 17:15에도 바뀌었다. 화면을 열면 쓰기가 일어난다는 뜻이다(**추측**: 어느 화면인지는 확인하지 못했다).

| 항목 | 값 |
|---|---|
| `wagtailcore_page` 행 | 31 |
| `wagtailimages_image` 행 | 37 |
| `wagtailsearch_query` 행 | 4 |
| `wagtailforms_formsubmission` 행 | 2 |
| `django_migrations` 행 | 185 |
| `bakerydemodb` SHA-256 | `d570eabc0796ff8e299f539649e03827f930697882aafbe76c7dc5f89707d2d5` |
| `bakerydemo/media/images` 파일 수 | 56 |
| `bakerydemo/media/original_images` 파일 수 | 39 |

- 데이터 비교는 페이지 · 이미지 수와 본문(화면 글자)으로 한다. 해시는 「실제 DB를 건드리지 않았다」를 확인할 때만 쓴다. 올리면 마이그레이션이 쓰므로 올린 뒤의 DB와는 달라야 정상이다(올린 DB는 복사본이다).

## 4. 변경 범위

경로는 저장소 루트(`bakerydemo/`) 기준이다. `notes/problems.md`는 앱 파일을 `base/models.py`처럼 적었지만 실제 경로는 `bakerydemo/base/models.py`다. 아래는 실제 경로다.

**고칠 파일 — 후보다.** 사람이 `notes/problems.md`의 「고름」 칸을 고르고 `notes/analysis.md`의 바꿀 파일을 확정하기 전에는 확정이 아니다. 고르지 않은 P번호의 파일은 고치지 않는다.

| 문제 | 파일 |
|---|---|
| P1 | `requirements/base.txt` · `requirements.txt`(운영 판 `requirements/production.txt`는 「올리지 않은 줄」이라 사람이 따로 고른 뒤에만) |
| P2 | `runtime.txt` · `Dockerfile` |
| P3 | `bakerydemo/base/models.py` · `bakerydemo/base/blocks.py` · `bakerydemo/blog/models.py` · `bakerydemo/breads/models.py` · `bakerydemo/locations/models.py` · `bakerydemo/api.py` · `bakerydemo/urls.py` · `bakerydemo/search/views.py` · `bakerydemo/base/templatetags/navigation_tags.py` · `bakerydemo/base/management/commands/load_initial_data.py` · `bakerydemo/settings/base.py` · 마이그레이션 8개(`bakerydemo/{base,blog,breads,locations}/migrations/0001_initial.py` · `base/migrations/0002_auto_20170329_0055.py` · `{blog,breads,locations}/migrations/0003_auto_20170329_0055.py`) |
| P4 | 위 `models.py` 네 개 |
| P5 | `bakerydemo/settings/base.py` · `bakerydemo/base/wagtail_hooks.py` |
| P6 · P7 | 새 마이그레이션(`bakerydemo/*/migrations/` 아래 새 파일) · 위 `models.py` |
| P8 | `bakerydemo/search/views.py` |
| P9 · P11 · P12 · P13 · P14 | 분석에서 정한다(코드를 바꾸지 않아도 될 수 있다 — **추측**) |
| P10 | `bakerydemo/templates/` 아래 템플릿(8.1에서 `self`가 사라졌다고 확인된 경우만 — **추측**) |
| 공통 | 올린 환경(새 가상환경)은 파일이 아니라 새로 만든 폴더다. 원본 `.venv`는 고치지 않는다 |

**고치지 않을 파일**

| 파일 | 이유 |
|---|---|
| `tests/expected/**` | 2022 원본이 낸 기대값(CLAUDE.md 「폴더」) |
| `tests/` 안의 기존 테스트 | 테스트가 실패하면 테스트와 기대값은 두고 멈춘다(CLAUDE.md 「공통 규칙」) |
| `bakerydemodb` | 실제 DB. 올림 · 마이그레이션 시험은 복사본에서 한다(`notes/problems.md` P7) |
| `bakerydemo/media/**` | 화면을 열면 렌디션이 쌓이는 곳이지만 올리는 일의 대상이 아니다 |
| `.venv/` | 2022 원본 환경(비교 기준). 올리기는 새 환경에서 한다 |
| `bakerydemo/base/fixtures/**` | fixture 재적재를 하지 않는다(`notes/problems.md` 「올리지 않은 줄」) |
| `bakerydemo/static/**` | jQuery · Bootstrap 등 이 저장소가 들고 있는 파일(올리는 일과 무관) |
| `bakerydemo/settings/production.py` · `requirements/production.txt` | 운영 배포 설정. 사람이 따로 고른 뒤에만 |
| `notes/request.md` · `notes/keep.md` · `notes/problems.md`의 「고름」 칸 | 요청 · 기록 · 사람이 정하는 곳 |
| `harness/CONTRACT.md`의 「2. 유지할 기능」 · 「원본 기준 값」 | 올리기 시작한 뒤에는 고치지 않는다 |
| 저장소 밖(`..\setup\` · `.tools/`) | 셋업 도구 |

**커밋에 끼면 안 되는 것** (커밋은 사람이 한다. 전에 `git status --short`로 본다)

| 파일 | 이유 |
|---|---|
| `.venv*/` · 새 가상환경 폴더 | 설치물. `.gitignore`가 `.venv*/`로 막는다(이름이 `.venv`로 시작할 때만) |
| `bakerydemodb` · 그 복사본 | 실제 DB와 데이터. `.gitignore`는 이름이 정확히 `bakerydemodb`일 때만 막는다 |
| `bakerydemo/media/images/**` · `collect_static/` · `__pycache__` | 생성물(`.gitignore`가 막는다) |
| `.claude/settings.local.json` | 이 PC 규칙(`.gitignore`가 막는다) |

## 5. 하지 말 것

- 기대값(`tests/expected/`) 수정, 테스트를 기대값에 맞춰 고치기
- 원본 `.venv`와 실제 DB(`bakerydemodb`) 바꾸기
- 테스트 값에 맞춘 분기나 상수로 통과시키기
- 커밋 · 태그(사람이 한다)
