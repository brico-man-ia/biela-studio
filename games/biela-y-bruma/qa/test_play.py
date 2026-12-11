#!/usr/bin/env python3
"""
Biela Studio — QA Gatekeeper Real Playtest Suite for Biela & Bruma v0.2 (4x4 Puzzle-Combat).
Verifies:
  - Clean load (<2s), 0 JS/console errors
  - Guided Level 1 onboarding: placing 1 Gear on (1,1) powers the Cannon (previewDamage == 12)
  - Firing turns defeats Level 1 enemy cleanly and unlocks Level 2
  - Level 2 Shield + Cannon placement blocks incoming damage & deals damage
  - Audio mute toggle & mobile layout screenshots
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


def click_grid(page, gx, gy):
    box = page.locator("#board").bounding_box()
    cx = box["x"] + box["width"] * ((gx + 0.5) / 4.0)
    cy = box["y"] + box["height"] * ((gy + 0.5) / 4.0)
    page.mouse.click(cx, cy)


def main():
    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{port}/index.html"

    console_errors = []
    page_errors = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(viewport={"width": 1020, "height": 740})
            page = context.new_page()
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: page_errors.append(str(e)))

            t0 = time.monotonic()
            page.goto(url, wait_until="networkidle")
            load_sec = time.monotonic() - t0
            page.wait_for_timeout(300)

            st0 = page.evaluate("() => window.__BIELA_STATE__")
            page.screenshot(path=str(SHOTS_DIR / "01-level1-start.png"))

            # Level 1: click guided cell (1,1) to place Gear -> powers Cannon at (2,1)
            click_grid(page, 1, 1)
            page.wait_for_timeout(200)
            st_connected = page.evaluate("() => window.__BIELA_STATE__")
            page.screenshot(path=str(SHOTS_DIR / "02-level1-connected.png"))

            # Fire twice (12 x 2 = 24 HP -> defeats Centinela Oxidado!)
            page.click("#btn-fire")
            page.wait_for_timeout(200)
            page.click("#btn-fire")
            page.wait_for_timeout(250)
            st_win1 = page.evaluate("() => window.__BIELA_STATE__")
            page.screenshot(path=str(SHOTS_DIR / "03-level1-victory.png"))

            # Advance to Level 2, place a Shield at (1,2) next to Boiler (1,1), fire once
            page.click("#ov-btn")
            page.wait_for_timeout(200)
            page.click('[data-tool="shield"]')
            page.wait_for_timeout(100)
            click_grid(page, 1, 2)
            page.wait_for_timeout(200)
            st_lv2_ready = page.evaluate("() => window.__BIELA_STATE__")
            page.click("#btn-fire")
            page.wait_for_timeout(200)
            st_lv2_fired = page.evaluate("() => window.__BIELA_STATE__")
            page.screenshot(path=str(SHOTS_DIR / "04-level2-combat.png"))

            # Audio mute toggle
            page.click("#btn-mute")
            st_m1 = page.evaluate("() => window.__BIELA_STATE__")
            page.click("#btn-mute")
            st_m2 = page.evaluate("() => window.__BIELA_STATE__")

            # Mobile check
            mctx = browser.new_context(viewport={"width": 390, "height": 844})
            mp = mctx.new_page()
            mp.goto(url, wait_until="networkidle")
            mp.wait_for_timeout(250)
            mp.screenshot(path=str(SHOTS_DIR / "05-mobile.png"))
            mctx.close()
            browser.close()
    finally:
        httpd.shutdown()

    checks = {
        "QA-01_clean_load_no_errors": load_sec < 2.0 and not console_errors and not page_errors and st0["level"] == 1,
        "QA-02_guided_gear_connects_power": st_connected["previewDamage"] == 12 and st_connected["linksCount"] >= 2,
        "QA-03_level1_defeats_enemy": st_win1["status"] == "victory" and st_win1["enemyHp"] == 0,
        "QA-04_level2_shield_and_cannon": st_lv2_ready["level"] == 2 and st_lv2_ready["previewShield"] == 10 and st_lv2_fired["enemyHp"] < 48,
        "QA-05_audio_mute_toggle": st_m1["muted"] is True and st_m2["muted"] is False,
        "QA-06_visual_evidence": all((SHOTS_DIR / f).exists() for f in ["01-level1-start.png", "02-level1-connected.png", "03-level1-victory.png", "04-level2-combat.png", "05-mobile.png"]),
    }

    passed = all(checks.values())
    verdict = {
        "status": "APPROVED" if passed else "BLOCKED",
        "game": "biela-y-bruma",
        "version": "0.2.0",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "load_sec": round(load_sec, 3),
        "checks": checks,
        "summary": "Biela & Bruma v0.2 (4x4 puzzle-combat) passed all 6 real Playwright QA checks." if passed else f"BLOCKED: {[k for k, v in checks.items() if not v]}",
    }
    (QA_DIR / "qa-verdict.json").write_text(json.dumps(verdict, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(verdict, indent=2, ensure_ascii=False))
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()
