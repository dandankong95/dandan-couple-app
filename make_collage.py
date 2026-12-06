#!/usr/bin/env python3
"""최종 모바일 스크린샷 콜라주 (다운로드용)"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DL = os.path.abspath(os.path.join(HERE, "..", "..", "downloads"))
SERIF = "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.otf"
SANS = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"
PLUM = (74, 51, 80)
SUB = (156, 139, 159)
ROSE = (228, 102, 127)

shots = [
    ("_f1_dday.png", "① 우리 D-day", "다음 100일·기념일까지 자동 계산"),
    ("_f2_quiz.png", "② 오늘의 커문답", "50개 질문 · 매일 하나씩"),
    ("_f3_bingo.png", "③ 데이트 빙고", "체크하고 스토리용 이미지로"),
]

SW, SH = 560, 1211
BEZEL = 13
GAP = 60
MARGIN = 90
TOP = 300
CAP = 96
W = MARGIN * 2 + SW * 3 + GAP * 2
H = TOP + SH + BEZEL * 2 + CAP + 70


def soft_bg(W, H):
    base = Image.new("RGB", (W, H), (255, 246, 241))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.ellipse([-300, -420, 700, 420], fill=(255, 196, 210, 90))
    d.ellipse([W - 700, H - 600, W + 260, H + 200], fill=(198, 178, 255, 80))
    d.ellipse([W * 0.35, -200, W * 0.72, 260], fill=(255, 214, 186, 70))
    ov = ov.filter(ImageFilter.GaussianBlur(120))
    return Image.alpha_composite(base.convert("RGBA"), ov)


def rounded_mask(size, r):
    m = Image.new("L", (size[0] * 2, size[1] * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0] * 2 - 1, size[1] * 2 - 1], radius=r * 2, fill=255)
    return m.resize(size, Image.LANCZOS)


def main():
    img = soft_bg(W, H)
    d = ImageDraw.Draw(img)

    f_title = ImageFont.truetype(SERIF, 86)
    f_sub = ImageFont.truetype(SANS, 33)
    f_url = ImageFont.truetype(SANS, 26)
    f_cap = ImageFont.truetype(SERIF, 34)
    f_cd = ImageFont.truetype(SANS, 24)

    title = "콩닥콩닥 우리 사이"
    tw = d.textlength(title, font=f_title)
    d.text(((W - tw) / 2, 96), title, font=f_title, fill=PLUM)

    sub = "커플 문답 50 · 디데이 · 데이트 빙고"
    sw = d.textlength(sub, font=f_sub)
    d.text(((W - sw) / 2, 208), sub, font=f_sub, fill=SUB)

    x = MARGIN
    for fn, cap, csub in shots:
        shot = Image.open(os.path.join(HERE, fn)).convert("RGB")
        shot = shot.resize((SW, SH), Image.LANCZOS)

        # 그림자
        sh = Image.new("RGBA", (SW + BEZEL * 2 + 80, SH + BEZEL * 2 + 80), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle(
            [40, 40, 40 + SW + BEZEL * 2, 40 + SH + BEZEL * 2], radius=66, fill=(120, 70, 100, 70))
        sh = sh.filter(ImageFilter.GaussianBlur(22))
        img.alpha_composite(sh, (x - 40, TOP - 28))

        # 프레임
        d.rounded_rectangle([x, TOP, x + SW + BEZEL * 2, TOP + SH + BEZEL * 2], radius=58, fill=(52, 42, 58))
        m = rounded_mask((SW, SH), 44)
        img.paste(shot, (x + BEZEL, TOP + BEZEL), m)

        # 캡션
        cw = d.textlength(cap, font=f_cap)
        cy = TOP + SH + BEZEL * 2 + 22
        d.text((x + (SW + BEZEL * 2 - cw) / 2, cy), cap, font=f_cap, fill=PLUM)
        cw2 = d.textlength(csub, font=f_cd)
        d.text((x + (SW + BEZEL * 2 - cw2) / 2, cy + 48), csub, font=f_cd, fill=SUB)

        x += SW + BEZEL * 2 + GAP

    url = "dandankong95.github.io/dandan-couple-app"
    uw = d.textlength(url, font=f_url)
    d.text(((W - uw) / 2, H - 62), url, font=f_url, fill=(190, 176, 190))

    os.makedirs(DL, exist_ok=True)
    out = os.path.join(DL, "커플웹앱_1호_2026-12-06.png")
    img.convert("RGB").save(out, "PNG", optimize=True)
    print("saved", out, img.size)


if __name__ == "__main__":
    main()
