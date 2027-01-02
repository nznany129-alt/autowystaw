"""Logika Kowal Client: ustawienia, Modrinth, logowanie Microsoft, uruchamianie."""
import base64
import hashlib
import json
import os
import shutil
import sys
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import minecraft_launcher_lib as mll
import psutil

HOME = Path(os.environ.get("APPDATA", str(Path.home()))) / "KowalClient"
API = "https://api.modrinth.com/v2"
AGENT = "KowalClient/1.0 (github.com/nznany129-alt/autowystaw)"
REDIRECT = "http://localhost:8765"
PERFORMANCE_PACK = ["fabric-api", "sodium", "lithium", "ferrite-core", "immediatelyfast", "entityculling", "dynamic-fps"]
DEFAULTS = {"version": "1.21.4", "ram": 4, "accent": "Fiolet", "client_id": "", "close_on_start": False}


def _write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _read(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def auto_settings():
    """Dobiera RAM i tryb lekki do komputera (dopoki sam czegos nie zapiszesz)."""
    total = psutil.virtual_memory().total / 1024 ** 3
    ram = 2 if total < 5 else 3 if total < 9 else 4
    return {"ram": ram, "lite": (os.cpu_count() or 4) <= 4 or total < 7}


def load_settings():
    return {**DEFAULTS, **auto_settings(), **_read(HOME / "settings.json")}


def save_settings(settings):
    _write(HOME / "settings.json", settings)


# ---------- Modrinth ----------

def _get(url):
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def search(query, version, category=""):
    facets = [["project_type:mod"], [f"versions:{version}"], ["categories:fabric"]]
    if category:
        facets.append([f"categories:{category}"])
    params = urllib.parse.urlencode({"query": query, "facets": json.dumps(facets), "limit": 20, "index": "relevance" if query else "downloads"})
    return json.loads(_get(f"{API}/search?{params}"))["hits"]


def mods_dir(version):
    path = HOME / "instances" / version / "mods"
    path.mkdir(parents=True, exist_ok=True)
    return path


def download_mod(project, version, log=print, done=None):
    """Pobiera mod razem z wymaganymi zaleznosciami i sprawdza sume SHA-512."""
    done = set() if done is None else done
    if project in done:
        return
    done.add(project)
    params = urllib.parse.urlencode({"loaders": '["fabric"]', "game_versions": json.dumps([version])})
    releases = json.loads(_get(f"{API}/project/{urllib.parse.quote(project)}/version?{params}"))
    if not releases:
        raise RuntimeError(f"Brak wersji {project} dla {version}")
    release = next((r for r in releases if r["version_type"] == "release"), releases[0])
    done.add(release["project_id"])
    file = next((f for f in release["files"] if f["primary"]), release["files"][0])
    name = Path(file["filename"]).name
    if not name.endswith(".jar"):
        raise RuntimeError(f"Nieoczekiwany plik: {name}")

    # Stara wersja tego samego projektu znika, zeby nie bylo duplikatow
    folder = mods_dir(version)
    index_path = folder.parent / "mods.json"
    index = _read(index_path)
    old = index.get(release["project_id"])
    target = folder / name
    if old != name or not target.exists():
        log(f"Pobieram {name}")
        data = _get(file["url"])
        if hashlib.sha512(data).hexdigest() != file["hashes"]["sha512"]:
            raise RuntimeError(f"Zla suma kontrolna: {name}")
        target.write_bytes(data)
        (folder / f"{name}.disabled").unlink(missing_ok=True)
        if old:
            (folder / f"{Path(old).name}.disabled").unlink(missing_ok=True)
        if old and old != name:
            (folder / Path(old).name).unlink(missing_ok=True)
        index[release["project_id"]] = name
        _write(index_path, index)

    for dependency in release["dependencies"]:
        if dependency["dependency_type"] == "required" and dependency.get("project_id"):
            download_mod(dependency["project_id"], version, log, done)


def resource(name):
    """Plik dolaczony do programu."""
    return Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / name


# Wlasne mody Kowal Client (tylko Minecraft 1.21.4)
KOWAL_MODS = [{
    "project_id": "kowal:autoczat",
    "slug": "autoczat",
    "file": "autoczat.jar",
    "title": "AutoCzat",
    "description": "Sam wysyła na czacie dwie Twoje wiadomości co kilka sekund. J: menu, H: start i stop.",
}]


def kowal_installed(mod, version):
    folder = mods_dir(version)
    return (folder / mod["file"]).exists() or (folder / (mod["file"] + ".disabled")).exists()


def install_kowal_mod(mod, version, log=print):
    if version != "1.21.4":
        raise RuntimeError("Ten mod działa tylko na Minecraft 1.21.4. Zmień wersję w Ustawieniach.")
    download_mod("fabric-api", version, log)
    folder = mods_dir(version)
    shutil.copyfile(resource(f"mods/{mod['file']}"), folder / mod["file"])
    (folder / (mod["file"] + ".disabled")).unlink(missing_ok=True)


def install_hud(version, log=print):
    """Wrzuca wbudowany mod Kowal HUD (tylko 1.21.4) i Fabric API."""
    bundled = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / "kowal-hud.jar"
    if version != "1.21.4" or not bundled.exists():
        return False
    download_mod("fabric-api", version, log)
    if (mods_dir(version) / "kowal-hud.jar.disabled").exists():
        return False
    shutil.copyfile(bundled, mods_dir(version) / "kowal-hud.jar")
    return True


# ---------- Logowanie Microsoft ----------

def login(client_id, open_browser):
    """Logowanie w przegladarce; odpowiedz wraca na localhost."""
    url, state, verifier = mll.microsoft_account.get_secure_login_data(client_id, REDIRECT)
    answer = {}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if "code=" in self.path or "error=" in self.path:
                answer["url"] = REDIRECT + self.path
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("Wroc do Kowal Client.".encode("utf-8"))

        def log_message(self, *args):
            pass

    with HTTPServer(("127.0.0.1", 8765), Handler) as server:
        server.timeout = 1
        open_browser(url)
        for _ in range(300):
            server.handle_request()
            if answer:
                break
    if not answer:
        raise RuntimeError("Nie dokonczono logowania (limit 5 minut).")
    code = mll.microsoft_account.parse_auth_code_url(answer["url"], state)
    return _remember(mll.microsoft_account.complete_login(client_id, None, REDIRECT, code, verifier))


def refresh(client_id):
    token = _read(HOME / "account.json").get("refresh_token")
    if not token:
        raise RuntimeError("Najpierw zaloguj sie kontem Microsoft.")
    return _remember(mll.microsoft_account.complete_refresh(client_id, None, REDIRECT, token))


def _remember(account):
    _write(HOME / "account.json", {k: account[k] for k in ("name", "id", "refresh_token")})
    return account


def saved_account():
    return _read(HOME / "account.json")


def logout():
    (HOME / "account.json").unlink(missing_ok=True)


# ---------- Gra ----------

def _install_fabric(version, directory, log):
    """Instaluje Fabric bez instalatora w Javie: gotowy profil pobrany z meta.fabricmc.net."""
    callback = {"setStatus": log}
    mll.install.install_minecraft_version(version, directory, callback=callback)
    base = f"https://meta.fabricmc.net/v2/versions/loader/{urllib.parse.quote(version)}"
    loaders = json.loads(_get(base))
    if not loaders:
        raise RuntimeError(f"Fabric nie obsluguje wersji {version}.")
    loader = next((x for x in loaders if x["loader"]["stable"]), loaders[0])["loader"]["version"]
    profile = json.loads(_get(f"{base}/{loader}/profile/json"))
    name = Path(profile["id"]).name
    _write(Path(directory) / "versions" / name / f"{name}.json", profile)
    log("Pobieram biblioteki Fabric...")
    mll.install.install_minecraft_version(name, directory, callback=callback)
    return name


def play(settings, account, log):
    """Start z wlasnego launchera. Wymaga konta, na ktorym kupiono Minecrafta."""
    version = settings["version"]
    directory = str(HOME / "minecraft")
    install_hud(version, log)
    installed = _install_fabric(version, directory, log)
    game = mods_dir(version).parent
    options = {
        "username": account["name"],
        "uuid": account["id"],
        "token": account["access_token"],
        "gameDirectory": str(game),
        "jvmArguments": [f"-Xmx{int(settings['ram'])}G"],
        "launcherName": "KowalClient",
    }
    command = mll.command.get_minecraft_command(installed, directory, options)
    log("Uruchamiam gre...")
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    return subprocess.Popen(command, cwd=game, creationflags=flags)


def open_official_launcher():
    """Otwiera oficjalny Minecraft Launcher (instalator, Xbox lub Sklep Microsoft)."""
    paths = [Path(os.environ.get(key, "")) / "Minecraft Launcher" / "MinecraftLauncher.exe"
             for key in ("ProgramFiles(x86)", "ProgramFiles") if os.environ.get(key)]
    paths.append(Path("C:/XboxGames/Minecraft Launcher/Content/Minecraft.exe"))
    for path in paths:
        if path.exists():
            subprocess.Popen([str(path)])
            return True
    try:
        check = subprocess.run(
            ["powershell", "-NoProfile", "-Command", "(Get-StartApps -Name 'Minecraft Launcher').AppID"],
            capture_output=True, text=True, timeout=20,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        app_id = check.stdout.strip().splitlines()[0]
    except (OSError, IndexError, subprocess.TimeoutExpired):
        return False
    subprocess.Popen(["explorer.exe", f"shell:AppsFolder\\{app_id}"])
    return True


def game_running():
    """Czy dziala Minecraft z folderem gry Kowal Client (z dowolnego launchera)."""
    for process in psutil.process_iter(["name"]):
        if (process.info["name"] or "").lower() not in ("java.exe", "javaw.exe", "java"):
            continue
        try:
            command = " ".join(process.cmdline()).lower().replace("\\", "/")
        except (psutil.Error, OSError):
            continue
        if "kowalclient/instances/" in command:
            return True
    return False


def add_to_official_launcher(settings, log):
    """Dodaje profil z modami do oficjalnego launchera (takze wersji ze Sklepu Microsoft)."""
    version = settings["version"]
    directory = mll.utils.get_minecraft_directory()
    names = ("launcher_profiles.json", "launcher_profiles_microsoft_store.json")
    files = [Path(directory) / name for name in names if (Path(directory) / name).exists()]
    if not files:
        raise RuntimeError("Uruchom najpierw raz oficjalny Minecraft Launcher i go zamknij.")
    install_hud(version, log)
    installed = _install_fabric(version, directory, log)
    now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    for path in files:
        data = json.loads(path.read_text(encoding="utf-8"))
        shutil.copyfile(path, path.with_name(path.name + ".kopia"))
        # Staly klucz: kolejne klikniecia nie mnoza profili
        data.setdefault("profiles", {})[f"kowal-client-{version}"] = {
            "name": f"Kowal Client {version}",
            "type": "custom",
            "icon": "data:image/png;base64," + base64.b64encode(resource("assets/logo.png").read_bytes()).decode(),
            "lastVersionId": installed,
            "gameDir": str(mods_dir(version).parent),
            "javaArgs": f"-Xmx{int(settings['ram'])}G",
            "created": now,
            "lastUsed": now,
        }
        _write(path, data)
