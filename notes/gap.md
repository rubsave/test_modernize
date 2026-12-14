# 차이 분석 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로

> 출처: 2부 차이 분석 프롬프트(부록 31)에 대한 Claude의 답을 그대로 옮겼다. 분석할 때는 notes/keep.md가 아직 없어 request.md의 8줄을 기준으로 했다.

**요약:** 지금 상태로는 설치 단계에서 막힙니다. `requirements/base.txt`의 고정 범위 4개가 Wagtail 8.1 · Django 6과 충돌합니다. 설치를 통과해도 코드에서 막힙니다. 임포트 경로, 패널 클래스, `modeladmin`, `Query`, `StreamField` 데이터 형식이 8.1에서 없거나 바뀐 것들입니다. 아무것도 고치거나 설치하지 않았습니다.

## 먼저 알아 둘 것
- **`notes/keep.md`는 없습니다.** `notes/request.md`의 「유지할 기능」 8줄을 체크리스트로 썼습니다.
- **Wagtail 8.1은 실제로 있습니다.** 2026-11-02에 출시됐고(PyPI 최신은 8.1.1), LTS가 아닙니다. 보안 지원은 2027-05-04까지입니다. 현재 LTS는 7.4이고 2027-11-02까지 지원됩니다(위키 · 지원 표 기준).
- **Python 3.12는 8.1이 지원합니다**(3.11~3.15). 지금 `.venv`는 3.10.22라서, Django 6이 요구하는 3.12 이상으로 먼저 올려야 합니다.
- **설치된 판**(`kituv.py pip list`)은 Wagtail 2.16.3 · Django 4.0.10 · modelcluster 5.3 · taggit 2.1.0 · DRF 3.15.1 · django-filter 21.1 · willow 1.4.1 · draftjs-exporter 2.1.7 · beautifulsoup4 4.9.3 · treebeard 4.7.1입니다.
- **공식 문서 권고:** 「업그레이드는 기능 릴리스 하나씩」, 「Django · Python은 Wagtail과 별도 단계로」. 2.16에서 8.1까지 건너뛰는 것이니 중간 단계가 필요합니다. 아래 표는 서브에이전트 4명이 읽어 온 문서 근거와 제가 직접 읽은 코드 · DB를 합쳤습니다.

## 막는 것과 깨질 위험

근거 약어: **지원표** = Upgrading Wagtail의 지원 표, **8.1** · **8.0** · **7.x** · **6.0** · **5.0** · **3.0** = 해당 릴리스 노트, **PyPI** = 패키지 메타데이터. 파일 경로는 `bakerydemo/` 아래입니다.

### 패키지
| 구분 | 항목 | 판정 | 근거 |
|---|---|---|---|
| 🚫 막음 | `Django>=4.0,<4.1` | 8.1은 Django>=5.2를 요구하고 지원표는 5.2 · 6.0 · 6.1입니다. 고정 범위와 겹치지 않아 설치가 안 됩니다. | `requirements/base.txt:1`, 8.1의 `requires_dist` |
| 🚫 막음 | `wagtail>=2.16,<2.17` | 8.1로 바꿔야 합니다. 한 번에 건너뛰지 말라는 권고가 있습니다. | 같은 파일 · upgrading 문서 |
| 🚫 막음 | `django-debug-toolbar>=3.2,<4` | 3.x는 Django 4.0까지만 표기돼 있습니다. 최신 9.0.0은 django>=5.2입니다. 게다가 `INSTALLED_APPS` · `MIDDLEWARE` · `urls.py`에 무조건 들어 있어, 빠지면 `import debug_toolbar`에서 죽습니다. | PyPI, `settings/base.py`, `urls.py:6` |
| 🚫 막음 | `wagtailfontawesome>=1.1.3,<1.2` | 상한을 올려야 합니다(최신 1.2.1). 8.1이 이 패키지와 동작하는지는 메타데이터로 못 가렸습니다. | PyPI · 추측 |
| 🚫 막음 | 8.1이 요구하는 범위 | 설치된 modelcluster 5.3은 `>=6.5`, DRF 3.15.1은 `>=3.18.0`, django-filter 21.1은 `>=23.3`, willow 1.4.1은 `>=1.11`, draftjs-exporter 2.1.7은 `>=7.3.0`, bs4 4.9.3은 `>=4.13.3`, treebeard 4.7.1은 `>=4.8`, taggit 2.1.0은 `>=5.0`을 요구합니다. 새로 들어오는 것은 django-permissionedforms · django-ninja · pydantic · laces · django-tasks · modelsearch · swapper입니다. | 8.1 `requires_dist` vs 설치 목록 |
| 🚫 막음 | Python 3.10.22 | 8.1은 `>=3.11`이고, Django 6은 3.12 이상입니다. | 8.1 · `app/requirements.txt` 주석 |
| ⚠ 위험 | `wagtail.contrib.modeladmin`(`INSTALLED_APPS`, `base/wagtail_hooks.py`) | 6.0에서 앱이 제거됐습니다. 외부 `wagtail-modeladmin`(2.5.0, Wagtail>=7.0)을 설치하고 앱 이름을 바꾸거나, 스니펫 viewset으로 옮겨야 합니다. | 6.0 · PyPI |
| ⚠ 위험 | 운영용 `requirements/production.txt` 고정판 | `elasticsearch==5.5.3`(ES 5 백엔드는 6.0에서 제거), `whitenoise<5.1`(Django 3.0까지 표기), `django-storages<1.9`, `django_cache_url==2.0.0`(Django 6 · Python 3.12 표기는 최신 3.4.6에만), `django-redis==5.2.0`(최신 7.0.0은 Django<7·>=5.2), `dj-database-url==0.4.1`, `boto3==1.9.189`, `google-cloud-storage==1.20.0`, `botocore<1.13`, `aws-requests-auth==0.4.0`. 모두 Python 3.12나 Django 6 표기가 없습니다(추측: 실제로는 설치해 봐야 압니다). | PyPI 메타데이터 |
| ⚠ 보안 | `uwsgi>=2.0.17,<2.1` | 이 범위는 CVE-2023-27522(2.0.22 미만)에 걸린다고 PyPI가 표시합니다. | PyPI `vulnerabilities` |
| ⚠ 기타 | `Dockerfile`(`python:3.9-slim`), `runtime.txt`(python-3.10.2) | Python 3.12 이상으로 바꿔야 합니다. | `Dockerfile:1`, `runtime.txt` |

### 코드
| 구분 | 항목 | 판정 | 근거 |
|---|---|---|---|
| 🚫 막음 | `wagtail.core` 임포트 전부(`models.py`, `blocks.py`, `api.py`, `urls.py`, `search/views.py`, `load_initial_data.py`, `navigation_tags.py`, 마이그레이션 8개) | 3.0에서 `wagtail.core`가 `wagtail`로 이동했고 5.0에서 제거됐습니다. 열려 있는 폴더에 임포트가 수십 곳 있어 전부 `ImportError`가 됩니다. | 3.0 · 5.0 |
| 🚫 막음 | `INSTALLED_APPS`의 `'wagtail.core'`와 `wagtail.contrib.search_promotions`, `wagtail.contrib.modeladmin` 순서 | `'wagtail'`로 바꿔야 한다고 알고 있습니다. 이동 문서는 읽었지만 이 설정 줄의 원문은 못 봤습니다(추측). | `settings/base.py` |
| 🚫 막음 | `wagtail.admin.edit_handlers` + `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` · `PageChooserPanel`(`base/models.py`, `blog`, `breads`, `locations`) | `edit_handlers`는 `panels`로 바뀌었고, 특수 패널 클래스는 5.0에서 제거돼 `FieldPanel`을 써야 합니다. | 3.0 · 5.0 |
| 🚫 막음 | `wagtail.search.models.Query`(`search/views.py:6`) | 5.0에서 `wagtail.contrib.search_promotions.models`로 이동했습니다. `Query.get(...).add_hit()`가 검색 화면의 마지막 줄이라 검색이 500이 됩니다. | 5.0 |
| 🚫 막음 | `StreamField(...)` 정의에 `use_json_field`가 없음 | 5.0에서 필수였다가 6.0에서 무효가 됩니다. 아래 데이터 표의 변환 문제와 한 묶음입니다. | 3.0 · 5.0 · 6.0 |
| ⚠ 위험 | `modeladmin_register`와 `ModelAdminGroup`(`base/wagtail_hooks.py`) | 위 패키지 행과 같은 원인입니다. 관리자 화면 기능이고 사용자 화면은 아닙니다. | 6.0 |
| ⚠ 위험 | `serve_preview`를 `BlogIndexPage`에서 직접 정의 | 4.0에서 `serve`와 분리됐습니다. 미리보기만 영향을 받습니다. | 4.0 |
| ⚠ 위험 | `wagtail.contrib.routable_page`의 `@route(r'^tags/...')`(블로그 태그 화면) | 4.0은 `route`를 `re_path`로 처리하고 당장 제거하지 않는다고 합니다. 현재 정규식 경로가 그대로 되는지는 실행해 봐야 압니다(추측). | 4.0 |
| ⚠ 위험 | `settings/production.py`의 `STATICFILES_STORAGE`와 `DEFAULT_FILE_STORAGE` | Django 5.1에서 제거된 설정으로 알고 있습니다(Django 릴리스 노트는 못 읽음, 추측). 무시되면 정적 · 미디어 저장소가 기본값으로 돌아갑니다. | `production.py` |
| ⚠ 위험 | `USE_L10N = True` | Django 5.0에서 제거됐다고 알고 있습니다(추측). 설정만 지우면 됩니다. | `settings/base.py` |
| ⚠ 위험 | `elasticsearch5` 백엔드 + `WAGTAILSEARCH_BACKENDS`의 `INDEX` 옵션 | 백엔드 5 · 6은 6.0에서 제거, `INDEX`는 8.0에서 `INDEX_PREFIX`로 바뀌었습니다. 운영에서 ES 환경 변수를 켜는 경우에만 해당합니다. | 6.0 · 8.0 · `production.py` |
| ⚠ 위험 | `is_open()`이 `datetime.now()`(시간대 없는 값)와 `strftime('%a')`를 씀 | `TIME_ZONE='UTC'`라서 서버 시각 기준으로 동작합니다. 올리는 것과 무관하지만, 「영업 상태 문구」 테스트가 현재 시각에 따라 달라질 수 있습니다. | `locations/models.py:185` |
| ℹ 위험 낮음 | `api.py`(`PagesAPIViewSet` 등 v2) | 8.1에서는 그대로 동작합니다. 8.2부터 deprecation 경고, 9.0에서 제거됩니다. | 8.1 |
| ℹ 위험 낮음 | `construct_wagtail_userbar` · `register_*_buttons` 훅 | 이 프로젝트에는 정의가 없어 영향이 없습니다. | grep |

### 템플릿
| 구분 | 항목 | 판정 | 근거 |
|---|---|---|---|
| ⚠ 위험 | `self` 변수(`base.html:7,12`, `includes/head.html`, `gallery_page`, `blog_page`, `location_page`, 블록 템플릿들) | 읽은 릴리스 노트 어디에도 「`self` 제거」는 없었습니다. 8.1에서도 컨텍스트에 있는지는 확인하지 못했습니다(추측). 사라지면 제목, 헤더, 메뉴, 이미지가 모두 비어 보입니다. | 템플릿 grep · 릴리스 노트 부재 |
| ⚠ 위험 | `{% image ... fill-WxH %}`(홈 · 블로그 · 빵 · 매장 · 갤러리) | 문법은 유지됩니다. 다만 8.0은 AVIF · WebP를 PNG로 바꾸지 않게 됐고, 7.3은 JPEG 기본 품질을 85에서 76으로 낮췄습니다. 새로 만드는 이미지 크기 · 형식이 달라질 수 있습니다. | 8.0 · 7.3 |
| ⚠ 위험 | `{% wagtailuserbar %}`(`base.html:8`) | 8.0에서 userbar 내부 구조가 바뀌었습니다. 이 프로젝트에는 커스텀 항목이 없어서 영향이 작다고 봅니다(추측). | 8.0 · 7.3 |
| ⚠ 위험 | `{% load wagtailfontawesome %}`(`includes/head.html:30`) | 패키지가 8.1을 지원하는지 모릅니다(위 패키지 행). 빠지면 head가 통째로 깨집니다. | `head.html` |
| ℹ | `{% pageurl %}` · `richtext` · `{% load wagtailcore_tags %}` | 읽은 릴리스 노트에서 변경 항목이 없었습니다. | 6.4 · 8.1 |

### 프런트
| 구분 | 항목 | 판정 | 근거 |
|---|---|---|---|
| ✅ 낮음 | jQuery 1.12.4 · Bootstrap 3.3.7 · html5shiv · respond(`static/js/`) | 이 프로젝트가 직접 들고 있는 파일입니다. 그래서 메뉴 「☰」 단추는 Wagtail 업그레이드와 무관하게 동작합니다. 다만 오래된 라이브러리입니다. | `base.html:42-43` |
| ⚠ 위험 | Google Maps 스크립트와 키(`location_page.html:109`, `settings/base.py`) | 외부 서비스에 의존합니다. 데모 키가 코드에 박혀 있습니다. 업그레이드와 직접 관계는 없지만 매장 화면 검증 때 같이 봐야 합니다. | 해당 파일 |
| ℹ | 관리자 쪽 JS · CSS 변경(jQuery 제거, Stimulus, 아이콘 폰트 제거) | 사용자 화면이 아니라 관리자 화면 영향입니다. 이 프로젝트는 커스텀 관리자 JS가 없습니다. | 5.0 · 6.0 · 8.1 |

### 데이터
| 구분 | 항목 | 판정 | 근거 |
|---|---|---|---|
| 🚫 막음 | `StreamField` 본문이 **텍스트 JSON**으로 저장돼 있음(`blog_blogpage.body`가 `[{"type": "paragraph_block", ...`로 시작) | 3.0에서 `use_json_field=True`를 붙이고 마이그레이션을 만들어 변환하라고 했고, 5.0에서 필수, 5.0 이전 TextField 형식은 5.0 때 변환돼 있어야 한다고 6.0이 못 박았습니다. 한 번에 건너뛰면 데이터 변환이 빠집니다. | DB 읽기 · 3.0 · 5.0 · 6.0 |
| 🚫 막음 | `wagtailcore`가 마이그레이션 68개, 마지막이 `0066_collection_management_permissions`(2.16 시점) | 8.1까지 가려면 중간 마이그레이션 수십 개가 순서대로 돌아야 합니다. 3.0은 `PageRevision.content_json`을 `content`(JSON)로, 4.0은 `PageRevision`을 `Revision`으로 바꿉니다. 페이지 31개와 이미지 37개 데이터가 이 변환을 모두 거칩니다. | DB `django_migrations` · 3.0 · 4.0 |
| ⚠ 위험 | 4.1 이후 `./manage.py rebuild_references_index` 필요 | 이미지 · 문서 사용 횟수가 틀어집니다. | 4.1 |
| ⚠ 위험 | 7.3 이후 `wagtailcore 0097` 로그 테이블 인덱스 | 큰 사이트는 느립니다. 이 DB는 작아서 영향이 작다고 봅니다(추측). | 7.3 |
| ⚠ 위험 | 8.0 이후 `fixtures` | 번역 모델 fixture는 `locale_id`를 명시해야 합니다. `base/fixtures/bakerydemo.json`을 다시 쓸 때만 해당합니다. | 7.3 · 8.0 |
| ⚠ 위험 | `wagtailsearch_query` 4행(검색어 기록) | `Query`가 이동한 5.0 이후 테이블이 그대로 이어지는지 확인이 필요합니다. 데이터 이동 명령 `copy_daily_hits_from_wagtailsearch`가 문서에 있습니다. | DB · 5.0 |
| ⚠ 위험 | 8.1 사이트맵 | `WAGTAIL_I18N_ENABLED=True`라서 모든 로케일 페이지가 사이트맵에 들어갑니다. `sitemap.xml`을 쓰는 곳이 있으면 항목이 늘어납니다. | 8.1 · `settings/base.py` |
| ⚠ 위험 | 8.1 리다이렉트 자동 생성 | 라이브 페이지 이동 · 이름 변경에만 자동 생성됩니다(초안 제외). 이전 동작은 `WAGTAILREDIRECTS_AUTO_CREATE = 'always'`로 되돌립니다. | 8.1 |
| ✅ | 폼 빌더 `clean_name` | `base/0005_formfield_clean_name` 마이그레이션이 이미 적용돼 있어 3.0의 선행 조건(2.10~2.16에서 마이그레이션 실행)을 만족합니다. | DB · 3.0 |

## 내 체크리스트(`notes/request.md`)의 기능별 위험
| 기능 | 위험 | 무엇이 영향을 주나 |
|---|---|---|
| 메뉴 · ☰ 단추 | 중간 | `top_menu` 태그 · 헤더가 `self`에 의존합니다. ☰ 단추 자체는 자체 jQuery · Bootstrap이라 안전합니다. |
| 블로그 순서 · 태그 | **높음** | `BlogIndexPage`의 `@route` 정규식, `modelcluster.taggit`과 taggit 2.1.0 → 5.0 이상(`tags.set` 인자 변경 등), 본문 StreamField 변환 |
| 빵 원산지 · 종류 | 중간 | `ParentalManyToManyField`(modelcluster 6.5), `StreamField` 변환. 템플릿(`bread_page.html`)에 `origin` · `bread_type`이 바로 나옵니다. |
| 매장 영업시간 · 상태 | 중간 | `is_open()`이 서버 시각(UTC)에 의존해 올리는 것과 무관하게 시각마다 달라집니다. 테스트에서 시각을 고정해야 합니다. |
| 검색 | **높음** | `Query` 이동(500 확정), `index.SearchField`와 DB 검색 백엔드가 7.2부터 `django-modelsearch`로 이동(대부분 설정 변경 불필요라고 하나 이 프로젝트의 `.live().search()`가 그대로인지는 실행해 봐야 압니다, 추측) |
| 문의 | 중간 | `AbstractEmailForm` · `AbstractFormField`(3.0은 폼 데이터가 JSON으로 변환됨), `thank_you_text`의 `richtext`. 감사 화면 템플릿은 `pageurl`을 씁니다. |
| 외부 연동 API `/api/v2/pages/` | **높음(값)** | 8.1에서 v2 자체는 유지됩니다. 하지만 항목 이름은 같아도 **값**이 바뀔 수 있습니다. 본문 StreamField 직렬화(JSON 저장 이후), 이미지 렌디션 URL, `meta` 필드가 대상입니다. 문서에는 응답 필드 이름이 바뀐다는 말이 없었지만 값 비교는 못 해 봤습니다(추측). 8.2부터 경고, 9.0에서 제거 예고가 있어 계획이 필요합니다. |
| 데이터(페이지 · 이미지) | **높음** | 위 데이터 표의 마이그레이션 변환, 이미지 렌디션 재생성, `rebuild_references_index` |

## 사람이 판단할 것
1. **목표 버전이 8.1로 맞는지.** 8.1은 LTS가 아니고, 7.4 LTS가 더 오래(2027-11-02까지) 지원됩니다. 8.1(또는 이후 8.3 LTS 예정)을 고집하는 이유가 있으면 알려 주세요.
2. **업그레이드 순서.** 문서 권고대로 기능 릴리스를 하나씩 올릴지, 사이트를 다시 만들고 데이터를 옮길지 정해야 합니다. 제 의견은 2.16 → 3.0 → 4.0 → 4.1 → 5.0 → 5.2 → 6.0 → … 순서로, 단계마다 `/api/v2/pages/` 응답을 저장해 두고 비교하는 것입니다.
3. **modeladmin 대체 방식.** 외부 `wagtail-modeladmin`을 쓸지, 스니펫 viewset으로 옮길지 정해 주세요. 사용자 화면은 아니지만 관리자 메뉴 구성이 달라집니다.
4. **`/api/v2/` 이후 계획.** 8.2부터 경고가 나오고 9.0에서 제거됩니다. v3로 옮길지, 별도 패키지로 유지할지 정해야 합니다.

## 직접 확인하지 못한 것(추측)
- 이 표의 판정은 소스 읽기, 설치 목록, DB 읽기 전용 조회, 문서 · PyPI 메타데이터로 낸 것입니다. 실제로 설치하거나 서버를 띄워 보지 않았습니다.
- 서브에이전트가 읽지 못한 페이지: 4.2 · 5.1 · 6.1 · 6.3 · 7.4 · 8.2 릴리스 노트와 Django 4.1~6.0 릴리스 노트입니다. 그래서 Django 쪽 제거 항목(`USE_L10N` · `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`)은 제 지식 기반 추측입니다.
- 위 서브에이전트들의 보고는 모델 출력이라, 숫자와 인용은 제가 모두 재검증하지는 못했습니다.
- 다른 설정(`wagtail.contrib.search_promotions`의 DB 테이블 이동, 템플릿 `self`)은 실행해 봐야 확정됩니다.