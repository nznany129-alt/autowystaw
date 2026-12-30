"""Zrzut ekranu startowego do logu (podglad wygladu)."""
import base64
import io

from PIL import ImageGrab

import customtkinter as ctk

import app as gui

ctk.set_appearance_mode("dark")
window = gui.App()
window.geometry("920x660+0+0")
window.attributes("-topmost", True)


def shot():
    x, y = window.winfo_rootx(), window.winfo_rooty()
    image = ImageGrab.grab((x, y, x + window.winfo_width(), y + window.winfo_height())).convert("RGB")
    data = io.BytesIO()
    image.save(data, "JPEG", quality=70)
    text = base64.b64encode(data.getvalue()).decode()
    for i in range(0, len(text), 4000):
        print("SHOT:" + text[i:i + 4000])
    window.destroy()


def kowal(widget=window):
    for child in widget.winfo_children():
        if isinstance(child, ctk.CTkButton) and child.cget("text") == "\u2692 Kowal":
            child.invoke()
            return
        kowal(child)


window.after(1000, lambda: window.show("Mody"))
window.after(6000, kowal)
window.after(9000, shot)
window.mainloop()
