#!/usr/bin/env python3
"""Verify the V6.1 ZIP against its checked-in release manifest. No server changes."""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

manifest = json.loads(Path(__file__).with_name("manifest.json").read_text(encoding="utf-8"))
pack = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(manifest["artifact"])
if hashlib.sha1(pack.read_bytes()).hexdigest() != manifest["sha1"]:
    raise SystemExit("SHA1 mismatch: this is not the recorded V6.1 build")
with zipfile.ZipFile(pack) as z:
    names = set(z.namelist())
    if z.testzip() is not None:
        raise SystemExit("Corrupt ZIP")
    if len(names) != manifest["resource_entries"]:
        raise SystemExit("Unexpected entry count")
    meta = json.loads(z.read("pack.mcmeta"))["pack"]
    if meta["min_format"] != [75, 0] or meta["max_format"] != [75, 0]:
        raise SystemExit("Unexpected Minecraft resource format")
    for path in names:
        if path.endswith(".json") or path.endswith(".mcmeta"):
            json.loads(z.read(path))
        if path.startswith("assets/anime/items/technique/") and path.endswith(".json"):
            model = json.loads(z.read(path))["model"]["model"]
            ns, key = model.split(":", 1)
            model_path = f"assets/{ns}/models/{key}.json"
            definition = json.loads(z.read(model_path))
            for texture in definition.get("textures", {}).values():
                if texture.startswith("#"):
                    continue
                ns, key = texture.split(":", 1)
                if f"assets/{ns}/textures/{key}.png" not in names:
                    raise SystemExit(f"Missing texture: {texture}")
print("V6.1 checksum, ZIP, JSON and technique model links verified. Runtime testing still required.")
