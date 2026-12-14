#!/usr/bin/env python3
"""바톤스 공유 카드(og.png 1200x630) + 파비콘 생성."""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
SERIF = "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.ttf"
SANS = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf"

W, H = 1200, 630
TOP = (14, 59, 44)      # #0E3B2C
BOT = (28, 95, 73)      # #1C5F49
GOLD = (232, 193, 112)
CREAM = (249, 247, 241)

img = Image.new("RGB", (W, H), TOP)
d = ImageDraw.Draw(img)

# 대각선 그라데이션
for y in range(H):
    t = y / (H - 1)
    for_x = 0
    col = tuple(int(TOP[i] + (BOT[i] - TOP[i]) * t) for i in range(3))
    d.line([(0, y), (W, y)], fill=col)

# 우상단 골드 글로우
glow = Image.new("L", (W, H), 0)
gd = ImageDraw.Draw(glow)
gd.ellipse([W - 430, -250, W + 130, 310], fill=90)
glow = glow.filter(ImageFilter.GaussianBlur(90))
img.paste(Image.new("RGB", (W, H), GOLD), (0, 0), glow)
d = ImageDraw.Draw(img)

# 가는 테두리
d.rounded_rectangle([24, 24, W - 25, H - 25], radius=26, outline=(255, 255, 255, 40), width=2)


def font(path, size):
    return ImageFont.truetype(path, size)


def text(x, y, s, f, fill, anchor="la", stroke=0):
    d.text((x, y), s, font=f, fill=fill, anchor=anchor,
           stroke_width=stroke, stroke_fill=fill)


# 상단 브랜드
d.rounded_rectangle([72, 66, 128, 122], radius=17, fill=(10, 40, 30))
text(100, 94, "B", font(SERIF, 34), GOLD, anchor="mm")
text(146, 78, "바톤스", font(SANS, 34), CREAM, stroke=1)
text(150, 116, "B A T O N S", font(SANS, 15), GOLD)
d.line([72, 160, W - 72, 160], fill=(255, 255, 255, 46), width=1)

# 헤드라인
f_h1 = font(SERIF, 62)
f_h1b = font(SERIF, 66)
text(72, 196, "집기 헐값 처분 대신,", f_h1, CREAM, stroke=1)
text(72, 288, "1년 순수익으로", f_h1b, GOLD, stroke=1)
text(72 + 452, 288, "제값 받기", f_h1b, CREAM, stroke=1)

# 서브
text(72, 392, "알짜 음식점 통인수 플랫폼 · 바톤스", font(SANS, 30), (205, 226, 214))

# 배지들
badges = ["선입금 0원", "방문 전 상호 비공개", "매수자 수수료 0원"]
x = 72
f_b = font(SANS, 22)
for b in badges:
    tw = d.textlength(b, font=f_b)
    d.rounded_rectangle([x, 462, x + tw + 44, 516], radius=27,
                        fill=(45, 82, 66), outline=(232, 193, 112), width=2)
    text(x + 22, 489, b, f_b, GOLD, anchor="lm")
    x += tw + 44 + 14

# 하단 주소
text(W - 72, H - 62, "mf888m2gz5-coder.github.io/batons", font(SANS, 19), (150, 180, 166), anchor="ra")

img.save(HERE / "og.png", optimize=True)

# --- 파비콘 ---
icon = Image.new("RGB", (180, 180), (14, 59, 44))
idr = ImageDraw.Draw(icon)
idr.rounded_rectangle([6, 6, 174, 174], radius=44, fill=(17, 68, 51))
idr.rounded_rectangle([6, 6, 174, 174], radius=44, outline=GOLD, width=4)
idr.text((90, 92), "B", font=font(SERIF, 108), fill=GOLD, anchor="mm")
icon.save(HERE / "apple-touch-icon.png", optimize=True)
icon.resize((64, 64), Image.LANCZOS).save(HERE / "favicon-64.png", optimize=True)

# --- SVG 파비콘 ---
(HERE / "favicon.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 180" role="img" aria-label="바톤스">'
    '<rect width="180" height="180" rx="44" fill="#113F33"/>'
    '<rect x="4" y="4" width="172" height="172" rx="42" fill="none" stroke="#E8C170" stroke-width="4"/>'
    '<text x="90" y="126" font-family="Georgia, serif" font-size="112" font-weight="700" '
    'fill="#E8C170" text-anchor="middle">B</text></svg>',
    encoding="utf-8",
)

print("ok")
