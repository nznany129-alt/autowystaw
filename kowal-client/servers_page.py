"""Zakladka Serwery: podglad na zywo."""
import threading

import customtkinter as ctk

import core
import servers


def build(app, panel, card_color):
    app.label(app.content, "Serwery na żywo", 24, "#ffffff", True).pack(anchor="w")
    total = app.label(app.content, "Sprawdzam...", 13, "#8888a0")
    total.pack(anchor="w", pady=(0, 6))
    bar = ctk.CTkFrame(app.content, fg_color="transparent")
    bar.pack(fill="x", pady=(0, 6))
    name = ctk.CTkEntry(bar, placeholder_text="Nazwa", width=160, height=34)
    name.pack(side="left", padx=(0, 6))
    address = ctk.CTkEntry(bar, placeholder_text="Adres, np. play.serwer.pl", height=34)
    address.pack(side="left", fill="x", expand=True, padx=(0, 6))
    box = ctk.CTkScrollableFrame(app.content, fg_color=panel, corner_radius=14)
    box.pack(fill="both", expand=True)

    def items():
        return app.settings.get("servers", servers.DEFAULT)

    def store(new):
        app.settings["servers"] = new
        core.save_settings(app.settings)
        refresh()

    def copy(text):
        app.clipboard_clear()
        app.clipboard_append(text)
        app.log(f"Skopiowano: {text}")

    def refresh():
        for child in box.winfo_children():
            child.destroy()
        online = {}
        total.configure(text="Sprawdzam..." if items() else "Dodaj pierwszy serwer.")
        for index, server in enumerate(items()):
            card = ctk.CTkFrame(box, fg_color=card_color, corner_radius=16, border_width=2, border_color="#26263a")
            card.pack(fill="x", padx=4, pady=5)
            picture = ctk.CTkLabel(card, text=server["name"][:1].upper(), width=64, height=64, corner_radius=12,
                                   fg_color=app.accent, font=("Segoe UI", 26, "bold"))
            picture.pack(side="left", padx=12, pady=12)
            actions = ctk.CTkFrame(card, fg_color="transparent")
            actions.pack(side="right", padx=12)
            app.button(actions, "Kopiuj IP", lambda s=server: copy(s["address"]), 100).pack(pady=3)
            ctk.CTkButton(actions, text="Usuń", width=100, height=26, fg_color="#4a1d28", hover_color="#7f1d1d",
                          command=lambda i=index: store([s for n, s in enumerate(items()) if n != i])).pack(pady=3)
            status = ctk.CTkFrame(card, fg_color="transparent")
            status.pack(side="right", padx=8)
            players = app.label(status, "...", 18, "#ffffff", True)
            players.pack(anchor="e")
            delay = app.label(status, "", 11, "#77778f")
            delay.pack(anchor="e")
            app.label(card, f"{server['name']}   {server['address']}", 15, "#ffffff", True).pack(anchor="w", pady=(12, 0))
            motd = app.label(card, "Łączenie...", 12, "#a8a8c0")
            motd.configure(justify="left")
            motd.pack(anchor="w", pady=(0, 10))

            def show(result, index=index, card=card, picture=picture, players=players, delay=delay, motd=motd):
                if not card.winfo_exists():
                    return
                if isinstance(result, Exception):
                    players.configure(text="OFFLINE", text_color="#ef4444")
                    motd.configure(text="Serwer nie odpowiada.")
                    card.configure(border_color="#4a1d28")
                    return
                players.configure(text=f"{result['online']:,} / {result['max']:,}".replace(",", " "))
                color = "#22c55e" if result["ping"] < 80 else "#f59e0b" if result["ping"] < 180 else "#ef4444"
                delay.configure(text=f"● {result['ping']} ms", text_color=color)
                motd.configure(text=result["motd"] or "Brak opisu.")
                card.configure(border_color="#1f5c38")
                if result["icon"]:
                    picture.configure(image=ctk.CTkImage(result["icon"], size=(64, 64)), text="",
                                      fg_color="transparent")
                online[index] = result["online"]
                total.configure(text=f"Teraz gra: {sum(online.values()):,} graczy".replace(",", " "))

            def work(address=server["address"], show=show):
                try:
                    result = servers.ping(address)
                except Exception as error:  # offline, zly adres, dziwna odpowiedz
                    result = error
                app.jobs.put(lambda: show(result))

            threading.Thread(target=work, daemon=True).start()

    def add():
        text = address.get().strip()
        try:
            servers.parse_address(text)
        except ValueError:
            app.log("Wpisz poprawny adres serwera.")
            return
        title = name.get().strip()[:24] or text
        name.delete(0, "end")
        address.delete(0, "end")
        store(items() + [{"name": title, "address": text}])

    app.button(bar, "Dodaj", add, 90).pack(side="left", padx=(0, 6))
    app.button(bar, "Odśwież", refresh, 90).pack(side="left")
    address.bind("<Return>", lambda _: add())
    refresh()
