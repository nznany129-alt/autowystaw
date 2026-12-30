def read(p):
    return open(p, encoding="utf-8").read()

def write(p, s):
    open(p, "w", encoding="utf-8").write(s)

def sub(s, a, b):
    assert s.count(a) == 1, a
    return s.replace(a, b)

s = read("app.py")
a = s.index("    # ---------- Mody ----------")
b = s.index("    # ---------- Ustawienia ----------")
s = s[:a] + '''    # ---------- Mody ----------
    def mods_page(self):
        mods_page.build(self, PANEL, CARD)

''' + s[b:]
s = sub(s, "from forge import Forge\n", "from forge import Forge\nimport mods_page\n")
write("app.py", s)

s = read("core.py")
s = sub(s, "def search(query, version):", 'def search(query, version, category=""):')
s = sub(s, '["categories:fabric"]]\n', '["categories:fabric"]]\n    if category:\n        facets.append([f"categories:{category}"])\n')
s = sub(s, '"limit": 25', '"limit": 20, "index": "relevance" if query else "downloads"')
# pobranie wlacza mod z powrotem zamiast robic duplikat
s = sub(s, '        target.write_bytes(data)\n', '        target.write_bytes(data)\n        (folder / f"{name}.disabled").unlink(missing_ok=True)\n        if old:\n            (folder / f"{Path(old).name}.disabled").unlink(missing_ok=True)\n')
# wylaczony HUD zostaje wylaczony
s = sub(s, '    download_mod("fabric-api", version, log)\n    shutil.copyfile', '    download_mod("fabric-api", version, log)\n    if (mods_dir(version) / "kowal-hud.jar.disabled").exists():\n        return False\n    shutil.copyfile')
write("core.py", s)

s = read("test_clicks.py")
s = sub(s, "import core\n", "import core\nimport mod_info\n")
s = sub(s, "core.download_mod = ", 'mod_info.translate = lambda slug, text: "opis"\ncore.download_mod = ')
s = sub(s, '"Pobierz", "Ustawienia"', '"Pobierz", "FPS", "Ustawienia"')
write("test_clicks.py", s)

s = read("test_core.py")
s = sub(s, 'print("OK", len(jars))', '''import mod_info

mods = mod_info.installed("1.21.4")
assert len(mods) == len(jars) and all(m["icon_url"] for m in mods if m["slug"] == "sodium"), mods
assert mod_info.icon(next(m for m in mods if m["slug"] == "sodium")["icon_url"]) is not None
off = mod_info.set_enabled(mods[0]["path"], False)
assert off.exists() and off.name.endswith(".disabled")
assert mod_info.set_enabled(off, True).exists()
print("tlumaczenie:", mod_info.translate("x", "Adds a minimap to the game.").encode("ascii", "replace"))
print("OK", len(jars))''')
write("test_core.py", s)
