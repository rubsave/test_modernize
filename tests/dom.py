"""화면(HTML)에서 유저가 보는 글 · 순서 · 링크만 꺼내는 작은 도구.

CSS 클래스나 태그 겹침 같은 세부는 보지 않는다. 쓰는 것은 의미가 있는 이름표
(`<title>`, `<nav aria-label=…>`, `<footer>`, `<main>`, 제목 h1~h4, 링크 a)뿐이다.
표준 라이브러리만 쓴다(올리는 판에 상관없이 같은 방식으로 읽기 위해).
"""
import re
from html.parser import HTMLParser

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
SKIP = {'script', 'style', 'noscript'}
# 앞뒤에 줄바꿈(공백)이 생기는 요소. 글이 붙어 읽히지 않게 공백을 넣는다.
BLOCK = {'p', 'div', 'li', 'ul', 'ol', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'br', 'tr', 'td', 'th',
         'nav', 'header', 'footer', 'main', 'section', 'address', 'figure', 'figcaption', 'form',
         'label', 'button', 'blockquote', 'hr', 'body', 'title', 'time'}


def squash(text):
    return re.sub(r'\s+', ' ', text).strip()


class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag = tag
        self.attrs = dict(attrs)
        self.parent = parent
        self.children = []

    def walk(self):
        for child in self.children:
            if isinstance(child, Node):
                yield child
                yield from child.walk()

    def find_all(self, tag=None, **attrs):
        found = []
        for node in self.walk():
            if tag and node.tag != tag:
                continue
            if all(node.attrs.get(k.replace('_', '-')) == v for k, v in attrs.items()):
                found.append(node)
        return found

    def find(self, tag=None, **attrs):
        found = self.find_all(tag, **attrs)
        return found[0] if found else None

    def raw_text(self):
        parts = []
        for child in self.children:
            if isinstance(child, str):
                parts.append(child)
            elif child.tag in SKIP:
                continue
            else:
                pad = ' ' if child.tag in BLOCK else ''
                parts.append(pad + child.raw_text() + pad)
        return ''.join(parts)

    def text(self):
        return squash(self.raw_text())

    def links(self):
        """(링크 글자, 주소) 목록. 그림 링크는 글자가 빈 문자열이다."""
        return [(a.text(), a.attrs.get('href', '')) for a in self.find_all('a') if 'href' in a.attrs]


class _Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node('#root', {})
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        node = Node(tag, [(k, v if v is not None else '') for k, v in attrs], self.cur)
        self.cur.children.append(node)
        if tag not in VOID:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        node = Node(tag, [(k, v if v is not None else '') for k, v in attrs], self.cur)
        self.cur.children.append(node)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        node = self.cur
        while node is not None and node.tag != tag:
            node = node.parent
        if node is not None and node.parent is not None:
            self.cur = node.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def parse(html):
    builder = _Builder()
    builder.feed(html)
    builder.close()
    return builder.root
