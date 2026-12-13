#!/usr/bin/env python3
"""
Build progressive-loading category chunks and a separate descriptions file from videos.json.
Generates:
  - data/cat_<slug>.js (without descriptions, ordered smallest -> largest)
  - data/descriptions.js (videoId -> description map)
  - data/manifest.js (load order manifest)
"""

import json
import os
import re
from collections import defaultdict

WORKSPACE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEOS_JSON = os.path.join(WORKSPACE_DIR, "videos.json")
DATA_DIR = os.path.join(WORKSPACE_DIR, "data")


def slugify(name):
    s = re.sub(r"[^a-z0-9]+", "_", (name or "general").lower()).strip("_")
    return s or "general"


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(VIDEOS_JSON, "r", encoding="utf-8") as f:
        raw = json.load(f)
    videos = raw if isinstance(raw, list) else raw.get("videos", [])

    by_cat = defaultdict(list)
    descriptions = {}

    for v in videos:
        vid = (v.get("id") or "").strip()
        desc = v.get("description") or ""
        if vid and desc:
            descriptions[vid] = desc

        slim = {k: val for k, val in v.items() if k != "description"}
        cat = (v.get("category") or "General Islamic").strip()
        by_cat[cat].append(slim)

    # Write category files and sort by byte size (smallest -> largest)
    cat_files = []
    for cat, items in by_cat.items():
        fname = f"cat_{slugify(cat)}.js"
        fpath = os.path.join(DATA_DIR, fname)
        payload = "window.VIDEOS_DATA = (window.VIDEOS_DATA || []).concat(" + json.dumps(items, ensure_ascii=False) + ");"
        with open(fpath, "w", encoding="utf-8") as f:
            f.write(payload)
        size = os.path.getsize(fpath)
        cat_files.append((size, f"data/{fname}", cat, len(items)))

    cat_files.sort(key=lambda x: x[0])

    # Write descriptions.js
    desc_path = os.path.join(DATA_DIR, "descriptions.js")
    with open(desc_path, "w", encoding="utf-8") as f:
        f.write("window.VIDEO_DESCRIPTIONS = ")
        json.dump(descriptions, f, ensure_ascii=False)
        f.write(";")
    desc_size = os.path.getsize(desc_path)

    # Write manifest.js
    manifest = {
        "categories": [c[1] for c in cat_files],
        "descriptions": "data/descriptions.js",
    }
    manifest_path = os.path.join(DATA_DIR, "manifest.js")
    with open(manifest_path, "w", encoding="utf-8") as f:
        f.write("window.VIDEOS_MANIFEST = ")
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write(";")

    print(f"Generated {len(cat_files)} category files + descriptions.js + manifest.js:")
    for size, rel, cat, count in cat_files:
        print(f"  {rel:<40} {count:>6} videos  {size/1024:>8.1f} KB  ({cat})")
    print(f"  {'data/descriptions.js':<40} {len(descriptions):>6} descs   {desc_size/1024/1024:>7.2f} MB")


if __name__ == "__main__":
    main()
