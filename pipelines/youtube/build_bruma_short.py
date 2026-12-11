#!/usr/bin/env python3
"""
Biela Studio — HTML5 Motion-Graphics YouTube Short Renderer (1080x1920, 9:16).
ZERO raw `ffmpeg drawtext`! Renders an HTML5/CSS/Canvas animated motion-graphics stage
in native 1080x1920 Chromium (Playwright) with live Biela & Bruma M0 gear physics,
kinetic CSS spring typography, geometric transitions, animated HUD callouts,
neural Spanish voiceover (es-ES-AlvaroNeural), and layered whoosh/clockwork SFX.
"""

import asyncio
import http.server
import json
import math
import socketserver
import struct
import subprocess
import tempfile
import threading
import time
import wave
from pathlib import Path
import edge_tts
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "games" / "biela-y-bruma" / "marketing" / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)
GAME_DIST = REPO_ROOT / "games" / "biela-y-bruma" / "dist"
BRAND_LOGO = REPO_ROOT / "studio" / "brand" / "logo-youtube-800x800.png"
TEASER_ART = REPO_ROOT / "studio" / "marketing" / "assets" / "biela-y-bruma-teaser.jpg"

VOICE = "es-ES-AlvaroNeural"

BEATS = [
    {
        "id": "b1_hook",
        "vo": "¿Y si en un roguelite tus piezas tuvieran física real de engranajes?",
        "kicker": "BIELA STUDIO · PROYECTO GRANDE",
        "title": "FÍSICA REAL DE",
        "accent": "ENGRANAJES",
        "badge": "MOTOR 6×6 EN VIVO",
        "mode": "live_zoom",
        "preset": "spring_battery",
    },
    {
        "id": "b2_torque",
        "vo": "Una caldera mueve engranajes y multiplicadores que disparan el par, pero también el calor.",
        "kicker": "TRANSMISIÓN MECÁNICA",
        "title": "MÁS PAR MOTOR",
        "accent": "MÁS CALOR ×1.6",
        "badge": "ENGRANAJES 1:1 Y 1:2",
        "mode": "live_board",
        "preset": "spring_battery",
    },
    {
        "id": "b3_combos",
        "vo": "Las bielas cruzan lentes de ámbar y los muelles cargan tres pulsos para soltar descargas masivas.",
        "kicker": "SINERGIAS EMERGENTES",
        "title": "BIELAS + LENTES",
        "accent": "MUELLES ×3",
        "badge": "LENTE ÁMBAR ×1.8",
        "mode": "live_action",
        "preset": "spring_battery",
    },
    {
        "id": "b4_overheat",
        "vo": "Si te pasas de revoluciones, el bloque se sobrecalienta. Toca equilibrar con válvulas de bruma.",
        "kicker": "RIESGO Y RECOMPENSA",
        "title": "CUIDADO CON EL",
        "accent": "SOBRECALOR",
        "badge": "VÁLVULAS DE VAPOR",
        "mode": "live_overdrive",
        "preset": "overdrive",
    },
    {
        "id": "b5_reveal",
        "vo": "Esto es Biela y Bruma, creado por nuestro estudio de videojuegos cien por cien autónomo por IA.",
        "kicker": "ESTUDIO VIVO · 100% IA",
        "title": "BIELA & BRUMA",
        "accent": "HITO M0 LISTO",
        "badge": "CÓDIGO ABIERTO · QA REAL",
        "mode": "teaser_art",
        "preset": None,
    },
    {
        "id": "b6_cta",
        "vo": "El prototipo ya es jugable gratis en el navegador. Enlace en comentarios, ¿rompes el récord de daño?",
        "kicker": "JUEGA GRATIS HOY",
        "title": "PRUÉBALO EN",
        "accent": "TU NAVEGADOR",
        "badge": "brico-man-ia.github.io/biela-studio",
        "mode": "cta",
        "preset": None,
    },
]


def ffprobe_duration(path: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            text=True,
        ).strip()
    )


async def generate_vos(tmp: Path) -> list[tuple[Path, float]]:
    out = []
    for b in BEATS:
        mp3 = tmp / f"{b['id']}.mp3"
        await edge_tts.Communicate(b["vo"], VOICE, rate="+11%", pitch="+1Hz").save(str(mp3))
        out.append((mp3, ffprobe_duration(mp3)))
    return out


def synthesize_sfx_bed(out_wav: Path, beat_starts: list[float], total_dur: float):
    """Layered clockwork ticks + whoosh risers on beat cuts + subtle sub-bass hits + warm ambient drone."""
    sr = 44100
    n = int(sr * total_dur)
    buf = [0.0] * n

    # 1. Warm atmospheric brass/workshop pad
    for i in range(n):
        t = i / sr
        fade = min(1.0, t / 0.3) * min(1.0, max(0.0, (total_dur - t) / 0.6))
        buf[i] += (
            math.sin(2 * math.pi * 110.0 * t) * 0.045
            + math.sin(2 * math.pi * 164.81 * t) * 0.025
            + math.sin(2 * math.pi * 220.0 * t) * 0.015
        ) * fade

    # 2. Crisp clockwork pulse every 0.32s
    t_tick = 0.12
    step = 0
    while t_tick < total_dur - 0.3:
        start = int(t_tick * sr)
        length = int(0.035 * sr)
        freq = 1120.0 if step % 2 == 0 else 840.0
        amp = 0.065 if step % 4 == 0 else 0.04
        for i in range(length):
            idx = start + i
            if idx >= n:
                break
            dt = i / sr
            buf[idx] += math.sin(2 * math.pi * freq * dt) * math.exp(-dt * 120.0) * amp
        t_tick += 0.32
        step += 1

    # 3. Sub-bass impact + filtered noise whoosh at every scene transition!
    import random
    rng = random.Random(42)
    for bt in beat_starts:
        # Whoosh riser 0.22s before cut
        w_start = max(0, int((bt - 0.20) * sr))
        w_len = int(0.26 * sr)
        prev = 0.0
        for i in range(w_len):
            idx = w_start + i
            if idx >= n:
                break
            p = i / max(1, w_len)
            env = math.sin(math.pi * p) ** 1.5
            # Simple 1-pole lowpass noise sweep
            raw = rng.uniform(-1.0, 1.0)
            alpha = 0.05 + 0.35 * p
            prev = prev + alpha * (raw - prev)
            buf[idx] += prev * env * 0.16

        # Punchy sub-bass thump right on the cut
        i_start = int(bt * sr)
        i_len = int(0.28 * sr)
        for i in range(i_len):
            idx = i_start + i
            if idx >= n:
                break
            dt = i / sr
            freq = 125.0 * math.exp(-dt * 8.0) + 42.0
            env = math.exp(-dt * 12.0)
            buf[idx] += math.sin(2 * math.pi * freq * dt) * env * 0.28

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for s in buf:
            v = int(max(-1.0, min(1.0, s)) * 32767)
            frames += struct.pack("<hh", v, v)
        wf.writeframes(frames)


def build_stage_html(stage_dir: Path, beat_durs: list[float]):
    """Build a self-contained 1080x1920 HTML5 motion-graphics composition embedding the real game."""
    # Copy game dist and brand assets into stage_dir
    (stage_dir / "game.html").write_text((GAME_DIST / "index.html").read_text())
    (stage_dir / "logo.png").write_bytes(BRAND_LOGO.read_bytes())
    (stage_dir / "teaser.jpg").write_bytes(TEASER_ART.read_bytes())

    timeline = []
    acc = 0.0
    for b, d in zip(BEATS, beat_durs):
        timeline.append({**b, "start": acc, "dur": d})
        acc += d

    stage_html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px; height: 1920px; overflow: hidden;
    background: #0d1217; color: #f6efe4;
    font-family: "DejaVu Sans", system-ui, sans-serif;
  }}
  .stage {{
    position: relative; width: 1080px; height: 1920px; overflow: hidden;
    background: radial-gradient(circle at 50% 35%, #1d2833 0%, #0b0f14 75%);
  }}
  /* Top animated brass progress bar */
  .prog-track {{ position: absolute; top: 0; left: 0; width: 1080px; height: 12px; background: rgba(20,16,12,0.75); z-index: 90; }}
  .prog-fill {{ height: 100%; width: 0%; background: linear-gradient(90deg, #e0b15a, #ffdc85); }}

  /* Top brand strip */
  .brand-bar {{
    position: absolute; top: 54px; left: 56px; right: 56px; z-index: 60;
    display: flex; align-items: center; justify-content: space-between;
  }}
  .brand-left {{ display: flex; align-items: center; gap: 18px; }}
  .brand-left img {{
    width: 68px; height: 68px; border-radius: 50%;
    border: 2px solid rgba(224,177,90,0.85);
    box-shadow: 0 6px 20px rgba(0,0,0,0.5);
  }}
  .brand-name {{ font-weight: 800; font-size: 26px; letter-spacing: 0.12em; color: #f5efe4; }}
  .brand-sub {{ font-size: 18px; color: #e0b15a; letter-spacing: 0.08em; font-weight: 700; }}
  .live-pill {{
    padding: 10px 20px; border-radius: 999px;
    background: rgba(15,20,26,0.82); border: 2px solid rgba(224,177,90,0.65);
    font-size: 20px; font-weight: 800; letter-spacing: 0.08em; color: #ffda82;
  }}

  /* Live embedded game viewport */
  .game-layer {{
    position: absolute; top: 190px; left: 40px; width: 1000px; height: 1000px;
    border-radius: 32px; overflow: hidden;
    border: 3px solid rgba(224,177,90,0.45);
    box-shadow: 0 28px 80px rgba(0,0,0,0.65), 0 0 60px rgba(224,177,90,0.12);
    transition: transform 0.65s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.4s ease;
    background: #0f151b;
    z-index: 20;
  }}
  .game-layer iframe {{
    width: 1060px; height: 1060px; border: 0;
    transform: translate(-155px, -195px) scale(1.66);
    transform-origin: top left;
    pointer-events: none;
  }}
  .game-layer.zoomed {{ transform: scale(1.06) translateY(-10px); }}
  .game-layer.hidden {{ opacity: 0; transform: scale(0.92); }}

  /* Full-bleed art layer for reveal / CTA */
  .art-layer {{
    position: absolute; inset: 0; z-index: 25;
    opacity: 0; transform: scale(1.08);
    transition: opacity 0.45s ease, transform 3.8s linear;
  }}
  .art-layer.visible {{ opacity: 1; transform: scale(1.0); }}
  .art-layer img {{ width: 100%; height: 100%; object-fit: cover; filter: brightness(0.76) contrast(1.08); }}
  .art-vignette {{
    position: absolute; inset: 0;
    background: linear-gradient(180deg, rgba(11,15,20,0.72) 0%, rgba(11,15,20,0.12) 38%, rgba(11,15,20,0.92) 78%, #0b0f14 100%);
  }}

  /* Kinetic Typography Lower Third (zero clunky drawtext boxes!) */
  .typo-layer {{
    position: absolute; left: 56px; right: 56px; bottom: 185px; z-index: 50;
    text-align: center;
  }}
  .kicker {{
    display: inline-block; padding: 8px 22px; border-radius: 999px;
    background: rgba(224,177,90,0.16); border: 1.5px solid rgba(224,177,90,0.7);
    color: #f5cb72; font-size: 24px; font-weight: 800; letter-spacing: 0.14em;
    margin-bottom: 20px;
    transform: translateY(24px); opacity: 0;
    transition: all 0.42s cubic-bezier(0.22, 1, 0.36, 1);
  }}
  .headline {{
    font-family: "DejaVu Serif", Georgia, serif;
    font-size: 74px; font-weight: 900; line-height: 1.06;
    color: #fffaf0; text-shadow: 0 8px 28px rgba(0,0,0,0.85);
    transform: translateY(34px); opacity: 0;
    transition: all 0.48s cubic-bezier(0.22, 1, 0.36, 1) 0.06s;
  }}
  .accent {{
    font-family: "DejaVu Serif", Georgia, serif;
    font-size: 82px; font-weight: 900; line-height: 1.08;
    background: linear-gradient(90deg, #f3c669, #ffe7a8, #e09f3e);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 8px 24px rgba(0,0,0,0.9));
    margin-bottom: 26px;
    transform: translateY(38px) scale(0.95); opacity: 0;
    transition: all 0.52s cubic-bezier(0.22, 1, 0.36, 1) 0.12s;
  }}
  .badge {{
    display: inline-block; padding: 16px 34px; border-radius: 18px;
    background: linear-gradient(135deg, #e6b55a, #cf9438);
    color: #171109; font-size: 32px; font-weight: 900; letter-spacing: 0.04em;
    box-shadow: 0 14px 36px rgba(224,177,90,0.35);
    transform: translateY(24px) scale(0.92); opacity: 0;
    transition: all 0.48s cubic-bezier(0.22, 1, 0.36, 1) 0.18s;
  }}
  .typo-layer.in .kicker,
  .typo-layer.in .headline,
  .typo-layer.in .accent,
  .typo-layer.in .badge {{
    transform: translateY(0) scale(1); opacity: 1;
  }}

  /* Geometric brass flash wipe on cuts */
  .wipe {{
    position: absolute; inset: 0; z-index: 80; pointer-events: none;
    background: linear-gradient(115deg, transparent 30%, rgba(230,181,90,0.35) 50%, transparent 70%);
    transform: translateX(-110%);
  }}
  .wipe.flash {{
    animation: whip 0.34s cubic-bezier(0.4, 0, 0.2, 1);
  }}
  @keyframes whip {{
    0% {{ transform: translateX(-110%); }}
    100% {{ transform: translateX(110%); }}
  }}
</style>
</head>
<body>
<div class="stage">
  <div class="prog-track"><div id="prog" class="prog-fill"></div></div>
  <div class="brand-bar">
    <div class="brand-left">
      <img src="./logo.png" alt="Biela Studio" />
      <div>
        <div class="brand-name">BIELA STUDIO</div>
        <div class="brand-sub">ESTUDIO 100% IA</div>
      </div>
    </div>
    <div id="live-pill" class="live-pill">DEVLOG #1</div>
  </div>

  <div id="game-layer" class="game-layer zoomed">
    <iframe id="game-frame" src="./game.html"></iframe>
  </div>

  <div id="art-layer" class="art-layer">
    <img src="./teaser.jpg" alt="Biela y Bruma" />
    <div class="art-vignette"></div>
  </div>

  <div id="typo" class="typo-layer">
    <div id="kicker" class="kicker"></div>
    <div id="headline" class="headline"></div>
    <div id="accent" class="accent"></div>
    <div id="badge" class="badge"></div>
  </div>

  <div id="wipe" class="wipe"></div>
</div>

<script>
  const TIMELINE = {json.dumps(timeline, ensure_ascii=False)};
  const TOTAL = {acc:.3f};
  const prog = document.getElementById("prog");
  const gameLayer = document.getElementById("game-layer");
  const artLayer = document.getElementById("art-layer");
  const typo = document.getElementById("typo");
  const wipe = document.getElementById("wipe");
  const frame = document.getElementById("game-frame");

  let currentIdx = -1;
  let startedAt = null;
  let pulseInterval = null;

  function triggerGamePulse() {{
    try {{
      const btn = frame.contentDocument && frame.contentDocument.getElementById("btn-step");
      if (btn) btn.click();
    }} catch (e) {{}}
  }}

  function setGamePreset(name) {{
    try {{
      const btn = frame.contentDocument && frame.contentDocument.querySelector(`[data-preset="${{name}}"]`);
      if (btn) btn.click();
    }} catch (e) {{}}
  }}

  function applyBeat(b) {{
    typo.classList.remove("in");
    wipe.classList.remove("flash");
    void wipe.offsetWidth;
    wipe.classList.add("flash");

    setTimeout(() => {{
      document.getElementById("kicker").textContent = b.kicker;
      document.getElementById("headline").textContent = b.title;
      document.getElementById("accent").textContent = b.accent;
      document.getElementById("badge").textContent = b.badge;
      typo.classList.add("in");
    }}, 80);

    if (b.mode === "teaser_art" || b.mode === "cta") {{
      gameLayer.classList.add("hidden");
      artLayer.classList.add("visible");
    }} else {{
      artLayer.classList.remove("visible");
      gameLayer.classList.remove("hidden");
      gameLayer.classList.toggle("zoomed", b.mode === "live_zoom" || b.mode === "live_action");
      if (b.preset) {{
        setGamePreset(b.preset);
        setTimeout(triggerGamePulse, 140);
      }}
    }}
  }}

  window.__START_SHOW__ = () => {{
    startedAt = performance.now();
    pulseInterval = setInterval(triggerGamePulse, 620);
    function tick(now) {{
      const t = (now - startedAt) / 1000;
      prog.style.width = `${{Math.min(100, (t / TOTAL) * 100)}}%`;
      let idx = 0;
      for (let i = 0; i < TIMELINE.length; i++) {{
        if (t >= TIMELINE[i].start) idx = i;
      }}
      if (idx !== currentIdx) {{
        currentIdx = idx;
        applyBeat(TIMELINE[idx]);
      }}
      if (t < TOTAL + 0.4) requestAnimationFrame(tick);
      else clearInterval(pulseInterval);
    }}
    requestAnimationFrame(tick);
  }};
</script>
</body>
</html>
"""
    (stage_dir / "stage.html").write_text(stage_html)
    return acc


def record_stage(stage_dir: Path, total_dur: float, out_dir: Path) -> Path:
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(stage_dir), **kwargs)

        def log_message(self, format, *args):
            pass

    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{port}/stage.html"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={"width": 1080, "height": 1920},
                device_scale_factor=1,
                record_video_dir=str(out_dir),
                record_video_size={"width": 1080, "height": 1920},
            )
            page = context.new_page()
            page.goto(url, wait_until="networkidle")
            page.wait_for_timeout(450)
            page.evaluate("() => window.__START_SHOW__()")
            page.wait_for_timeout(int((total_dur + 0.6) * 1000))
            vpath = Path(page.video.path())
            context.close()
            browser.close()
            return vpath
    finally:
        httpd.shutdown()


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        stage_dir = tmp / "stage"
        stage_dir.mkdir()

        print("1/4 Generating Spanish neural voiceovers (es-ES-AlvaroNeural, +11% pace)...")
        vo_list = asyncio.run(generate_vos(tmp))
        beat_durs = [d + 0.25 for _, d in vo_list]
        beat_starts = []
        acc = 0.0
        for d in beat_durs:
            beat_starts.append(acc)
            acc += d
        total_dur = acc
        print(f"    Total duration: {total_dur:.2f}s across {len(BEATS)} dynamic beats")

        print("2/4 Recording HTML5 Motion-Graphics + Live Biela & Bruma Gameplay in Chromium...")
        build_stage_html(stage_dir, beat_durs)
        raw_vid = record_stage(stage_dir, total_dur, tmp)

        print("3/4 Mixing voiceover + whoosh transitions + sub-bass impacts + clockwork bed...")
        vo_wavs = []
        for idx, ((mp3, _), bd) in enumerate(zip(vo_list, beat_durs)):
            w = tmp / f"vo_{idx:02d}.wav"
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(mp3), "-af", f"apad=pad_dur=0.25,atrim=0:{bd:.3f},aresample=44100", "-ac", "2", str(w)],
                check=True,
                capture_output=True,
            )
            vo_wavs.append(w)
        vo_list_txt = tmp / "vo_list.txt"
        vo_list_txt.write_text("\n".join(f"file '{w}'" for w in vo_wavs) + "\n")
        vo_full = tmp / "vo_full.wav"
        subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(vo_list_txt), "-c", "copy", str(vo_full)], check=True, capture_output=True)

        sfx_bed = tmp / "sfx_bed.wav"
        synthesize_sfx_bed(sfx_bed, beat_starts, total_dur + 0.4)

        mixed_wav = tmp / "mixed.wav"
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(vo_full), "-i", str(sfx_bed),
                "-filter_complex", "[0:a]volume=1.18[v];[1:a]volume=0.55[b];[v][b]amix=inputs=2:duration=first:dropout_transition=1,alimiter=limit=0.95[aout]",
                "-map", "[aout]", "-ar", "44100", "-ac", "2", str(mixed_wav),
            ],
            check=True,
            capture_output=True,
        )

        print("4/4 Encoding final 1080x1920 H.264/AAC YouTube Short...")
        out_mp4 = OUT_DIR / "biela-y-bruma-m0-short.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(raw_vid),
                "-i", str(mixed_wav),
                "-vf", f"trim=start=0.50:duration={total_dur:.3f},setpts=PTS-STARTPTS,fps=30,format=yuv420p",
                "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "fast", "-crf", "20",
                "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                "-movflags", "+faststart",
                "-shortest",
                str(out_mp4),
            ],
            check=True,
            capture_output=True,
        )
    print(f"DONE! Created {out_mp4} ({out_mp4.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
