import tempfile
from pathlib import Path

import core

core.HOME = Path(tempfile.mkdtemp())
assert core.search("sodium", "1.21.4"), "brak wynikow"
done = set()
for slug in core.PERFORMANCE_PACK:
    core.download_mod(slug, "1.21.4", done=done)
jars = list(core.mods_dir("1.21.4").glob("*.jar"))
assert len(jars) >= len(core.PERFORMANCE_PACK), jars
assert core.load_settings()["version"] == "1.21.4"
import mod_info

mods = mod_info.installed("1.21.4")
assert len(mods) == len(jars) and all(m["icon_url"] for m in mods if m["slug"] == "sodium"), mods
assert mod_info.icon(next(m for m in mods if m["slug"] == "sodium")["icon_url"]) is not None
off = mod_info.set_enabled(mods[0]["path"], False)
assert off.exists() and off.name.endswith(".disabled")
assert mod_info.set_enabled(off, True).exists()
print("tlumaczenie:", mod_info.translate("x", "Adds a minimap to the game.").encode("ascii", "replace"))
# wykrywanie gry: udawany proces javy z folderem gry w komendzie
assert core.game_running() is False
import json
import socket
import threading

from PIL import Image

import servers
import skins


def fake_server(sock):
    connection, _ = sock.accept()
    connection.recv(1000)
    body = json.dumps({"players": {"online": 3, "max": 20},
                       "description": {"text": "\u00a7aHej", "extra": [" swiat"]}}).encode()
    packet = b"\x00" + servers._varint(len(body)) + body
    connection.sendall(servers._varint(len(packet)) + packet)
    connection.close()


listener = socket.create_server(("127.0.0.1", 0))
threading.Thread(target=fake_server, args=(listener,), daemon=True).start()
status = servers.ping(f"127.0.0.1:{listener.getsockname()[1]}")
assert (status["online"], status["max"], status["motd"]) == (3, 20, "Hej swiat"), status
for height in (32, 64):
    for slim in (False, True):
        for back in (False, True):
            assert skins.render(Image.new("RGBA", (64, height), (1, 2, 3, 255)), slim, back).size == (16, 32)
for name, check in (("anarchia", lambda: servers.ping("anarchia.gg")["online"]),
                    ("skin", lambda: skins.fetch("Notch")[0])):
    try:
        print("siec", name, check())
    except Exception as error:  # zewnetrzne serwery: tylko informacja
        print("siec", name, "niedostepne", type(error).__name__)
print("OK", len(jars))
