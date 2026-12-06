"""
Picture card for a shared recipe (1200 x 630 PNG).

Social apps (WhatsApp, Facebook, Pinterest, X) show this image as the
link preview. It shows the recipe name, goal, timing and four nutrition
numbers. It never shows the owner.
"""

from __future__ import annotations

import io
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1200, 630
TEAL = (14, 165, 164)
TEAL_DARK = (11, 127, 126)
INK = (26, 53, 50)
WHITE = (255, 255, 255)
SOFT = (230, 246, 245)

_FONT_DIR = Path(__file__).resolve().parent / "static" / "fonts"


@lru_cache(maxsize=32)
def _font(weight: str, size: int):
    return ImageFont.truetype(str(_FONT_DIR / f"Inter-{weight}.otf"), size)


def _text_width(draw, text, font):
    left, _, right, _ = draw.textbbox((0, 0), text, font=font)
    return right - left


def _wrap(draw, text, font, max_width, max_lines):
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = f"{current} {word}".strip()
        if _text_width(draw, trial, font) <= max_width:
            current = trial
            continue
        if current:
            lines.append(current)
        current = word
        if len(lines) == max_lines:
            break
    if current and len(lines) < max_lines:
        lines.append(current)
    used = " ".join(lines).split()
    if len(used) < len(words) and lines:
        last = lines[-1]
        while last and _text_width(draw, last + "…", font) > max_width:
            last = last[:-1].rstrip()
        lines[-1] = last + "…"
    return lines


def _fit_title(draw, title, max_width):
    for size in (84, 76, 68, 60, 54):
        font = _font("Bold", size)
        lines = _wrap(draw, title, font, max_width, 2)
        if len(lines) <= 2 and not lines[-1].endswith("…"):
            return font, lines
    font = _font("Bold", 54)
    return font, _wrap(draw, title, font, max_width, 2)


def render_share_card(name, goal="", timing="", stats=()):
    """Return PNG bytes. stats: up to 4 (value_text, label) pairs."""
    image = Image.new("RGB", (WIDTH, HEIGHT), TEAL)
    draw = ImageDraw.Draw(image)

    # Soft background circles, matching the site's hero style.
    draw.ellipse((880, -160, 1360, 320), fill=(30, 175, 174))
    draw.ellipse((-140, 430, 260, 830), fill=(26, 171, 170))

    left = 72
    max_width = WIDTH - left * 2

    draw.text((left, 56), "PureFyul", font=_font("Bold", 40), fill=WHITE)
    draw.text(
        (left, 112), "SHARED SMOOTHIE RECIPE",
        font=_font("Medium", 22), fill=SOFT,
    )

    title = " ".join(str(name or "Smoothie").split()) or "Smoothie"
    title_font, lines = _fit_title(draw, title, max_width)
    y = 168
    line_height = int(title_font.size * 1.12)
    for line in lines:
        draw.text((left, y), line, font=title_font, fill=WHITE)
        y += line_height

    tag_text = "  ·  ".join(part for part in (goal, timing) if part)
    if tag_text:
        draw.text((left, y + 12), tag_text, font=_font("Medium", 30),
                  fill=SOFT)

    stats = [s for s in stats if s and s[0]][:4]
    if stats:
        gap = 20
        box_w = (max_width - gap * 3) // 4
        box_h = 112
        top = HEIGHT - 72 - box_h
        for index, (value, label) in enumerate(stats):
            x = left + index * (box_w + gap)
            draw.rounded_rectangle(
                (x, top, x + box_w, top + box_h), radius=22, fill=WHITE
            )
            value_font = _font("Bold", 44)
            label_font = _font("Medium", 20)
            vw = _text_width(draw, value, value_font)
            lw = _text_width(draw, label, label_font)
            draw.text((x + (box_w - vw) / 2, top + 16), value,
                      font=value_font, fill=INK)
            draw.text((x + (box_w - lw) / 2, top + 74), label,
                      font=label_font, fill=TEAL_DARK)

    buffer = io.BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()
