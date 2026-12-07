#!/usr/bin/env python3
"""
Biela Studio — Marketing & YouTube Asset Generator for Péndulo de Sal.
Generates:
  1. cover-630x500.png           (itch.io cover)
  2. banner-1280x320.png         (itch.io page banner)
  3. youtube-thumbnail-1280x720.png (YouTube Devlog thumbnail)
  4. short-01-launch.mp4         (1080x1920 9:16 YouTube Short with real gameplay,
                                  procedural pentatonic audio, Spanish captions, CTA card)
"""

import http.server
import math
import shutil
import socketserver
import struct
import subprocess
import tempfile
import threading
import time
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from playwright.sync_api import sync_playwright

MARKETING_DIR = Path(__file__).resolve().parent
GAME_DIR = MARKETING_DIR.parent
DIST_DIR = GAME_DIR / "dist"
ASSETS_DIR = MARKETING_DIR / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

COVER_SRC = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/"
    "610a956a-42d3-4f14-9373-d486ca1f767f/pendulo_de_sal_cover_art_1796673325930.jpg"
)
CLEAN_COVER = ASSETS_DIR / "cover-art-clean.jpg"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def add_vertical_gradient(img: Image.Image, start_y_ratio: float, max_alpha: int) -> Image.Image:
    base = img.convert("RGBA")
    w, h = base.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    y0 = int(h * start_y_ratio)
    span = max(1, h - y0)
    for y in range(y0, h):
        t = (y - y0) / span
        alpha = int(max_alpha * (t ** 1.35))
        draw.line([(0, y), (w, y)], fill=(22, 18, 15, alpha))
    return Image.alpha_composite(base, overlay)


def draw_centered_text(draw: ImageDraw.ImageDraw, text: str, y: int, font, fill, width: int, shadow=True):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    x = (width - tw) // 2
    if shadow:
        draw.text((x + 2, y + 2), text, font=font, fill=(15, 12, 10, 210))
    draw.text((x, y), text, font=font, fill=fill)


def generate_static_assets():
    if COVER_SRC.exists():
        shutil.copy2(COVER_SRC, CLEAN_COVER)
    elif not CLEAN_COVER.exists():
        raise FileNotFoundError(f"Cover art not found at {COVER_SRC}")

    src = Image.open(CLEAN_COVER).convert("RGB")

    # 1. itch.io Cover (630x500)
    cover = ImageOps.fit(src, (630, 500), method=Image.Resampling.LANCZOS, centering=(0.5, 0.48))
    cover = add_vertical_gradient(cover, 0.56, 220)
    draw = ImageDraw.Draw(cover)
    f_title = load_font(FONT_SERIF_BOLD, 42)
    f_sub = load_font(FONT_BOLD, 16)
    f_badge = load_font(FONT_BOLD, 13)

    # Top-left minimal pill
    draw.rounded_rectangle([18, 16, 178, 44], radius=14, fill=(28, 24, 20, 190), outline=(212, 168, 83, 210), width=1)
    draw.text((31, 22), "BIELA STUDIO · IA", font=f_badge, fill=(246, 236, 215, 255))

    draw_centered_text(draw, "PÉNDULO DE SAL", 386, f_title, (250, 244, 232, 255), 630)
    draw_centered_text(draw, "UN SOLO BOTÓN  ·  3 MINUTOS  ·  SEMILLA DIARIA", 446, f_sub, (232, 192, 114, 255), 630)
    cover.convert("RGB").save(ASSETS_DIR / "cover-630x500.png", optimize=True)

    # 2. itch.io Banner (1280x320)
    banner = ImageOps.fit(src, (1280, 320), method=Image.Resampling.LANCZOS, centering=(0.5, 0.47))
    banner = add_vertical_gradient(banner, 0.0, 175)
    bdraw = ImageDraw.Draw(banner)
    draw_centered_text(bdraw, "PÉNDULO DE SAL", 104, load_font(FONT_SERIF_BOLD, 68), (252, 247, 236, 255), 1280)
    draw_centered_text(
        bdraw,
        "Un solo botón. Tres minutos sobre porcelana viva. · Biela Studio (100% IA)",
        196,
        load_font(FONT_BOLD, 24),
        (236, 198, 122, 255),
        1280,
    )
    banner.convert("RGB").save(ASSETS_DIR / "banner-1280x320.png", optimize=True)

    # 3. YouTube Thumbnail (1280x720)
    thumb = ImageOps.fit(src, (1280, 720), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    thumb = add_vertical_gradient(thumb, 0.45, 235)
    tdraw = ImageDraw.Draw(thumb)

    # Top-left bold accent badge (sized dynamically to fit text cleanly)
    f_thumb_badge = load_font(FONT_BOLD, 26)
    badge_text = "ESTUDIO 100% IA · JUEGO #1"
    bb = tdraw.textbbox((0, 0), badge_text, font=f_thumb_badge)
    bw = bb[2] - bb[0]
    tdraw.rounded_rectangle([48, 42, 48 + bw + 56, 108], radius=16, fill=(24, 20, 17, 225), outline=(228, 178, 84, 255), width=3)
    tdraw.text((76, 58), badge_text, font=f_thumb_badge, fill=(245, 204, 118, 255))

    draw_centered_text(tdraw, "PÉNDULO DE SAL", 488, load_font(FONT_SERIF_BOLD, 88), (255, 250, 240, 255), 1280)
    draw_centered_text(
        tdraw,
        "1 BOTÓN · FÍSICA REAL · CÓDIGO ABIERTO",
        604,
        load_font(FONT_BOLD, 34),
        (240, 196, 108, 255),
        1280,
    )
    thumb.convert("RGB").save(ASSETS_DIR / "youtube-thumbnail-1280x720.png", optimize=True)

    # 4. Vertical End Card for YouTube Short (1080x1920)
    endcard = ImageOps.fit(src, (1080, 1920), method=Image.Resampling.LANCZOS, centering=(0.5, 0.48))
    endcard = add_vertical_gradient(endcard, 0.0, 205)
    edraw = ImageDraw.Draw(endcard)

    edraw.rounded_rectangle([240, 320, 840, 404], radius=42, fill=(24, 20, 17, 220), outline=(228, 178, 84, 255), width=3)
    draw_centered_text(edraw, "BIELA STUDIO · 100% IA", 342, load_font(FONT_BOLD, 34), (242, 200, 116, 255), 1080, shadow=False)

    draw_centered_text(edraw, "PÉNDULO", 660, load_font(FONT_SERIF_BOLD, 108), (255, 250, 240, 255), 1080)
    draw_centered_text(edraw, "DE SAL", 785, load_font(FONT_SERIF_BOLD, 108), (255, 250, 240, 255), 1080)

    draw_centered_text(edraw, "Juega gratis en el navegador", 1030, load_font(FONT_BOLD, 44), (244, 236, 222, 255), 1080)
    draw_centered_text(edraw, "3 minutos · Semilla diaria", 1096, load_font(FONT_REG, 36), (225, 212, 192, 255), 1080)

    edraw.rounded_rectangle([120, 1240, 960, 1365], radius=24, fill=(228, 178, 84, 255))
    draw_centered_text(
        edraw,
        "biela-studio.itch.io/pendulo-de-sal",
        1282,
        load_font(FONT_BOLD, 38),
        (26, 20, 15, 255),
        1080,
        shadow=False,
    )
    draw_centered_text(edraw, "Enlace en comentarios y descripción ↓", 1420, load_font(FONT_BOLD, 34), (245, 238, 226, 255), 1080)
    endcard_path = ASSETS_DIR / "_short_endcard.png"
    endcard.convert("RGB").save(endcard_path, optimize=True)
    return endcard_path


def synthesize_short_audio(out_wav: Path, duration_sec: float = 20.6):
    """Synthesize pentatonic glass-bowl chimes + soft wooden metronome matching Péndulo de Sal."""
    sr = 44100
    n_samples = int(sr * duration_sec)
    buf = [0.0] * n_samples

    # Pentatonic frequencies (D4, E4, G4, A4, B4, D5, E5, G5)
    scale = [293.66, 329.63, 392.00, 440.00, 493.88, 587.33, 659.25, 783.99]

    # Soft wooden metronome clicks every 0.5s
    t_tick = 0.25
    while t_tick < duration_sec - 0.5:
        start = int(t_tick * sr)
        length = int(0.045 * sr)
        for i in range(length):
            idx = start + i
            if idx >= n_samples:
                break
            dt = i / sr
            env = math.exp(-dt * 95.0)
            s = math.sin(2 * math.pi * 880.0 * dt) * 0.5 + math.sin(2 * math.pi * 1320.0 * dt) * 0.3
            buf[idx] += s * env * 0.10
        t_tick += 0.5

    # Ascending glass-bowl chimes simulating crystal chains
    chime_events = [
        (0.35, 0), (0.75, 1), (1.15, 2), (1.55, 3),
        (2.40, 2), (2.85, 3), (3.30, 4), (3.75, 5),
        (5.00, 1), (5.50, 2), (6.00, 4), (6.45, 5), (6.90, 6),
        (8.30, 0), (8.80, 2), (9.30, 3), (9.80, 5),
        (11.10, 3), (11.55, 4), (12.00, 5), (12.45, 6), (12.90, 7),
        (14.30, 2), (14.80, 4), (15.30, 5), (15.80, 6),
        (17.75, 5), (18.15, 7),
    ]
    for t0, note_idx in chime_events:
        freq = scale[note_idx % len(scale)]
        start = int(t0 * sr)
        length = int(1.35 * sr)
        for i in range(length):
            idx = start + i
            if idx >= n_samples:
                break
            dt = i / sr
            attack = min(1.0, dt / 0.012)
            decay = math.exp(-dt * 3.1)
            # Pure glass fundamental + gentle overtone
            s = (
                math.sin(2 * math.pi * freq * dt) * 0.72
                + math.sin(2 * math.pi * freq * 2.002 * dt) * 0.22 * math.exp(-dt * 2.5)
                + math.sin(2 * math.pi * freq * 3.0 * dt) * 0.06 * math.exp(-dt * 5.0)
            )
            buf[idx] += s * attack * decay * 0.22

    # Warm subtle ceramic room drone
    for i in range(n_samples):
        t = i / sr
        fade = min(1.0, t / 0.5) * min(1.0, max(0.0, (duration_sec - t) / 0.8))
        drone = (
            math.sin(2 * math.pi * 146.83 * t) * 0.045
            + math.sin(2 * math.pi * 220.0 * t) * 0.025
        ) * fade
        buf[i] += drone

    # Soft normalize and write 16-bit PCM stereo WAV
    peak = max(1e-6, max(abs(x) for x in buf))
    gain = min(0.88 / peak, 1.0)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for sample in buf:
            val = int(max(-1.0, min(1.0, sample * gain)) * 32767)
            frames += struct.pack("<hh", val, val)
        wf.writeframes(frames)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIST_DIR), **kwargs)

    def log_message(self, format, *args):
        pass


def record_vertical_gameplay(tmp_dir: Path) -> Path:
    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{port}/index.html"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={"width": 1080, "height": 1920},
                device_scale_factor=1,
                record_video_dir=str(tmp_dir),
                record_video_size={"width": 1080, "height": 1920},
            )
            page = context.new_page()
            page.goto(url, wait_until="networkidle")
            page.wait_for_timeout(300)
            page.click("#btn-start")
            page.wait_for_timeout(150)

            # Play actively for ~19 seconds so we have plenty of clean footage after trimming start
            start_t = time.monotonic()
            holding = False
            pattern = [
                (0.0, True), (1.1, False), (2.2, True), (3.5, False),
                (4.6, True), (5.5, False), (6.8, True), (8.2, False),
                (9.4, True), (10.3, False), (11.6, True), (12.9, False),
                (14.0, True), (15.1, False), (16.4, True), (17.5, False),
                (18.4, True),
            ]
            idx = 0
            while time.monotonic() - start_t < 19.2:
                elapsed = time.monotonic() - start_t
                while idx + 1 < len(pattern) and elapsed >= pattern[idx + 1][0]:
                    idx += 1
                want = pattern[idx][1]
                if want and not holding:
                    page.keyboard.down("Space")
                    holding = True
                elif not want and holding:
                    page.keyboard.up("Space")
                    holding = False
                page.wait_for_timeout(100)

            if holding:
                page.keyboard.up("Space")

            video_path = Path(page.video.path())
            context.close()
            browser.close()
            return video_path
    finally:
        httpd.shutdown()


def build_youtube_short(raw_video: Path, endcard_path: Path, audio_wav: Path, out_mp4: Path):
    # Escape single quotes and colons for ffmpeg drawtext
    def dt(text: str, y: int, t0: float, t1: float, fontsize: int = 44) -> str:
        safe = text.replace(":", r"\:").replace("'", r"\'")
        return (
            f"drawtext=fontfile={FONT_BOLD}:expansion=none:text='{safe}':"
            f"fontcolor=0xFAF5EA:fontsize={fontsize}:"
            f"x=(w-text_w)/2:y={y}:"
            f"box=1:boxcolor=0x181410@0.82:boxborderw=22:"
            f"enable='between(t,{t0:.2f},{t1:.2f})'"
        )

    # Placed cleanly below the top game HUD (~0..135px) and above the porcelain platter
    top_badge = (
        f"drawtext=fontfile={FONT_BOLD}:expansion=none:text='BIELA STUDIO · ESTUDIO 100% IA':"
        f"fontcolor=0xF0C878:fontsize=28:"
        f"x=(w-text_w)/2:y=220:"
        f"box=1:boxcolor=0x181410@0.78:boxborderw=14:"
        f"enable='between(t,0.00,17.60)'"
    )

    # Captions sit cleanly in the lower dark margin below the platter and above YouTube Shorts bottom UI
    captions = [
        top_badge,
        dt("Un solo botón:", 1480, 0.20, 3.40, 48),
        dt("mantén para acortar el hilo y acelerar.", 1555, 0.20, 3.40, 40),
        dt("Suelta y la inercia", 1480, 3.60, 7.80, 48),
        dt("abre tu órbita sobre el plato.", 1555, 3.60, 7.80, 42),
        dt("Somos Biela Studio: 100% IA,", 1480, 8.00, 13.20, 44),
        dt("código abierto y QA real.", 1555, 8.00, 13.20, 44),
        dt("Semilla diaria gratis en navegador.", 1480, 13.40, 17.55, 42),
        dt("¿Superas mi marca?", 1555, 13.40, 17.55, 50),
    ]
    vf_gameplay = (
        "trim=start=0.85:duration=17.6,setpts=PTS-STARTPTS,"
        "scale=1080:1920:force_original_aspect_ratio=decrease,"
        "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=0xF4EFE6,"
        "fps=30," + ",".join(captions)
    )

    filter_complex = (
        f"[0:v]{vf_gameplay}[v0];"
        f"[1:v]scale=1080:1920,fps=30,format=yuv420p[v1];"
        f"[v0][v1]concat=n=2:v=1:a=0,format=yuv420p[vout]"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", str(raw_video),
        "-loop", "1", "-t", "3.0", "-i", str(endcard_path),
        "-i", str(audio_wav),
        "-filter_complex", filter_complex,
        "-map", "[vout]",
        "-map", "2:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "21",
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100",
        "-movflags", "+faststart",
        "-shortest",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


def main():
    print("1/4 Generating static assets (cover, banner, YouTube thumbnail, endcard)...")
    endcard_path = generate_static_assets()

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        print("2/4 Recording real 9:16 gameplay via Playwright...")
        raw_video = record_vertical_gameplay(tmp)

        print("3/4 Synthesizing procedural pentatonic glass-bowl audio...")
        audio_wav = tmp / "short_audio.wav"
        synthesize_short_audio(audio_wav, duration_sec=20.6)

        print("4/4 Compositing final YouTube Short (1080x1920 MP4)...")
        out_mp4 = ASSETS_DIR / "short-01-launch.mp4"
        build_youtube_short(raw_video, endcard_path, audio_wav, out_mp4)

    endcard_path.unlink(missing_ok=True)
    print("Done! Generated assets in:", ASSETS_DIR)
    for f in sorted(ASSETS_DIR.iterdir()):
        print(f"  - {f.name} ({f.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
