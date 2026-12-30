"""Zakladka Mody: karty z ikonkami, kategorie i zainstalowane."""
import threading
from concurrent.futures import ThreadPoolExecutor

import customtkinter as ctk

import core
import mod_info

CATEGORIES = [("Popularne", ""), ("\u2692 Kowal", "kowal"), ("FPS", "optimization"), ("Przydatne", "utility"),
              ("Dekoracje", "decoration"), ("Przygoda", "adventure"), ("Świat", "worldgen"), ("Magia", "magic")]
POOL = ThreadPoolExecutor(max_workers=6)


def _downloads(number):
    if number >= 1_000_000:
        return f"{number / 1_000_000:.1f} mln pobrań"
    return f"{number // 1000} tys. pobrań" if number >= 1000 else f"{number} pobrań"


def build(app, panel, card_color):
    version = app.settings["version"]
    state = {"category": "", "view": "find", "request": 0}
    ws = ctk.ScalingTracker.get_widget_scaling(app)
    columns = max(2, min(4, int(app.winfo_width() / ws // 440)))

    top = ctk.CTkFrame(app.content, fg_color="transparent")
    top.pack(fill="x")
    switch = ctk.CTkSegmentedButton(top, values=["Odkrywaj", "Zainstalowane"], selected_color=app.accent)
    switch.set("Odkrywaj")
    switch.pack(side="left")
    entry = ctk.CTkEntry(top, placeholder_text="Czego szukasz?", height=34, corner_radius=17)
    entry.pack(side="left", fill="x", expand=True, padx=8)
    chips = ctk.CTkFrame(app.content, fg_color="transparent")
    chips.pack(fill="x", pady=6)
    grid = ctk.CTkScrollableFrame(app.content, fg_color=panel, corner_radius=14)
    grid.pack(fill="both", expand=True)
    grid.grid_columnconfigure(tuple(range(columns)), weight=1, uniform="col")

    def background(work, then):
        """Wlasny watek; starsza odpowiedz nie nadpisze nowszej."""
        state["request"] += 1
        ticket = state["request"]

        def task():
            try:
                result = work()
            except Exception as error:
                app.log(f"Blad: {type(error).__name__} {error}")
                return
            app.jobs.put(lambda: then(result) if ticket == state["request"] else None)

        threading.Thread(target=task, daemon=True).start()

    def clear():
        for child in grid.winfo_children():
            child.destroy()

    def card(index, title):
        frame = ctk.CTkFrame(grid, fg_color=card_color, corner_radius=14, border_width=1, border_color="#2c2c40")
        frame.grid(row=index // columns, column=index % columns, sticky="nsew", padx=4, pady=4)
        frame.bind("<Enter>", lambda _: frame.configure(border_color=app.accent))
        frame.bind("<Leave>", lambda _: frame.configure(border_color="#2c2c40"))
        head = ctk.CTkFrame(frame, fg_color="transparent")
        head.pack(fill="x", padx=10, pady=(10, 4))
        picture = ctk.CTkLabel(head, text=title[:1].upper(), width=52, height=52, corner_radius=10,
                               fg_color=app.accent, font=("Segoe UI", 22, "bold"))
        picture.pack(side="left")
        app.label(head, title[:26], 15, "#ffffff", True).pack(side="left", padx=10)
        description = app.label(frame, "Tłumaczę opis...", 12, "#a8a8c0")
        description.configure(wraplength=360, justify="left", anchor="w", height=40)
        description.pack(fill="x", padx=12)
        bottom = ctk.CTkFrame(frame, fg_color="transparent")
        bottom.pack(fill="x", padx=10, pady=(4, 10))
        return picture, description, bottom

    def decorate(picture, description, mod):
        """Ikonka i opis doczytuja sie w tle."""
        def show_icon(image):
            if image and picture.winfo_exists():
                picture.configure(image=ctk.CTkImage(image, size=(52, 52)), text="", fg_color="transparent")

        def show_text(text):
            if description.winfo_exists():
                description.configure(text=text if len(text) <= 120 else text[:117] + "...")

        def load_icon():
            image = mod.get("image") or mod_info.icon(mod.get("icon_url"))
            app.jobs.put(lambda: show_icon(image))

        def load_text():
            text = mod_info.translate(mod.get("slug"), mod.get("description"))
            app.jobs.put(lambda: show_text(text))

        POOL.submit(load_icon)
        POOL.submit(load_text)

    # ---------- Odkrywaj ----------
    def fill(hits):
        if not grid.winfo_exists() or state["view"] != "find":
            return
        clear()
        have = mod_info.installed_ids(version)
        have |= {m["project_id"] for m in core.KOWAL_MODS if core.kowal_installed(m, version)}
        for index, hit in enumerate(hits):
            picture, description, bottom = card(index, hit["title"])
            info = "Mod Kowal Client" if "file" in hit else _downloads(hit.get("downloads", 0))
            if hit.get("server_side") == "required":
                info += "  •  serwer też musi go mieć"
            app.label(bottom, info, 11, "#77778f").pack(side="left", padx=4)
            button = app.button(bottom, "Pobierz", None, 100)
            button.configure(command=lambda h=hit, b=button: get(h, b))
            if hit["project_id"] in have:
                button.configure(text="✓ Masz", state="disabled", fg_color="#1f5c38")
            button.pack(side="right")
            decorate(picture, description, hit)
        app.log(f"Znaleziono: {len(hits)}" if hits else "Nic nie znaleziono.")

    def get(hit, button):
        def finished(_):
            if button.winfo_exists():
                button.configure(text="✓ Masz", state="disabled", fg_color="#1f5c38")
            app.done(f"Zainstalowano {hit['title']}.")

        if "file" in hit:
            app.run(lambda: core.install_kowal_mod(hit, version, app.log), finished)
        else:
            app.run(lambda: core.download_mod(hit["project_id"], version, app.log), finished)

    def search(*_):
        state["view"] = "find"
        switch.set("Odkrywaj")
        text, category = entry.get(), state["category"]
        if category == "kowal":
            state["request"] += 1
            words = text.strip().lower()
            fill([{**m, "image": mod_info.own_icon(m)} for m in core.KOWAL_MODS
                  if words in (m["title"] + m["description"]).lower()])
            return
        app.log("Szukam...")
        background(lambda: core.search(text, version, category), fill)

    # ---------- Zainstalowane ----------
    def show_installed():
        def fill_installed(mods):
            if not grid.winfo_exists() or state["view"] != "installed":
                return
            clear()
            for index, mod in enumerate(mods):
                picture, description, bottom = card(index, mod["title"])
                add_controls(bottom, mod)
                decorate(picture, description, mod)
            app.log(f"Zainstalowane mody: {len(mods)}")

        background(lambda: mod_info.installed(version), fill_installed)

    def add_controls(bottom, mod):
        toggle = ctk.CTkSwitch(bottom, text="Włączony", progress_color=app.accent)
        if mod["path"].suffix != ".disabled":
            toggle.select()

        def flip():
            try:
                mod["path"] = mod_info.set_enabled(mod["path"], bool(toggle.get()))
            except OSError:
                app.fail("Nie można zmienić pliku. Zamknij grę i spróbuj jeszcze raz.")

        def remove():
            try:
                mod["path"].unlink(missing_ok=True)
            except OSError:
                app.fail("Nie można usunąć pliku. Zamknij grę i spróbuj jeszcze raz.")
            show_installed()

        toggle.configure(command=flip)
        toggle.pack(side="left", padx=4)
        ctk.CTkButton(bottom, text="Usuń", width=70, height=28, fg_color="#4a1d28",
                      hover_color="#7f1d1d", command=remove).pack(side="right")

    def change_view(name):
        state["view"] = "find" if name == "Odkrywaj" else "installed"
        if state["view"] == "find":
            search()
        else:
            show_installed()

    def pick(category):
        state["category"] = category
        for button, value in buttons:
            button.configure(fg_color=app.accent if value == category else card_color)
        search()

    buttons = []
    for name, value in CATEGORIES:
        chip = ctk.CTkButton(chips, text=name, width=76, height=28, corner_radius=14, hover_color="#33334a",
                             fg_color=app.accent if value == "" else card_color,
                             command=lambda v=value: pick(v))
        chip.pack(side="left", padx=2)
        buttons.append((chip, value))

    app.button(top, "Szukaj", search, 90).pack(side="left")
    switch.configure(command=change_view)
    entry.bind("<Return>", search)
    search()
