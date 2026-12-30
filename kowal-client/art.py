"""Kowadlo, mlot i sztabka malowane w Pillow (w 3x wiekszej rozdzielczosci, potem wygladzane)."""
from PIL import Image, ImageDraw, ImageFilter

S = 3  # nadprobkowanie
RAISE = 54  # o ile stopni unosi sie mlot
STEPS = 24
REACH = 140  # od dloni do srodka obucha


def _rgb(color):
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))


def _scaled(points):
    return [(x * S, y * S) for x, y in points]


def _metal(image, points, stops, outline=(20, 18, 30)):
    """Wielokat wypelniony pionowym gradientem: stops = [(0..1, kolor), ...]."""
    points = _scaled(points)
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).polygon(points, fill=255)
    left, top, right, bottom = mask.getbbox()
    strip = Image.new("RGBA", (1, bottom - top))
    for y in range(bottom - top):
        t = y / max(1, bottom - top - 1)
        for (a, c1), (b, c2) in zip(stops, stops[1:]):
            if a <= t <= b:
                f = (t - a) / (b - a or 1)
                strip.putpixel((0, y), (*[int(p + (q - p) * f) for p, q in zip(c1, c2)], 255))
    fill = Image.new("RGBA", image.size, (0, 0, 0, 0))
    fill.paste(strip.resize((right - left, bottom - top)), (left, top))
    image.paste(fill, (0, 0), mask)
    ImageDraw.Draw(image).line(points + [points[0]], fill=outline, width=2 * S, joint="curve")


def _finish(image, scale):
    size = (max(1, round(image.width / S * scale)), max(1, round(image.height / S * scale)))
    return image.resize(size, Image.LANCZOS)


STEEL = [(0, (150, 152, 176)), (0.3, (98, 98, 122)), (0.55, (150, 148, 170)), (1, (44, 42, 62))]


def anvil(accent, scale):
    """Obraz 240x110; lewy gorny rog w scenie to (360, 180), lico na y=10."""
    image = Image.new("RGBA", (240 * S, 110 * S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    # pien pod kowadlem
    _metal(image, [(66, 72), (178, 72), (186, 108), (58, 108)],
           [(0, (128, 82, 46)), (1, (52, 30, 20))])
    draw = ImageDraw.Draw(image)
    for x in range(74, 178, 13):
        draw.line(_scaled([(x, 76), (x - 3, 106)]), fill=(62, 36, 22), width=2 * S)
    _metal(image, [(62, 84), (181, 84), (182, 91), (61, 91)], [(0, (110, 110, 128)), (1, (48, 46, 62))])

    # korpus: rog, podstawa i przewezenie
    horn = [(74, 12), (52, 13), (30, 16), (12, 20), (2, 25), (14, 28), (34, 34), (54, 37), (74, 38)]
    _metal(image, horn, STEEL)
    _metal(image, [(96, 36), (156, 36), (146, 50), (150, 58), (166, 64), (86, 64), (102, 58), (106, 50)], STEEL)
    _metal(image, [(80, 62), (172, 62), (180, 74), (72, 74)], STEEL)
    _metal(image, [(72, 16), (206, 16), (206, 30), (196, 38), (80, 38), (72, 34)], STEEL)
    _metal(image, [(72, 10), (208, 10), (208, 17), (72, 17)],
           [(0, (246, 246, 255)), (1, (158, 160, 188))])
    draw = ImageDraw.Draw(image)
    draw.line(_scaled([(6, 24), (30, 17), (72, 13)]), fill=(225, 226, 245), width=2 * S)
    for x, y in ((188, 25), (178, 25)):
        draw.ellipse(_scaled([(x, y), (x + 5, y + 5)]), fill=(24, 22, 36))
    for x in (88, 158):
        draw.ellipse(_scaled([(x, 66), (x + 4, 70)]), fill=(200, 200, 220))

    # swiecaca runa "K"
    rune = Image.new("RGBA", image.size, (0, 0, 0, 0))
    pen = ImageDraw.Draw(rune)
    for line in ([(120, 20), (120, 36)], [(133, 20), (121, 28), (133, 36)]):
        pen.line(_scaled(line), fill=(*_rgb(accent), 255), width=3 * S, joint="curve")
    image.alpha_composite(rune.filter(ImageFilter.GaussianBlur(5 * S)))
    image.alpha_composite(rune.filter(ImageFilter.GaussianBlur(2 * S)))
    image.alpha_composite(rune)
    return _finish(image, scale)


def hammer_frames(accent, scale):
    """Klatki zamachu: 0 = na kowadle. Srodek obrazka to dlon (os obrotu)."""
    size = 400
    c = size // 2
    image = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    _metal(image, [(c - 122, c - 7), (c + 34, c - 9), (c + 40, c), (c + 34, c + 9), (c - 122, c + 7)],
           [(0, (190, 132, 78)), (0.5, (136, 86, 46)), (1, (72, 42, 24))])
    draw = ImageDraw.Draw(image)
    for x in range(c - 22, c + 30, 9):  # skorzany oplot
        draw.line(_scaled([(x, c - 9), (x + 7, c + 9)]), fill=(46, 26, 22), width=5 * S)
    draw.ellipse(_scaled([(c + 32, c - 11), (c + 52, c + 11)]), fill=(*_rgb(accent), 255),
                 outline=(20, 18, 30), width=2 * S)

    head = c - REACH
    _metal(image, [(head - 22, c - 30), (head + 22, c - 30), (head + 22, c + 24), (head - 22, c + 24)],
           [(0, (210, 212, 232)), (0.2, (128, 128, 156)), (0.5, (170, 168, 192)), (1, (60, 58, 82))])
    for top, bottom in ((c - 38, c - 28), (c + 22, c + 32)):  # stalowe okucia
        _metal(image, [(head - 26, top), (head + 26, top), (head + 26, bottom), (head - 26, bottom)],
               [(0, (236, 236, 250)), (1, (90, 90, 116))])
    band = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ImageDraw.Draw(band).rectangle(_scaled([(head - 22, c - 8), (head + 22, c + 2)]), fill=(*_rgb(accent), 255))
    image.alpha_composite(band.filter(ImageFilter.GaussianBlur(4 * S)))
    image.alpha_composite(band)

    work = min(S, max(1.2, scale * 1.3))
    image = image.resize((round(size * work),) * 2, Image.LANCZOS)
    final = (round(size * scale),) * 2
    frames = []
    for step in range(STEPS + 1):
        angle = RAISE * step / STEPS
        turned = image.rotate(-angle, resample=Image.BICUBIC, center=(c * work, c * work))
        frames.append(turned.resize(final, Image.BILINEAR))
    return frames


def ingot_frames(scale, levels=8):
    """Sztabka od ciemnoczerwonej do bialej. Obraz 130x60, sztabka na srodku."""
    frames = []
    for level in range(levels):
        heat = level / (levels - 1)
        hot = (255, int(80 + 170 * heat), int(20 + 190 * heat * heat))
        image = Image.new("RGBA", (130 * S, 60 * S), (0, 0, 0, 0))
        glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse(_scaled([(24, 16), (106, 46)]), fill=(255, 130, 30, int(90 + 160 * heat)))
        image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(9 * S)))
        _metal(image, [(38, 24), (92, 24), (98, 36), (32, 36)],
               [(0, (255, 245, 200)), (0.4, hot), (1, (190, 50, 10))], outline=(120, 30, 10))
        frames.append(_finish(image, scale))
    return frames
