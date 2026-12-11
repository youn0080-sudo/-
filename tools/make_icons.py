#!/usr/bin/env python3
"""한입 사진 압축기 앱 아이콘 생성 — 청록(#0f766e) 바탕에 흰 카메라 + 압축(아래 화살표) 모양.

192x192, 512x512 두 장을 만든다. 마스커블 아이콘으로도 잘리지 않도록
핵심 그림을 가운데 80% 안전 영역 안에 배치한다.
"""
from PIL import Image, ImageDraw

BG = (15, 118, 110, 255)      # #0f766e
FG = (255, 255, 255, 255)     # white

S = 2048  # 작업 해상도 (4x of 512)


def rounded(draw, box, radius, fill):
    draw.rounded_rectangle(box, radius=radius, fill=fill)


def build() -> Image.Image:
    img = Image.new("RGBA", (S, S), BG)
    d = ImageDraw.Draw(img)

    # 안전 영역: 512 기준 약 80% (=409) 안쪽. 작업 해상도 기준 여백 204.
    pad = int(S * 0.10)
    inner = S - 2 * pad                     # 1638

    # 카메라 몸통
    body_top = pad + int(inner * 0.16)
    body_bottom = S - pad - int(inner * 0.06)
    body_left = pad + int(inner * 0.02)
    body_right = S - pad - int(inner * 0.02)
    rounded(d, (body_left, body_top, body_right, body_bottom), radius=int(inner * 0.13), fill=FG)

    # 위쪽 뷰파인더 돌출부
    bump_w = int(inner * 0.30)
    bump_h = int(inner * 0.11)
    bump_left = (S - bump_w) // 2
    rounded(
        d,
        (bump_left, body_top - bump_h // 2, bump_left + bump_w, body_top + int(inner * 0.06)),
        radius=int(bump_h * 0.45),
        fill=FG,
    )

    # 렌즈 (청록 원)
    cx = S // 2
    cy = int((body_top + body_bottom) / 2) + int(inner * 0.02)
    r_outer = int(inner * 0.285)
    d.ellipse((cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer), fill=BG)

    # 렌즈 안의 압축 표시: 아래 화살표 + 받침선 (흰색)
    arrow_top = cy - int(r_outer * 0.52)
    arrow_bottom = cy + int(r_outer * 0.30)
    stem_w = int(r_outer * 0.20)
    d.rectangle(
        (cx - stem_w // 2, arrow_top, cx + stem_w // 2, arrow_bottom - int(r_outer * 0.16)),
        fill=FG,
    )
    head_w = int(r_outer * 0.62)
    head_h = int(r_outer * 0.34)
    d.polygon(
        [
            (cx - head_w // 2, arrow_bottom - head_h),
            (cx + head_w // 2, arrow_bottom - head_h),
            (cx, arrow_bottom),
        ],
        fill=FG,
    )
    # 받침선
    line_w = int(r_outer * 0.80)
    line_h = int(r_outer * 0.11)
    line_y = cy + int(r_outer * 0.50)
    rounded(d, (cx - line_w // 2, line_y, cx + line_w // 2, line_y + line_h), radius=line_h // 2, fill=FG)

    # 섬광등
    flash = int(inner * 0.075)
    fx = body_right - int(inner * 0.10) - flash
    fy = body_top + int(inner * 0.085)
    rounded(d, (fx, fy, fx + flash, fy + flash), radius=int(flash * 0.35), fill=BG)

    return img


def main() -> None:
    base = build()
    for size in (512, 192):
        out = base.resize((size, size), Image.LANCZOS)
        path = f"icon-{size}.png"
        out.save(path, "PNG", optimize=True)
        print("wrote", path, out.size)


if __name__ == "__main__":
    main()
