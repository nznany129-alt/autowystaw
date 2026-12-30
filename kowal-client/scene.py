"""Nieruchome tlo kuzni malowane w Pillow (niebo, zorza, gory, napis)."""
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H = 1000, 290


def _rgb(color):
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))


def _font(names, size):
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def _glow(image, shape, box, color, alpha, blur):
    layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
    getattr(ImageDraw.Draw(layer), shape)(box, fill=(*color, alpha))
    image.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))


def render(accent, version):
    rng = random.Random(21)  # zawsze ten sam krajobraz
    tint = _rgb(accent)

    # niebo: plynny gradient
    sky = Image.new("RGBA", (1, H))
    stops = [(0, (6, 5, 18)), (0.45, (24, 14, 46)), (0.75, (66, 24, 62)), (1, (150, 52, 40))]
    for y in range(H):
        t = y / (H - 1)
        for (a, c1), (b, c2) in zip(stops, stops[1:]):
            if a <= t <= b:
                f = (t - a) / (b - a)
                sky.putpixel((0, y), (*[int(p + (q - p) * f) for p, q in zip(c1, c2)], 255))
    image = sky.resize((W, H))

    # zorza w kolorze motywu i turkusie
    for color, base, alpha in ((tint, 70, 150), ((40, 220, 190), 45, 90), (tint, 110, 85)):
        points, y = [], base
        for x in range(-50, W + 100, 70):
            y = max(10, min(150, y + rng.randint(-28, 28)))
            points.append((x, y))
        ribbon = points + [(x, y + 34) for x, y in reversed(points)]
        _glow(image, "polygon", ribbon, color, alpha, 18)

    draw = ImageDraw.Draw(image)
    for _ in range(170):
        x, y = rng.randrange(W), rng.randrange(170)
        draw.point((x, y), fill=(255, 255, 255, rng.randint(60, 200)))

    # ksiezyc z poswiata
    _glow(image, "ellipse", (826, 4, 934, 112), (190, 180, 255), 110, 20)
    draw = ImageDraw.Draw(image)
    draw.ellipse((855, 33, 905, 83), fill=(236, 232, 255))
    for x, y, r in ((868, 46, 7), (888, 62, 5), (872, 68, 3)):
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(196, 188, 226))

    # trzy warstwy blokowych gor, im blizej tym ciemniej
    for color, base, step, fog in (((52, 30, 72), 205, 14, 50), ((33, 19, 48), 232, 12, 35), ((18, 11, 28), 258, 10, 0)):
        height = 3
        for x in range(0, W, step):
            height = max(0, min(7, height + rng.choice((-1, -1, 0, 1, 1))))
            draw.rectangle((x, base - height * step, x + step, H), fill=color)
        if fog:
            _glow(image, "rectangle", (0, base - 6, W, base + 26), (170, 80, 110), fog, 14)
            draw = ImageDraw.Draw(image)

    # kuznia: dom z kominem i cieplymi oknami
    draw.rectangle((775, 190, 905, 262), fill=(14, 9, 20))
    for i in range(6):
        draw.rectangle((765 + i * 12, 182 - i * 8, 915 - i * 12, 190 - i * 8), fill=(24, 14, 32))
    draw.rectangle((875, 128, 893, 170), fill=(24, 14, 32))
    for x in (792, 862):
        _glow(image, "ellipse", (x - 22, 190, x + 48, 260), (255, 140, 40), 100, 12)
        draw = ImageDraw.Draw(image)
        draw.rectangle((x, 208, x + 26, 234), fill=(255, 184, 70))
        draw.line((x + 13, 208, x + 13, 234), fill=(60, 30, 20), width=3)
        draw.line((x, 221, x + 26, 221), fill=(60, 30, 20), width=3)

    # blask lawy i kowadla
    _glow(image, "ellipse", (470, 110, 790, 330), (255, 120, 30), 95, 40)
    _glow(image, "rectangle", (0, 248, W, H), (255, 110, 20), 150, 14)

    # kowadlo
    draw = ImageDraw.Draw(image)
    draw.polygon([(520, 196), (566, 190), (710, 190), (710, 214), (566, 214)], fill=(126, 126, 150))
    draw.rectangle((566, 190, 710, 195), fill=(214, 214, 236))
    draw.polygon([(598, 214), (672, 214), (660, 242), (610, 242)], fill=(78, 78, 100))
    draw.rectangle((578, 242, 692, 264), fill=(58, 58, 78))
    draw.rectangle((578, 242, 692, 246), fill=(104, 104, 128))

    # napis ze swieceniem
    big = _font(("impact.ttf", "DejaVuSans-Bold.ttf"), 76)
    small = _font(("segoeuib.ttf", "DejaVuSans-Bold.ttf"), 19)
    note = _font(("segoeui.ttf", "DejaVuSans.ttf"), 15)
    halo = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ImageDraw.Draw(halo).text((34, 12), "KOWAL", font=big, fill=(*tint, 255))
    halo = halo.filter(ImageFilter.GaussianBlur(9))
    image.alpha_composite(halo)
    image.alpha_composite(halo)
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).text((34, 12), "KOWAL", font=big, fill=255)
    top, bottom = mask.getbbox()[1], mask.getbbox()[3]
    metal = Image.new("RGBA", (1, H), (255, 255, 255, 255))
    for y in range(top, bottom):
        f = (y - top) / (bottom - top)
        metal.putpixel((0, y), (255, int(255 - 70 * f), int(255 - 150 * f), 255))
    image.paste(metal.resize((W, H)), (0, 0), mask)
    draw = ImageDraw.Draw(image)
    for i, letter in enumerate("CLIENT"):
        draw.text((38 + i * 33, 102), letter, font=small, fill=(255, 255, 255))
    draw.line((38, 134, 225, 134), fill=tint, width=3)
    draw.text((38, 142), f"Wykuty pod Minecraft {version}", font=note, fill=(214, 204, 232))

    # winieta: ciemniejsze brzegi
    edge = Image.new("L", image.size, 120)
    ImageDraw.Draw(edge).ellipse((-180, -110, W + 180, H + 160), fill=0)
    edge = edge.filter(ImageFilter.GaussianBlur(60))
    black = Image.new("RGBA", image.size, (0, 0, 0, 255))
    black.putalpha(ImageChops.multiply(edge, Image.new("L", image.size, 230)))
    image.alpha_composite(black)
    return image.convert("RGB")
