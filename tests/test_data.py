"""데이터 — notes/keep.md 「데이터」 한 줄. 기대값: tests/expected/data.json (원본이 낸 값)."""
from django.apps import apps

from tests.base import FeatureTestCase, load_expected

EXPECTED = load_expected('data')


class DataTests(FeatureTestCase):

    # - DB `bakerydemodb`의 페이지 31개 · 이미지 37개가 그대로 있다(셋업 점검 기준)
    # 실제 DB가 아니라 같은 예제 데이터를 넣은 테스트 DB에서 센다(실제 DB의 숫자는 올린 복사본에서 사람이 센다).
    def test_34_page_and_image_counts(self):
        self.assertEqual(apps.get_model('wagtailcore', 'Page').objects.count(), EXPECTED['pages'])
        self.assertEqual(apps.get_model('wagtailimages', 'Image').objects.count(), EXPECTED['images'])
        self.assertEqual((EXPECTED['pages'], EXPECTED['images']), (31, 37))
