#!/usr/bin/env python3
"""
Biela Studio — QA Gatekeeper Real Playtest Suite for Eco de Cal (v0.1.0).
Tests clean load (<2s, 0 errors), real UI start, active acoustic ripple pushes causing real merges & score,
mute toggle, < 5 min duration, and visual evidence in 960x600 and 390x844.
"""

import http.server
import json
import socketserver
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


def main():
    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{port}/index.html"

    console_errors, page_errors = [], []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(viewport={"width": 960, "height": 600})
            page = context.new_page()
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: page_errors.append(str(e)))

            t0 = time.monotonic()
            page.goto(url, wait_until="networkidle")
            load_sec = time.monotonic() - t0
            page.wait_for_timeout(250)
            st0 = page.evaluate("() => window.__BIELA_STATE__")
            page.screenshot(path=str(SHOTS_DIR / "01-title.png"))

            # Start via real button click
            page.click("#btn-start")
            page.wait_for_timeout(200)
            st_start = page.evaluate("() => window.__BIELA_STATE__")

            # Smart real clicks behind matching buoys to push them together!
            for step_i in range(28):
                buoys = page.evaluate("() => window.__ECO_API__.getBuoys()")
                # Find closest matching pair
                best_pair = None
                best_d = 1e9
                for i in range(len(buoys)):
                    for j in range(i + 1, len(buoys)):
                        if buoys[i]["tone"] == buoys[j]["tone"]:
                            d = ((buoys[i]["x"] - buoys[j]["x"])**2 + (buoys[i]["y"] - buoys[j]["y"])**2) ** 0.5
                            if d < best_d:
                                best_d = d
                                best_pair = (buoys[i], buoys[j])
                if best_pair:
                    a, b = best_pair
                    dx, dy = b["x"] - a["x"], b["y"] - a["y"]
                    dist = max(1.0, (dx*dx + dy*dy) ** 0.5)
                    # Click just behind buoy 'a' opposite 'b' so ripple pushes 'a' directly into 'b'
                    tx = max(220, min(740, a["x"] - (dx / dist) * 42))
                    ty = max(110, min(510, a["y"] - (dy / dist) * 42))
                    page.mouse.click(tx, ty)
                page.wait_for_timeout(240)
                if step_i == 6:
                    page.screenshot(path=str(SHOTS_DIR / "02-gameplay.png"))
                st_now = page.evaluate("() => window.__BIELA_STATE__")
                if step_i >= 10 and st_now["score"] >= 300:
                    break

            st_played = page.evaluate("() => window.__BIELA_STATE__")
            page.screenshot(path=str(SHOTS_DIR / "03-action.png"))

            # Mute toggle
            page.click("#btn-mute")
            st_m1 = page.evaluate("() => window.__BIELA_STATE__")
            page.click("#btn-mute")
            st_m2 = page.evaluate("() => window.__BIELA_STATE__")

            # Mobile viewport check
            mctx = browser.new_context(viewport={"width": 390, "height": 844})
            mp = mctx.new_page()
            mp.goto(url, wait_until="networkidle")
            mp.click("#btn-start")
            mp.wait_for_timeout(250)
            mp.mouse.click(195, 420)
            mp.wait_for_timeout(200)
            mp.screenshot(path=str(SHOTS_DIR / "04-mobile.png"))
            mctx.close()
            browser.close()
    finally:
        httpd.shutdown()

    checks = {
        "QA-01_clean_load_no_errors": load_sec < 2.0 and not console_errors and not page_errors and st0["screen"] == "title",
        "QA-02_real_start": st_start["screen"] == "playing",
        "QA-03_real_ripples_and_merges": st_played["pulsesSent"] >= 3 and st_played["merges"] >= 1 and st_played["score"] >= 150,
        "QA-04_audio_mute_toggle": st_m1["muted"] is True and st_m2["muted"] is False,
        "QA-05_under_5_min": st0["maxDuration"] < 300,
        "QA-06_visual_evidence": all((SHOTS_DIR / f).exists() for f in ["01-title.png", "02-gameplay.png", "03-action.png", "04-mobile.png"]),
    }

    passed = all(checks.values())
    verdict = {
        "status": "APPROVED" if passed else "BLOCKED",
        "game": "eco-de-cal",
        "version": "0.1.0",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "load_sec": round(load_sec, 3),
        "checks": checks,
        "metrics": {
            "score": st_played["score"],
            "merges": st_played["merges"],
            "maxCombo": st_played["maxCombo"],
            "pulsesSent": st_played["pulsesSent"],
        },
        "summary": "Eco de Cal v0.1.0 passed all 6 real Playwright QA checks." if passed else f"BLOCKED: {[k for k, v in checks.items() if not v]}",
    }
    (QA_DIR / "qa-verdict.json").write_text(json.dumps(verdict, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(verdict, indent=2, ensure_ascii=False))
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()
