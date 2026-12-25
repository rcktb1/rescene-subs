import json
import os
import re
import subprocess

CHANNEL_URLS = [
    "https://www.youtube.com/@PandanimRS/videos",
    "https://www.youtube.com/@PandanimRS/shorts",
]

YT_REGEX = re.compile(
    r"(?:(?:www\.|m\.)?youtube(?:-nocookie)?\.com/(?:watch\?(?:[^&\s]+&)*v=|shorts/|live/|embed/)|youtu\.be/)([a-zA-Z0-9_-]{11})"
)

print("Running build_map.py (v2 defensive parse)...", flush=True)

sub_map = {}
if os.path.exists("subs.json"):
    with open("subs.json", "r", encoding="utf-8") as f:
        sub_map = json.load(f)

initial_count = len(sub_map)
print(f"Loaded {initial_count} existing entries from subs.json.", flush=True)

for url in CHANNEL_URLS:
    print(f"\nScanning {url}...", flush=True)
    cmd = [
        "yt-dlp",
        "--dump-json",
        "--skip-download",
        "--ignore-errors",
        "--ignore-no-formats-error",
        "--no-warnings",
        url,
    ]

    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True, encoding="utf-8")
    tab_scanned = 0

    for line in proc.stdout:
        try:
            data = json.loads(line)
            if not isinstance(data, dict):
                continue
            tab_scanned += 1
            pandanim_id = data.get("id")
            raw_desc = data.get("description")
            description = raw_desc if isinstance(raw_desc, str) else ""

            matched_ids = set(YT_REGEX.findall(description))
            if not matched_ids and ("youtube" in description.lower() or "youtu.be" in description.lower()):
                print(f"  [Regex-miss] {pandanim_id} had a YouTube link that did not match", flush=True)

            for orig_id in matched_ids:
                if orig_id == pandanim_id:
                    continue
                if orig_id in sub_map:
                    print(f"  [Skip-exists] {orig_id} -> {sub_map[orig_id]} (seen on {pandanim_id})", flush=True)
                    continue
                sub_map[orig_id] = pandanim_id
                print(f"  [New] {orig_id} -> {pandanim_id}", flush=True)
                
        except (json.JSONDecodeError, TypeError):
            continue

    proc.wait()
    print(f"Finished tab ({tab_scanned} items checked).", flush=True)

with open("subs.json", "w", encoding="utf-8") as f:
    json.dump(sub_map, f, indent=2)

print(f"\nDone! Total mapped videos: {len(sub_map)} (+{len(sub_map) - initial_count} new).", flush=True)
