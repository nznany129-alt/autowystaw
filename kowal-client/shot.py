"""Zrzut ekranu startowego w chwili uderzenia (podglad wygladu)."""
import base64
import io

import customtkinter as ctk
from PIL import ImageGrab

import app as gui

ctk.set_appearance_mode("dark")
window = gui.App()
window.geometry("920x660+0+0")
window.attributes("-topmost", True)


def find(widget):
    for child in widget.winfo_children():
        if isinstance(child, gui.Forge):
            return child
        found = find(child)
        if found:
            return found


def shot():
    x, y = window.winfo_rootx(), window.winfo_rooty()
    image = ImageGrab.grab((x, y, x + window.winfo_width(), y + window.winfo_height())).convert("RGB")
    data = io.BytesIO()
    image.save(data, "JPEG", quality=75)
    text = base64.b64encode(data.getvalue()).decode()
    for i in range(0, len(text), 4000):
        print("SHOT:" + text[i:i + 4000])
    window.destroy()


def strike():
    find(window).frame = 36
    window.after(170, shot)


window.after(3000, strike)
window.mainloop()
