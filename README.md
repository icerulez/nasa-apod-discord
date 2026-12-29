# NASA APOD → Discord Bot

Posts NASA's **Astronomy Picture of the Day (APOD)** to a Discord channel every day as a full-resolution file attachment — so the image renders crisp and directly inline in Discord instead of as a plain link.

## How It Works

- Runs automatically every day at **08:00 UTC** via GitHub Actions *(and supports manual runs via `workflow_dispatch`)*.
- Fetches the latest entry from NASA's updated `science.nasa.gov/wp-json/wp/v2/apod-basic` endpoint (**no API key required**; the legacy `api.nasa.gov/planetary/apod` endpoint was archived on December 1, 2026).
- Downloads the full-resolution image (`hdurl`) and uploads it directly to your Discord webhook as a file attachment (`attachment://`).
- If an image exceeds Discord's **20 MB** upload limit (above 19 MB buffer), it automatically falls back to NASA's resized `dynamicimage` (`w=2048`) version, and then to a standard embed image URL if needed.
- If the day's APOD is a video, it posts the video link along with its title and explanation.
- Strips HTML tags and leftover footer links from the explanation, and includes the date and photographer/copyright credit in the embed footer.
- Requires no always-on PC or server.

## Create a Discord Webhook

1. Open your target channel's settings in Discord.
2. Go to **Integrations → Webhooks → New Webhook**.
3. Give it a name (e.g., `Wall-E`) and copy the **Webhook URL**.
4. Keep this URL private — only store it as a GitHub Secret.

## GitHub Setup

1. Fork this repository (or create your own public/private repo) with:
   - `nasa_apod.py`
   - `.github/workflows/nasa-apod.yml`
2. Go to **Settings → Security and quality → Secrets and variables → Actions → New repository secret**:
   - **Name:** `NASA_DISCORD_WEBHOOK`
   - **Secret:** your Discord Webhook URL
3. Open the **Actions** tab → select **NASA APOD to Discord** → click **Run workflow** to test it right away.
4. The photo should appear in your Discord channel within ~15–20 seconds.

> Note: GitHub Actions minutes are unlimited on public repositories. On private repositories, the free tier includes 2,000 minutes/month (this workflow uses ~30 minutes/month).

## Local Test

```powershell
py -3 -m pip install requests
$env:NASA_DISCORD_WEBHOOK="https://discord.com/api/webhooks/..."
py -3 nasa_apod.py
```

## Notes

- Never hardcode your Discord webhook URL in code; always store it in GitHub Secrets.
- GitHub Actions scheduled workflows can occasionally be delayed by a few minutes during peak load.
- Explanations are provided in English by NASA.
- No `NASA_API_KEY` secret is needed.
