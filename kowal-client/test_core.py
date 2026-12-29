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
print("OK", len(jars))
