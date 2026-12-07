#!/usr/bin/env python3
"""
Biela Studio — Unattended YouTube Analytics & Feedback Fetcher.
Pulls channel stats, per-video performance (views, likes, comments, retention),
and recent viewer comments via YouTube Data API v3 + YouTube Analytics API,
writing a structured report to `reports/youtube-metrics.json` for Product/Growth decisions.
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


def get_access_token() -> str:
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
        print(
            "ERROR: Missing YouTube OAuth credentials (env vars or ~/.config/biela-studio/youtube_oauth.json).",
            file=sys.stderr,
        )
        sys.exit(2)

    data = urllib.parse.urlencode(
        {
            "client_id": client_id,
            "client_secret": client_secret,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        }
    ).encode("utf-8")
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data, method="POST")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))["access_token"]


def api_get(url: str, token: str) -> dict:
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    token = get_access_token()

    # 1. Channel info & uploads playlist
    ch = api_get(
        "https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics,contentDetails&mine=true",
        token,
    )
    items = ch.get("items", [])
    if not items:
        print("ERROR: No YouTube channel found for these credentials.", file=sys.stderr)
        sys.exit(3)

    channel = items[0]
    uploads_playlist = channel["contentDetails"]["relatedPlaylists"]["uploads"]

    # 2. Recent uploaded videos
    pl = api_get(
        f"https://www.googleapis.com/youtube/v3/playlistItems?part=snippet&playlistId={uploads_playlist}&maxResults=25",
        token,
    )
    video_ids = [it["snippet"]["resourceId"]["videoId"] for it in pl.get("items", [])]

    videos = []
    if video_ids:
        vdata = api_get(
            f"https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails&id={','.join(video_ids)}",
            token,
        )
        for v in vdata.get("items", []):
            vid = v["id"]
            comments = []
            try:
                cdata = api_get(
                    f"https://www.googleapis.com/youtube/v3/commentThreads?part=snippet&videoId={vid}&maxResults=20&order=relevance",
                    token,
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
                    "duration": v["contentDetails"]["duration"],
                    "statistics": v.get("statistics", {}),
                    "comments": comments,
                }
            )

    # 3. YouTube Analytics (last 28 days retention & watch time)
    end_d = date.today()
    start_d = end_d - timedelta(days=28)
    analytics = None
    try:
        analytics_url = (
            "https://youtubeanalytics.googleapis.com/v2/reports"
            f"?ids=channel==MINE&startDate={start_d}&endDate={end_d}"
            "&metrics=views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,subscribersGained"
            "&dimensions=video&sort=-views&maxResults=25"
        )
        analytics = api_get(analytics_url, token)
    except urllib.error.HTTPError as e:
        analytics = {"warning": f"YouTube Analytics API unavailable: {e}"}

    report = {
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "channel": {
            "id": channel["id"],
            "title": channel["snippet"]["title"],
            "statistics": channel.get("statistics", {}),
        },
        "videos": videos,
        "analytics_28d": analytics,
    }
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(f"Saved YouTube metrics to {OUT_FILE} ({len(videos)} videos).")


if __name__ == "__main__":
    main()
