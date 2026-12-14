"""빵 — notes/keep.md 「빵」 세 줄. 기대값: tests/expected/breads.json (원본이 낸 출력)."""
from tests import observe
from tests.base import FeatureTestCase, load_expected

EXPECTED = load_expected('breads')


class BreadTests(FeatureTestCase):

    # - 빵 목록 `/breads/`를 연다 → 빵 11개가 보인다
    def test_16_eleven_breads(self):
        got = observe.bread_index(self.client)
        self.assertEqual(got['status'], 200)
        self.assertEqual(len(got['items']), 11)
        self.assertEqual(got['items'], EXPECTED['index']['items'])

    # - 빵 하나를 연다(예: `/breads/bolani/`) → 원산지와 종류가 보인다(Origin Afghanistan · Type Flatbread)
    # 예 하나만이 아니라 빵 열한 개 모두의 원산지 · 종류를 견준다.
    def test_17_origin_and_type(self):
        bolani = observe.bread_detail(self.client, '/breads/bolani/')
        self.assertEqual(bolani['meta'], ['Origin Afghanistan', 'Type Flatbread'])
        for url, want in EXPECTED['details'].items():
            with self.subTest(bread=url):
                self.assertEqual(observe.bread_detail(self.client, url), want)

    # - 빵 목록은 최근 게시 순이다(Bolani · Black bread · Bhakri · Bazin · Bammy · Baguette · Bagel · Arepa · Appam · Anpan · Anadama), 아래에 쪽 번호 「previous 1 next」가 보인다
    # 원본의 특이점(그대로 지킨다): 「최근 게시 순」이지만 이름 역순으로 나온다. 쪽 번호에 보조 글자 「(current)」가 붙는다.
    def test_18_order_and_pagination(self):
        got = observe.bread_index(self.client)
        titles = [text.split(' Origin ')[0] for text, _ in got['items']]
        self.assertEqual(titles, ['Bolani', 'Black bread', 'Bhakri', 'Bazin', 'Bammy', 'Baguette',
                                  'Bagel', 'Arepa', 'Appam', 'Anpan', 'Anadama'])
        self.assertEqual(got['pagination'], EXPECTED['index']['pagination'])
