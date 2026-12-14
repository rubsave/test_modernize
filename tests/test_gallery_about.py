"""갤러리 · 소개 — notes/keep.md 「갤러리 · 소개」 네 줄. 기대값: tests/expected/gallery_about.json (원본이 낸 출력)."""
from tests import observe
from tests.base import FeatureTestCase, load_expected

EXPECTED = load_expected('gallery_about')


class GalleryAboutTests(FeatureTestCase):

    # - 갤러리 `/gallery/`를 연다 → 「Some of our best-baked images, from around the world.」와 그림 목록이 보인다
    def test_25_gallery_intro_and_images(self):
        got = observe.gallery(self.client)
        self.assertEqual(got['status'], 200)
        self.assertEqual(got['text_before_images'], EXPECTED['gallery']['text_before_images'])
        self.assertEqual(got['image_count'], EXPECTED['gallery']['image_count'])

    # - 소개 `/about/`를 연다 → 제목 About 화면이 뜬다
    def test_26_about_title(self):
        got = observe.about(self.client)
        self.assertEqual(got['status'], 200)
        self.assertEqual(got['h1'], EXPECTED['about']['h1'])
        self.assertEqual(got['tab_title'], EXPECTED['about']['tab_title'])

    # - 갤러리 그림마다 이름(Breads 1 · Breads 2 … Yeast · Bedouins)이 붙는다
    # 원본이 낸 것: 위 여덟 이름 뒤에 Ølandshvedebrød · Soda Bread · Sandwich Bread가 이어져 모두 11개다.
    def test_27_gallery_image_names(self):
        got = observe.gallery(self.client)
        self.assertEqual(got['image_names'], EXPECTED['gallery']['image_names'])

    # - 소개 화면에 「Welcome to the Wagtail Demo Site!」로 시작하는 본문이 보인다
    def test_28_about_body(self):
        got = observe.about(self.client)
        self.assertEqual(got['text'], EXPECTED['about']['text'])
        self.assertTrue(got['text'].startswith('About Welcome to the Wagtail Demo Site!'))
