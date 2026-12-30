"""Ikonki, polskie opisy i dane zainstalowanych modow."""
import hashlib
import html
import io
import json
import threading
import urllib.parse
import zipfile
from pathlib import Path

from PIL import Image

import core

# Recznie napisane opisy popularnych modow (bez tlumaczenia z internetu)
POLISH = {
    "sodium": "Mocno zwiększa FPS dzięki nowemu silnikowi renderowania.",
    "autoczat": core.KOWAL_MODS[0]["description"],
    "fabric-api": "Biblioteka wymagana przez większość modów Fabric.",
    "lithium": "Przyspiesza logikę gry bez zmiany rozgrywki.",
    "ferrite-core": "Zmniejsza zużycie pamięci RAM.",
    "immediatelyfast": "Przyspiesza rysowanie interfejsu, napisów i przedmiotów.",
    "entityculling": "Nie rysuje mobów i bloków, których nie widać. Więcej FPS.",
    "iris": "Pozwala używać shaderów razem z Sodium.",
    "modmenu": "Lista zainstalowanych modów i ich ustawienia w grze.",
    "dynamic-fps": "Oszczędza komputer, gdy gra jest w tle.",
    "zoomify": "Przybliżanie obrazu z wieloma ustawieniami.",
    "cloth-config": "Biblioteka do ekranów ustawień innych modów.",
    "appleskin": "Pokazuje, ile głodu i sytości daje jedzenie.",
    "sodium-extra": "Dodatkowe opcje grafiki dla Sodium.",
    "reeses-sodium-options": "Wygodniejsze menu ustawień Sodium.",
    "3dskinlayers": "Trójwymiarowe warstwy skinów graczy.",
    "lambdynamiclights": "Trzymana pochodnia świeci dookoła.",
    "not-enough-animations": "Więcej płynnych animacji postaci i przedmiotów.",
}
CACHE = "cache"
_lock = threading.Lock()


def _cache_file(name):
    path = core.HOME / CACHE / name
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def translate(slug, text):
    """Opis po polsku: z listy, z pamieci podrecznej albo z darmowego MyMemory."""
    if slug in POLISH:
        return POLISH[slug]
    text = " ".join((text or "").split())[:180]
    if not text:
        return "Brak opisu."
    cache_path = _cache_file("opisy.json")
    with _lock:
        cached = core._read(cache_path).get(text)
    if cached:
        return cached
    try:
        query = urllib.parse.urlencode({"q": text, "langpair": "en|pl"})
        answer = json.loads(core._get(f"https://api.mymemory.translated.net/get?{query}"))
        result = html.unescape(answer["responseData"]["translatedText"])
        if int(answer["responseStatus"]) != 200 or "MYMEMORY WARNING" in result:
            return text  # limit dzienny: zostaje oryginal
    except (OSError, ValueError, KeyError, TypeError):
        return text
    with _lock:
        data = core._read(cache_path)
        data[text] = result
        core._write(cache_path, data)
    return result


def _open_image(data):
    image = Image.open(io.BytesIO(data)).convert("RGBA")
    image.thumbnail((96, 96))
    return image


def icon(url):
    if not url:
        return None
    path = _cache_file(hashlib.sha1(url.encode()).hexdigest() + ".img")
    try:
        data = path.read_bytes() if path.exists() else core._get(url)
        image = _open_image(data)
        path.write_bytes(data)
        return image
    except Exception:  # brak ikonki to nie blad
        return None


def own_icon(mod):
    try:
        return _open_image(core.resource(f"mods/{mod['slug']}.png").read_bytes())
    except OSError:
        return None


def installed(version):
    """Lista zainstalowanych plikow z nazwa, opisem i ikonka."""
    folder = core.mods_dir(version)
    index = core._read(folder.parent / "mods.json")
    by_file = {name: project for project, name in index.items()}
    projects = {}
    if index:
        try:
            ids = urllib.parse.urlencode({"ids": json.dumps(list(index))})
            projects = {p["id"]: p for p in json.loads(core._get(f"{core.API}/projects?{ids}"))}
        except (OSError, ValueError):
            pass
    result = []
    for path in sorted([*folder.glob("*.jar"), *folder.glob("*.jar.disabled")]):
        name = path.name.removesuffix(".disabled")
        mod = {"path": path, "title": name, "description": "", "slug": "", "icon_url": None, "image": None}
        project = projects.get(by_file.get(name))
        if project:
            mod.update({k: project.get(k) for k in ("title", "description", "slug", "icon_url")})
        else:
            _read_jar(path, mod)
        for own in core.KOWAL_MODS:
            if name == own["file"]:
                mod["image"] = own_icon(own)
        result.append(mod)
    return result


def _read_jar(path, mod):
    """Mody wrzucone recznie: dane z fabric.mod.json w srodku pliku."""
    try:
        with zipfile.ZipFile(path) as jar:
            info = json.loads(jar.read("fabric.mod.json"), strict=False)
            mod.update(title=info.get("name", mod["title"]), description=info.get("description", ""),
                       slug=info.get("id", ""))
            if isinstance(info.get("icon"), str):
                mod["image"] = _open_image(jar.read(info["icon"]))
    except Exception:  # uszkodzony lub nietypowy plik: zostaje sama nazwa
        pass


def installed_ids(version):
    folder = core.mods_dir(version)
    index = core._read(folder.parent / "mods.json")
    return {project for project, name in index.items()
            if (folder / name).exists() or (folder / f"{name}.disabled").exists()}


def set_enabled(path, enabled):
    path = Path(path)
    name = path.name.removesuffix(".disabled")
    target = path.with_name(name if enabled else name + ".disabled")
    if path != target:
        path.replace(target)
    return target
