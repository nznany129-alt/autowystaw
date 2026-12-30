"""Animowana pikselowa kuznia na ekranie startowym."""
import random
import tkinter

WIDTH, HEIGHT = 1000, 290


class Forge(tkinter.Canvas):
    def __init__(self, parent, accent, scale, version):
        super().__init__(parent, height=int(HEIGHT * scale), bg="#0a0814", highlightthickness=0)
        self.accent, self.k, self.frame, self.hits = accent, scale, 0, 0
        self.sparks = []
        rng = random.Random(7)  # zawsze ten sam krajobraz
        for i, color in enumerate(("#0a0814", "#0f0b1c", "#150e24", "#1d102a", "#2a122c", "#3a1528")):
            self.box(0, i * 42, WIDTH, 42, color)
        self.stars = [self.box(rng.randrange(WIDTH), rng.randrange(130), 2, 2, "#ffffff") for _ in range(60)]
        # Ksiezyc z pikselowymi kraterami
        self.box(788, 26, 28, 44, "#e8e4ff")
        self.box(780, 34, 44, 28, "#e8e4ff")
        for x, y, size in ((792, 36, 8), (806, 52, 6), (788, 54, 4)):
            self.box(x, y, size, size, "#b9b3d6")
        for color, base, low, high in (("#1a1024", 250, 3, 9), ("#110a18", 260, 1, 5)):
            for x in range(0, WIDTH, 20):
                top = base - rng.randint(low, high) * 10
                self.box(x, top, 20, HEIGHT - top, color)
        self.lava = [self.box(x, 262, 20, 28, "#ff6a00") for x in range(0, WIDTH, 20)]

        # Kowadlo
        for x, y, w, h, color in ((560, 190, 150, 24, "#8b8ba3"), (530, 196, 30, 12, "#8b8ba3"),
                                  (560, 190, 150, 6, "#c4c4d8"), (600, 214, 70, 26, "#5c5c72"),
                                  (575, 240, 120, 22, "#44445a")):
            self.box(x, y, w, h, color)
        self.handle = self.create_line(0, 0, 0, 0, fill="#8a5a2b", width=9 * scale)
        self.head = self.create_polygon(0, 0, 0, 0, 0, 0, fill="#b8b8cc", outline=accent, width=3 * scale)

        self.text(32, 34, "KOWAL", 40, "#ffffff")
        self.text(36, 90, "C L I E N T", 16, accent)
        self.text(36, 122, f"Wykuty pod Minecraft {version}", 11, "#a8a0bc")
        self.counter = self.text(36, 146, "Kliknij kowadlo!", 10, "#776f8c")
        self.bind("<Button-1>", self.click)
        self.tick()

    def box(self, x, y, w, h, color):
        k = self.k
        return self.create_rectangle(x * k, y * k, (x + w) * k, (y + h) * k, fill=color, width=0)

    def text(self, x, y, value, size, color):
        return self.create_text(x * self.k, y * self.k, anchor="nw", text=value, fill=color,
                                font=("Consolas", size, "bold"))

    def burst(self, amount):
        for _ in range(amount):
            item = self.box(628, 186, random.choice((3, 4, 5)), random.choice((3, 4)),
                            random.choice((self.accent, "#ffb020", "#ff6a00", "#ffe9a8")))
            self.sparks.append([item, random.uniform(-7, 7), random.uniform(-9, -2), random.randint(18, 40)])

    def click(self, event):
        if 520 * self.k <= event.x <= 720 * self.k and 150 * self.k <= event.y <= 265 * self.k:
            self.hits += 1
            self.frame = 38  # od razu uderzenie
            self.itemconfigure(self.counter, text=f"Wykute uderzenia: {self.hits}")

    def hammer(self, angle):
        """angle: 0 = na kowadle, 1 = w gorze"""
        k = self.k
        x, y = 628 + 70 * angle, 178 - 90 * angle
        self.coords(self.handle, x * k, y * k, 760 * k, 150 * k)
        points = (x - 26, y - 20, x + 26, y - 20, x + 26, y + 12, x - 26, y + 12)
        self.coords(self.head, *[p * k for p in points])

    def tick(self):
        if not self.winfo_exists():
            return
        self.frame = (self.frame + 1) % 45
        # 0-35: zamach w gore, 36-40: szybkie uderzenie, potem odpoczynek
        if self.frame <= 35:
            self.hammer(min(1.0, self.frame / 30))
        elif self.frame <= 40:
            self.hammer(max(0.0, 1 - (self.frame - 35) / 4))
        if self.frame == 39:
            self.burst(35)
        for spark in self.sparks[:]:
            spark[2] += 0.6
            spark[3] -= 1
            self.move(spark[0], spark[1] * self.k, spark[2] * self.k)
            if spark[3] <= 0:
                self.delete(spark[0])
                self.sparks.remove(spark)
        if self.frame % 5 == 0:
            for item in self.lava:
                self.itemconfigure(item, fill=random.choice(("#ff6a00", "#ff8c1a", "#e84d00", "#ffb020")))
            for item in random.sample(self.stars, 12):
                self.itemconfigure(item, fill=random.choice(("#ffffff", "#6b6485")))
        self.after(33, self.tick)
