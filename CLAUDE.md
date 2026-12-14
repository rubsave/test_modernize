# bakerydemo — 현행 판으로 올리기

## 목표

- Wagtail 8.1 · Django 6 · Python 3.12로 올린다.
- 올린 뒤에도 지킬 기능은 `notes/request.md`의 「유지할 기능」 그대로다. 문제 목록은 `notes/problems.md`다.

## 실행 환경

가상환경을 활성화하지 않고 가상환경의 Python을 직접 부른다. 명령은 저장소 루트에서 실행한다.

| 하는 일 | 명령 (Windows PowerShell) |
|---|---|
| 서버 | `.\.venv\Scripts\python.exe manage.py runserver 8040` |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test` |

- `.venv`는 2022 원본 환경(비교 기준)이다. 고치거나 그 안에 설치하지 않는다. 올리기는 새 가상환경(`.venv312`)에서 하고, 그때는 위 명령의 `.venv`를 `.venv312`로 바꾼다.
- 실제 DB `bakerydemodb`에 `migrate` · `loaddata` · `flush`를 하기 전에는 사람에게 묻는다(사람이 먼저 복사본을 만든다).

- Git Bash는 `.venv/Scripts/python.exe`, macOS · Linux는 `.venv/bin/python`으로 바꾼다.
- 답과 보고는 한국어로 쓴다.

## 폴더

| 폴더 | Claude 권한 |
|---|---|
| `notes/` | 묻지 않고 쓴다 |
| `tests/expected/` | 고치지 않는다 |
| `requirements/` · `.claude/` | 고칠 때마다 묻는다 |

## 공통 규칙

- 목표 판으로 한 번에 올린다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춰서 사람에게 보고한다.
- 파일은 편집 도구(Edit · Write)로만 고친다. 명령(셸 · 파이썬 스크립트)으로 파일을 쓰지 않는다.
- 완료 보고에는 `harness/CONTRACT.md` 「완료 기준」(D1~D10)을 확인한 명령 출력 줄을 그대로 붙인다. 테스트를 0개 실행했으면 실패다.
- 커밋과 태그는 참여자가 한다. 요청받지 않으면 `git commit` · `git tag`를 하지 않는다.

## 보고 형식

1. 결론 한 줄
2. 근거가 있는 표(근거: 파일:줄 또는 명령 출력)
3. 사람이 판단할 것

- 확인하지 못한 것은 「추측」이라고 쓴다.
