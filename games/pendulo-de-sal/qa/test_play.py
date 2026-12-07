#!/usr/bin/env python3
"""
Biela Studio — QA Gatekeeper Real Playtest Suite for Péndulo de Sal.
Plays the compiled dist/ build in real Chromium via Playwright, sends real inputs,
captures visual evidence, checks performance/console/reset, and emits qa-verdict.json.
"""

import http.server
import json
import os
import socketserver
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright

GAME_DIR = Path(__file__).resolve().parent.parent
DIST_DIR = GAME_DIR / "dist"
QA_DIR = GAME_DIR / "qa"
SHOTS_DIR = QA_DIR / "screenshots"
SHOTS_DIR.mkdir(parents=True, exist_ok=True)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIST_DIR), **kwargs)

    def log_message(self, format, *args):
        pass


def start_server():
    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def get_git_sha():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], cwd=str(GAME_DIR), text=True
        ).strip()
    except Exception:
        return "unknown"


def main():
    httpd, port = start_server()
    url = f"http://127.0.0.1:{port}/index.html"

    console_errors = []
    page_errors = []
    failed_requests = []
    fps_samples = []

    checks = {
        "QA-01_clean_load": False,
        "QA-02_real_start": False,
        "QA-03_real_gameplay": False,
        "QA-04_gameover_restart": False,
        "QA-05_performance": False,
        "QA-06_visual_evidence": False,
        "QA-07_audio_mute": False,
        "QA-08_under_5_min": False,
    }

    r_min_seen = 1.0
    r_max_seen = 0.0
    peak_score = 0
    peak_crystals = 0
    reached_gameover = False
    restarted_cleanly = False
    bundle_size_kb = round((DIST_DIR / "index.html").stat().st_size / 1024.0, 1)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(viewport={"width": 960, "height": 600})
            page = context.new_page()

            page.on(
                "console",
                lambda msg: console_errors.append(msg.text)
                if msg.type == "error"
                else None,
            )
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            page.on(
                "requestfailed",
                lambda req: failed_requests.append(f"{req.url}: {req.failure}"),
            )

            # QA-01: Clean Load
            t0 = time.monotonic()
            page.goto(url, wait_until="networkidle")
            load_sec = time.monotonic() - t0
            page.wait_for_timeout(350)
            page.screenshot(path=str(SHOTS_DIR / "01-title.png"))

            st0 = page.evaluate("() => window.__BIELA_STATE__")
            checks["QA-01_clean_load"] = (
                load_sec < 2.0
                and len(console_errors) == 0
                and len(page_errors) == 0
                and len(failed_requests) == 0
                and st0 is not None
                and st0.get("screen") == "title"
            )
            checks["QA-08_under_5_min"] = bool(
                st0 and st0.get("maxDuration", 999) < 300
            )

            # QA-07: Audio mute toggle
            page.click("#btn-mute")
            st_muted = page.evaluate("() => window.__BIELA_STATE__")
            page.click("#btn-mute")
            st_unmuted = page.evaluate("() => window.__BIELA_STATE__")
            checks["QA-07_audio_mute"] = (
                st_muted.get("muted") is True
                and st_unmuted.get("muted") is False
                and len(console_errors) == 0
                and len(page_errors) == 0
            )

            # QA-02: Real start via UI click
            page.click("#btn-start")
            page.wait_for_timeout(250)
            st_play = page.evaluate("() => window.__BIELA_STATE__")
            checks["QA-02_real_start"] = st_play.get("screen") == "playing"

            # QA-03: Play for real (~15s), varying Space hold/release to sweep crystals
            shot2_taken = False
            shot3_taken = False
            play_start = time.monotonic()
            holding = False

            while time.monotonic() - play_start < 15.0:
                elapsed = time.monotonic() - play_start
                # Alternate pulling in and letting out to sweep across inner/outer platter rings
                want_hold = (int(elapsed * 1.4) % 2) == 0
                if want_hold and not holding:
                    page.keyboard.down("Space")
                    holding = True
                elif not want_hold and holding:
                    page.keyboard.up("Space")
                    holding = False

                page.wait_for_timeout(180)
                st = page.evaluate("() => window.__BIELA_STATE__")
                r_min_seen = min(r_min_seen, st["rNorm"])
                r_max_seen = max(r_max_seen, st["rNorm"])
                peak_score = max(peak_score, st["score"])
                peak_crystals = max(peak_crystals, st["crystalsCollected"])
                if st["fps"] > 0:
                    fps_samples.append(st["fps"])

                if elapsed >= 3.5 and not shot2_taken:
                    page.screenshot(path=str(SHOTS_DIR / "02-gameplay.png"))
                    shot2_taken = True
                if elapsed >= 9.5 and not shot3_taken:
                    page.screenshot(path=str(SHOTS_DIR / "03-action.png"))
                    shot3_taken = True

                if st["screen"] == "gameover":
                    reached_gameover = True
                    break

            if holding:
                page.keyboard.up("Space")
                holding = False

            checks["QA-03_real_gameplay"] = (
                (r_max_seen - r_min_seen) >= 0.25
                and peak_crystals > 0
                and peak_score > 0
            )

            # QA-04: Continue playing to reach genuine gameover (by sweeping through cracks)
            go_wait_start = time.monotonic()
            while not reached_gameover and (time.monotonic() - go_wait_start) < 40.0:
                # Sweep rhythmically across middle/outer bands where cracks spawn
                t_now = time.monotonic() - go_wait_start
                want_hold = (int(t_now * 2.1) % 2) == 0
                if want_hold and not holding:
                    page.keyboard.down("Space")
                    holding = True
                elif not want_hold and holding:
                    page.keyboard.up("Space")
                    holding = False
                page.wait_for_timeout(160)
                st = page.evaluate("() => window.__BIELA_STATE__")
                if st["fps"] > 0:
                    fps_samples.append(st["fps"])
                if st["screen"] == "gameover":
                    reached_gameover = True
                    break

            if holding:
                page.keyboard.up("Space")
                holding = False

            if reached_gameover:
                page.wait_for_timeout(300)
                page.screenshot(path=str(SHOTS_DIR / "04-gameover.png"))
                page.click("#btn-restart")
                page.wait_for_timeout(250)
                st_reset = page.evaluate("() => window.__BIELA_STATE__")
                restarted_cleanly = (
                    st_reset.get("screen") == "playing"
                    and st_reset.get("score") == 0
                    and st_reset.get("integrity") == 3
                    and st_reset.get("timeRemaining", 0) > 175
                )

            checks["QA-04_gameover_restart"] = reached_gameover and restarted_cleanly

            # Mobile viewport check (390x844)
            m_ctx = browser.new_context(viewport={"width": 390, "height": 844})
            m_page = m_ctx.new_page()
            m_page.goto(url, wait_until="networkidle")
            m_page.wait_for_timeout(250)
            m_page.screenshot(path=str(SHOTS_DIR / "05-mobile.png"))
            m_ctx.close()

            browser.close()
    finally:
        httpd.shutdown()

    avg_fps = round(sum(fps_samples) / len(fps_samples), 1) if fps_samples else 0
    # Headless software Chromium runs lower than GPU desktop; require >= 25 FPS headless or >= 50 GPU
    checks["QA-05_performance"] = avg_fps >= 25 and len(page_errors) == 0
    checks["QA-06_visual_evidence"] = all(
        (SHOTS_DIR / name).exists() and (SHOTS_DIR / name).stat().st_size > 5000
        for name in [
            "01-title.png",
            "02-gameplay.png",
            "03-action.png",
            "04-gameover.png",
            "05-mobile.png",
        ]
    )

    all_passed = all(checks.values()) and len(console_errors) == 0 and len(page_errors) == 0
    status = "APPROVED" if all_passed else "BLOCKED"
    failed_list = [k for k, v in checks.items() if not v]

    verdict = {
        "game_slug": "pendulo-de-sal",
        "version": "0.1.0",
        "commit_sha": get_git_sha(),
        "tested_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status": status,
        "summary": (
            f"Todas las pruebas QA pasaron ({peak_score} pts, {peak_crystals} cristales, {avg_fps} FPS medios, 0 errores)."
            if all_passed
            else f"Bloqueado por QA. Fallaron: {', '.join(failed_list)} | console_errors={len(console_errors)}, page_errors={len(page_errors)}"
        ),
        "environment": {
            "browser": "chromium-headless",
            "viewport": "960x600 + 390x844",
        },
        "checks": checks,
        "metrics": {
            "console_errors": len(console_errors),
            "page_errors": len(page_errors),
            "failed_requests": len(failed_requests),
            "avg_fps": avg_fps,
            "bundle_size_kb": bundle_size_kb,
            "r_min_seen": round(r_min_seen, 3),
            "r_max_seen": round(r_max_seen, 3),
            "peak_score": peak_score,
            "peak_crystals": peak_crystals,
        },
        "artifacts": [
            "screenshots/01-title.png",
            "screenshots/02-gameplay.png",
            "screenshots/03-action.png",
            "screenshots/04-gameover.png",
            "screenshots/05-mobile.png",
        ],
    }

    with open(QA_DIR / "qa-verdict.json", "w", encoding="utf-8") as f:
        json.dump(verdict, f, indent=2, ensure_ascii=False)

    print(json.dumps(verdict, indent=2, ensure_ascii=False))
    if not all_passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
