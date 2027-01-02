"""Animowana kuznia na ekranie startowym: tlo z scene.py + ruchome elementy."""
import math
import random
import time
import tkinter
from functools import lru_cache

from PIL import Image, ImageTk

import art
import scene


@lru_cache(maxsize=4)
def graphics(accent, version, k):
    """Ciezkie rysowanie robimy raz dla danego koloru i rozmiaru."""
    background = scene.finish(scene.render(accent), accent, version, k)
    return background, art.anvil(accent, k), art.ingot_frames(k), art.hammer_frames(accent, k)


class Forge(tkinter.Canvas):
    def __init__(self, parent, accent, scale, version, paused=lambda: False, lite=False):
        super().__init__(parent, width=round(scene.W * scale), height=round(scene.H * scale), bg="#0b0b10",
                         highlightthickness=0)
        self.paused, self.lite, self.active = paused, lite, 0
        self.accent, self.k, self.frame, self.hits, self.time = accent, scale, 0, 0, 0
        self.sparks, self.meteors = [], []
        photo = lambda image: ImageTk.PhotoImage(image, master=self)
        background, anvil, ingots, hammers = graphics(accent, version, round(scale, 2))
        self.photo = photo(background)
        self.create_image(0, 0, anchor="nw", image=self.photo)
        rng = random.Random(3)
        self.stars = [self.box(rng.randrange(240, scene.W), rng.randrange(120), 2, 2, "#ffffff") for _ in range(22)]
        self.lava = [self.box(x, 266, 17, 24, "#ff6a00") for x in range(0, scene.W, 16)]
        self.anvil_photo = photo(anvil)
        self.ingots = [photo(i) for i in ingots]
        self.hammers = [photo(i) for i in hammers]
        self.anvil = self.create_image(360 * scale, 180 * scale, anchor="nw", image=self.anvil_photo)
        self.ingot = self.create_image(488 * scale, 184 * scale, image=self.ingots[2])
        self.tool = self.create_image(628 * scale, 150 * scale, image=self.hammers[0])
        self.counter = self.create_text(475 * scale, 30 * scale, text="Kliknij kowadło!", fill="#cfc6e6",
                                        font=("Segoe UI", 11, "bold"))
        self.heat, self.shake, self.combo, self.last_hit = 0.3, 0, 0, -100
        self.rings, self.flashes = [], []
        self.bind("<Button-1>", self.click)
        self.tick()

    def box(self, x, y, w, h, color):
        k = self.k
        return self.create_rectangle(x * k, y * k, (x + w) * k, (y + h) * k, fill=color, width=0)

    def burst(self, amount, power=1.0):
        """Iskry jako swietlne smugi."""
        amount = min(amount, max(0, (30 if self.lite else 260) - len(self.sparks)))  # limit, zeby nie przycinalo
        for _ in range(amount):
            angle = random.uniform(math.pi * 1.02, math.pi * 1.98)
            speed = random.uniform(4, 14) * power
            vx, vy = math.cos(angle) * speed, math.sin(angle) * speed
            x, y = 488 * self.k, 180 * self.k
            item = self.create_line(x, y, x, y, width=random.choice((1, 2, 2, 3)) * self.k, capstyle="round",
                                    fill=random.choice((self.accent, "#ffd060", "#ff7a10", "#fff3c4", "#ffffff")))
            self.sparks.append([item, vx, vy, random.randint(12, 34), 0.7, True])

    def impact(self):
        power = 1.0 + min(self.combo, 10) * 0.07
        self.heat, self.shake = 1.0, 7
        self.burst(min(110, 40 + self.combo * 8), power)
        for delay, color in ((0, "#fff3c4"), (-3, self.accent)):
            item = self.create_oval(0, 0, 0, 0, outline=color, width=3 * self.k)
            self.rings.append([item, delay])
        points = []
        for i in range(16):
            radius = (46 if i % 2 == 0 else 14) * power
            points += [(488 + math.cos(i * math.pi / 8) * radius) * self.k,
                       (180 + math.sin(i * math.pi / 8) * radius * 0.6) * self.k]
        self.flashes.append([self.create_polygon(points, fill="#fffbe6", outline="#ffd060"), 3])
        self.tag_raise(self.tool)

    def click(self, event):
        if 370 * self.k <= event.x <= 660 * self.k and 120 * self.k <= event.y <= 270 * self.k:
            self.hits += 1
            self.combo = self.combo + 1 if self.time - self.last_hit < 30 else 1
            self.last_hit = self.time
            self.frame = 36  # od razu uderzenie
            self.active = 45
            text = f"COMBO x{self.combo}!" if self.combo > 1 else f"Wykute uderzenia: {self.hits}"
            self.itemconfigure(self.counter, text=text,
                               fill="#ffd060" if self.combo > 1 else "#cfc6e6",
                               font=("Segoe UI", min(22, 11 + self.combo), "bold"))
            if self.combo and self.combo % 10 == 0:
                self.burst(120, 1.6)

    def hammer(self, lift):
        """lift: 0 = na kowadle, 1 = w gorze"""
        self.itemconfigure(self.tool, image=self.hammers[round(max(0.0, min(1.0, lift)) * art.STEPS)])

    def effects(self):
        k = self.k
        self.heat = max(0.15, self.heat * 0.955)
        self.itemconfigure(self.ingot, image=self.ingots[round(self.heat * (len(self.ingots) - 1))])
        jolt = 0
        if self.shake:
            self.shake -= 1
            jolt = (self.shake % 2 * 2 - 1) * self.shake * 0.6
        self.coords(self.anvil, (360 + jolt) * k, (180 + abs(jolt) * 0.5) * k)
        self.coords(self.ingot, (488 + jolt) * k, (184 + abs(jolt) * 0.5) * k)
        for ring in self.rings[:]:
            ring[1] += 1
            r = max(0, ring[1]) * 13
            self.coords(ring[0], (488 - r) * k, (184 - r * 0.35) * k, (488 + r) * k, (184 + r * 0.35) * k)
            if ring[1] > 11:
                self.delete(ring[0])
                self.rings.remove(ring)
        for flash in self.flashes[:]:
            flash[1] -= 1
            if flash[1] <= 0:
                self.delete(flash[0])
                self.flashes.remove(flash)

    def tick(self):
        if not self.winfo_exists():
            return
        if self.paused():  # gra dziala albo okno zminimalizowane: nie zabieramy procesora
            self.after(500, self.tick)
            return
        if self.lite and not self.active:  # tryb lekki: nic sie nie rusza, dopoki nie klikniesz
            self.after(100, self.tick)
            return
        self.active = max(0, self.active - 1)
        started = time.perf_counter()
        self.time += 1
        self.frame = (self.frame + 1) % 52
        if self.frame <= 34:  # powolny, plynny zamach i krotkie zawieszenie
            t = min(1.0, self.frame / 28)
            self.hammer(t * t * (3 - 2 * t))
        elif self.frame <= 39:  # przyspieszajace uderzenie
            self.hammer(1 - ((self.frame - 34) / 5) ** 2)
        if self.frame == 39:
            self.impact()
        self.effects()
        if not self.lite and self.time % 3 == 0:  # zar unosi sie nad lawa
            size = random.choice((2, 2, 3))
            item = self.box(random.randrange(scene.W), 266, size, size, random.choice(("#ffb020", "#ff6a00")))
            self.sparks.append([item, random.uniform(-0.5, 0.5), random.uniform(-2, -0.8), 60, 0, False])
        if not self.lite and self.time % 6 == 0:  # dym z komina
            x = 798 + random.randint(-2, 6)
            item = self.create_oval(x * self.k, 112 * self.k, (x + 12) * self.k, 124 * self.k,
                                    fill="#4a3a5c", width=0, stipple="gray25")
            self.sparks.append([item, random.uniform(0.2, 0.9), -0.9, 55, 0, False])
        if not self.lite and self.time % 140 == 20:  # spadajaca gwiazda
            x, y = random.randrange(300, 780), random.randrange(10, 60)
            item = self.create_line(x * self.k, y * self.k, (x + 40) * self.k, (y - 16) * self.k,
                                    fill="#ffffff", width=2)
            self.meteors.append([item, 22])

        for spark in self.sparks[:]:
            spark[2] += spark[4]
            spark[3] -= 1
            if spark[5]:  # smuga: ogon pokazuje kierunek lotu
                x = self.coords(spark[0])[0] + spark[1] * self.k
                y = self.coords(spark[0])[1] + spark[2] * self.k
                self.coords(spark[0], x, y, x - spark[1] * 1.8 * self.k, y - spark[2] * 1.8 * self.k)
            else:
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

        if not self.lite and self.time % 3 == 0:  # fala na lawie
            colors = ("#c93c00", "#e84d00", "#ff6a00", "#ff8c1a", "#ffb020", "#ffd060")
            for i, item in enumerate(self.lava):
                wave = math.sin(i * 0.55 + self.time * 0.09) + math.sin(i * 0.21 - self.time * 0.05)
                self.itemconfigure(item, fill=colors[min(5, int((wave + 2) * 1.5))])
                x1, _, x2, y2 = self.coords(item)
                self.coords(item, x1, (267 + wave * 3) * self.k, x2, y2)
        if not self.lite and self.time % 5 == 0:
            for item in random.sample(self.stars, 6):
                self.itemconfigure(item, fill=random.choice(("#ffffff", "#8a80ad", "#cfc6e6")))
        self.after(max(5, 33 - int((time.perf_counter() - started) * 1000)), self.tick)
