"""블로그 — notes/keep.md 「블로그」 일곱 줄. 기대값: tests/expected/blog.json (원본이 낸 출력)."""
from tests import observe
from tests.base import FeatureTestCase, load_expected

EXPECTED = load_expected('blog')

TITLES_IN_ORDER = [
    'The Great Icelandic Baking Show', 'Desserts with Benefits', 'Bread and Circuses',
    'The Joy of (Baking) Soda', 'The Greatest Thing Since Sliced Bread', 'Tracking Wild Yeast',
]


class BlogTests(FeatureTestCase):

    # - 블로그 `/blog/`를 연다 → 글이 The Great Icelandic Baking Show · Desserts with Benefits · Bread and Circuses · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread · Tracking Wild Yeast 순서로 보인다
    def test_09_post_order(self):
        got = observe.blog_index(self.client, '/blog/')
        self.assertEqual(got['status'], 200)
        self.assertEqual(got['posts'], EXPECTED['index']['posts'])
        self.assertEqual(len(got['posts']), len(TITLES_IN_ORDER))
        for (text, _href), title in zip(got['posts'], TITLES_IN_ORDER):
            self.assertTrue(text.startswith(title + ' '), (text, title))

    # - 블로그에서 태그 단추 여덟 개(baking · dessert · fermentation · fire · grain · sandwich · soda · yeast)가 보인다
    # 원본의 특이점(그대로 지킨다): 태그 단추 주소 끝에 /가 없다(/blog/tags/yeast).
    def test_10_tag_buttons(self):
        got = observe.blog_index(self.client, '/blog/')
        self.assertEqual(got['tags'], EXPECTED['index']['tags'])
        self.assertEqual([t for t, _ in got['tags']],
                         ['baking', 'dessert', 'fermentation', 'fire', 'grain', 'sandwich', 'soda', 'yeast'])

    # - 태그 yeast를 누른다(`/blog/tags/yeast/`) → Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda 세 글만 남는다
    def test_11_tag_yeast_keeps_three_posts(self):
        got = observe.blog_index(self.client, '/blog/tags/yeast/')
        self.assertEqual(got['status'], 200)
        self.assertEqual(got['posts'], EXPECTED['tag_yeast']['posts'])
        self.assertEqual(len(got['posts']), 3)
        # 단추의 주소(끝에 /가 없는 것)를 눌러도 같은 세 글이 남는다
        pressed = observe.blog_index(self.client, dict(EXPECTED['index']['tags'])['yeast'], follow=True)
        self.assertEqual(pressed['posts'], EXPECTED['tag_yeast']['posts'])

    # - 블로그 목록의 글마다 제목 · 소개 · 게시일 · 저자가 보인다(예: The Great Icelandic Baking Show … March 21, 2019 by Lightnin' Hopkins)
    def test_12_list_item_title_intro_date_author(self):
        got = observe.blog_index(self.client, '/blog/')
        first_text = got['posts'][0][0]
        self.assertEqual(first_text, EXPECTED['index']['posts'][0][0])
        self.assertTrue(first_text.startswith('The Great Icelandic Baking Show '))
        self.assertTrue(first_text.endswith('March 21, 2019 by Lightnin\' Hopkins'))
        for (text, _), (want, _) in zip(got['posts'], EXPECTED['index']['posts']):
            self.assertEqual(text, want)

    # - 글 하나를 연다(예: `/blog/icelandic-baking/`) → 제목 · 부제 · 저자 · 게시일 · 본문이 보인다
    def test_13_post_page(self):
        got = observe.blog_post(self.client, '/blog/icelandic-baking/')
        self.assertEqual(got, EXPECTED['post_icelandic_baking'])

    # - 태그 화면 위에 「Viewing all blog posts by yeast」가 보인다
    # 원본의 특이점(그대로 지킨다): 이 화면의 큰 제목(h1)은 빈 글자이고 태그 단추 줄이 없다.
    def test_14_tag_page_heading(self):
        got = observe.blog_index(self.client, '/blog/tags/yeast/')
        self.assertEqual(got['viewing'], ['Viewing all blog posts by yeast'])
        self.assertEqual(got['h1'], EXPECTED['tag_yeast']['h1'])
        self.assertEqual(got['tags'], EXPECTED['tag_yeast']['tags'])

    # - 없는 태그(`/blog/tags/nothing/`)를 연다 → 블로그 목록으로 돌아가고 「There are no blog posts tagged with "nothing"」 메시지가 보인다
    def test_15_unknown_tag_redirects_with_message(self):
        got = observe.blog_index(self.client, '/blog/tags/nothing/', follow=True)
        self.assertEqual(got, EXPECTED['tag_nothing'])
        self.assertEqual(got['messages'], ['There are no blog posts tagged with "nothing"'])
