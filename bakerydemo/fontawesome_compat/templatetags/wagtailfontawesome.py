from django import template
from django.conf import settings
from django.utils.html import format_html

register = template.Library()


@register.simple_tag
def fontawesome_css():
    """Font Awesome CSS 링크(원래 패키지의 태그와 같은 출력)."""
    return format_html(
        '<link rel="stylesheet" href="{}wagtailfontawesome/css/fontawesome.css">',
        settings.STATIC_URL,
    )
