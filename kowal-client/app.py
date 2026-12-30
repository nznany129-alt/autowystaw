"""Kowal Client - mroczny launcher Minecraft."""
import queue
import random
import sys
import threading
import tkinter
import webbrowser
from tkinter import messagebox

import customtkinter as ctk

import core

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
        self.geometry("920x640")
        self.minsize(820, 600)
        self.page = "Start"
        self.build()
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

    def fail(self, text):
        self.log(f"Blad: {text}")
        self.jobs.put(lambda: messagebox.showerror("Kowal Client", text))

    def done(self, text):
        self.log(text)
        messagebox.showinfo("Kowal Client", text)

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
        side = ctk.CTkFrame(self, width=190, corner_radius=0, fg_color=PANEL)
        side.pack(side="left", fill="y")
        self.label(side, "\u2692 KOWAL", 26, self.accent, True).pack(padx=20, pady=(24, 0))
        self.label(side, "C L I E N T", 12, "#8888a0").pack(pady=(0, 24))
        for name in ("Start", "Mody", "Ustawienia"):
            ctk.CTkButton(side, text=name, height=40, corner_radius=10,
                          fg_color=self.accent if name == self.page else "transparent",
                          hover_color=CARD, command=lambda n=name: self.show(n)).pack(fill="x", padx=14, pady=4)
        who = self.account["name"] if self.account else core.saved_account().get("name", "Gosc")
        self.label(side, f"Konto: {who}", 12, "#8888a0").pack(side="bottom", pady=16)

        right = ctk.CTkFrame(self, fg_color=BG)
        right.pack(side="right", fill="both", expand=True)
        self.status = self.label(right, "Gotowy.", 12, "#8888a0")
        self.status.pack(side="bottom", anchor="w", padx=20, pady=8)
        self.progress = ctk.CTkProgressBar(right, height=6, mode="indeterminate", progress_color=self.accent)
        self.progress.pack(side="bottom", fill="x", padx=20)
        self.progress.set(0)
        if self.busy:
            self.progress.start()
        self.content = ctk.CTkFrame(right, fg_color=BG)
        self.content.pack(fill="both", expand=True, padx=20, pady=(20, 0))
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
        version = self.settings["version"]
        hero = tkinter.Canvas(self.content, height=230, bg="#100b14", highlightthickness=0)
        hero.pack(fill="x")
        hero.create_text(30, 50, anchor="w", text="KOWAL CLIENT", fill="#ffffff", font=("Segoe UI", 30, "bold"))
        hero.create_text(32, 90, anchor="w", text=f"Wykuty pod Minecraft {version}", fill="#9a9ab0",
                         font=("Segoe UI", 12))
        play = ctk.CTkButton(hero, text="\u25b6  GRAJ", width=230, height=60, corner_radius=8,
                             font=("Segoe UI", 22, "bold"), fg_color=self.accent, hover_color="#33334a",
                             bg_color="#100b14", command=self.play)
        hero.create_window(30, 160, anchor="w", window=play)
        self.sparks(hero)

        row = ctk.CTkFrame(self.content, fg_color="transparent")
        row.pack(fill="x", pady=10)
        self.tile(row, "Konto premium", "Logowanie Microsoft", [("Zaloguj", self.login), ("Wyloguj", self.logout)])
        self.tile(row, "Tryb goscia", "Gra przez oficjalny\nlauncher", [("Dodaj profil", self.official)])
        self.tile(row, "Paczka FPS", "Sodium, Lithium\ni reszta", [("Zainstaluj", self.pack_fps)])
        self.label(self.content, "W grze: prawy Shift otwiera edytor Kowal HUD.", 12, "#8888a0").pack(anchor="w")

    def tile(self, parent, title, text, buttons):
        frame = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=14)
        frame.pack(side="left", fill="both", expand=True, padx=4)
        self.label(frame, title, 15, bold=True).pack(pady=(12, 0))
        self.label(frame, text, 12, "#8888a0").pack(pady=(0, 8))
        for name, command in buttons:
            self.button(frame, name, command, 130).pack(pady=(0, 8))

    def sparks(self, canvas):
        """Iskry z kowadla: male czasteczki lecace do gory."""
        embers = []

        def tick():
            if not canvas.winfo_exists():
                return
            width, height = max(canvas.winfo_width(), 300), int(canvas.cget("height"))
            if len(embers) < 90:
                for _ in range(2):
                    x = random.gauss(width * 0.76, 40)
                    size = random.uniform(1, 3.5)
                    color = random.choice([self.accent, "#ffb020", "#ff6a00", "#ffe08a"])
                    item = canvas.create_oval(x, height, x + size, height + size, fill=color, outline="")
                    embers.append([item, random.uniform(-1.4, 1.4), random.uniform(-5, -1.5), random.randint(25, 70)])
            for ember in embers[:]:
                ember[2] += 0.05
                ember[3] -= 1
                canvas.move(ember[0], ember[1] + random.uniform(-0.4, 0.4), ember[2])
                if ember[3] <= 0:
                    canvas.delete(ember[0])
                    embers.remove(ember)
            canvas.create_text(width * 0.76, height - 45, text="\u2692", fill=self.accent,
                               font=("Segoe UI", 54), tags="hammer") if not canvas.find_withtag("hammer") else None
            canvas.tag_raise("hammer")
            canvas.after(33, tick)

        tick()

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
            core.play(settings, account, self.log)
            return account

        def started(account):
            self.account = account
            if settings["close_on_start"]:
                self.destroy()

        self.run(work, started)

    def official(self):
        settings = dict(self.settings)
        self.log("Przygotowuje gre, pierwszy raz moze to potrwac kilka minut...")
        self.run(lambda: core.add_to_official_launcher(settings, self.log),
                 lambda _: self.done("Gotowe. Zamknij i otworz Minecraft Launcher, "
                                     f"wybierz profil Kowal Client {settings['version']} i kliknij Graj."))

    def pack_fps(self):
        version = self.settings["version"]

        def work():
            done = set()
            for slug in core.PERFORMANCE_PACK:
                core.download_mod(slug, version, self.log, done)

        self.run(work, lambda _: self.done("Paczka FPS zainstalowana."))

    # ---------- Mody ----------
    def mods_page(self):
        version = self.settings["version"]
        tabs = ctk.CTkTabview(self.content, fg_color=PANEL, segmented_button_selected_color=self.accent)
        tabs.pack(fill="both", expand=True)
        find = tabs.add("Modrinth")
        installed = tabs.add("Zainstalowane")

        row = ctk.CTkFrame(find, fg_color="transparent")
        row.pack(fill="x")
        entry = ctk.CTkEntry(row, placeholder_text="Szukaj moda...", height=34)
        entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        results = ctk.CTkScrollableFrame(find, fg_color=PANEL)
        results.pack(fill="both", expand=True, pady=(8, 0))

        def fill(hits):
            if not results.winfo_exists():
                return
            for child in results.winfo_children():
                child.destroy()
            for hit in hits:
                item = ctk.CTkFrame(results, fg_color=CARD, corner_radius=10)
                item.pack(fill="x", pady=3)
                self.button(item, "Pobierz", lambda h=hit: self.get_mod(h), 90).pack(side="right", padx=10)
                self.label(item, hit["title"], 14, bold=True).pack(anchor="w", padx=12, pady=(6, 0))
                self.label(item, hit["description"][:75], 11, "#8888a0").pack(anchor="w", padx=12, pady=(0, 6))
            self.log(f"Znaleziono: {len(hits)}")

        def do_search(*_):
            text = entry.get()
            self.run(lambda: core.search(text, version), fill)

        entry.bind("<Return>", do_search)
        self.button(row, "Szukaj", do_search, 100).pack(side="left")

        files = ctk.CTkScrollableFrame(installed, fg_color=PANEL)
        files.pack(fill="both", expand=True)

        def refresh_files():
            for child in files.winfo_children():
                child.destroy()
            for path in sorted(core.mods_dir(version).glob("*.jar")):
                item = ctk.CTkFrame(files, fg_color=CARD)
                item.pack(fill="x", pady=2)
                self.label(item, path.name).pack(side="left", padx=12, pady=6)
                self.button(item, "Usun", lambda p=path: (p.unlink(missing_ok=True), refresh_files()),
                            70).pack(side="right", padx=8)

        refresh_files()
        tabs.configure(command=refresh_files)

    def get_mod(self, hit):
        version = self.settings["version"]
        self.run(lambda: core.download_mod(hit["project_id"], version, self.log),
                 lambda _: self.done(f"Zainstalowano {hit['title']}."))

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
