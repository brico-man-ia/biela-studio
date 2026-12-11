#!/usr/bin/env python3
"""
Biela Studio — QA Gatekeeper Real Playtest Suite for Biela & Bruma (M0).
Plays the bundled dist/index.html in real Chromium via Playwright:
  - Verifies clean load (<2s), 0 console/page errors
  - Runs pulses (Space & UI button), verifies mechanical damage, spring bursts & steam shield
  - Places a new part on the 6x6 grid via real canvas click & verifies part count increases
  - Switches presets & tests Overdrive heat/overheat physics
  - Tests audio mute toggle & captures visual evidence in 960x600 and 390x844
  - Emits games/biela-y-bruma/qa/qa-verdict.json (`APPROVED` / `BLOCKED`)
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

    console_errors = []
    page_errors = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(viewport={"width": 1080, "height": 720})
            page = context.new_page()
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: page_errors.append(str(e)))

            t0 = time.monotonic()
            page.goto(url, wait_until="networkidle")
            load_sec = time.monotonic() - t0
            page.wait_for_timeout(300)

            st0 = page.evaluate("() => window.__BIELA_STATE__")
            page.screenshot(path=str(SHOTS_DIR / "01-initial.png"))

            # Run 4 pulses (enough to trigger pistons, valves, and 3-charge spring burst!)
            for _ in range(4):
                page.click("#btn-step")
                page.wait_for_timeout(160)
            st_after_pulses = page.evaluate("() => window.__BIELA_STATE__")
            page.screenshot(path=str(SHOTS_DIR / "02-pulses.png"))

            # Place a gear on empty cell (0,0) via real canvas click
            parts_before = st_after_pulses["partsTotal"]
            box = page.locator("#board").bounding_box()
            page.mouse.click(box["x"] + box["width"] * 0.08, box["y"] + box["height"] * 0.08)
            page.wait_for_timeout(150)
            st_after_place = page.evaluate("() => window.__BIELA_STATE__")

            # Switch to Overdrive preset and run 8 pulses to verify high damage + overheat physics
            page.click('[data-preset="overdrive"]')
            page.wait_for_timeout(120)
            for _ in range(8):
                page.keyboard.press("Space")
                page.wait_for_timeout(90)
            st_overdrive = page.evaluate("() => window.__BIELA_STATE__")
            page.screenshot(path=str(SHOTS_DIR / "03-overdrive.png"))

            # Mute toggle check
            page.click("#btn-mute")
            st_muted = page.evaluate("() => window.__BIELA_STATE__")
            page.click("#btn-mute")
            st_unmuted = page.evaluate("() => window.__BIELA_STATE__")

            # Mobile viewport check
            mctx = browser.new_context(viewport={"width": 390, "height": 844})
            mpage = mctx.new_page()
            mpage.goto(url, wait_until="networkidle")
            mpage.wait_for_timeout(250)
            mpage.screenshot(path=str(SHOTS_DIR / "04-mobile.png"))
            mctx.close()
            browser.close()
    finally:
        httpd.shutdown()

    checks = {
        "QA-01_clean_load_no_errors": load_sec < 2.0 and len(console_errors) == 0 and len(page_errors) == 0 and st0 is not None,
        "QA-02_pulses_damage_and_shield": st_after_pulses["turn"] == 4 and st_after_pulses["totalDamage"] >= 100 and st_after_pulses["totalShield"] > 0,
        "QA-03_real_canvas_part_placement": st_after_place["partsTotal"] == parts_before + 1,
        "QA-04_overdrive_physics_and_overheat": st_overdrive["totalDamage"] >= 300 and st_overdrive["overheats"] >= 1,
        "QA-05_audio_mute_toggle": st_muted["muted"] is True and st_unmuted["muted"] is False,
        "QA-06_visual_evidence": all((SHOTS_DIR / f).exists() for f in ["01-initial.png", "02-pulses.png", "03-overdrive.png", "04-mobile.png"]),
    }

    passed = all(checks.values())
    verdict = {
        "status": "APPROVED" if passed else "BLOCKED",
        "game": "biela-y-bruma",
        "milestone": "M0",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "load_sec": round(load_sec, 3),
        "checks": checks,
        "metrics": {
            "battery_4_pulses_damage": st_after_pulses["totalDamage"],
            "battery_4_pulses_shield": st_after_pulses["totalShield"],
            "overdrive_8_pulses_damage": st_overdrive["totalDamage"],
            "overdrive_overheats": st_overdrive["overheats"],
            "console_errors": console_errors,
            "page_errors": page_errors,
        },
        "summary": (
            "Biela & Bruma M0 passed all 6 real Playwright QA checks (gears, pistons, springs, valves, heat/overheat, canvas placement, audio mute)."
            if passed
            else f"BLOCKED: failed {[k for k, v in checks.items() if not v]}"
        ),
    }
    (QA_DIR / "qa-verdict.json").write_text(json.dumps(verdict, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(verdict, indent=2, ensure_ascii=False))
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()
