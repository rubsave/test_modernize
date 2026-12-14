"""매장 — notes/keep.md 「매장」 네 줄. 기대값: tests/expected/locations.json (원본이 낸 출력).

영업 상태 문구는 현재 시각으로 정해지므로 시각을 고정해서 본다(월요일 2026-12-14 10:00, 일요일 2026-12-13 10:00).
"""
from tests import observe
from tests.base import MONDAY_10, SUNDAY_10, FeatureTestCase, frozen_now, load_expected

EXPECTED = load_expected('locations')
DETAIL_URLS = list(EXPECTED['details'])


def detail_without_status_text(got):
    return {k: v for k, v in got.items() if k != 'status_text'}


class LocationTests(FeatureTestCase):

    # - 매장 목록 `/locations/`를 연다 → 매장 6곳이 보인다
    def test_19_six_locations(self):
        got = observe.location_index(self.client)
        self.assertEqual(got['status'], 200)
        self.assertEqual(len(got['addresses']), 6)
        self.assertEqual(got['addresses'], EXPECTED['index']['addresses'])

    # - 매장 하나를 연다(예: `/locations/akranes/`) → 영업 상태 문구(「This location is currently open」 등)와 요일별 영업시간(MON 9 a.m. - 6 p.m. … SUN Closed)과 주소가 보인다
    # 시각을 월요일 10시 · 일요일 10시로 고정해서 두 번 본다. 요일별 시간 · 주소는 매장 여섯 곳 모두 견준다.
    def test_20_status_hours_address(self):
        for when_name, when in (('MONDAY_10', MONDAY_10), ('SUNDAY_10', SUNDAY_10)):
            with frozen_now(when):
                for url in DETAIL_URLS:
                    with self.subTest(when=when_name, location=url):
                        got = observe.location_detail(self.client, url)
                        self.assertEqual(got['status_text'], EXPECTED['status_text'][when_name][url])
                        self.assertEqual(got['hours'], EXPECTED['details'][url]['hours'])
                        self.assertEqual(got['address'], EXPECTED['details'][url]['address'])
        akranes = EXPECTED['details']['/locations/akranes/']['hours']
        self.assertEqual((akranes[0], akranes[-1]), ('MON: 9 a.m. - 6 p.m.', 'SUN: Closed'))

    # - 매장 목록은 이름순(Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik)이고, 매장마다 「Map」 링크가 있다
    # 원본의 특이점(그대로 지킨다): 매장 이름과 주소(slug)가 다르고(Hof → /locations/new-york/ 등),
    # Reykjavik · Selfoss의 Map 링크 주소에 공백이 들어 있다.
    def test_21_order_and_map_links(self):
        got = observe.location_index(self.client)
        self.assertEqual(got['links'], EXPECTED['index']['links'])
        names = [text for text, _ in got['links'] if text != 'Map']
        self.assertEqual(names, ['Akranes', 'Hof', 'Höfn', 'Reykjavik', 'Selfoss', 'Vik'])
        self.assertEqual([text for text, _ in got['links']].count('Map'), 6)

    # - 매장 하나를 연다 → 지도가 들어 있다
    # (지도 스크립트와 중심 좌표까지만 본다. 지도가 실제로 그려지는지는 외부 서비스라 사람이 확인한다.)
    def test_22_map_on_location_page(self):
        for url in DETAIL_URLS:
            with self.subTest(location=url):
                got = observe.location_detail(self.client, url)
                want = EXPECTED['details'][url]
                for key in ('map_script', 'map_center', 'map_container', 'h1', 'status'):
                    self.assertEqual(got[key], want[key], key)
