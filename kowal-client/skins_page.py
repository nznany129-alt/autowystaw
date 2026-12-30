"""Zakladka Skiny: podejrzyj i zapisz skin dowolnego gracza premium."""
import threading
from pathlib import Path

import customtkinter as ctk
from PIL import Image

import skins


def build(app, panel, card_color):
    app.label(app.content, "Przymierzalnia skinów", 24, "#ffffff", True).pack(anchor="w")
    app.label(app.content, "Wpisz nick gracza premium, zobacz jego skin i zapisz go na dysk.",
              13, "#8888a0").pack(anchor="w", pady=(0, 6))
    bar = ctk.CTkFrame(app.content, fg_color="transparent")
    bar.pack(fill="x")
    entry = ctk.CTkEntry(bar, placeholder_text="Nick, np. Notch", height=34)
    entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
    stage = ctk.CTkFrame(app.content, fg_color=panel, corner_radius=18, border_width=2, border_color=app.accent)
    stage.pack(fill="both", expand=True, pady=8)
    title = app.label(stage, "Czekam na nick...", 18, "#ffffff", True)
    title.pack(pady=(12, 0))
    bottom = ctk.CTkFrame(stage, fg_color="transparent")
    bottom.pack(side="bottom", pady=12)
    views = ctk.CTkFrame(stage, fg_color="transparent")
    views.pack(expand=True)
    front = ctk.CTkLabel(views, text="?", width=150, height=290, font=("Segoe UI", 90, "bold"),
                         text_color="#33334a")
    front.pack(side="left", padx=30)
    back = ctk.CTkLabel(views, text="?", width=150, height=290, font=("Segoe UI", 90, "bold"),
                        text_color="#33334a")
    back.pack(side="left", padx=30)
    current = {}

    def size():
        # skala postaci zalezy od wysokosci okna
        height = app.winfo_height() / ctk.ScalingTracker.get_widget_scaling(app)
        return max(5, min(18, int((height - 330) / 32)))

    def show(result):
        if not stage.winfo_exists():
            return
        if isinstance(result, Exception):
            title.configure(text=str(result)[:70])
            return
        nick, skin, slim = result
        current.update(nick=nick, skin=skin)
        app.settings["last_skin"] = nick
        title.configure(text=nick)
        zoom = size()
        for label, is_back in ((front, False), (back, True)):
            picture = skins.render(skin, slim, is_back).resize((16 * zoom, 32 * zoom), Image.NEAREST)
            label.configure(image=ctk.CTkImage(picture, size=picture.size), text="", width=16 * zoom,
                            height=32 * zoom)

    def look(*_):
        nick = entry.get().strip()
        title.configure(text="Szukam...")

        def work():
            try:
                result = skins.fetch(nick)
            except Exception as error:
                result = error
            app.jobs.put(lambda: show(result))

        threading.Thread(target=work, daemon=True).start()

    def save():
        if not current:
            app.log("Najpierw wyszukaj gracza.")
            return
        folder = Path.home() / "Downloads"
        folder.mkdir(exist_ok=True)
        path = folder / f"skin_{current['nick']}.png"
        current["skin"].save(path)
        app.done(f"Zapisano skin w:\n{path}")

    app.button(bar, "Pokaż skin", look, 110).pack(side="left")
    app.button(bottom, "Zapisz skin (PNG)", save, 180).pack()
    entry.bind("<Return>", look)
    if app.settings.get("last_skin"):
        entry.insert(0, app.settings["last_skin"])
        look()
