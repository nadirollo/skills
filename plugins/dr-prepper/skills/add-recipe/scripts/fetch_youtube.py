#!/usr/bin/env python3
"""Fetch a YouTube video's title, channel and description, plus candidate frames.

Usage: fetch_youtube.py <youtube-url-or-id> [out-dir]

Prints a JSON object to stdout:
  {"id", "video_url", "title", "author", "description", "frames": [paths]}

Frames are YouTube's own stills (default thumbnail + three auto-captured
frames, in landscape and, for Shorts, full-res portrait) saved to out-dir
(default /tmp/dr-prepper/<id>). Stdlib only; no yt-dlp needed.
"""
import json
import os
import re
import sys
import urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 Chrome/124 Safari/537.36"
FRAMES = ["maxresdefault", "maxres1", "maxres2", "maxres3", "oar2"]


def video_id(arg):
    m = re.search(r"(?:shorts/|v=|youtu\.be/|embed/)([A-Za-z0-9_-]{11})", arg)
    if m:
        return m.group(1)
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", arg):
        return arg
    sys.exit(f"Can't find a video id in {arg!r}")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-GB,en"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def player_response(vid):
    html = get(f"https://www.youtube.com/shorts/{vid}").decode("utf8", "replace")
    m = re.search(r"ytInitialPlayerResponse\s*=\s*(\{.+?\});(?:var|</script>)", html, re.S)
    if not m:
        sys.exit("No ytInitialPlayerResponse on the page (consent wall or layout change?)")
    return json.loads(m.group(1))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    vid = video_id(sys.argv[1])
    out = sys.argv[2] if len(sys.argv) > 2 else f"/tmp/dr-prepper/{vid}"
    os.makedirs(out, exist_ok=True)

    details = player_response(vid).get("videoDetails", {})

    frames = []
    for name in FRAMES:
        try:
            data = get(f"https://i.ytimg.com/vi/{vid}/{name}.jpg")
        except Exception:
            continue
        path = os.path.join(out, f"{name}.jpg")
        with open(path, "wb") as f:
            f.write(data)
        frames.append(path)

    print(json.dumps({
        "id": vid,
        "video_url": f"https://youtube.com/shorts/{vid}",
        "title": details.get("title"),
        "author": details.get("author"),
        "description": details.get("shortDescription"),
        "frames": frames,
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
