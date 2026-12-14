"""유저가 보는 것(글 · 순서 · 링크 · 응답의 이름과 값)만 꺼내는 관찰 함수.

테스트와, 원본(.venv)에서 기대값을 뽑는 일이 같은 함수를 쓴다.
쿼리 모양 · 함수 이름 · 내부 값은 보지 않는다.
"""
import json
import re

from tests.dom import parse, squash

NAV_LABEL = 'Primary site navigation'

# 「모든 화면」으로 보는 화면들(메뉴 · 바닥글이 같아야 한다)
SCREENS = [
    '/', '/breads/', '/locations/', '/blog/', '/gallery/', '/contact-us/', '/about/',
    '/blog/icelandic-baking/', '/breads/bolani/', '/locations/akranes/',
    '/blog/tags/yeast/', '/search/?q=bread',
]


def open_screen(client, url, **kwargs):
    response = client.get(url, **kwargs)
    return response, parse(response.content.decode('utf-8'))


def tab_title(root):
    node = root.find('title')
    return node.text() if node else None


def menu_links(root):
    nav = root.find('nav', aria_label=NAV_LABEL)
    return [list(x) for x in nav.links()] if nav else None


def mobile_menu(root):
    """☰ 단추와, 단추가 여는 메뉴. 펼쳐지는 동작은 브라우저에서 사람이 확인한다."""
    button = root.find('button', aria_label='Mobile menu')
    if button is None:
        return None
    target = button.attrs.get('data-target', '').lstrip('#')
    panel = None
    for node in root.walk():
        if node.attrs.get('id') == target:
            panel = node
    return {
        'button_label': button.attrs.get('aria-label'),
        'menu_links_in_target': [list(x) for x in panel.links()] if panel else None,
    }


def breadcrumb(root):
    nav = root.find('nav', aria_label='breadcrumb')
    if nav is None:
        return None
    return {'text': nav.text(), 'links': [list(x) for x in nav.links()]}


def footer(root):
    node = root.find('footer')
    if node is None:
        return None
    return {'link_hrefs': [href for _, href in node.links()], 'text': node.text()}


def chrome(client, url):
    """모든 화면에 있는 틀: 탭 제목 · 메뉴 · ☰ · 빵 부스러기 · 바닥글."""
    response, root = open_screen(client, url)
    return {
        'status': response.status_code,
        'tab_title': tab_title(root),
        'menu_links': menu_links(root),
        'mobile_menu': mobile_menu(root),
        'breadcrumb': breadcrumb(root),
        'footer': footer(root),
    }


def main_of(root):
    return root.find('main')


def home(client):
    response, root = open_screen(client, '/')
    main = main_of(root)
    learn_more = [list(x) for x in main.links() if 'Learn more' in x[0]]
    # 제목들을 화면 순서대로 읽어 구역을 나눈다: 첫 h2 앞의 h3 = 홍보, h2 아래 h3 = 추천 항목
    promo, sections, current = [], [], None
    for node in main.walk():
        if node.tag == 'h2':
            current = {'heading': node.text(), 'items': []}
            sections.append(current)
        elif node.tag == 'h3':
            (current['items'] if current else promo).append(node.text())
    return {
        'status': response.status_code,
        'h1': [n.text() for n in main.find_all('h1')],
        'learn_more_links': learn_more,
        'promo_headings': promo,
        'sections': sections,
    }


def not_found(client, url='/this-page-does-not-exist/'):
    response, root = open_screen(client, url)
    return {'status': response.status_code,
            'h1': [n.text() for n in root.find_all('h1')],
            'h2': [n.text() for n in root.find_all('h2')]}


def blog_index(client, url, **kwargs):
    response, root = open_screen(client, url, **kwargs)
    main = main_of(root)
    links = main.links()
    return {
        'status': response.status_code,
        'redirects': [list(r) for r in getattr(response, 'redirect_chain', [])],
        'h1': [n.text() for n in main.find_all('h1')],
        'viewing': [p.text() for p in main.find_all('p') if p.text().startswith('Viewing')],
        'tags': [list(x) for x in links if '/tags/' in x[1]],
        'posts': [list(x) for x in links if '/tags/' not in x[1]],
        'messages': [n.text() for n in root.find_all('li', role='alert')],
    }


def blog_post(client, url):
    response, root = open_screen(client, url)
    main = main_of(root)
    return {
        'status': response.status_code,
        'tab_title': tab_title(root),
        'h1': [n.text() for n in main.find_all('h1')],
        'text': main.text(),
    }


def bread_index(client, url='/breads/'):
    response, root = open_screen(client, url)
    main = main_of(root)
    pagination = root.find('nav', aria_label='Pagination')
    pager_hrefs = {href for _, href in pagination.links()} if pagination else set()
    return {
        'status': response.status_code,
        'h1': [n.text() for n in main.find_all('h1')],
        'items': [list(x) for x in main.links() if x[1] not in pager_hrefs and x[0] not in ('previous', 'next')],
        'pagination': pagination.text() if pagination else None,
    }


def bread_detail(client, url):
    response, root = open_screen(client, url)
    main = main_of(root)
    return {
        'status': response.status_code,
        'h1': [n.text() for n in main.find_all('h1')],
        'meta': [n.parent.text() for n in main.find_all('h4')],
    }


def location_index(client, url='/locations/'):
    response, root = open_screen(client, url)
    main = main_of(root)
    return {
        'status': response.status_code,
        'links': [list(x) for x in main.links()],
        'addresses': [n.text() for n in main.find_all('address')],
    }


def location_detail(client, url):
    response, root = open_screen(client, url)
    main = main_of(root)
    script_text = ' '.join(
        c for s in root.find_all('script') for c in s.children if isinstance(c, str))
    center = re.search(r'lat:\s*([-\d.]+),\s*lng:\s*([-\d.]+)', script_text)
    map_scripts = [s.attrs['src'].split('?')[0] for s in root.find_all('script')
                   if 'maps.googleapis.com' in s.attrs.get('src', '')]
    return {
        'status': response.status_code,
        'h1': [n.text() for n in main.find_all('h1')],
        'status_text': [p.text() for p in main.find_all('p') if 'currently' in p.text()],
        'hours': [n.text() for n in main.find_all('time')],
        'address': [n.text() for n in main.find_all('address')],
        'map_script': map_scripts,
        'map_center': list(center.groups()) if center else None,
        'map_container': bool(root.find('div', id='map')),
    }


def search(client, query):
    response, root = open_screen(client, '/search/', data={'q': query})
    main = main_of(root)
    return {
        'status': response.status_code,
        'h1': [n.text() for n in main.find_all('h1')],
        'lead': [p.text() for p in main.find_all('p') if p.text().startswith('You searched')],
        'results': [{'text': li.text(), 'links': [list(x) for x in li.links()]} for li in main.find_all('li')],
    }


def contact_form(client):
    response, root = open_screen(client, '/contact-us/')
    main = main_of(root)
    return {
        'status': response.status_code,
        'h1': [n.text() for n in main.find_all('h1')],
        'labels': [n.text() for n in main.find_all('label')],
    }


def contact_thanks(response):
    root = parse(response.content.decode('utf-8'))
    main = main_of(root)
    return {
        'status': response.status_code,
        'h1': [n.text() for n in main.find_all('h1')],
        'text': main.text(),
    }


def gallery(client):
    response, root = open_screen(client, '/gallery/')
    main = main_of(root)
    return {
        'status': response.status_code,
        'h1': [n.text() for n in main.find_all('h1')],
        'text_before_images': [p.text() for p in main.find_all('p')],
        'image_names': [n.text() for n in main.find_all('figcaption')],
        'image_count': len(main.find_all('img')),
    }


def about(client):
    response, root = open_screen(client, '/about/')
    main = main_of(root)
    return {
        'status': response.status_code,
        'tab_title': tab_title(root),
        'h1': [n.text() for n in main.find_all('h1')],
        'text': main.text(),
    }


def api_json(client, url):
    response = client.get(url)
    return response.status_code, json.loads(response.content.decode('utf-8'))


def api_item_summary(item):
    meta = item.get('meta', {})
    return {
        'id': item.get('id'),
        'type': meta.get('type'),
        'slug': meta.get('slug'),
        'detail_url': meta.get('detail_url'),
        'html_url': meta.get('html_url'),
        'first_published_at': meta.get('first_published_at'),
        'locale': meta.get('locale'),
        'meta_keys': sorted(meta.keys()),
        'keys': sorted(item.keys()),
        'title': item.get('title'),
    }


def sitemap(client):
    response = client.get('/sitemap.xml')
    body = response.content.decode('utf-8')
    return {'status': response.status_code, 'locs': re.findall(r'<loc>(.*?)</loc>', body)}
