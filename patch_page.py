#!/usr/bin/env python3
"""바톤스 미니앱 원본 -> 웹 배포용 index.html 생성기.
원본(mini-apps/secret-succession/index.html)은 건드리지 않는다.
"""
import io
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "mini-apps/secret-succession/index.html"
OUT = pathlib.Path(__file__).resolve().parent / "index.html"

BASE_URL = "https://batons.kr/"
TITLE = "바톤스 · 외식업 인수창업 플랫폼"
DESC = "넘기는 사장님은 제값, 시작하는 사장님은 실패 확률을 낮추는 외식업 인수창업 플랫폼 · 증빙으로 확인한 매출·레시피·단골 위에서 시작 · 선입금 0원 · 매도자 승인에 따른 단계별 정보 공개"

html = SRC.read_text(encoding="utf-8")

# 1) <head> 메타데이터 ------------------------------------------------------
anchor = '<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">'
assert anchor in html, "viewport meta not found"

head_extra = anchor + """
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{base}">
<meta name="theme-color" content="#0E3B2C">
<meta name="robots" content="index, follow">
<meta name="author" content="바톤스 Batons">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<!-- Open Graph (카카오톡·인스타그램·페이스북 공유 카드) -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="바톤스 Batons">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{base}">
<meta property="og:image" content="{base}og.png">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="바톤스 · 외식업 인수창업 플랫폼 소개 이미지">
<meta property="og:locale" content="ko_KR">
<!-- Twitter / X 카드 -->
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{base}og.png">
<!-- 웹폰트: 앱 안에서 쓰던 Pretendard / Hahmlet -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.css">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hahmlet:wght@400;500;600;700&display=swap">
""".format(base=BASE_URL, title=TITLE, desc=DESC)

# 원본의 <title>은 head_extra의 것으로 대체
html = html.replace(anchor, head_extra, 1)
html = html.replace("<title>바톤스 · 외식업 인수창업 플랫폼</title>\n<style>",
                    "<style>", 1)

# 2) 웹 전용 스타일: 테스트 드로어 숨김 + 시범 운영 안내 -------------------
style_anchor = "  .hidden {\n    display: none !important;\n  }\n</style>"
assert style_anchor in html, "style anchor not found"
web_css = """  .hidden {
    display: none !important;
  }

  /* ---- 웹 배포 전용 (앱 화면 아님) ---- */
  /* 내부 테스트용 접수 내역 드로어는 외부 방문자에게 보이지 않게 숨긴다 */
  .owner-drawer {
    display: none !important;
  }

  .web-notice {
    margin: 18px 4px 0;
    padding: 11px 13px;
    border: 1px dashed var(--line);
    border-radius: 12px;
    font-size: 11.5px;
    line-height: 1.65;
    color: var(--ink-faint);
    background: transparent;
  }

  .web-notice strong {
    color: var(--ink-soft);
    font-weight: 700;
  }

  /* 공유 카드용 미리보기는 og.png 사용 */
</style>"""
html = html.replace(style_anchor, web_css, 1)

# 3) 설문 카드 아래 접수 안내 문구 ------------------------------------------
# 접수 전 방문자에게 보이는 기본 문구. 페이지 스크립트의 syncWebNotice()가 접수 완료 화면에서는
# 이 안내를 감춰(카드 안의 접수 안내와 엇갈리지 않게) 다시 보이게 한다.
drawer_anchor = '  <div class="owner-drawer">'
assert drawer_anchor in html, "owner drawer anchor not found"
beta_note = """  <p class="web-notice" id="webNotice">
    ※ 접수된 조건은 <strong>바톤스 담당자에게 바로 전달</strong>됩니다. 연락처를 남겨주시면 담당자가 <strong>영업일 기준 1일 이내로</strong> 전화상담해드립니다.
  </p>

""" + drawer_anchor
html = html.replace(drawer_anchor, beta_note, 1)

# 4) 원본이 mini-app 전용으로 쓰던 흔적 정리 ---------------------------------
html = html.replace('<html lang="ko" data-wide>', '<html lang="ko">', 1)

OUT.write_text(html, encoding="utf-8")
print("wrote", OUT, len(html), "bytes")
