"""외부 연동 API — notes/keep.md 「외부 연동 API」 다섯 줄. 기대값: tests/expected/api.json (원본이 낸 출력)."""
from tests import observe
from tests.base import FeatureTestCase, load_expected

EXPECTED = load_expected('api')
BASIC_META = ('type', 'detail_url', 'html_url', 'slug', 'first_published_at', 'locale')


def basic(item):
    """항목에서 id · 기본 meta 값 · title만 뽑는다."""
    summary = observe.api_item_summary(item)
    return {k: summary[k] for k in ('id', 'type', 'slug', 'detail_url', 'html_url',
                                    'first_published_at', 'locale', 'title')}


class ApiTests(FeatureTestCase):

    # - `/api/v2/pages/`를 연다 → JSON의 `meta.total_count`가 30이고, 항목마다 `id` · `meta`(type · detail_url · html_url · slug · first_published_at · locale) · `title`이 있다
    # 기본 응답과 `?fields=*` 응답 모두 항목 이름과 값을 견준다.
    def test_29_pages_listing(self):
        status, data = observe.api_json(self.client, '/api/v2/pages/')
        want = EXPECTED['pages']
        self.assertEqual(status, 200)
        self.assertEqual(data['meta']['total_count'], 30)
        self.assertEqual(data['meta']['total_count'], want['total_count'])
        self.assertEqual([basic(i) for i in data['items']], want['items'])
        for item in data['items']:
            self.assertEqual(sorted(item), sorted(want['item_keys']))
            self.assertEqual(sorted(item['meta']), sorted(want['meta_keys']))

        status, full = observe.api_json(self.client, '/api/v2/pages/?fields=*')
        want_all = EXPECTED['pages_fields_all']
        self.assertEqual(status, 200)
        self.assertEqual(full['meta']['total_count'], want_all['total_count'])
        self.assertEqual([basic(i) for i in full['items']], want['items'])
        got_extra = [{'id': i['id'], 'title': i['title'],
                      'extra': {k: v for k, v in i['meta'].items() if k not in BASIC_META}}
                     for i in full['items']]
        self.assertEqual(got_extra, want_all['extra_meta'])
        for item in full['items']:
            self.assertEqual(sorted(item), sorted(want_all['item_keys']))

    # - 첫 항목은 `id` 60 · type `base.HomePage` · slug `home` · title 「Welcome to the Wagtail Bakery!」다
    def test_30_first_item(self):
        _status, data = observe.api_json(self.client, '/api/v2/pages/')
        first = data['items'][0]
        self.assertEqual(first['id'], 60)
        self.assertEqual(first['meta']['type'], 'base.HomePage')
        self.assertEqual(first['meta']['slug'], 'home')
        self.assertEqual(first['title'], 'Welcome to the Wagtail Bakery!')
        self.assertEqual(basic(first), EXPECTED['pages']['items'][0])

    # - `/api/v2/images/` → `total_count` 37, `/api/v2/documents/` → `total_count` 0
    def test_31_images_and_documents_counts(self):
        status, images = observe.api_json(self.client, '/api/v2/images/')
        self.assertEqual(status, 200)
        self.assertEqual(images['meta']['total_count'], 37)
        self.assertEqual([i['id'] for i in images['items']], EXPECTED['images']['ids'])
        self.assertEqual(images['items'][:2], EXPECTED['images']['first_two'])
        status, docs = observe.api_json(self.client, '/api/v2/documents/')
        self.assertEqual(status, 200)
        self.assertEqual(docs['meta']['total_count'], 0)
        self.assertEqual(docs['items'], EXPECTED['documents']['items'])

    # - `/api/v2/pages/60/`(상세) → 항목 `id` · `meta` · `title`, `/api/v2/pages/?type=blog.BlogPage` → `total_count` 6
    def test_32_detail_and_type_filter(self):
        status, detail = observe.api_json(self.client, '/api/v2/pages/60/')
        self.assertEqual(status, 200)
        self.assertEqual(detail, EXPECTED['detail_60']['body'])
        self.assertEqual(sorted(detail), ['id', 'meta', 'title'])

        status, blogs = observe.api_json(self.client, '/api/v2/pages/?type=blog.BlogPage')
        self.assertEqual(status, 200)
        self.assertEqual(blogs['meta']['total_count'], 6)
        self.assertEqual([i['id'] for i in blogs['items']], EXPECTED['blog_type']['ids'])
        self.assertEqual(blogs['items'][0], EXPECTED['blog_type']['first'])

    # - `/sitemap.xml` → 200, 주소 30개
    def test_33_sitemap(self):
        got = observe.sitemap(self.client)
        self.assertEqual(got['status'], 200)
        self.assertEqual(len(got['locs']), 30)
        self.assertEqual(got['locs'], EXPECTED['sitemap']['locs'])
