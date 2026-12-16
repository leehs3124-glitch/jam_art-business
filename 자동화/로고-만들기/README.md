# 로고 만들기 도구

## 무엇을 하나요?

브랜딩 폴더의 로고 시안 5가지(`브랜딩/로고-시안/`)를 만든 설계도입니다.
색 코드나 글자를 바꾼 뒤 다시 돌리면, 새 SVG(원본)와 PNG(그림) 파일이 한 번에 만들어집니다.
사장님이 직접 돌릴 필요는 없고, Claude에게 "로고 색 바꿔 줘"라고 하시면 이 도구로 다시 만들어 드립니다.

## 어떻게 쓰나요? (Claude나 개발자용)

1. 글꼴 파일을 `/tmp/fonts/`에 받습니다: 고운바탕(Bold, Regular), 고운돋움, 나눔명조 Bold, Cormorant Garamond(SemiBold), Jost(Light, Medium).
   (Google Fonts 공개 저장소 `google/fonts`의 `ofl/` 폴더에 있습니다. 가변 글꼴은 fontTools로 굵기를 고정해 저장합니다.)
2. `pip install fonttools` 후 `python3 gen.py 출력폴더` → SVG 10개가 만들어집니다.
3. `node render.js 출력폴더 PNG폴더 5 transparent` → 투명 배경 PNG가 만들어집니다. (Playwright 필요)

- 색은 `gen.py` 안의 `P1`~`P5`에서 바꿉니다. `light`가 밝은 배경용, `dark`가 어두운 배경용입니다.
