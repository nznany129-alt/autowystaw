"""Status serwera Minecraft (protokol Server List Ping)."""
import base64
import io
import json
import re
import socket
import struct
import time

from PIL import Image

DEFAULT = [{"name": "Anarchia", "address": "anarchia.gg"}, {"name": "Hypixel", "address": "mc.hypixel.net"}]


def _varint(number):
    out = b""
    while True:
        byte = number & 0x7F
        number >>= 7
        out += bytes([byte | (0x80 if number else 0)])
        if not number:
            return out


def _read_varint(stream):
    number = 0
    for shift in range(0, 35, 7):
        byte = stream.read(1)
        if not byte:
            raise ConnectionError("Serwer zamknal polaczenie")
        number |= (byte[0] & 0x7F) << shift
        if not byte[0] & 0x80:
            return number
    raise ValueError("Zla odpowiedz serwera")


def parse_address(address):
    host, _, port = address.strip().partition(":")
    if not host or (port and not (port.isdigit() and 0 < int(port) < 65536)):
        raise ValueError("Zly adres serwera")
    return host, int(port) if port else None


def resolve(host, port):
    """Bez podanego portu sprawdzamy rekord SRV, tak jak robi to gra."""
    if port:
        return host, port
    try:
        import dns.resolver

        record = dns.resolver.resolve(f"_minecraft._tcp.{host}", "SRV", lifetime=3)[0]
        return str(record.target).rstrip("."), record.port
    except Exception:  # brak rekordu SRV to normalna sytuacja
        return host, 25565


def text_of(part):
    """Opis serwera (tekst lub zagniezdzony komponent) jako zwykly napis."""
    if isinstance(part, str):
        return part
    if isinstance(part, list):
        return "".join(text_of(p) for p in part)
    if isinstance(part, dict):
        return str(part.get("text", "")) + text_of(part.get("extra", []))
    return ""


def clean(description):
    text = re.sub("\u00a7.", "", text_of(description))
    return "\n".join(" ".join(line.split()) for line in text.split("\n") if line.strip())[:120]


def ping(address, timeout=5):
    host, port = parse_address(address)
    target, port = resolve(host, port)
    name = host.encode("idna")
    start = time.time()
    with socket.create_connection((target, port), timeout=timeout) as sock:
        delay = int((time.time() - start) * 1000)
        handshake = b"\x00" + _varint(769) + _varint(len(name)) + name + struct.pack(">H", port) + b"\x01"
        sock.sendall(_varint(len(handshake)) + handshake + b"\x01\x00")
        stream = sock.makefile("rb")
        length = _read_varint(stream)
        if length > 1_000_000:
            raise ValueError("Zla odpowiedz serwera")
        _read_varint(stream)
        size = _read_varint(stream)
        if size > length:
            raise ValueError("Zla odpowiedz serwera")
        data = json.loads(stream.read(size).decode("utf-8"))
    icon = None
    favicon = data.get("favicon", "")
    if favicon.startswith("data:image/png;base64,"):
        try:
            icon = Image.open(io.BytesIO(base64.b64decode(favicon.split(",", 1)[1]))).convert("RGBA")
        except Exception:
            icon = None
    players = data.get("players", {})
    return {"online": players.get("online", 0), "max": players.get("max", 0), "ping": delay,
            "motd": clean(data.get("description", "")), "icon": icon}
