"""Kowal Client - mroczny launcher Minecraft."""
import math
import queue
import sys
import threading
import time
import webbrowser
from tkinter import messagebox

import customtkinter as ctk

import core
from forge import Forge
import mods_page

ACCENTS = {"Fiolet": "#7c3aed", "Krew": "#b91c1c", "Lawa": "#ea580c",
           "Toksyk": "#15803d", "Lod": "#0369a1"}
BG, PANEL, CARD = "#0b0b10", "#12121a", "#1a1a25"


class App(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color=BG)
        self.settings = core.load_settings()
        self.account = None
        self.jobs = queue.Queue()
        self.busy = False
        self.title("Kowal Client")
        self.geometry("920x660")
        self.minsize(820, 600)
        self.page = "Start"
        self.game, self.since, self.process, self.play_button = "idle", 0, None, None
        self.build()
        self.fade_in()
        threading.Thread(target=self.watch_game, daemon=True).start()
        self.after(100, self.pump)

    # ---------- watki ----------
    def pump(self):
        while not self.jobs.empty():
            self.jobs.get()()
        self.after(100, self.pump)

    def log(self, text):
        self.jobs.put(lambda: self.status.configure(text=str(text)[:110]))

    def run(self, work, then=None):
        if self.busy:
            self.log("Poczekaj, trwa poprzednie zadanie.")
            return
        self.busy = True
        self.progress.configure(progress_color=self.accent)
        self.progress.start()

        def task():
            try:
                result = work()
                if then:
                    self.jobs.put(lambda: then(result))
            except Exception as error:  # pokazujemy blad zamiast zamykac program
                self.fail(f"{type(error).__name__}: {error}")
            finally:
                self.busy = False
                self.jobs.put(self.idle)

        threading.Thread(target=task, daemon=True).start()

    def idle(self):
        self.progress.stop()
        self.progress.set(0)
        self.progress.configure(progress_color=BG)
        if self.game == "starting":  # zadanie skonczylo sie bledem
            self.set_game("idle")

    def fail(self, text):
        self.log(f"Blad: {text}")
        self.jobs.put(lambda: messagebox.showerror("Kowal Client", text))

    def done(self, text):
        self.log(text)
        messagebox.showinfo("Kowal Client", text)

    # ---------- stan gry ----------
    def watch_game(self):
        while True:
            try:
                running = core.game_running()
                self.jobs.put(lambda r=running: self.game_tick(r))
            except Exception:  # podglad stanu gry nie moze wywalic programu
                pass
            time.sleep(3)

    def set_game(self, state):
        self.game, self.since = state, time.time()
        self.refresh_play()

    def game_tick(self, running):
        if running:
            if self.game != "running":
                self.set_game("running")
                self.log("Minecraft dziala. Milej gry!")
        elif self.game == "running":
            self.set_game("idle")
            self.log("Gra zamknieta.")
        elif self.game == "launching" and self.process is not None and self.process.poll() is not None:
            self.set_game("idle")
            self.fail("Gra zamknela sie zaraz po starcie.")
        elif self.game == "waiting" and time.time() - self.since > 600:
            self.set_game("idle")

    def refresh_play(self):
        if self.play_button is None or not self.play_button.winfo_exists():
            return
        text, color, size, state = {
            "idle": ("\u25b6  GRAJ", self.accent, 24, "normal"),
            "starting": ("\u23f3 URUCHAMIANIE...", "#4b4b60", 17, "disabled"),
            "launching": ("\u23f3 URUCHAMIANIE...", "#4b4b60", 17, "disabled"),
            "waiting": ("KLIKNIJ GRAJ\nW LAUNCHERZE", "#b45309", 16, "normal"),
            "running": ("\u2713 GRA DZIA\u0141A", "#15803d", 20, "disabled"),
        }[self.game]
        self.play_button.configure(text=text, fg_color=color, state=state, font=("Segoe UI", size, "bold"),
                                   text_color_disabled="#ffffff")

    # ---------- wyglad ----------
    @property
    def accent(self):
        return ACCENTS.get(self.settings["accent"], ACCENTS["Fiolet"])

    def button(self, parent, text, command, width=140):
        return ctk.CTkButton(parent, text=text, command=command, width=width, fg_color=self.accent,
                             hover_color="#33334a", corner_radius=10, height=34)

    def label(self, parent, text, size=13, color="#d4d4e0", bold=False):
        return ctk.CTkLabel(parent, text=text, text_color=color,
                            font=("Segoe UI", size, "bold" if bold else "normal"))

    def build(self):
        for child in self.winfo_children():
            child.destroy()
        top = ctk.CTkFrame(self, height=58, corner_radius=0, fg_color=PANEL)
        top.pack(side="top", fill="x")
        self.label(top, "\u2692 KOWAL", 20, self.accent, True).pack(side="left", padx=(20, 24), pady=12)
        for name in ("Start", "Mody", "Ustawienia"):
            ctk.CTkButton(top, text=name, width=110, height=34, corner_radius=17,
                          fg_color=self.accent if name == self.page else "transparent",
                          hover_color=CARD, command=lambda n=name: self.show(n)).pack(side="left", padx=4)
        who = self.account["name"] if self.account else core.saved_account().get("name", "Gosc")
        self.label(top, f"\u25cf {who}", 13, "#8888a0").pack(side="right", padx=20)
        ctk.CTkFrame(self, height=2, corner_radius=0, fg_color=self.accent).pack(side="top", fill="x")

        right = ctk.CTkFrame(self, fg_color=BG)
        right.pack(side="top", fill="both", expand=True)
        self.status = self.label(right, "Gotowy.", 12, "#8888a0")
        self.status.pack(side="bottom", anchor="w", padx=20, pady=8)
        self.progress = ctk.CTkProgressBar(right, height=6, mode="indeterminate", fg_color=BG, progress_color=BG)
        self.progress.pack(side="bottom", fill="x", padx=20)
        self.progress.set(0)
        if self.busy:
            self.progress.configure(progress_color=self.accent)
            self.progress.start()
        self.content = ctk.CTkFrame(right, fg_color=BG)
        self.content.pack(fill="both", expand=True, padx=20, pady=(12, 0))
        {"Start": self.start_page, "Mody": self.mods_page, "Ustawienia": self.settings_page}[self.page]()

    def show(self, page):
        self.page = page
        self.build()

    def card(self):
        frame = ctk.CTkFrame(self.content, fg_color=CARD, corner_radius=14)
        frame.pack(fill="x", pady=5)
        return frame

    # ---------- Start ----------
    def start_page(self):
        scale = ctk.ScalingTracker.get_widget_scaling(self)
        hero = Forge(self.content, self.accent, scale, self.settings["version"])
        hero.pack(fill="x")
        play = ctk.CTkButton(hero, text="\u25b6  GRAJ", width=240, height=62, corner_radius=4,
                             font=("Segoe UI", 24, "bold"), fg_color=self.accent, hover_color="#33334a",
                             border_width=3, border_color="#ffffff", bg_color="#2a1232", command=self.play)
        hero.create_window(36 * scale, 212 * scale, anchor="w", window=play)
        self.play_button = play
        self.refresh_play()
        self.pulse()

        row = ctk.CTkFrame(self.content, fg_color="transparent")
        row.pack(fill="both", expand=True, pady=(10, 4))
        self.tile(row, "Konto premium", "Logowanie Microsoft", [("Zaloguj", self.login), ("Wyloguj", self.logout)])
        self.tile(row, "Tryb goscia", "Gra przez oficjalny\nlauncher", [("Dodaj profil", self.official)])
        self.tile(row, "Paczka FPS", "Sodium, Lithium\ni reszta", [("Zainstaluj", self.pack_fps)])

    def tile(self, parent, title, text, buttons):
        icon = {"Konto premium": "\u2605", "Tryb goscia": "\u2692", "Paczka FPS": "\u26a1"}.get(title, "\u25c6")
        frame = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=18, border_width=2, border_color="#26263a")
        frame.pack(side="left", fill="both", expand=True, padx=5)
        frame.bind("<Enter>", lambda _: frame.configure(border_color=self.accent))
        frame.bind("<Leave>", lambda _: frame.configure(border_color="#26263a"))
        ctk.CTkLabel(frame, text=icon, width=48, height=48, corner_radius=24, fg_color=self.accent,
                     text_color="#ffffff", font=("Segoe UI Symbol", 22)).pack(pady=(12, 4))
        self.label(frame, title, 16, "#ffffff", True).pack()
        self.label(frame, text, 12, "#9696b0").pack(pady=(0, 6))
        row = ctk.CTkFrame(frame, fg_color="transparent")
        row.pack(side="bottom", pady=(0, 12))
        for name, command in buttons:
            self.button(row, name, command, 120 if len(buttons) == 1 else 90).pack(side="left", padx=3)

    def pulse(self, step=0):
        """Delikatnie pulsujaca ramka przycisku GRAJ."""
        button = self.play_button
        if button is None or not button.winfo_exists():
            return
        f = (math.sin(step / 7) + 1) / 2 if self.game == "idle" else 0
        base = [int(self.accent[i:i + 2], 16) for i in (1, 3, 5)]
        mixed = "#" + "".join(f"{int(c + (255 - c) * f):02x}" for c in base)
        button.configure(border_color=mixed)
        self.after(60, lambda: self.pulse(step + 1) if button is self.play_button else None)

    def fade_in(self, alpha=0.0):
        self.attributes("-alpha", min(1.0, alpha))
        if alpha < 1.0:
            self.after(20, lambda: self.fade_in(alpha + 0.08))

    def login(self):
        client_id = self.settings["client_id"].strip()
        if not client_id:
            self.done("Logowanie w Kowal Client wymaga Client ID (Ustawienia).\n\n"
                      "Bez niego kliknij GRAJ: dodam profil do oficjalnego Minecraft Launchera.")
            return
        self.log("Dokoncz logowanie w przegladarce...")
        self.run(lambda: core.login(client_id, webbrowser.open), self.logged_in)

    def logged_in(self, account):
        self.account = account
        self.build()
        self.log(f"Zalogowano jako {account['name']}.")

    def logout(self):
        core.logout()
        self.account = None
        self.build()

    def play(self):
        settings = dict(self.settings)
        if not core.saved_account() or not settings["client_id"].strip():
            # Bez logowania: gra startuje z oficjalnego launchera
            self.official()
            return

        def work():
            account = self.account or core.refresh(settings["client_id"].strip())
            return account, core.play(settings, account, self.log)

        def started(result):
            account, self.process = result
            self.account = account
            self.set_game("launching")
            if settings["close_on_start"]:
                self.destroy()

        if not self.busy:
            self.set_game("starting")
        self.run(work, started)

    def official(self):
        settings = dict(self.settings)
        self.log("Przygotowuje gre, pierwszy raz moze to potrwac kilka minut...")
        def opened(_):
            version = settings["version"]
            if self.game != "running":
                self.set_game("waiting")
            if core.open_official_launcher():
                self.done(f"Otwieram Minecraft Launcher. Wybierz profil Kowal Client {version} i kliknij Graj.\n\n"
                          "Jesli launcher byl juz otwarty, zamknij go i otworz ponownie.")
            else:
                self.done(f"Profil gotowy. Otworz Minecraft Launcher i wybierz Kowal Client {version}.")

        if not self.busy and self.game != "running":
            self.set_game("starting")
        self.run(lambda: core.add_to_official_launcher(settings, self.log), opened)

    def pack_fps(self):
        version = self.settings["version"]

        def work():
            done = set()
            for slug in core.PERFORMANCE_PACK:
                core.download_mod(slug, version, self.log, done)

        self.run(work, lambda _: self.done("Paczka FPS zainstalowana."))

    # ---------- Mody ----------
    def mods_page(self):
        mods_page.build(self, PANEL, CARD)

    # ---------- Ustawienia ----------
    def settings_page(self):
        self.label(self.content, "Ustawienia", 24, bold=True).pack(anchor="w", pady=(0, 6))

        card = self.card()
        self.label(card, "Wersja Minecrafta").pack(anchor="w", padx=16, pady=(8, 2))
        version = ctk.CTkOptionMenu(card, values=["1.21.4", "1.21.1", "1.20.4", "1.20.1"],
                                    fg_color=PANEL, button_color=self.accent)
        version.set(self.settings["version"])
        version.pack(anchor="w", padx=16, pady=(0, 8))

        card = self.card()
        ram_label = self.label(card, f"Pamiec RAM: {self.settings['ram']} GB")
        ram_label.pack(anchor="w", padx=16, pady=(8, 2))
        ram = ctk.CTkSlider(card, from_=2, to=16, number_of_steps=14, progress_color=self.accent,
                            button_color=self.accent,
                            command=lambda v: ram_label.configure(text=f"Pamiec RAM: {int(v)} GB"))
        ram.set(self.settings["ram"])
        ram.pack(fill="x", padx=16, pady=(0, 8))

        card = self.card()
        self.label(card, "Kolor akcentu").pack(anchor="w", padx=16, pady=(8, 2))
        accent = ctk.CTkSegmentedButton(card, values=list(ACCENTS), selected_color=self.accent)
        accent.set(self.settings["accent"])
        accent.pack(anchor="w", padx=16, pady=(0, 8))

        card = self.card()
        self.label(card, "Client ID aplikacji Microsoft (do logowania premium)").pack(anchor="w", padx=16, pady=(8, 2))
        client = ctk.CTkEntry(card, placeholder_text="00000000-0000-0000-0000-000000000000")
        if self.settings["client_id"]:
            client.insert(0, self.settings["client_id"])
        client.pack(fill="x", padx=16, pady=(0, 8))
        close = ctk.CTkSwitch(card, text="Zamknij launcher po starcie gry", progress_color=self.accent)
        if self.settings["close_on_start"]:
            close.select()
        close.pack(anchor="w", padx=16, pady=(0, 8))

        def save():
            self.settings.update(version=version.get(), ram=int(ram.get()), accent=accent.get(),
                                 client_id=client.get().strip(), close_on_start=bool(close.get()))
            core.save_settings(self.settings)
            self.build()
            self.log("Zapisano.")

        self.button(self.content, "Zapisz", save).pack(anchor="w", pady=6)


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    app = App()
    if "--selftest" in sys.argv:
        for name in ("Mody", "Ustawienia", "Start"):
            app.show(name)
            app.update()
        app.destroy()
    else:
        app.mainloop()
