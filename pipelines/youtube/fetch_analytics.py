#!/usr/bin/env python3
"""
Biela Studio — Unattended YouTube Stats & Comments Fetcher.
Primary mode (never expires, zero OAuth): uses `YOUTUBE_API_KEY` against YouTube Data API v3
for channel stats, per-video views/likes/comments, and real viewer comments.
Optional enrichment: if valid OAuth credentials exist, also appends 28-day private retention
metrics from YouTube Analytics API (gracefully skipped if OAuth is absent or expired).
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_FILE = REPO_ROOT / "reports" / "youtube-metrics.json"
DEFAULT_CHANNEL_ID = "UCCBPIG4GdV2aoDhRlR339ow"


def get_oauth_token() -> str | None:
    client_id = os.environ.get("YOUTUBE_CLIENT_ID", "").strip()
    client_secret = os.environ.get("YOUTUBE_CLIENT_SECRET", "").strip()
    refresh_token = os.environ.get("YOUTUBE_REFRESH_TOKEN", "").strip()

    if not (client_id and client_secret and refresh_token):
        cfg_file = Path.home() / ".config" / "biela-studio" / "youtube_oauth.json"
        if cfg_file.exists():
            cfg = json.loads(cfg_file.read_text())
            client_id = client_id or cfg.get("client_id", "")
            client_secret = client_secret or cfg.get("client_secret", "")
            refresh_token = refresh_token or cfg.get("refresh_token", "")

    if not (client_id and client_secret and refresh_token):
        return None

    try:
        data = urllib.parse.urlencode(
            {
                "client_id": client_id,
                "client_secret": client_secret,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token",
            }
        ).encode("utf-8")
        req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data, method="POST")
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))["access_token"]
    except Exception:
        return None


def api_get(url: str, api_key: str | None = None, bearer: str | None = None) -> dict:
    headers = {}
    if bearer:
        headers["Authorization"] = f"Bearer {bearer}"
    elif api_key:
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}key={urllib.parse.quote(api_key)}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    api_key = os.environ.get("YOUTUBE_API_KEY", "").strip() or None
    channel_id = os.environ.get("YOUTUBE_CHANNEL_ID", DEFAULT_CHANNEL_ID).strip()
    bearer = None if api_key else get_oauth_token()

    if not api_key and not bearer:
        print("ERROR: Missing YOUTUBE_API_KEY (and no valid OAuth fallback).", file=sys.stderr)
        sys.exit(2)

    auth_mode = "api_key" if api_key else "oauth"

    # 1. Channel info & uploads playlist
    ch_url = (
        f"https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics,contentDetails&id={channel_id}"
        if api_key
        else "https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics,contentDetails&mine=true"
    )
    ch = api_get(ch_url, api_key=api_key, bearer=bearer)
    items = ch.get("items", [])
    if not items:
        print(f"ERROR: Channel {channel_id} not found.", file=sys.stderr)
        sys.exit(3)

    channel = items[0]
    uploads_playlist = channel["contentDetails"]["relatedPlaylists"]["uploads"]

    # 2. Recent uploaded videos
    pl = api_get(
        f"https://www.googleapis.com/youtube/v3/playlistItems?part=snippet&playlistId={uploads_playlist}&maxResults=25",
        api_key=api_key,
        bearer=bearer,
    )
    video_ids = [it["snippet"]["resourceId"]["videoId"] for it in pl.get("items", [])]

    videos = []
    if video_ids:
        vdata = api_get(
            f"https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails,status&id={','.join(video_ids)}",
            api_key=api_key,
            bearer=bearer,
        )
        for v in vdata.get("items", []):
            vid = v["id"]
            comments = []
            try:
                cdata = api_get(
                    f"https://www.googleapis.com/youtube/v3/commentThreads?part=snippet&videoId={vid}&maxResults=20&order=relevance",
                    api_key=api_key,
                    bearer=bearer,
                )
                for c in cdata.get("items", []):
                    sn = c["snippet"]["topLevelComment"]["snippet"]
                    comments.append(
                        {
                            "author": sn.get("authorDisplayName"),
                            "text": sn.get("textOriginal"),
                            "likes": sn.get("likeCount", 0),
                            "published_at": sn.get("publishedAt"),
                        }
                    )
            except urllib.error.HTTPError:
                pass

            videos.append(
                {
                    "id": vid,
                    "url": f"https://youtu.be/{vid}",
                    "title": v["snippet"]["title"],
                    "published_at": v["snippet"]["publishedAt"],
                    "privacy": v.get("status", {}).get("privacyStatus"),
                    "duration": v["contentDetails"]["duration"],
                    "statistics": v.get("statistics", {}),
                    "comments": comments,
                }
            )

    # 3. Optional private YouTube Analytics (only if OAuth is valid)
    analytics = None
    oauth_token = bearer or get_oauth_token()
    if oauth_token:
        end_d = date.today()
        start_d = end_d - timedelta(days=28)
        try:
            analytics_url = (
                "https://youtubeanalytics.googleapis.com/v2/reports"
                f"?ids=channel==MINE&startDate={start_d}&endDate={end_d}"
                "&metrics=views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,subscribersGained"
                "&dimensions=video&sort=-views&maxResults=25"
            )
            analytics = api_get(analytics_url, bearer=oauth_token)
        except urllib.error.HTTPError as e:
            analytics = {"info": f"Private analytics skipped ({e.code}); public Data API metrics complete."}

    report = {
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "auth_mode": auth_mode,
        "channel": {
            "id": channel["id"],
            "title": channel["snippet"]["title"],
            "handle": channel["snippet"].get("customUrl"),
            "statistics": channel.get("statistics", {}),
        },
        "videos": videos,
        "analytics_28d": analytics,
    }
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(f"Saved YouTube metrics to {OUT_FILE} ({len(videos)} public videos, mode={auth_mode}).")


if __name__ == "__main__":
    main()
