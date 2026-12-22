"""Downloads the free sky light and ground maps the preview renders use, from Poly Haven (CC0: no sign-up, no credit
needed). They go to mara/third_party/polyhaven/, which git ignores. Files already there are kept.

  python mara/tools/blender/fetch_lookdev.py
"""
import hashlib
import json
import os
import sys
import urllib.request

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "third_party", "polyhaven"))
SKIES = {"rolling_hills": "4k"}
GROUNDS = {"red_laterite_soil_stones": "4k"}
MAPS = {"diffuse": "jpg", "nor_gl": "jpg", "rough": "jpg", "displacement": "png"}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "asset-fetch"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def save(name, entry):
    path = os.path.join(OUT, name)
    if os.path.isfile(path):
        return
    data = get(entry["url"])
    if hashlib.md5(data).hexdigest() != entry["md5"]:
        raise SystemExit(f"{name}: the download is damaged, try again")
    with open(path, "wb") as f:
        f.write(data)
    print(f"{name}: {len(data) / 1e6:.1f} MB")


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, res in SKIES.items():
        save(name + ".hdr", json.loads(get(f"https://api.polyhaven.com/files/{name}"))["hdri"][res]["hdr"])
    for name, res in GROUNDS.items():
        files = {k.lower(): v for k, v in json.loads(get(f"https://api.polyhaven.com/files/{name}")).items()}
        for m, ext in MAPS.items():
            save(f"{name}_{m}.{ext}", files[m][res][ext])
    print("ready in " + OUT)


if __name__ == "__main__":
    sys.exit(main())
