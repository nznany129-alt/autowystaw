"""Zrzuty ekranu do logu (podglad wygladu)."""
import base64
import io

import customtkinter as ctk
from PIL import ImageGrab

import app as gui

ctk.set_appearance_mode("dark")
window = gui.App()
window.geometry("920x660+0+0")
window.attributes("-topmost", True)


def shot(tag):
    x, y = window.winfo_rootx(), window.winfo_rooty()
    image = ImageGrab.grab((x, y, x + window.winfo_width(), y + window.winfo_height())).convert("RGB")
    data = io.BytesIO()
    image.save(data, "JPEG", quality=70)
    text = base64.b64encode(data.getvalue()).decode()
    for i in range(0, len(text), 4000):
        print(f"SHOT{tag}:" + text[i:i + 4000])


def skin_page():
    window.settings["last_skin"] = "Notch"
    window.show("Skiny")


window.after(2500, lambda: shot(1))
window.after(3000, lambda: window.show("Serwery"))
window.after(11000, lambda: shot(2))
window.after(11500, skin_page)
window.after(18000, lambda: shot(3))
window.after(19000, window.destroy)
window.mainloop()
