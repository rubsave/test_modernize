"""모든 기능 테스트의 바탕.

- 테스트 DB에 원본 서버와 같은 예제 데이터(`bakerydemo/base/fixtures/bakerydemo.json`)를 넣는다.
  `load_initial_data` 명령이 하는 일과 같은 순서다: 처음에 생기는 기본 사이트 · 기본 페이지를 지우고,
  fixture를 읽고, 검색 색인을 만든다.
- 시각에 따라 바뀌는 값(매장 영업 상태)은 시각을 고정해서 본다.
- 올리는 판에 따라 이름이 바뀌는 wagtail 모듈은 가져오지 않는다(`apps.get_model`만 쓴다).
"""
import contextlib
import datetime as _dt
import json
import os
from unittest import mock

from django.apps import apps
from django.conf import settings
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

FIXTURE = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures', 'bakerydemo.json')
EXPECTED_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'expected')

# 고정하는 시각(UTC). 월요일 10시와 일요일 10시.
MONDAY_10 = _dt.datetime(2026, 12, 14, 10, 0, 0)
SUNDAY_10 = _dt.datetime(2026, 12, 13, 10, 0, 0)


def load_expected(name):
    """원본이 낸 출력(tests/expected/<name>.json)을 읽는다. 읽기만 한다."""
    with open(os.path.join(EXPECTED_DIR, name + '.json'), encoding='utf-8') as f:
        return json.load(f)


@contextlib.contextmanager
def frozen_now(naive_now):
    """`datetime.now()`와 `timezone.now()`를 모두 같은 시각으로 고정한다."""

    class FrozenDatetime(_dt.datetime):
        @classmethod
        def now(cls, tz=None):
            if tz is None:
                return cls(*naive_now.timetuple()[:6])
            return cls(*naive_now.timetuple()[:6], tzinfo=_dt.timezone.utc).astimezone(tz)

    aware = naive_now.replace(tzinfo=_dt.timezone.utc)
    patches = [mock.patch.object(timezone, 'now', return_value=aware)]
    locations_models = __import__('bakerydemo.locations.models', fromlist=['models'])
    if hasattr(locations_models, 'datetime'):
        patches.append(mock.patch.object(locations_models, 'datetime', FrozenDatetime))
    with contextlib.ExitStack() as stack:
        for p in patches:
            stack.enter_context(p)
        yield


class FeatureTestCase(TestCase):
    """예제 데이터가 들어 있는 테스트 DB 위에서 도는 테스트."""

    @classmethod
    def setUpTestData(cls):
        Site = apps.get_model('wagtailcore', 'Site')
        Page = apps.get_model('wagtailcore', 'Page')
        # load_initial_data와 같다: 설치 때 생기는 기본 사이트 · 페이지는 fixture가 대신한다.
        if Site.objects.filter(hostname='localhost').exists():
            Site.objects.get(hostname='localhost').delete()
        if Page.objects.filter(title='Welcome to your new Wagtail site!').exists():
            Page.objects.get(title='Welcome to your new Wagtail site!').delete()
        call_command('loaddata', FIXTURE, verbosity=0)
        call_command('update_index', verbosity=0)

    def get(self, url, **kwargs):
        """화면을 열어 (응답, 해석한 화면)을 돌려준다."""
        from tests.dom import parse
        response = self.client.get(url, **kwargs)
        return response, parse(response.content.decode('utf-8'))
