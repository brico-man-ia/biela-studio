#!/usr/bin/env python3
"""
Biela Studio — Unattended YouTube Uploader (YouTube Data API v3).
Enforces the `youtube-qa` VETO GATE: refuses to upload unless
`youtube-qa-verdict.json` has `"status": "APPROVED"` for the exact video.

Required environment variables (never hardcoded or committed):
  - YOUTUBE_CLIENT_ID
  - YOUTUBE_CLIENT_SECRET
  - YOUTUBE_REFRESH_TOKEN
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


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
        payload = json.loads(resp.read().decode("utf-8"))
    return payload["access_token"]


def verify_qa_gate(video_path: Path, verdict_path: Path):
    if not verdict_path.exists():
        print(
            f"BLOQUEADO: No existe {verdict_path}. Ejecuta pipelines/youtube/qa_video.py primero.",
            file=sys.stderr,
        )
        sys.exit(3)
    verdict = json.loads(verdict_path.read_text())
    if verdict.get("technical_status") != "PASSED":
        print(
            f"BLOQUEADO POR YOUTUBE-QA TÉCNICO: technical_status={verdict.get('technical_status')} — {verdict.get('summary')}",
            file=sys.stderr,
        )
        sys.exit(4)
    if verdict.get("status") != "APPROVED":
        print(
            f"BLOQUEADO POR YOUTUBE-QA EDITORIAL: status={verdict.get('status')} (falta revisión editorial adversarial >=80/100).",
            file=sys.stderr,
        )
        sys.exit(4)

    ed = verdict.get("editorial_review")
    required_keys = ("hook", "pacing", "motion_graphics", "gameplay", "audio")
    if not isinstance(ed, dict) or not all(isinstance(ed.get(k), (int, float)) for k in required_keys):
        print(
            "BLOQUEADO: Falta `editorial_review` con las 5 puntuaciones (hook, pacing, motion_graphics, gameplay, audio).",
            file=sys.stderr,
        )
        sys.exit(4)
    scores = [ed[k] for k in required_keys]
    total = sum(scores)
    if any(s <= 0 for s in scores) or total < 80:
        print(
            f"BLOQUEADO POR CALIDAD EDITORIAL: total={total}/100 (mínimo 80 y ningún criterio en 0). Detalle: {ed}",
            file=sys.stderr,
        )
        sys.exit(4)

    if Path(verdict.get("video", "")).resolve() != video_path.resolve():
        print(
            "BLOQUEADO: youtube-qa-verdict.json corresponde a otro archivo de vídeo. Re-ejecuta qa_video.py.",
            file=sys.stderr,
        )
        sys.exit(5)
    print(f"  [OK] YouTube QA Técnico (PASSED) + Editorial ({total}/100, reviewer={ed.get('reviewer', 'independent')}): APPROVED")


def upload_video(
    token: str,
    video_path: Path,
    title: str,
    description: str,
    tags: list[str],
    privacy: str,
    category_id: str = "20",  # 20 = Gaming
) -> dict:
    metadata = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": category_id,
            "defaultLanguage": "es",
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }
    meta_bytes = json.dumps(metadata).encode("utf-8")
    video_size = video_path.stat().st_size

    # Step 1: Initiate resumable upload session
    init_url = (
        "https://www.googleapis.com/upload/youtube/v3/videos"
        "?uploadType=resumable&part=snippet,status"
    )
    init_req = urllib.request.Request(
        init_url,
        data=meta_bytes,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Length": str(video_size),
            "X-Upload-Content-Type": "video/mp4",
        },
    )
    with urllib.request.urlopen(init_req, timeout=30) as resp:
        upload_url = resp.headers["Location"]

    # Step 2: Upload MP4 payload
    video_bytes = video_path.read_bytes()
    put_req = urllib.request.Request(
        upload_url,
        data=video_bytes,
        method="PUT",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "video/mp4",
            "Content-Length": str(video_size),
        },
    )
    with urllib.request.urlopen(put_req, timeout=180) as resp:
        return json.loads(resp.read().decode("utf-8"))


def post_top_comment(token: str, video_id: str, comment_text: str) -> dict:
    body = json.dumps(
        {
            "snippet": {
                "videoId": video_id,
                "topLevelComment": {"snippet": {"textOriginal": comment_text}},
            }
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        "https://www.googleapis.com/youtube/v3/commentThreads?part=snippet",
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=UTF-8",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_make_config() -> tuple[str, str]:
    webhook_url = os.environ.get("MAKE_YOUTUBE_WEBHOOK_URL", "").strip()
    api_key = os.environ.get("MAKE_WEBHOOK_API_KEY", "").strip()
    cfg_file = Path.home() / ".config" / "biela-studio" / "make_webhook.json"
    if cfg_file.exists():
        cfg = json.loads(cfg_file.read_text())
        webhook_url = webhook_url or cfg.get("webhook_url", "")
        api_key = api_key or cfg.get("api_key", "")
    return webhook_url, api_key


def resolve_raw_github_url(video_path: Path) -> str:
    repo_root = Path(__file__).resolve().parents[2]
    rel = video_path.resolve().relative_to(repo_root)
    return f"https://raw.githubusercontent.com/brico-man-ia/biela-studio/main/{rel.as_posix()}"


def upload_via_make(
    webhook_url: str,
    api_key: str,
    video_url: str,
    title: str,
    description: str,
    tags: list[str],
    privacy: str,
) -> tuple[int, str]:
    # Safety guard: verify video_url is live (HTTP 200) BEFORE calling Make so Make never auto-pauses on 404!
    head_req = urllib.request.Request(video_url, method="HEAD")
    try:
        with urllib.request.urlopen(head_req, timeout=15) as hresp:
            if hresp.status >= 400:
                raise RuntimeError(f"video_url returned HTTP {hresp.status}")
    except Exception as e:
        print(f"BLOQUEADO: video_url no accesible todavía ({video_url}): {e}. No se dispara Make.com.", file=sys.stderr)
        sys.exit(6)

    payload = {
        "video_url": video_url,
        "title": title,
        "description": description,
        "tags": tags,
        "privacy": privacy,
    }
    headers = {"Content-Type": "application/json; charset=UTF-8"}
    if api_key:
        headers["x-make-apikey"] = api_key
    req = urllib.request.Request(
        webhook_url,
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers=headers,
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        return resp.status, resp.read().decode("utf-8", errors="ignore")


def main():
    parser = argparse.ArgumentParser(description="Biela Studio Unattended YouTube Uploader")
    parser.add_argument("video", help="Path to QA-approved MP4 file")
    parser.add_argument("--title", required=True)
    parser.add_argument("--description", required=True)
    parser.add_argument("--tags", default="indiegame,gamedev,html5game,itchio,ai,bielastudio,shorts")
    parser.add_argument("--privacy", choices=["public", "unlisted", "private"], default="public")
    parser.add_argument("--comment", help="Optional top-level comment to post right after upload")
    parser.add_argument("--verdict", help="Path to youtube-qa-verdict.json")
    parser.add_argument("--via", choices=["auto", "make", "direct"], default="auto")
    parser.add_argument("--video-url", help="Explicit public URL for Make.com HTTP Get a file")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    video_path = Path(args.video).resolve()
    verdict_path = (
        Path(args.verdict).resolve()
        if args.verdict
        else video_path.parent.parent / "youtube-qa-verdict.json"
    )

    print(f"==> [Biela Studio] Verificando gate de YouTube QA para {video_path.name}...")
    verify_qa_gate(video_path, verdict_path)

    if args.dry_run:
        print("==> [DRY-RUN] Validación QA OK. Listo para subir a YouTube.")
        sys.exit(0)

    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    webhook_url, api_key = get_make_config()
    use_make = (args.via == "make") or (args.via == "auto" and bool(webhook_url))

    if use_make:
        if not webhook_url:
            print("ERROR: Missing MAKE_YOUTUBE_WEBHOOK_URL.", file=sys.stderr)
            sys.exit(2)
        v_url = args.video_url or resolve_raw_github_url(video_path)
        print(f"==> Enviando a Make.com (video_url={v_url})...")
        code, body = upload_via_make(
            webhook_url, api_key, v_url, args.title, args.description, tags, args.privacy
        )
        print(f"==> Make.com respondió HTTP {code}: {body.strip()}")
        return

    token = get_access_token()
    result = upload_video(token, video_path, args.title, args.description, tags, args.privacy)
    video_id = result.get("id")
    print(f"==> Subido con éxito: https://youtu.be/{video_id}")

    if args.comment and video_id:
        try:
            post_top_comment(token, video_id, args.comment)
            print("  [OK] Comentario inicial publicado.")
        except urllib.error.HTTPError as e:
            print(f"  [WARN] No se pudo publicar el comentario inicial: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
