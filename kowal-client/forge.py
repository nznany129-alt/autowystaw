"""Animowana kuznia na ekranie startowym: tlo z scene.py + ruchome elementy."""
import math
import random
import tkinter

from PIL import Image, ImageTk

import scene


class Forge(tkinter.Canvas):
    def __init__(self, parent, accent, scale, version):
        super().__init__(parent, height=int(scene.H * scale), bg="#0b0b10", highlightthickness=0)
        self.accent, self.k, self.frame, self.hits, self.time = accent, scale, 0, 0, 0
        self.sparks, self.meteors = [], []
        picture = scene.render(accent, version)
        size = (int(scene.W * scale), int(scene.H * scale))
        self.photo = ImageTk.PhotoImage(picture.resize(size, Image.LANCZOS), master=self)
        self.create_image(0, 0, anchor="nw", image=self.photo)
        rng = random.Random(3)
        self.stars = [self.box(rng.randrange(240, scene.W), rng.randrange(120), 2, 2, "#ffffff") for _ in range(22)]
        self.lava = [self.box(x, 266, 17, 24, "#ff6a00") for x in range(0, scene.W, 16)]
        self.handle = self.create_line(0, 0, 0, 0, fill="#8a5a2b", width=9 * scale, capstyle="round")
        self.head = self.create_polygon(0, 0, 0, 0, 0, 0, fill="#c9c9dc", outline=accent, width=3 * scale)
        self.counter = self.create_text(475 * scale, 30 * scale, text="Kliknij kowadło!", fill="#cfc6e6",
                                        font=("Segoe UI", 10, "bold"))
        self.bind("<Button-1>", self.click)
        self.tick()

    def box(self, x, y, w, h, color):
        k = self.k
        return self.create_rectangle(x * k, y * k, (x + w) * k, (y + h) * k, fill=color, width=0)

    def burst(self, amount):
        for _ in range(amount):
            size = random.choice((2, 3, 4, 5))
            item = self.box(488, 186, size, size,
                            random.choice((self.accent, "#ffd060", "#ff7a10", "#fff3c4")))
            self.sparks.append([item, random.uniform(-8, 8), random.uniform(-10, -2), random.randint(18, 44), 0.6])

    def click(self, event):
        if 375 * self.k <= event.x <= 575 * self.k and 150 * self.k <= event.y <= 268 * self.k:
            self.hits += 1
            self.frame = 38  # od razu uderzenie
            self.itemconfigure(self.counter, text=f"Wykute uderzenia: {self.hits}")

    def hammer(self, angle):
        """angle: 0 = na kowadle, 1 = w gorze"""
        k = self.k
        x, y = 488 + 60 * angle, 176 - 92 * angle
        self.coords(self.handle, x * k, y * k, 608 * k, 156 * k)
        points = (x - 27, y - 19, x + 27, y - 19, x + 27, y + 13, x - 27, y + 13)
        self.coords(self.head, *[p * k for p in points])

    def tick(self):
        if not self.winfo_exists():
            return
        self.time += 1
        self.frame = (self.frame + 1) % 50
        if self.frame <= 35:  # zamach, potem szybkie uderzenie
            self.hammer(min(1.0, self.frame / 30))
        elif self.frame <= 40:
            self.hammer(max(0.0, 1 - (self.frame - 35) / 4))
        if self.frame == 39:
            self.burst(45)

        if self.time % 3 == 0:  # zar unosi sie nad lawa
            size = random.choice((2, 2, 3))
            item = self.box(random.randrange(scene.W), 266, size, size, random.choice(("#ffb020", "#ff6a00")))
            self.sparks.append([item, random.uniform(-0.5, 0.5), random.uniform(-2, -0.8), 60, 0])
        if self.time % 6 == 0:  # dym z komina
            x = 798 + random.randint(-2, 6)
            item = self.create_oval(x * self.k, 112 * self.k, (x + 12) * self.k, 124 * self.k,
                                    fill="#4a3a5c", width=0, stipple="gray25")
            self.sparks.append([item, random.uniform(0.2, 0.9), -0.9, 55, 0])
        if self.time % 140 == 20:  # spadajaca gwiazda
            x, y = random.randrange(300, 780), random.randrange(10, 60)
            item = self.create_line(x * self.k, y * self.k, (x + 40) * self.k, (y - 16) * self.k,
                                    fill="#ffffff", width=2)
            self.meteors.append([item, 22])

        for spark in self.sparks[:]:
            spark[2] += spark[4]
            spark[3] -= 1
            self.move(spark[0], spark[1] * self.k, spark[2] * self.k)
            if spark[3] <= 0:
                self.delete(spark[0])
                self.sparks.remove(spark)
        for meteor in self.meteors[:]:
            meteor[1] -= 1
            self.move(meteor[0], -12 * self.k, 5 * self.k)
            if meteor[1] <= 0:
                self.delete(meteor[0])
                self.meteors.remove(meteor)

        if self.time % 3 == 0:  # fala na lawie
            colors = ("#c93c00", "#e84d00", "#ff6a00", "#ff8c1a", "#ffb020", "#ffd060")
            for i, item in enumerate(self.lava):
                wave = math.sin(i * 0.55 + self.time * 0.09) + math.sin(i * 0.21 - self.time * 0.05)
                self.itemconfigure(item, fill=colors[min(5, int((wave + 2) * 1.5))])
                x1, _, x2, y2 = self.coords(item)
                self.coords(item, x1, (267 + wave * 3) * self.k, x2, y2)
        if self.time % 5 == 0:
            for item in random.sample(self.stars, 6):
                self.itemconfigure(item, fill=random.choice(("#ffffff", "#8a80ad", "#cfc6e6")))
        self.after(33, self.tick)
