#!/usr/bin/env python3
"""바톤스 미니앱 원본 -> 웹 배포용 index.html 생성기.
원본(mini-apps/secret-succession/index.html)은 건드리지 않는다.

주의: 이 스크립트를 다시 돌리면 index.html이 통째로 새로 만들어진다.
그래서 검색·AI 노출용으로 직접 넣었던 항목(네이버 소유확인 메타 태그,
llms.txt alternate 링크, JSON-LD Organization/WebSite/WebPage/Service/FAQPage)은
반드시 이 스크립트 안에도 함께 유지해야 한다. (2026-12-24 추가)
"""
import io
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "mini-apps/secret-succession/index.html"
OUT = pathlib.Path(__file__).resolve().parent / "index.html"

BASE_URL = "https://batons.kr/"
TITLE = "바톤스 · 외식업 인수창업 플랫폼"
DESC = "넘기는 사장님은 제값, 시작하는 사장님은 실패 확률을 낮추는 외식업 인수창업 플랫폼 · 증빙으로 확인한 매출·레시피·단골 위에서 시작 · 선입금 0원 · 매도자 승인에 따른 단계별 정보 공개"
NAVER_VERIFICATION = "d8b4680ba0d194f593f316da3fa78c109b08403a"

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
<meta name="naver-site-verification" content="{naver}" />
<meta name="author" content="바톤스 Batons">
<link rel="alternate" type="text/plain" href="{base}llms.txt" title="Batons LLMs.txt">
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
""".format(base=BASE_URL, title=TITLE, desc=DESC, naver=NAVER_VERIFICATION)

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

# 5) JSON-LD 구조화 데이터 (검색·AI 검색 노출) -------------------------------
# 2026-12-24 추가: sameAs(인스타·유튜브), areaServed(서울·경기 중심), Service(정찰제 수수료),
# FAQPage 질문 보강. 화면 본문·UI는 건드리지 않고 <head>에만 넣는다.
AREA_SERVED = [
    {"@type": "AdministrativeArea", "name": "서울특별시"},
    {"@type": "AdministrativeArea", "name": "경기도"},
    {"@type": "Country", "name": "대한민국"},
]

FAQ = [
    {
        "q": "바톤스는 어떤 서비스인가요?",
        "a": "바톤스는 외식업 인수창업 플랫폼입니다. 넘기는 사장님은 제값을 받고, 시작하는 사장님은 실패 확률을 낮추도록 매출·레시피·단골 등 증빙으로 확인된 가게를 연결합니다. 선입금·가입비 0원으로 접수와 전화 상담을 진행합니다.",
    },
    {
        "q": "어느 지역에서 이용할 수 있나요?",
        "a": "서울·경기를 중심으로 운영하며 전국에서 접수할 수 있습니다. 초기 집중 지역은 서울·경기입니다.",
    },
    {
        "q": "수수료는 얼마인가요?",
        "a": "매수자 권리금 수수료는 0원이고, 매도자 수수료는 권리금의 2% 정찰제입니다. 부가세와 임대차 중개보수는 별도입니다. 거래가 성사되기 전까지 어떤 비용도 먼저 받지 않으며, 선입금·가입비는 0원입니다.",
    },
    {
        "q": "권리금은 어떻게 정하나요?",
        "a": "바톤스는 권리금을 임의로 산정하지 않습니다. 매도자가 희망 권리금을 직접 제시하거나 '아직 미정·시세 협의'로 접수하면, 상권 바닥권리·매출 증빙·시설 감가 등을 정리한 매장 가치 분석 리포트로 양측이 납득하는 협상을 돕습니다.",
    },
    {
        "q": "가게 상호가 외부에 공개되나요?",
        "a": "상호는 비공개가 원칙입니다. 전화 상담과 비밀유지서약(NDA)을 마친 인수자에게도 사장님 승인 후에만 상호를 공개합니다.",
    },
    {
        "q": "거래는 어떤 순서로 진행되나요?",
        "a": "① 접수 및 전화 상담(영업일 기준 1일 이내) → ② 매칭·NDA·사장님 승인 후 상호 공개 → ③ 권리금 가계약(임대차·프랜차이즈 본사 승계 불발 시 계약금 100% 반환) → ④ 사전 매장 확인·일반 인계(핵심 레시피는 임대인 동의 확인 후 마지막) → ⑤ 제휴 공인중개사 합류·임대차 본계약일에 권리금 잔금 100% 정산.",
    },
    {
        "q": "계약이 불발되면 가계약금은 어떻게 되나요?",
        "a": "권리금 가계약 단계에서 임대차 계약 또는 프랜차이즈 본사 승계가 불발되면 가계약금은 100% 반환됩니다.",
    },
    {
        "q": "프랜차이즈 가게도 인수할 수 있나요?",
        "a": "프랜차이즈 매장은 인수자와 가맹본부(본사)의 승계 동의가 필요한 경우가 있습니다. 바톤스는 본사 승계 가능 여부를 확인하며, 본사 승계가 불발되면 가계약 단계의 계약금을 100% 반환합니다.",
    },
    {
        "q": "공인중개사는 어떤 역할을 하나요?",
        "a": "상가 임대차 본계약과 확인설명은 제휴 공인중개사가 담당하며, 법정 중개보수 100%는 계약을 맡은 공인중개사가 수령합니다. 바톤스는 권리금·인수인계 컨설팅만 담당하고, 임대차 중개보수를 나누거나 계약서를 대신 작성하지 않습니다.",
    },
    {
        "q": "기존 점포 중개업체와 무엇이 다른가요?",
        "a": "바톤스는 매수자 권리금 수수료 0원, 매도자 2% 정찰제(부가세 및 임대차 중개보수 별도)라는 미리 정해진 수수료 구조를 쓰고, 거래 성사 전에는 비용을 받지 않습니다. 기존 점포 중개업체나 동네 부동산은 업체·거래마다 요율과 비용 구조가 다를 수 있으므로, 비교할 때는 매수자·매도자가 각각 내는 총비용과 임대차 중개보수가 별도인지 함께 확인하는 것이 좋습니다.",
    },
    {
        "q": "접수 후 상담은 언제 받을 수 있나요?",
        "a": "홈페이지(batons.kr)에서 접수하면 담당자가 영업일 기준 1일 이내로 전화 상담을 드립니다. 매도자는 지역·업종, 희망 권리금(또는 '아직 미정·시세 협의'), 연락처만 적으면 접수되며, 세부 조건은 전화로 확인합니다.",
    },
]

SEO_GRAPH = {
    "@context": "https://schema.org",
    "@graph": [
        {
            "@type": "Organization",
            "@id": "https://batons.kr/#organization",
            "name": "바톤스",
            "alternateName": ["Batons", "바톤스 Batons"],
            "url": "https://batons.kr/",
            "logo": {
                "@type": "ImageObject",
                "url": "https://batons.kr/og.png",
                "width": 1200,
                "height": 630,
            },
            "description": "외식업 인수창업 플랫폼. 매수자 권리금 수수료 0원·매도자 2% 정찰제로 검증된 외식업 매장의 인수창업을 연결합니다.",
            "sameAs": [
                "https://www.instagram.com/batons.kr/",
                "https://www.youtube.com/@batons_kr",
            ],
            "areaServed": AREA_SERVED,
            "knowsLanguage": "ko-KR",
            "contactPoint": {
                "@type": "ContactPoint",
                "contactType": "customer service",
                "url": "https://batons.kr/",
                "availableLanguage": "ko",
            },
            "makesOffer": {"@id": "https://batons.kr/#service"},
        },
        {
            "@type": "WebSite",
            "@id": "https://batons.kr/#website",
            "url": "https://batons.kr/",
            "name": "바톤스",
            "alternateName": "Batons",
            "description": "외식업 인수창업 플랫폼",
            "inLanguage": "ko-KR",
            "publisher": {"@id": "https://batons.kr/#organization"},
        },
        {
            "@type": "WebPage",
            "@id": "https://batons.kr/#webpage",
            "url": "https://batons.kr/",
            "name": TITLE,
            "description": DESC,
            "inLanguage": "ko-KR",
            "isPartOf": {"@id": "https://batons.kr/#website"},
            "about": {"@id": "https://batons.kr/#organization"},
            "primaryImageOfPage": {"@type": "ImageObject", "url": "https://batons.kr/og.png"},
            "mainEntity": {"@id": "https://batons.kr/#faq"},
        },
        {
            "@type": "Service",
            "@id": "https://batons.kr/#service",
            "name": "바톤스 외식업 인수창업",
            "serviceType": "외식업 인수창업 · 권리금 및 인수인계 컨설팅",
            "url": "https://batons.kr/",
            "provider": {"@id": "https://batons.kr/#organization"},
            "areaServed": AREA_SERVED,
            "availableLanguage": "ko",
            "description": "외식업 가게를 넘기려는 매도자와 운영 중인 가게를 이어받으려는 매수자를 연결하는 인수창업 서비스입니다. 상호 비공개·NDA 후 사장님 승인 공개, 권리금 직접 제시(임의 산정 없음), 매수자 권리금 수수료 0원·매도자 2% 정찰제(부가세 및 임대차 중개보수 별도)로 진행합니다.",
            "audience": [
                {"@type": "Audience", "audienceType": "매도자 — 외식업 가게를 넘기려는 사장님"},
                {"@type": "Audience", "audienceType": "매수자 — 외식업 인수창업을 시작하려는 창업자"},
            ],
            "offers": [
                {
                    "@type": "Offer",
                    "name": "매수자 권리금 수수료 0원",
                    "description": "매수자 권리금 수수료는 0원입니다. 거래 성사 전 선비용 없음(선입금·가입비 0원).",
                    "price": "0",
                    "priceCurrency": "KRW",
                    "seller": {"@id": "https://batons.kr/#organization"},
                },
                {
                    "@type": "Offer",
                    "name": "매도자 수수료 2% 정찰제",
                    "description": "권리금의 2% 정찰제 수수료입니다. 부가세 및 임대차 중개보수는 별도이며, 거래가 성사될 때에만 발생합니다.",
                    "priceSpecification": {
                        "@type": "PriceSpecification",
                        "description": "권리금의 2% (부가세 별도)",
                        "priceCurrency": "KRW",
                    },
                    "seller": {"@id": "https://batons.kr/#organization"},
                },
            ],
        },
        {
            "@type": "FAQPage",
            "@id": "https://batons.kr/#faq",
            "url": "https://batons.kr/",
            "inLanguage": "ko-KR",
            "isPartOf": {"@id": "https://batons.kr/#website"},
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": item["q"],
                    "acceptedAnswer": {"@type": "Answer", "text": item["a"]},
                }
                for item in FAQ
            ],
        },
    ],
}

json_ld = (
    '<script type="application/ld+json">\n'
    + json.dumps(SEO_GRAPH, ensure_ascii=False, indent=2)
    + "\n</script>\n"
)
head_close = "</head>"
assert html.count(head_close) == 1, "head close anchor not unique"
html = html.replace(head_close, json_ld + head_close, 1)

OUT.write_text(html, encoding="utf-8")
print("wrote", OUT, len(html), "bytes")
