import json
import os
from pathlib import Path
from urllib.parse import urlparse
import requests

MAX_BYTES = 19 * 1024 * 1024

api_key = os.environ["NASA_API_KEY"]
webhook = os.environ["NASA_DISCORD_WEBHOOK"]

r = requests.get(
    "https://api.nasa.gov/planetary/apod",
    params={"api_key": api_key, "thumbs": "true"},
    timeout=30,
)
r.raise_for_status()
data = r.json()

title = data.get("title", "NASA Astronomy Picture of the Day")
desc = (data.get("explanation") or "").strip()
if len(desc) > 4000:
    desc = desc[:3997] + "..."

footer_parts = [data.get("date", "")]
if data.get("copyright"):
    footer_parts.append(f"© {data['copyright'].strip()}")

embed = {
    "title": f"🌌 {title}",
    "description": desc,
    "color": 0x1B2A4A,
    "footer": {"text": " • ".join(p for p in footer_parts if p)},
}

media_type = data.get("media_type", "image")

if media_type == "image":
    candidates = []
    for key in ("hdurl", "url"):
        u = data.get(key)
        if u and u not in candidates:
            candidates.append(u)

    uploaded = False
    for img_url in candidates:
        img = requests.get(img_url, timeout=60)
        if not img.ok:
            continue
        ctype = img.headers.get("Content-Type", "image/jpeg").split(";")[0].strip()
        if not ctype.startswith("image/") or len(img.content) > MAX_BYTES:
            continue

        ext = Path(urlparse(img_url).path).suffix.lower()
        if ext not in (".jpg", ".jpeg", ".png", ".gif", ".webp"):
            ext = ".jpg"
        filename = f"apod{ext}"

        embed["image"] = {"url": f"attachment://{filename}"}
        res = requests.post(
            webhook,
            data={"payload_json": json.dumps({"embeds": [embed]})},
            files={"files[0]": (filename, img.content, ctype)},
            timeout=60,
        )
        res.raise_for_status()
        uploaded = True
        break

    if not uploaded and candidates:
        embed["image"] = {"url": candidates[0]}
        res = requests.post(webhook, json={"embeds": [embed]}, timeout=30)
        res.raise_for_status()
else:
    video_url = data.get("url", "")
    if data.get("thumbnail_url"):
        embed["image"] = {"url": data["thumbnail_url"]}
    res = requests.post(webhook, json={"content": video_url, "embeds": [embed]}, timeout=30)
    res.raise_for_status()
