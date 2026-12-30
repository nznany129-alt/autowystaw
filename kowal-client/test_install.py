"""Prawdziwa instalacja na czystym komputerze bez Javy w PATH."""
import json
import os
import tempfile
from pathlib import Path
from types import SimpleNamespace

os.environ["APPDATA"] = tempfile.mkdtemp()
os.environ["PATH"] = os.pathsep.join(p for p in os.environ["PATH"].split(os.pathsep)
                                     if not any(x in p.lower() for x in ("java", "jdk", "temurin")))
os.environ.pop("JAVA_HOME", None)

import core

game = Path(os.environ["APPDATA"]) / ".minecraft"
game.mkdir()
for name in ("launcher_profiles.json", "launcher_profiles_microsoft_store.json"):
    (game / name).write_text('{"profiles": {}}')
settings = core.load_settings()
core.add_to_official_launcher(settings, lambda text: None)
core.add_to_official_launcher(settings, lambda text: None)
for name in ("launcher_profiles.json", "launcher_profiles_microsoft_store.json"):
    profiles = json.loads((game / name).read_text())["profiles"]
    assert len(profiles) == 1, profiles
    profile = next(iter(profiles.values()))
    assert (game / "versions" / profile["lastVersionId"]).is_dir()

# Przycisk GRAJ: sprawdzamy komende startu bez odpalania gry
started = []
core.subprocess = SimpleNamespace(Popen=lambda command, **kwargs: started.append(command))
core.play(settings, {"name": "Test", "id": "0" * 32, "access_token": "test"}, lambda text: None)
assert Path(started[0][0]).exists(), started[0][0]
print("OK instalacja")
