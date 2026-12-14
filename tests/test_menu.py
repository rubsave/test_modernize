"""메뉴 — notes/keep.md 「메뉴」 여덟 줄. 기대값: tests/expected/menu.json (원본이 낸 출력)."""
from tests import observe
from tests.base import FeatureTestCase, load_expected

EXPECTED = load_expected('menu')


class MenuTests(FeatureTestCase):

    # - 홈 `/`을 연다 → 제목 「Welcome to the Wagtail Bakery!」와 「Learn more about Wagtail」 링크가 보인다
    def test_01_home_title_and_learn_more_link(self):
        got = observe.home(self.client)
        self.assertEqual(got['status'], 200)
        self.assertEqual(got['h1'], EXPECTED['home']['h1'])
        self.assertEqual(got['learn_more_links'], EXPECTED['home']['learn_more_links'])

    # - 위 메뉴를 누른다 → Breads · Locations · Blog · Gallery · Contact Us · About 여섯 화면으로 간다(모든 화면에 같은 메뉴)
    def test_02_top_menu_same_on_every_screen_and_leads_to_six_screens(self):
        for url in EXPECTED['screens']:
            with self.subTest(screen=url):
                got = observe.chrome(self.client, url)
                self.assertEqual(got['status'], 200)
                self.assertEqual(got['menu_links'], EXPECTED['menu_links'])
        # 메뉴의 여섯 줄이 실제로 열리는 화면이다
        for _text, href in EXPECTED['menu_links']:
            with self.subTest(menu_target=href):
                self.assertEqual(self.client.get(href).status_code, 200)

    # - 좁은 화면(폭 375px)에서 ☰ 단추를 누른다 → 접혀 있던 메뉴 여섯 줄이 펼쳐진다
    # (자동으로 보는 것: 모든 화면에 ☰ 단추가 있고, 단추가 가리키는 메뉴에 여섯 줄이 들어 있다.
    #  375px에서 실제로 펼쳐지는 동작은 브라우저에서 사람이 확인한다.)
    def test_03_narrow_screen_menu_button_points_at_six_lines(self):
        for url in EXPECTED['screens']:
            with self.subTest(screen=url):
                got = observe.chrome(self.client, url)
                self.assertEqual(got['mobile_menu'], EXPECTED['mobile_menu'])

    # - 브라우저 탭 제목이 「Wagtail demo bakery」 뒤에 화면 제목을 붙인다(홈 → 「Wagtail demo bakery Home」)
    # 원본의 특이점(그대로 지킨다): 태그 화면과 검색 화면은 화면 제목이 붙지 않는다.
    def test_04_browser_tab_title(self):
        for url, title in EXPECTED['tab_titles'].items():
            with self.subTest(screen=url):
                self.assertEqual(observe.chrome(self.client, url)['tab_title'], title)

    # - 홈이 아닌 화면을 연다 → 위에 빵 부스러기(예: 블로그 → Home › Blog)가 보인다
    # 원본의 특이점(그대로 지킨다): 홈 · 태그 화면 · 검색 화면에는 빵 부스러기가 없다.
    def test_05_breadcrumbs(self):
        for url, crumb in EXPECTED['breadcrumbs'].items():
            with self.subTest(screen=url):
                self.assertEqual(observe.chrome(self.client, url)['breadcrumb'], crumb)

    # - 모든 화면 아래에 링크 아이콘 세 개(GitHub · Twitter · wagtail.org)와 「Copyright The Wagtail Bakery, 2019. All rights reserved.」 문구가 보인다
    def test_06_footer_links_and_copyright(self):
        for url in EXPECTED['screens']:
            with self.subTest(screen=url):
                got = observe.chrome(self.client, url)['footer']
                self.assertEqual(got, EXPECTED['footer'])
                self.assertIn('Copyright The Wagtail Bakery, 2019. All rights reserved.', got['text'])

    # - 홈을 연다 → 「Our most excellent bread」 홍보 구역과 추천 구역 셋(Breads 4개 · Locations 3곳 · Blog 6개)이 보인다
    def test_07_home_promo_and_featured_sections(self):
        got = observe.home(self.client)
        self.assertEqual(got['promo_headings'], EXPECTED['home']['promo_headings'])
        self.assertEqual(got['sections'], EXPECTED['home']['sections'])
        self.assertEqual([(s['heading'], len(s['items'])) for s in got['sections']],
                         [('Breads', 4), ('Locations', 3), ('Blog', 6)])

    # - 없는 주소를 연다 → 404 응답이 온다
    def test_08_unknown_address_is_404(self):
        self.assertEqual(observe.not_found(self.client), EXPECTED['not_found'])
