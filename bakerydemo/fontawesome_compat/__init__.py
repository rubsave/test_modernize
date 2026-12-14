"""wagtailfontawesome 1.2.1은 Wagtail 8.1에서 임포트가 깨진다(`wagtail.core`).
이 앱은 그 패키지의 템플릿 태그와 관리자 CSS 훅만 대신한다. 정적 파일(CSS · 글꼴)은
설치된 패키지의 것을 그대로 쓴다(settings의 STATICFILES_DIRS)."""
