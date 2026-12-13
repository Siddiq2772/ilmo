#!/usr/bin/env python3
"""
Fetch ALL videos from specific YouTube channels using yt-dlp (uploads playlist UU...)
and merge non-duplicate videos into videos.json, videos.js, and data/ chunks.

Usage:
  python scripts/fetch_full_channel.py UC_ID_1 UC_ID_2 ...
"""

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from yt_dlp import YoutubeDL

WORKSPACE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHANNELS_JSON = os.path.join(WORKSPACE_DIR, "channels.json")
VIDEOS_JSON = os.path.join(WORKSPACE_DIR, "videos.json")
VIDEOS_JS = os.path.join(WORKSPACE_DIR, "videos.js")
BUILD_CHUNKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_chunks.py")

VALID_ID_RE = re.compile(r"^[a-zA-Z0-9_-]{11}$")


def format_date(entry, fallback_iso):
    # Try upload_date (YYYYMMDD) or timestamp
    ts = entry.get("timestamp") or entry.get("release_timestamp")
    if ts:
        try:
            return datetime.fromtimestamp(int(ts), tz=timezone.utc).isoformat()
        except Exception:
            pass
    ud = entry.get("upload_date")
    if ud and len(str(ud)) == 8:
        s = str(ud)
        return f"{s[0:4]}-{s[4:6]}-{s[6:8]}T00:00:00+00:00"
    return fallback_iso


def main():
    target_ids = sys.argv[1:]
    if not target_ids:
        print("Usage: python scripts/fetch_full_channel.py <UC_ID> [<UC_ID> ...]")
        sys.exit(1)

    with open(CHANNELS_JSON, "r", encoding="utf-8") as f:
        channels = json.load(f)
    with open(VIDEOS_JSON, "r", encoding="utf-8") as f:
        raw_vids = json.load(f)
    videos = raw_vids if isinstance(raw_vids, list) else raw_vids.get("videos", [])

    existing_ids = {v.get("id") for v in videos if v.get("id")}

    # Map channelId -> (name, category) from channels.json and existing videos
    ch_meta = {}
    for c in channels:
        cid = (c.get("id") or "").strip()
        if cid:
            ch_meta[cid] = ((c.get("name") or "").strip(), (c.get("category") or "Lectures & Islamic Studies").strip())
    for v in videos:
        cid = (v.get("channelId") or "").strip()
        if cid and cid not in ch_meta:
            ch_meta[cid] = ((v.get("channel") or "").strip(), (v.get("category") or "Lectures & Islamic Studies").strip())

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": "in_playlist",
        "ignoreerrors": True,
    }

    total_added = 0
    now_iso = datetime.now(timezone.utc).isoformat()

    with YoutubeDL(ydl_opts) as ydl:
        for cid in target_ids:
            if not cid.startswith("UC") or len(cid) != 24:
                print(f"[Skip] Invalid UC channel ID: {cid}")
                continue

            ch_name, ch_cat = ch_meta.get(cid, ("", "Lectures & Islamic Studies"))
            uploads_url = f"https://www.youtube.com/playlist?list=UU{cid[2:]}"
            print(f"\nFetching all videos for {ch_name or cid} ({uploads_url})...")

            info = ydl.extract_info(uploads_url, download=False)
            if not info:
                fallback_url = f"https://www.youtube.com/channel/{cid}/videos"
                print(f"[Fallback] Trying {fallback_url}...")
                info = ydl.extract_info(fallback_url, download=False)
            if not info:
                print(f"[Warn] Could not fetch videos for {cid}")
                continue

            if not ch_name:
                ch_name = (info.get("uploader") or info.get("channel") or cid).strip()

            entries = info.get("entries") or []
            added_for_ch = 0
            for entry in entries:
                if not entry:
                    continue
                vid = (entry.get("id") or "").strip()
                if not VALID_ID_RE.match(vid) or vid in existing_ids:
                    continue
                title = (entry.get("title") or "").strip()
                if not title or title in ("[Private video]", "[Deleted video]"):
                    continue

                videos.append({
                    "id": vid,
                    "title": title,
                    "channelId": cid,
                    "channel": ch_name,
                    "category": ch_cat,
                    "publishedAt": format_date(entry, now_iso),
                    "thumbnail": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                    "description": (entry.get("description") or "").strip(),
                })
                existing_ids.add(vid)
                added_for_ch += 1

            total_added += added_for_ch
            print(f"[OK] {ch_name}: found {len(entries)} total entries, added {added_for_ch} new videos.")

    if total_added > 0:
        videos.sort(key=lambda v: v.get("publishedAt") or "", reverse=True)
        with open(VIDEOS_JSON, "w", encoding="utf-8") as f:
            json.dump(videos, f, ensure_ascii=False)
        with open(VIDEOS_JS, "w", encoding="utf-8") as f:
            f.write("window.VIDEOS_DATA = " + json.dumps(videos, ensure_ascii=False) + ";\n")
        print(f"\n[OK] Saved {len(videos)} total videos (+{total_added} new) to videos.json and videos.js")
        subprocess.run([sys.executable, BUILD_CHUNKS], check=True)
    else:
        print("\nNo new videos added.")


if __name__ == "__main__":
    main()
