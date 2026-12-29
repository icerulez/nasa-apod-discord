import html
import json
import os
from pathlib import Path
import re
from urllib.parse import urlparse
import requests

MAX_BYTES = 19 * 1024 * 1024
APOD_URL = "https://science.nasa.gov/wp-json/wp/v2/apod-basic?per_page=1"


def clean_html(text: str) -> str:
    text = re.sub(r"<br\s*/?>", "\n", text or "", flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


webhook = os.environ["NASA_DISCORD_WEBHOOK"]

r = requests.get(APOD_URL, timeout=30)
r.raise_for_status()
payload_list = r.json()
data = payload_list[0] if isinstance(payload_list, list) else payload_list

title = clean_html(data.get("title") or "NASA Astronomy Picture of the Day")
desc = clean_html(data.get("explanation") or "")
desc = re.sub(r"^Explanation:\s*", "", desc, flags=re.I)
for marker in ("\nJigsaw Challenge:", "\nTomorrow's picture:"):
    if marker in desc:
        desc = desc.split(marker, 1)[0].strip()
if len(desc) > 4000:
    desc = desc[:3997] + "..."

credit = clean_html(data.get("copyright") or data.get("credit") or "")
footer_parts = [data.get("date", "")]
if credit:
    footer_parts.append(f"© {credit}")

embed = {
    "title": f"🌌 {title}",
    "description": desc,
    "color": 0x1B2A4A,
    "footer": {"text": " • ".join(p for p in footer_parts if p)},
}

media_type = data.get("media_type", "image")

if media_type == "image":
    hdurl = data.get("hdurl") or ""
    candidates = []
    if hdurl:
        candidates.append(hdurl)
        if "assets.science.nasa.gov/content/dam/" in hdurl:
            candidates.append(
                hdurl.replace(
                    "assets.science.nasa.gov/content/dam/",
                    "assets.science.nasa.gov/dynamicimage/",
                )
                + "?w=2048&fit=clip"
            )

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

    if not uploaded and hdurl:
        embed["image"] = {"url": hdurl}
        res = requests.post(webhook, json={"embeds": [embed]}, timeout=30)
        res.raise_for_status()
    elif not uploaded:
        raise RuntimeError("APOD görsel adresi bulunamadı.")
else:
    video_url = data.get("url") or data.get("permalink") or ""
    res = requests.post(webhook, json={"content": video_url, "embeds": [embed]}, timeout=30)
    res.raise_for_status()
