# 문제 기록(초안) — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

> 상태: **초안**. 무엇을 올릴지는 사람이 고른다(아래 「고를 곳」 표의 체크 칸).
> 코드는 고치지 않았고 설치도 하지 않았다. 이 파일만 썼다.

## 출처와 한계
- 차이 분석은 `notes/gap.md`(이 초안을 쓸 때는 아직 파일로 저장하기 전이라, 같은 내용을 대화의 표에서 읽었다).
- 지킬 기능은 `notes/keep.md`의 줄이다(원본 서버 2022에서 화면으로 확인한 줄). 근거가 「추측」인 줄은 그렇게 적었다.
- 설치한 판(`py -3.12 ..\setup\kituv.py pip list -p .venv`): Wagtail 2.16.3 · Django 4.0.10 · modelcluster 5.3 · taggit 2.1.0 · DRF 3.15.1 · django-filter 21.1 · willow 1.4.1 · draftjs-exporter 2.1.7 · beautifulsoup4 4.9.3 · treebeard 4.7.1 · Python 3.10.22.
- 근거 약어: **지원표** = Upgrading Wagtail의 지원 표, **8.1 · 8.0 · 7.x · 6.0 · 5.0 · 4.0 · 3.0** = 해당 릴리스 노트, **PyPI** = 패키지 메타데이터. 파일 경로는 저장소 루트(`bakerydemo/`) 기준이다.
- 아래 「확인 방법」은 사람이 직접 해 보는 것이다. 이 초안을 쓰면서 실행한 것은 없다.

## 고를 곳
| 고름 | 번호 | 문제 | 막는가 | 깨질 수 있는 기능(keep.md) |
|---|---|---|---|---|
| ☐ | P1 | 고정한 패키지 범위가 8.1 · Django 6과 겹치지 않는다 | 막음 | 전부 |
| ☐ | P2 | Python이 3.10(도커는 3.9)이다 | 막음 | 전부 |
| ☐ | P3 | `wagtail.core` 임포트와 앱 이름이 5.0에서 사라졌다 | 막음 | 전부 |
| ☐ | P4 | 패널 임포트와 특수 패널 클래스가 사라졌다 | 막음 | 전부 |
| ☐ | P5 | `modeladmin` 앱이 6.0에서 제거됐다 | 막음 | 전부(서버가 안 뜸) |
| ☐ | P6 | `StreamField` 본문 저장 형식을 바꿔야 한다 | 막음 | 블로그 · 빵 · 매장 · 홈 본문, 데이터 |
| ☐ | P7 | 2.16에서 8.1까지 마이그레이션 수십 개를 순서대로 거쳐야 한다 | 막음 | 데이터(페이지 31 · 이미지 37) |
| ☐ | P8 | 검색 화면이 쓰는 `Query`가 이동했다 | 깨뜨림 | 검색 |
| ☐ | P9 | `wagtailfontawesome`가 8.1에서 도는지 모른다 | 깨뜨림 | 전부(head가 로드함) |
| ☐ | P10 | 템플릿의 `self` 변수가 8.1에서도 있는지 모른다 | 깨뜨림(추측) | 메뉴 · 블로그 · 매장 · 갤러리 |
| ☐ | P11 | 블로그 태그 화면(`@route` + taggit)이 그대로 되는지 모른다 | 깨뜨림 | 블로그 태그 |
| ☐ | P12 | 문의 폼 저장 형식과 확인 화면 | 깨뜨림 | 문의 |
| ☐ | P13 | `/api/v2/pages/`의 값이 바뀔 수 있다 | 깨뜨림 | 외부 연동 API |
| ☐ | P14 | 이미지 렌디션의 형식 · 품질 기본값이 바뀌었다 | 깨뜨림 | 갤러리 · 빵 · 홈 이미지 |

## 얽힘(함께 풀어야 하는 묶음)
- **묶음 A — 올라가는 길 자체: P1 · P2 · P7.** 패키지 범위를 바꿔도 Python이 낮으면 설치가 안 되고, 한 번에 건너뛰면 마이그레이션이 깨진다. 공식 문서는 「기능 릴리스를 하나씩」, 「Django · Python은 Wagtail과 별도 단계로」라고 권한다. 세 문제의 완료 상태는 같은 단계 계획 안에서만 맞는다.
- **묶음 B — 코드가 새 이름으로 로드되는 것: P3 · P4 · P5 · P6.** 모델 파일 하나가 `wagtail.core` 임포트(P3), 패널 임포트(P4), `StreamField`(P6)를 한꺼번에 가진다. 하나만 고치면 다음 오류가 이어서 나서, 서버가 뜨는지로는 따로 확인하기 어렵다. P5는 앱 목록(`INSTALLED_APPS`)과 관리자 훅이 한 곳에서 같이 로드된다.
- **묶음 C — 데이터와 API 값: P6 · P7 · P13 · P14.** 본문 저장 형식과 마이그레이션 변환이 끝나야 API 응답과 이미지 값을 비교할 수 있다. 같은 시점의 「전 / 후」 응답을 받아 두어야 한다.
- **묶음 D — 확인되지 않은 외부 패키지: P1 · P9 · P11.** `wagtailfontawesome`(P9)와 `taggit`(P11)의 새 판 선택은 P1의 범위 결정에 달려 있다.
- 독립: P8, P10, P12는 단독으로 확인할 수 있다. 다만 서버가 뜬 뒤(묶음 A · B 뒤)에만 화면으로 확인된다.

---

## 막는 문제

### P1. 고정한 패키지 범위가 8.1 · Django 6과 겹치지 않는다
- **근거**
  - `requirements/base.txt`: `Django>=4.0,<4.1` · `wagtail>=2.16,<2.17` · `django-debug-toolbar>=3.2,<4` · `wagtailfontawesome>=1.1.3,<1.2`. 8.1은 `Django>=5.2`를 요구하고 지원표의 Django는 5.2 · 6.0 · 6.1이다.
  - 8.1의 `requires_dist` 대 설치한 판: modelcluster `<7,>=6.5`(5.3) · djangorestframework `>=3.18.0`(3.15.1) · django-filter `>=23.3`(21.1) · Willow `>=1.11.0`(1.4.1) · draftjs_exporter `>=7.3.0`(2.1.7) · beautifulsoup4 `>=4.13.3`(4.9.3) · django-treebeard `>=4.8`(4.7.1) · django-taggit `>=5.0`(2.1.0).
  - 새로 들어오는 것: django-permissionedforms · django-ninja · pydantic · laces · django-tasks · modelsearch · swapper.
  - django-debug-toolbar 3.x는 Django 4.0까지만 표기됐고(PyPI) 최신 9.0.0은 `django>=5.2`다. 이 패키지는 `settings/base.py`의 `INSTALLED_APPS` · `MIDDLEWARE`와 `urls.py`의 `import debug_toolbar`에 **조건 없이** 들어 있어, 빠지거나 맞지 않으면 시작할 때 죽는다.
- **완료 상태**
  - `requirements/` 아래의 고정 범위가 Wagtail 8.1이 허용하는 범위와 모순되지 않고, 새 가상환경에서 의존성 해결이 오류 없이 끝난다.
  - 설치한 판 목록에서 Wagtail 8.1.x · Django 5.2 이상(6.0 또는 6.1) · 위 최소 판 이상이 보인다.
- **직접 해 볼 확인**
  1. 새 가상환경에 `requirements.txt`로 설치한다. 충돌 메시지 없이 끝나는지 본다.
  2. `py -3.12 ..\setup\kituv.py pip list -p .venv`로 판을 본다.
  3. `manage.py check`가 오류 0건인지 본다(P3 · P4 · P5도 풀려야 통과).
- **얽힘**: 묶음 A · D. P2와 같은 단계 계획에서 푼다.

### P2. Python이 3.10(도커는 3.9)이다
- **근거**: `runtime.txt`는 `python-3.10.2`, `Dockerfile` 첫 줄은 `FROM python:3.9-slim`, 설치한 `.venv`는 3.10.22. Wagtail 8.1의 `requires_python`은 `>=3.11`이고 지원표는 3.11~3.15. Django 6은 3.12 이상이다(이 저장소 밖 `app/requirements.txt` 주석 「Django 6.0은 Python 3.12 이상」).
- **완료 상태**: 올린 환경 · `runtime.txt` · `Dockerfile`이 모두 3.12이고, 그 Python에서 서버가 뜬다.
- **직접 해 볼 확인**: 올린 환경에서 Python 버전을 출력해 3.12.x인지 본다. `runtime.txt`와 `Dockerfile`에 적힌 버전도 눈으로 본다.
- **얽힘**: 묶음 A. 문서 권고는 「Python은 Wagtail과 별도 단계로」다.

### P3. `wagtail.core` 임포트와 앱 이름이 5.0에서 사라졌다
- **근거**
  - `wagtail.core`는 3.0에서 `wagtail`로 옮겨졌고 5.0에서 제거됐다(3.0 · 5.0 노트).
  - 쓰는 곳: `base/models.py` · `base/blocks.py` · `blog/models.py` · `breads/models.py` · `locations/models.py` · `api.py` · `urls.py` · `search/views.py` · `base/templatetags/navigation_tags.py` · `base/management/commands/load_initial_data.py` · 마이그레이션 8개(`wagtail.core.blocks` · `wagtail.core.fields`).
  - `settings/base.py`의 `INSTALLED_APPS`에 `'wagtail.core'`가 있다. 이 줄이 `'wagtail'`이 되어야 한다는 문서 원문은 읽지 못했다(**추측**).
- **완료 상태**: 저장소에 `wagtail.core`를 임포트하는 줄이 없고(마이그레이션 포함) 서버가 임포트 오류 없이 뜬다.
- **직접 해 볼 확인**: 저장소에서 `wagtail.core`를 검색해 0건인지 본다. 서버를 띄워 `/`가 열리는지 본다.
- **얽힘**: 묶음 B(P4 · P5 · P6과 한 파일에 같이 있다).

### P4. 패널 임포트와 특수 패널 클래스가 사라졌다
- **근거**: `wagtail.admin.edit_handlers`는 `panels`로 바뀌었고(3.0), `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` · `PageChooserPanel` 같은 특수 패널은 5.0에서 제거돼 `FieldPanel`을 쓴다(3.0 · 5.0). `base/models.py` · `blog/models.py` · `breads/models.py` · `locations/models.py`가 모두 쓴다.
- **완료 상태**: 위 파일에 옛 임포트가 없고, 모델이 로드되며, 관리자에서 페이지 편집 화면이 열린다.
- **직접 해 볼 확인**: 서버를 띄우고 관리자(`/admin/`)에서 블로그 글 하나의 편집 화면을 연다. 필드(이미지 · 본문 · 태그)가 보이는지 본다.
- **얽힘**: 묶음 B.

### P5. `modeladmin` 앱이 6.0에서 제거됐다
- **근거**: `settings/base.py`의 `INSTALLED_APPS`에 `wagtail.contrib.modeladmin`, `base/wagtail_hooks.py`가 `ModelAdmin` · `ModelAdminGroup` · `modeladmin_register`를 쓴다. 6.0 노트: 「`wagtail.contrib.modeladmin` app has been removed」, 외부 패키지 `wagtail-modeladmin`(2.5.0, Wagtail>=7.0)이나 스니펫 viewset으로 옮긴다. 앱이 없으면 시작할 때 모듈을 못 찾는다.
- **완료 상태**: `modeladmin` 앱이 없는 상태에서 서버가 뜨고, 「Bread Categories」 · 「Bakery Misc」 메뉴가 관리자에서 같은 모델(BreadIngredient · BreadType · Country · People · FooterText)을 보여 준다.
- **직접 해 볼 확인**: 서버가 뜨는지 본다. 관리자 왼쪽 메뉴에 두 그룹이 있고 목록이 열리는지 본다. 대체 방식(외부 패키지 · 스니펫 viewset)은 사람이 정한다.
- **얽힘**: 묶음 B. 사용자 화면이 아니라 관리자 화면이지만, 빠지면 서버가 떠야 하는 모든 확인이 막힌다.

### P6. `StreamField` 본문 저장 형식을 바꿔야 한다
- **근거**: 본문(`blog_blogpage.body`)이 텍스트 JSON(`[{"type": "paragraph_block", ...`)으로 저장돼 있고, `StreamField` 정의에 `use_json_field`가 없다. 3.0은 `use_json_field=True`를 붙이고 마이그레이션을 만들어 변환하라고 했고, 5.0은 필수, 6.0은 인자를 무효로 하며 「5.0 이전 TextField 형식은 5.0 때 변환돼 있어야 한다」고 한다. 사용하는 모델: `StandardPage` · `HomePage` · `GalleryPage` · `FormPage`(`base`) · `BlogPage` · `BreadPage` · `LocationPage`.
- **완료 상태**: 모든 `StreamField` 열의 값이 새 형식으로 읽히고, 올리기 전과 같은 글 · 같은 순서의 본문이 화면에 나온다.
- **직접 해 볼 확인**: 올리기 전에 블로그 글 3개 · 빵 · 매장의 본문을 화면으로 저장해 둔다(글자 그대로 복사). 올린 뒤 같은 화면과 비교한다.
- **얽힘**: 묶음 B · C. P7의 마이그레이션 단계 중에 일어난다.

### P7. 2.16에서 8.1까지 마이그레이션 수십 개를 순서대로 거쳐야 한다
- **근거**: DB의 `wagtailcore` 마이그레이션 68개, 마지막이 `0066_collection_management_permissions`(2.16 시점). 3.0은 `PageRevision.content_json`을 JSON `content`로 바꾸고, 4.0은 `PageRevision`을 `Revision`으로 바꾼다. 7.3은 로그 테이블 인덱스를 더한다. 문서 권고는 「기능 릴리스 하나씩」이다. 폼 빌더 선행 조건(`base/0005_formfield_clean_name`)은 이미 적용돼 있다.
- **완료 상태**: 단계마다 `migrate`가 오류 없이 끝나고, 마지막에 `makemigrations --check`가 「변경 없음」이며, 페이지 31개 · 이미지 37개가 그대로 있다.
- **직접 해 볼 확인**
  1. 단계마다 DB 사본에 `migrate`를 돌린다(원본 `bakerydemodb`는 그대로 둔다).
  2. 끝난 뒤 페이지 수 · 이미지 수가 31 · 37인지 센다.
  3. `/admin/`에서 이미지 목록 · 페이지 트리를 열어 눈으로 본다.
- **얽힘**: 묶음 A · C. 단계 계획(P1 · P2)이 정해져야 확인 순서가 정해진다.

---

## 기능을 깨뜨릴 수 있는 문제

### P8. 검색 화면이 쓰는 `Query`가 이동했다
- **근거**: `search/views.py:6` `from wagtail.search.models import Query`. 5.0에서 `Query`는 `wagtail.contrib.search_promotions.models`로 옮겨졌다. 검색어가 있으면 `Query.get(...)` 뒤 `add_hit()`을 부르는 줄이 화면 처리 끝에 있어, 임포트가 틀리면 검색 화면이 오류가 된다. DB의 `wagtailsearch_query` 4행(검색어 기록)이 이동 뒤에도 이어지는지는 확인이 필요하다(문서에는 `copy_daily_hits_from_wagtailsearch` 명령이 있다). 7.2부터 검색 기능이 `django-modelsearch`로 옮겨졌고 대부분 설정 변경이 필요 없다고 하나, 이 프로젝트의 `.live().search()` 결과가 같은지는 **추측**이다.
- **완료 상태**: 「`bread` 검색」이 keep.md와 같은 결과를 낸다(빵 Bread · Bagel Bread · Black bread와 블로그 글).
- **직접 해 볼 확인**: `/search/?q=bread`를 연다. 「You searched for “bread”」 아래 빵 3개와 블로그 글이 나오는지 본다. 검색어를 하나 더 넣어 오류 없이 열리는지 본다.
- **얽힘**: 독립(서버가 뜬 뒤 확인).

### P9. `wagtailfontawesome`가 8.1에서 도는지 모른다
- **근거**: `includes/head.html:30` `{% load wagtailfontawesome %}`는 모든 화면의 head에서 로드된다. 설치한 판 1.1.4, 최신 1.2.1. 메타데이터는 `wagtail>=1.4.0`뿐이고 8.1 지원 표기가 없다(**추측**: 동작 여부는 설치해 봐야 안다). 아이콘 폰트는 Wagtail 6.0에서 제거됐다.
- **완료 상태**: 패키지가 로드되고 모든 화면의 head가 오류 없이 그려지며, 관리자 메뉴 아이콘(`fa-suitcase` · `fa-users` · `fa-cutlery`)이 보인다.
- **직접 해 볼 확인**: 아무 화면(`/`)을 열어 템플릿 오류가 없는지 본다. 관리자 메뉴의 아이콘이 보이는지 본다.
- **얽힘**: 묶음 D(P1의 범위 결정).

### P10. 템플릿의 `self` 변수가 8.1에서도 있는지 모른다
- **근거**: `templates/base.html:7,12`(본문 클래스 · 메뉴 `calling_page=self`), `includes/head.html`(제목 · 설명), `base/gallery_page.html` · `blog/blog_page.html` · `locations/location_page.html`(`{% image self.image ... %}`), 블록 템플릿(`self.text` 등). 읽은 릴리스 노트에는 「`self` 제거」가 없었다. 8.1에서도 컨텍스트에 있는지는 확인하지 못했다(**추측**). 사라지면 제목 · 메뉴 활성 표시 · 큰 이미지가 비어 보인다.
- **완료 상태**: 메뉴 · 블로그 글 · 매장 · 갤러리 화면의 제목과 큰 이미지가 올리기 전과 같다.
- **직접 해 볼 확인**: 홈의 메뉴 여섯 항목이 모든 화면에 같은 모양으로 있는지 본다. 블로그 글 하나 · 매장 하나 · 갤러리를 열어 큰 이미지와 제목이 있는지 본다.
- **얽힘**: 독립(서버가 뜬 뒤).

### P11. 블로그 태그 화면(`@route` + taggit)이 그대로 되는지 모른다
- **근거**: `blog/models.py`의 `BlogIndexPage`가 `RoutablePageMixin`과 `@route(r'^tags/$')` · `@route(r'^tags/([\w-]+)/$')`를 쓴다. 4.0은 `route`를 `re_path`로 처리하고 당장 제거하지 않는다고 한다. `ClusterTaggableManager` · `TaggedItemBase`는 modelcluster 6.5와 taggit 5.0 이상에서 동작해야 한다(2.16 때는 `tags.set` 인자 변경도 있었다).
- **완료 상태**: 태그 단추 8개가 보이고, 태그를 누르면 그 태그의 글만 남는다.
- **직접 해 볼 확인**: `/blog/`에서 태그 단추 여덟 개(baking · dessert · fermentation · fire · grain · sandwich · soda · yeast)를 센다. `/blog/tags/yeast/`에서 세 글(Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda)만 남는지 본다. `/blog/` 글 순서는 keep.md의 여섯 제목 순서와 같은지 본다.
- **얽힘**: 묶음 D(P1의 taggit · modelcluster 판).

### P12. 문의 폼 저장 형식과 확인 화면
- **근거**: `FormPage(AbstractEmailForm)` · `FormField(AbstractFormField)`(`base/models.py`). 3.0에서 `AbstractFormSubmission.form_data`가 TextField에서 JSONField로 바뀌고, 4.1은 폼 믹스인을 분리하며, 6.4는 폼 필드 이름 중복 검증을 더한다. 확인 화면은 `thank_you_text|richtext`를 쓴다(`form_page_landing.html`). 기존 제출 데이터가 있으면 7번의 변환을 거친다.
- **완료 상태**: 문의를 보내면 「Thanks! We've received your message and will get back to you shortly.」 화면이 뜨고, 관리자 「Forms」에서 그 제출이 보인다.
- **직접 해 볼 확인**: `/contact-us/`에서 제목 · 이름 · 이메일 · 내용을 채워 보낸다. 감사 문구를 본다. 개발 설정의 메일은 콘솔 백엔드라서 메일 본문은 서버 콘솔에 나온다.
- **얽힘**: P7과 같은 시점의 데이터 변환. 화면 확인 자체는 독립.

### P13. `/api/v2/pages/`의 값이 바뀔 수 있다
- **근거**: `api.py`가 v2 `PagesAPIViewSet` · `ImagesAPIViewSet` · `DocumentsAPIViewSet`을 등록한다. 8.1에서 v2는 그대로 지원되고(8.2부터 deprecation 경고, 9.0 제거 예고), 읽은 노트에는 응답 **항목 이름**이 바뀐다는 말이 없었다. 값(본문 직렬화, 이미지 렌디션 URL, `meta`)이 바뀌는지는 비교해 보지 못했다(**추측**).
- **완료 상태**: `/api/v2/pages/` 응답의 항목 이름과 값이 올리기 전과 같다. keep.md 기준: `meta.total_count` 30, 항목마다 `id` · `meta`(type · detail_url · html_url · slug · first_published_at · locale) · `title`, 첫 항목은 `id` 60 · type `base.HomePage` · slug `home` · title 「Welcome to the Wagtail Bakery!」.
- **직접 해 볼 확인**: 올리기 **전에** `/api/v2/pages/`의 응답 전체를 파일로 저장해 둔다. 올린 뒤 같은 주소의 응답을 저장해 두 파일을 비교한다(`?fields=*`를 붙인 응답도 한 쌍 저장하면 본문 값까지 비교된다).
- **얽힘**: 묶음 C(P6 본문 변환 · P14 이미지와 같은 비교 시점).

### P14. 이미지 렌디션의 형식 · 품질 기본값이 바뀌었다
- **근거**: 7.3은 JPEG 기본 품질을 85에서 76으로, AVIF를 80에서 61로 낮췄다(새로 만드는 이미지에만 적용). 8.0은 출력 형식을 지정하지 않으면 AVIF · WebP를 PNG로 바꾸지 않는다. 템플릿이 `{% image ... fill-WxH %}`를 홈 · 블로그 · 빵 · 매장 · 갤러리에서 쓴다. 문법은 유지되지만 새로 만든 이미지의 크기와 모양이 달라질 수 있다.
- **완료 상태**: 홈 · 갤러리 · 빵 · 매장 화면의 이미지가 모두 보이고(깨진 이미지 0), 모양 차이가 사람이 받아들일 수 있는 범위다. 페이지 31개 · 이미지 37개가 그대로 있다.
- **직접 해 볼 확인**: `/gallery/` 그림 목록과 `/breads/`(빵 11개)의 이미지가 모두 뜨는지 본다. 올리기 전 화면과 나란히 놓고 눈으로 비교한다. 이미지 수는 관리자 이미지 목록에서 37개인지 센다.
- **얽힘**: 묶음 C.

---

## 올리지 않은 줄
이유는 한 줄씩 적었다. 고르는 쪽에서 살리고 싶으면 위 표에 번호를 더한다.

| 줄 | 이유 |
|---|---|
| ☐ 운영 전용 고정 판(`requirements/production.txt`의 `elasticsearch==5.5.3` · `whitenoise<5.1` · `django-storages<1.9` · `django_cache_url==2.0.0` · `django-redis==5.2.0` · `dj-database-url==0.4.1` · `boto3` · `google-cloud-storage` 등) | 체크리스트(`keep.md`)는 개발 서버에서 확인한 화면이다. 운영 배포를 같이 올릴 때 따로 올린다(모두 Python 3.12 · Django 6 표기가 없다는 메타데이터 판단이고 실제 설치는 해 보지 않았다). |
| ☐ `uwsgi>=2.0.17,<2.1`(CVE-2023-27522, 2.0.22 미만) | 보안 문제이지 지킬 기능을 깨뜨리는 것이 아니다. 운영 배포를 올릴 때 같이 다룬다. |
| ☐ `settings/production.py`의 `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`(Django 5.1에서 제거됐다고 알고 있음, 추측) | 운영 설정이다. 개발 설정(`dev.py`)에서는 쓰지 않는다. 운영 배포 때 같이 다룬다. |
| ☐ `USE_L10N = True`(Django 5.0에서 제거, 추측) | 설정이 무시되는 쪽이라 화면이 깨지지 않는다고 본다(추측). 지우면 끝난다. |
| ☐ `elasticsearch5` 백엔드와 `WAGTAILSEARCH_BACKENDS`의 `INDEX` 옵션 | 환경 변수로 ES를 켤 때만 쓰인다. 개발 설정은 DB 검색 백엔드다. `INDEX`는 8.0에서 `INDEX_PREFIX`로 바뀌었다. |
| ☐ `BlogIndexPage.serve_preview` 직접 정의(4.0에서 `serve`와 분리) | 관리자 미리보기에만 영향을 준다. 지킬 기능에 없다. |
| ☐ `locations/models.py`의 `is_open()`이 서버 시각(시간대 없음)에 의존 | 올리는 것과 무관하게 시각마다 결과가 달라진다. 단, P-매장 확인은 시각을 고정하거나 시각을 적어 두고 해야 한다(문구가 「currently open」인지 아닌지가 시각에 따라 바뀐다). |
| ☐ Google Maps 스크립트와 키(`locations/location_page.html`, `settings/base.py`) | 업그레이드와 관계없다. 외부 서비스 · 키 관리는 별개 문제다. |
| ☐ jQuery 1.12.4 · Bootstrap 3.3.7 · html5shiv · respond(`static/js/`) | 이 저장소가 직접 들고 있는 파일이라 Wagtail 업그레이드와 무관하다. 그래서 ☰ 단추는 영향이 없다고 본다. 오래된 라이브러리 교체는 별개 작업이다. |
| ☐ `{% wagtailuserbar %}`, 사용자 정의 훅(`construct_wagtail_userbar` · `register_*_buttons`) | 이 프로젝트에 커스텀 userbar 항목이나 훅이 없다(grep). 영향이 작다고 본다(추측). |
| ☐ 8.1 사이트맵의 모든 로케일 포함 | `keep.md`에 `sitemap.xml`이 없다. 항목 수만 늘어난다. |
| ☐ 8.1 리다이렉트 자동 생성 변경(`WAGTAILREDIRECTS_AUTO_CREATE`) | 관리자에서 페이지를 옮길 때의 동작이다. 지킬 기능에 없다. |
| ☐ 4.1 이후 `rebuild_references_index` | 관리자의 이미지 · 문서 사용 횟수에만 영향을 준다. 올린 뒤 한 번 돌리는 작업으로 충분하다. |
| ☐ 7.3 로그 테이블 인덱스(`wagtailcore 0097`) | DB가 작아(페이지 31 · 이미지 37) 시간이 문제 되지 않는다고 본다(추측). |
| ☐ `fixtures/bakerydemo.json`의 `locale_id`(7.3 · 8.0) | fixture를 다시 읽을 때만 해당한다. 이번에는 DB를 올린다(fixture 재적재 없음). `load_initial_data.py`의 임포트는 P3에 들어 있다. |
| ☐ v2 API의 8.2 deprecation · 9.0 제거 | 8.1 범위 밖이다. 이후 계획으로 사람이 따로 정한다(P13에는 값 비교만 올렸다). |
| ☐ 목표가 8.1(LTS 아님)인 것 | 문제가 아니라 사람의 결정이다. 8.1은 보안 지원이 2027-05-04까지이고, 현재 LTS는 7.4(2027-11-02까지)다. |
