"""Draw static/og.jpg, the home page's link preview: five of the home card's
cards (static/deck/) dealt on the world map, drawn like a shared card.

    uv run python scripts/render_og.py
"""

import math
import os

from memi_engine.og import SCALE as S, _badge, _place, _seal, icon_image
from PIL import Image, ImageDraw, ImageOps

STATIC = os.path.join(os.path.dirname(__file__), "..", "memi", "static")
W, H = 1200, 630
BG = (244, 243, 241, 255)
TEAL = "#0d9488"
CARD_W, CARD_H, SEAL = 230, 300, 104
HAND = [  # (picture, question)
    ("eiffel", "what is it?"),
    ("frida", "who is it?"),
    ("redpanda", "what is it?"),
    ("pearl", "what is it?"),
    ("saturn", "what is it?"),
]
SPOTS = [
    (-12, (95, 150)),
    (-5, (300, 120)),
    (2, (505, 105)),
    (7, (710, 120)),
    (13, (915, 150)),
]


def card(name):
    layer = Image.new("RGBA", (CARD_W * S, CARD_H * S))
    draw = ImageDraw.Draw(layer)
    draw.rounded_rectangle(
        (0, 0, CARD_W * S - 1, CARD_H * S - 1), radius=18 * S, fill="white"
    )
    size = ((CARD_W - 24) * S, (CARD_H - 24) * S)
    picture = Image.open(os.path.join(STATIC, "deck", name + ".jpg")).convert("RGB")
    picture = ImageOps.fit(picture, size, Image.Resampling.LANCZOS).convert("RGBA")
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, *size), 12 * S, fill=255)
    picture.putalpha(mask)
    layer.alpha_composite(picture, (12 * S, 12 * S))
    _badge(ImageDraw.Draw(layer), 22, 22, 40)
    return layer


def main():
    canvas = Image.new("RGBA", (W * S, H * S), BG)
    world = Image.open(os.path.join(STATIC, "map-world.png")).convert("RGBA")
    world = world.resize((W * S, round(world.height * W * S / world.width)))
    tint = Image.new("RGBA", world.size, TEAL)
    tint.putalpha(world.getchannel("A").point(lambda v: round(v * 0.35)))
    canvas.alpha_composite(tint, (0, (H * S - tint.height) // 2))
    for (name, _), (angle, (x, y)) in zip(HAND, SPOTS, strict=True):
        _place(canvas, card(name), x * S, y * S, angle, (8 * S, 28 * S, 0.35))
    for (_, question), (angle, (x, y)) in zip(HAND, SPOTS, strict=True):
        # The seal sits on the card's top edge, right of centre, turned with it.
        cx, cy = x + CARD_W / 2, y + CARD_H / 2
        dx, dy = CARD_W * 0.28, -CARD_H / 2
        r = math.radians(angle)
        px = cx + dx * math.cos(r) - dy * math.sin(r)
        py = cy + dx * math.sin(r) + dy * math.cos(r)
        _seal(
            canvas,
            round((px - SEAL / 2) * S),
            round((py - SEAL / 2) * S),
            SEAL,
            angle + 6,
            question,
            30,
        )
    badge = icon_image(112 * S, TEAL)
    canvas.alpha_composite(badge, (24 * S, (H - 24 - 112) * S))
    out = canvas.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    out.save(os.path.join(STATIC, "og.jpg"), "JPEG", quality=88, optimize=True)


if __name__ == "__main__":
    main()
