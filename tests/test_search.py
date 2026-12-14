"""검색 — notes/keep.md 「검색」 한 줄. 기대값: tests/expected/search.json (원본이 낸 출력)."""
from tests import observe
from tests.base import FeatureTestCase, load_expected

EXPECTED = load_expected('search')


class SearchTests(FeatureTestCase):

    # - `bread`로 검색한다(`/search/?q=bread`) → 「You searched for “bread”」 아래 빵(Bread · Bagel Bread · Black bread)과 블로그 글(Blog post: …) 결과가 나온다
    # 원본이 낸 것: 빵 둘(Bagel · Black bread, 앞 글자 「Bread」)과 블로그 글 넷.
    def test_23_search_bread(self):
        got = observe.search(self.client, 'bread')
        self.assertEqual(got, EXPECTED['bread'])
        self.assertEqual(got['lead'], ['You searched for “bread”'])
        kinds = [r['text'].split(' ')[0] for r in got['results']]
        # 8.1에서 바뀐 점(A안): 원본은 이미지 id 39(Rye Bread)와 id가 겹친 Bagel도 걸렸다(오검색). 지금은 Black bread 하나.
        self.assertEqual(kinds.count('Bread'), 1)
        self.assertEqual(kinds.count('Blog'), 4)
