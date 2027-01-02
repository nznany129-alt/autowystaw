"""Klika kazdy przycisk w oknie i sprawdza, ze nic sie nie wywala."""
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

import customtkinter as ctk

import app as gui
import core
import mod_info
import skins
from PIL import Image

core.HOME = Path(tempfile.mkdtemp())
errors, popups, calls = [], [], []
gui.messagebox.showerror = lambda title, text: errors.append(text)
gui.messagebox.showinfo = lambda title, text: popups.append(text)
core.add_to_official_launcher = lambda *a: calls.append("official")
core.open_official_launcher = lambda: True
mod_info.translate = lambda slug, text: "opis"
core.game_running = lambda: False
core.download_mod = lambda *a: calls.append("download")
core.search = lambda *a: [{"title": "Test", "description": "x", "project_id": "test"}]

skins.fetch = lambda nick: (nick, Image.new("RGBA", (64, 64), (200, 100, 50, 255)), False)
core.save_settings({"lite": False})
window = gui.App()
window.report_callback_exception = lambda kind, value, trace: errors.append(repr(value))


def wait():
    for _ in range(60):
        window.update()
        time.sleep(0.02)


def buttons(widget):
    for child in widget.winfo_children():
        if isinstance(child, ctk.CTkButton):
            yield child
        yield from buttons(child)


def click(text):
    match = [b for b in buttons(window) if b.cget("text") == text]
    assert match, f"brak przycisku {text}"
    match[0].invoke()
    wait()


wait()
for name in ("\u25b6  GRAJ", "Zainstaluj", "Lekki: WY\u0141", "Lekki: W\u0141", "Mody", "Szukaj",
             "Pobierz", "FPS", "\u2692 Kowal", "Pobierz", "Ustawienia", "Zapisz", "Start"):
    click(name)
assert core.kowal_installed(core.KOWAL_MODS[0], "1.21.4"), "AutoCzat sie nie zainstalowal"
# nowe zakladki
click("Skiny")
click("Poka\u017c skin")
click("Start")
assert not errors, errors
# wieksze okno = wieksza scena
small = window.hero_scale
window.geometry("1000x720")
wait()
wait()
assert window.hero_scale >= small, (small, window.hero_scale)
window.geometry("920x660")
wait()
wait()

# kowadlo: seria klikniec daje combo, animacje nie rzucaja bledow
forge = window.play_button.master
while not isinstance(forge, gui.Forge):
    forge = forge.master
for _ in range(12):
    forge.click(SimpleNamespace(x=int(488 * forge.k), y=int(200 * forge.k)))
    window.update()
    time.sleep(0.1)
wait()
assert forge.combo >= 2 and forge.hits == 12, (forge.combo, forge.hits)
# przycisk GRAJ pokazuje stan gry
assert window.game == "waiting", window.game
window.game_tick(True)
assert window.play_button.cget("text") == "\u2713 GRA DZIA\u0141A"
assert window.play_button.cget("state") == "disabled"
window.game_tick(False)
assert window.play_button.cget("text") == "\u25b6  GRAJ"
assert not errors, errors
assert calls.count("official") == 1, calls
# tryb lekki: uderzenie po kliknieciu dalej dziala
click("Lekki: WY\u0141")
forge = window.play_button.master
while not isinstance(forge, gui.Forge):
    forge = forge.master
assert forge.lite
forge.click(SimpleNamespace(x=int(488 * forge.k), y=int(200 * forge.k)))
wait()
wait()
assert forge.hits == 1 and forge.time > 0, (forge.hits, forge.time)
assert not errors, errors
assert "download" in calls
window.destroy()
print("OK klikniecia", len(popups))
