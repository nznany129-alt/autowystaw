"""Klika kazdy przycisk w oknie i sprawdza, ze nic sie nie wywala."""
import tempfile
import time
from pathlib import Path

import customtkinter as ctk

import app as gui
import core
import mod_info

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
for name in ("\u25b6  GRAJ", "Dodaj profil", "Zainstaluj", "Zaloguj", "Wyloguj", "Mody", "Szukaj",
             "Pobierz", "FPS", "\u2692 Kowal", "Pobierz", "Ustawienia", "Zapisz", "Start"):
    click(name)
assert core.kowal_installed(core.KOWAL_MODS[0], "1.21.4"), "AutoCzat sie nie zainstalowal"
# przycisk GRAJ pokazuje stan gry
assert window.game == "waiting", window.game
window.game_tick(True)
assert window.play_button.cget("text") == "\u2713 GRA DZIA\u0141A"
assert window.play_button.cget("state") == "disabled"
window.game_tick(False)
assert window.play_button.cget("text") == "\u25b6  GRAJ"
assert not errors, errors
assert calls.count("official") == 2, calls
assert "download" in calls
window.destroy()
print("OK klikniecia", len(popups))
