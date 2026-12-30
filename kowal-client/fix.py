def read(p):
    return open(p, encoding="utf-8").read()

def write(p, s):
    open(p, "w", encoding="utf-8").write(s)

def sub(s, a, b):
    assert s.count(a) == 1, a
    return s.replace(a, b)

s = read("core.py")
s = sub(s, "def install_hud(version, log=print):", '''def resource(name):
    """Plik dolaczony do programu."""
    return Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / name


# Wlasne mody Kowal Client (tylko Minecraft 1.21.4)
KOWAL_MODS = [{
    "project_id": "kowal:autoczat",
    "slug": "autoczat",
    "file": "autoczat.jar",
    "title": "AutoCzat",
    "description": "Sam wysyła na czacie dwie Twoje wiadomości co kilka sekund. J: menu, H: start i stop.",
}]


def kowal_installed(mod, version):
    folder = mods_dir(version)
    return (folder / mod["file"]).exists() or (folder / (mod["file"] + ".disabled")).exists()


def install_kowal_mod(mod, version, log=print):
    if version != "1.21.4":
        raise RuntimeError("Ten mod działa tylko na Minecraft 1.21.4. Zmień wersję w Ustawieniach.")
    download_mod("fabric-api", version, log)
    folder = mods_dir(version)
    shutil.copyfile(resource(f"mods/{mod['file']}"), folder / mod["file"])
    (folder / (mod["file"] + ".disabled")).unlink(missing_ok=True)


def install_hud(version, log=print):''')
write("core.py", s)

s = read("mod_info.py")
s = sub(s, '    "fabric-api": "Biblioteka', '    "autoczat": core.KOWAL_MODS[0]["description"],\n    "fabric-api": "Biblioteka')
s = sub(s, "        result.append(mod)\n    return result", '''        for own in core.KOWAL_MODS:
            if name == own["file"]:
                mod["image"] = own_icon(own)
        result.append(mod)
    return result''')
s = sub(s, "def installed(version):", '''def own_icon(mod):
    try:
        return _open_image(core.resource(f"mods/{mod['slug']}.png").read_bytes())
    except OSError:
        return None


def installed(version):''')
write("mod_info.py", s)

s = read("mods_page.py")
s = sub(s, 'CATEGORIES = [("Popularne", ""), ', 'CATEGORIES = [("Popularne", ""), ("\\u2692 Kowal", "kowal"), ')
s = sub(s, '''        have = mod_info.installed_ids(version)
''', '''        have = mod_info.installed_ids(version)
        have |= {m["project_id"] for m in core.KOWAL_MODS if core.kowal_installed(m, version)}
''')
s = sub(s, '''            info = _downloads(hit.get("downloads", 0))''', '''            info = "Mod Kowal Client" if "file" in hit else _downloads(hit.get("downloads", 0))''')
s = sub(s, '''        app.run(lambda: core.download_mod(hit["project_id"], version, app.log), finished)''', '''        if "file" in hit:
            app.run(lambda: core.install_kowal_mod(hit, version, app.log), finished)
        else:
            app.run(lambda: core.download_mod(hit["project_id"], version, app.log), finished)''')
s = sub(s, '''        text, category = entry.get(), state["category"]
''', '''        text, category = entry.get(), state["category"]
        if category == "kowal":
            words = text.strip().lower()
            fill([{**m, "image": mod_info.own_icon(m)} for m in core.KOWAL_MODS
                  if words in (m["title"] + m["description"]).lower()])
            return
''')
s = sub(s, "width=80, height=28", "width=76, height=28")
write("mods_page.py", s)

s = read("test_clicks.py")
s = sub(s, '"Pobierz", "FPS", "Ustawienia"', '"Pobierz", "FPS", "\\u2692 Kowal", "Pobierz", "Ustawienia"')
s = sub(s, "assert not errors, errors\n# przycisk", '''assert not errors, errors
assert core.kowal_installed(core.KOWAL_MODS[0], "1.21.4"), "AutoCzat sie nie zainstalowal"
# przycisk''')
write("test_clicks.py", s)

s = read("shot.py")
s = sub(s, "window.after(4000, shot)", '''def kowal(widget=window):
    for child in widget.winfo_children():
        if isinstance(child, ctk.CTkButton) and child.cget("text") == "\\u2692 Kowal":
            child.invoke()
            return
        kowal(child)


window.after(1000, lambda: window.show("Mody"))
window.after(6000, kowal)
window.after(9000, shot)''')
s = s.replace("Zrzut ekranu startowego", "Zrzut ekranu modow Kowal")
write("shot.py", s)
