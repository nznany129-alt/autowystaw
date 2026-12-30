"""Pobieranie i rysowanie skinow graczy (publiczne API Mojang)."""
import base64
import io
import json
import re

from PIL import Image

import core


def fetch(nick):
    """Zwraca (nazwa, obraz skina, czy_smukly)."""
    if not re.fullmatch(r"[A-Za-z0-9_]{1,16}", nick):
        raise ValueError("Nick to 1-16 liter, cyfr lub _")
    try:
        player = json.loads(core._get(f"https://api.mojang.com/users/profiles/minecraft/{nick}"))
    except core.urllib.error.HTTPError as error:
        if error.code == 404:
            raise ValueError(f"Nie ma gracza premium o nicku {nick}") from None
        raise
    profile = json.loads(core._get(f"https://sessionserver.mojang.com/session/minecraft/profile/{player['id']}"))
    textures = json.loads(base64.b64decode(profile["properties"][0]["value"]))["textures"]
    if "SKIN" not in textures:
        raise ValueError("Ten gracz ma domyslny skin")
    skin = textures["SKIN"]
    url = skin["url"].replace("http://", "https://")
    image = Image.open(io.BytesIO(core._get(url))).convert("RGBA")
    return player["name"], image, skin.get("metadata", {}).get("model") == "slim"


def render(skin, slim=False, back=False):
    """Postac 16x32 z przodu lub z tylu."""
    out = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    new = skin.height >= 64
    arm = 3 if slim else 4

    def paste(x, y, w, h, to, mirror=False, overlay=False):
        part = skin.crop((x, y, x + w, y + h))
        if mirror:
            part = part.transpose(Image.FLIP_LEFT_RIGHT)
        if overlay and part.getextrema()[3][0] == 255:
            return  # pelne tlo zamiast przezroczystosci w starych skinach
        out.alpha_composite(part, to)

    # pozycje prawej i lewej strony postaci na obrazie
    right_arm, left_arm = (4 - arm, 8), (12, 8)
    right_leg, left_leg = (4, 20), (8, 20)
    if back:
        right_arm, left_arm = (12, 8), (4 - arm, 8)
        right_leg, left_leg = (8, 20), (4, 20)
    paste(24 if back else 8, 8, 8, 8, (4, 0))
    paste(32 if back else 20, 20, 8, 12, (4, 8))
    paste(48 + arm if back else 44, 20, arm, 12, right_arm)
    paste(12 if back else 4, 20, 4, 12, right_leg)
    if new:
        paste(40 + arm if back else 36, 52, arm, 12, left_arm)
        paste(28 if back else 20, 52, 4, 12, left_leg)
    else:
        paste(52 if back else 44, 20, 4, 12, left_arm, mirror=True)
        paste(12 if back else 4, 20, 4, 12, left_leg, mirror=True)
    paste(56 if back else 40, 8, 8, 8, (4, 0), overlay=True)
    if new:
        paste(32 if back else 20, 36, 8, 12, (4, 8), overlay=True)
        paste(48 + arm if back else 44, 36, arm, 12, right_arm, overlay=True)
        paste(56 + arm - (4 - arm) if back else 52, 52, arm, 12, left_arm, overlay=True)
        paste(12 if back else 4, 36, 4, 12, right_leg, overlay=True)
        paste(12 if back else 4, 52, 4, 12, left_leg, overlay=True)
    return out
