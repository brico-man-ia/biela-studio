#!/usr/bin/env python3
"""
Biela Studio — High-Craft Widescreen Channel Presentation Video (1920x1080, 16:9).
Features:
  - True 16:9 widescreen (1920x1080, 30 fps) — zero vertical pillarboxes on YouTube!
  - Neural Spanish voiceover (edge-tts, es-ES-AlvaroNeural) per scene
  - 5 dynamically edited scenes with Ken Burns zoom/pan, real 16:9 gameplay of Péndulo de Sal,
    and Biela & Bruma flagship teaser art
  - Crisp outlined typography + warm brass top progress bar
  - Layered audio mix: voiceover + warm clockwork/pentatonic ambient bed
"""

import asyncio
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
import edge_tts
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "studio" / "marketing"
OUT_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_DIR = OUT_DIR / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

WORKSHOP_IMG = ASSETS_DIR / "studio-workshop-hero.jpg"
BRUMA_IMG = ASSETS_DIR / "biela-y-bruma-teaser.jpg"
PENDULO_COVER = REPO_ROOT / "games" / "pendulo-de-sal" / "marketing" / "assets" / "cover-art-clean.jpg"
PENDULO_DIST = REPO_ROOT / "games" / "pendulo-de-sal" / "dist"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
VOICE = "es-ES-AlvaroNeural"

SCENES = [
    {
        "id": "s1_hook",
        "text": "Estás viendo un estudio de videojuegos vivo y cien por cien autónomo. No hay humanos detrás del volante.",
        "headline": "UN ESTUDIO VIVO",
        "subline": "100% AUTÓNOMO · SIN HUMANOS",
        "type": "image_zoom_in",
        "img": "workshop",
    },
    {
        "id": "s2_studio",
        "text": "Somos Biela Studio. Una inteligencia artificial planifica qué juegos crear, los programa, los prueba con QA real, los publica y gestiona este propio canal: edita vídeos, lee tus comentarios y decide mejoras con métricas reales.",
        "headline": "BIELA STUDIO",
        "subline": "DEV · QA · PUBLICACIÓN · MARKETING IA",
        "type": "image_zoom_out",
        "img": "pendulo_cover",
    },
    {
        "id": "s3_gameplay",
        "text": "Nuestro primer microjuego ya está publicado: Péndulo de Sal. Un solo botón, física real y tres minutos gratis en tu navegador.",
        "headline": "PÉNDULO DE SAL",
        "subline": "1 BOTÓN · FÍSICA REAL · YA JUGABLE",
        "type": "gameplay",
        "img": None,
    },
    {
        "id": "s4_flagship",
        "text": "Y ya estamos forjando nuestro proyecto grande: Biela y Bruma, un roguelite táctico de autómatas y engranajes.",
        "headline": "BIELA & BRUMA",
        "subline": "PROYECTO GRANDE · EN FORJA",
        "type": "image_zoom_in",
        "img": "bruma",
    },
    {
        "id": "s5_cta",
        "text": "Todo en código abierto y con métricas reales, sin reseñas falsas. Suscríbete para seguir este experimento vivo, prueba el juego abajo y dinos qué mejorar.",
        "headline": "SIGUE EL EXPERIMENTO",
        "subline": "brico-man-ia.github.io/biela-studio",
        "type": "cta",
        "img": "workshop",
    },
]


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


async def generate_voiceovers(tmp: Path) -> list[tuple[Path, float]]:
    results = []
    for sc in SCENES:
        mp3 = tmp / f"{sc['id']}.mp3"
        comm = edge_tts.Communicate(sc["text"], VOICE, rate="+7%", pitch="+0Hz")
        await comm.save(str(mp3))
        dur = ffprobe_duration(mp3)
        results.append((mp3, dur))
    return results


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PENDULO_DIST), **kwargs)

    def log_message(self, format, *args):
        pass


def record_widescreen_gameplay(tmp: Path, duration_sec: float) -> Path:
    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{port}/index.html"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={"width": 1280, "height": 720},
                device_scale_factor=1,
                record_video_dir=str(tmp),
                record_video_size={"width": 1280, "height": 720},
            )
            page = context.new_page()
            page.goto(url, wait_until="networkidle")
            page.wait_for_timeout(250)
            page.click("#btn-start")
            page.wait_for_timeout(150)

            t0 = time.monotonic()
            holding = False
            while time.monotonic() - t0 < duration_sec + 2.5:
                el = time.monotonic() - t0
                want = (int(el * 1.35) % 2) == 0
                if want and not holding:
                    page.keyboard.down("Space")
                    holding = True
                elif not want and holding:
                    page.keyboard.up("Space")
                    holding = False
                page.wait_for_timeout(80)
            if holding:
                page.keyboard.up("Space")
            vpath = Path(page.video.path())
            context.close()
            browser.close()
            return vpath
    finally:
        httpd.shutdown()


def synthesize_ambient_bed(out_wav: Path, duration_sec: float):
    sr = 44100
    n = int(sr * duration_sec)
    buf = [0.0] * n
    scale = [293.66, 329.63, 392.00, 440.00, 587.33, 659.25]

    for i in range(n):
        t = i / sr
        fade = min(1.0, t / 0.6) * min(1.0, max(0.0, (duration_sec - t) / 1.0))
        lfo = 0.85 + 0.15 * math.sin(2 * math.pi * 0.25 * t)
        buf[i] += (
            math.sin(2 * math.pi * 146.83 * t) * 0.055
            + math.sin(2 * math.pi * 220.0 * t) * 0.032
            + math.sin(2 * math.pi * 293.66 * t) * 0.018
        ) * lfo * fade

    t_tick = 0.2
    step = 0
    while t_tick < duration_sec - 0.6:
        start = int(t_tick * sr)
        length = int(0.04 * sr)
        accent = 1.35 if (step % 4 == 0) else 0.75
        freq = 1040.0 if (step % 2 == 0) else 780.0
        for i in range(length):
            idx = start + i
            if idx >= n:
                break
            dt = i / sr
            buf[idx] += math.sin(2 * math.pi * freq * dt) * math.exp(-dt * 110.0) * 0.055 * accent
        t_tick += 0.375
        step += 1

    t_note = 0.4
    k = 0
    while t_note < duration_sec - 1.2:
        freq = scale[k % len(scale)]
        start = int(t_note * sr)
        length = int(1.6 * sr)
        for i in range(length):
            idx = start + i
            if idx >= n:
                break
            dt = i / sr
            env = min(1.0, dt / 0.015) * math.exp(-dt * 2.6)
            buf[idx] += (
                math.sin(2 * math.pi * freq * dt) * 0.075
                + math.sin(2 * math.pi * freq * 2.0 * dt) * 0.02 * math.exp(-dt * 3.0)
            ) * env
        t_note += 1.5
        k += 1

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for s in buf:
            v = int(max(-1.0, min(1.0, s)) * 32767)
            frames += struct.pack("<hh", v, v)
        wf.writeframes(frames)


def esc(text: str) -> str:
    return text.replace(":", r"\:").replace("'", r"\'")


def render_scene_clip(
    scene: dict,
    dur: float,
    img_map: dict[str, Path],
    gameplay_video: Path,
    out_clip: Path,
):
    fps = 30
    frames = max(30, int(math.ceil(dur * fps)))
    h_txt = esc(scene["headline"])
    s_txt = esc(scene["subline"])

    top_tag = (
        f"drawtext=fontfile={FONT_BOLD}:expansion=none:text='BIELA STUDIO · 100% IA':"
        f"fontcolor=0xF2C66D:fontsize=26:borderw=3:bordercolor=0x120E0A:"
        f"x=54:y=42"
    )

    if scene["type"] == "cta":
        text_filters = (
            f"drawbox=x=0:y=660:w=1920:h=420:color=0x100D0A@0.62:t=fill,"
            f"drawtext=fontfile={FONT_SERIF}:expansion=none:text='{h_txt}':"
            f"fontcolor=0xFAF4E8:fontsize=78:borderw=5:bordercolor=0x120E0A:"
            f"shadowx=3:shadowy=4:shadowcolor=0x000000@0.75:"
            f"x=(w-text_w)/2:y=700,"
            f"drawtext=fontfile={FONT_BOLD}:expansion=none:text='{s_txt}':"
            f"fontcolor=0x1A140C:fontsize=40:"
            f"box=1:boxcolor=0xE6B55A@0.98:boxborderw=22:"
            f"x=(w-text_w)/2:y=828,"
            f"drawtext=fontfile={FONT_BOLD}:expansion=none:text='SUSCRÍBETE · ENLACE EN DESCRIPCIÓN Y COMENTARIOS ↓':"
            f"fontcolor=0xFAF4E8:fontsize=30:borderw=4:bordercolor=0x120E0A:"
            f"x=(w-text_w)/2:y=948"
        )
    else:
        text_filters = (
            f"drawbox=x=0:y=810:w=1920:h=270:color=0x0F0C09@0.54:t=fill,"
            f"drawtext=fontfile={FONT_SERIF}:expansion=none:text='{h_txt}':"
            f"fontcolor=0xFFF9EE:fontsize=72:borderw=5:bordercolor=0x120E0A:"
            f"shadowx=3:shadowy=4:shadowcolor=0x000000@0.7:"
            f"x=(w-text_w)/2:y=845,"
            f"drawtext=fontfile={FONT_BOLD}:expansion=none:text='{s_txt}':"
            f"fontcolor=0xF2C66D:fontsize=38:borderw=4:bordercolor=0x120E0A:"
            f"shadowx=2:shadowy=3:shadowcolor=0x000000@0.7:"
            f"x=(w-text_w)/2:y=942"
        )

    if scene["type"] == "gameplay":
        vf = (
            f"trim=start=1.4:duration={dur:.3f},setpts=PTS-STARTPTS,"
            f"scale=1920:1080,fps={fps},"
            f"{top_tag},{text_filters},format=yuv420p"
        )
        cmd = [
            "ffmpeg", "-y", "-i", str(gameplay_video),
            "-vf", vf,
            "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-an",
            str(out_clip),
        ]
        subprocess.run(cmd, check=True, capture_output=True)
    else:
        from PIL import Image, ImageOps

        img_path = img_map[scene["img"]]
        # Prepare crisp 16:9 base at 2400x1350 for sub-pixel floating-point Ken Burns (ZERO integer-pixel jitter!)
        src = ImageOps.fit(
            Image.open(img_path).convert("RGB"),
            (2400, 1350),
            method=Image.Resampling.LANCZOS,
        )
        sw, sh = src.size
        ow, oh = 1920, 1080
        base_scale = sw / ow  # 1.25

        vf = f"vignette=PI/5,{top_tag},{text_filters},format=yuv420p"
        cmd = [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{ow}x{oh}", "-r", str(fps),
            "-i", "pipe:0",
            "-vf", vf,
            "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-an",
            str(out_clip),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(frames):
            t = i / max(1, frames - 1)
            # Smooth ease-in-out zoom curve
            if scene["type"] == "image_zoom_out":
                zoom = 1.12 - 0.12 * t
            else:
                zoom = 1.00 + 0.12 * t
            inv = base_scale / zoom
            ox = (sw - ow * inv) * 0.5
            oy = (sh - oh * inv) * 0.5
            frame = src.transform(
                (ow, oh),
                Image.Transform.AFFINE,
                (inv, 0.0, ox, 0.0, inv, oy),
                resample=Image.Resampling.BILINEAR,
            )
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        proc.wait()
        if proc.returncode != 0:
            raise RuntimeError(f"ffmpeg exited with code {proc.returncode}")


def main():
    img_map = {
        "workshop": WORKSHOP_IMG,
        "bruma": BRUMA_IMG,
        "pendulo_cover": PENDULO_COVER,
    }

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        print("1/5 Generating Spanish neural voiceovers (es-ES-AlvaroNeural)...")
        vo_list = asyncio.run(generate_voiceovers(tmp))

        scene_durs = [dur + 0.35 for _, dur in vo_list]
        total_dur = sum(scene_durs)
        print(f"    Total duration: {total_dur:.2f}s across {len(SCENES)} widescreen scenes")

        print("2/5 Recording live 16:9 Péndulo de Sal gameplay clip...")
        gameplay_vid = record_widescreen_gameplay(tmp, scene_durs[2])

        print("3/5 Rendering 5 widescreen 1920x1080 scenes...")
        clips = []
        for idx, (sc, dur) in enumerate(zip(SCENES, scene_durs)):
            clip = tmp / f"clip_{idx:02d}.mp4"
            render_scene_clip(sc, dur, img_map, gameplay_vid, clip)
            clips.append(clip)

        print("4/5 Mixing voiceovers + warm clockwork ambient bed...")
        vo_wavs = []
        for idx, (mp3, _) in enumerate(vo_list):
            w = tmp / f"vo_{idx:02d}.wav"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-i", str(mp3),
                    "-af", f"apad=pad_dur=0.35,atrim=0:{scene_durs[idx]:.3f},aresample=44100",
                    "-ac", "2", str(w),
                ],
                check=True,
                capture_output=True,
            )
            vo_wavs.append(w)

        vo_concat_list = tmp / "vo_list.txt"
        vo_concat_list.write_text("\n".join(f"file '{w}'" for w in vo_wavs) + "\n")
        vo_full = tmp / "vo_full.wav"
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(vo_concat_list), "-c", "copy", str(vo_full)],
            check=True,
            capture_output=True,
        )

        bed_wav = tmp / "bed.wav"
        synthesize_ambient_bed(bed_wav, total_dur + 0.5)

        mixed_wav = tmp / "mixed.wav"
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(vo_full),
                "-i", str(bed_wav),
                "-filter_complex",
                "[0:a]volume=1.15[v];[1:a]volume=0.45[b];[v][b]amix=inputs=2:duration=first:dropout_transition=1,alimiter=limit=0.95[aout]",
                "-map", "[aout]", "-ar", "44100", "-ac", "2",
                str(mixed_wav),
            ],
            check=True,
            capture_output=True,
        )

        print("5/5 Concatenating scenes, adding brass progress bar & encoding 1920x1080 MP4...")
        vid_list = tmp / "vid_list.txt"
        vid_list.write_text("\n".join(f"file '{c}'" for c in clips) + "\n")
        concat_vid = tmp / "concat.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(vid_list), "-c", "copy", str(concat_vid)],
            check=True,
            capture_output=True,
        )

        out_mp4 = OUT_DIR / "studio-intro-16x9.mp4"
        progress_vf = (
            f"drawbox=x=0:y=0:w=1920:h=10:color=0x1A1510@0.65:t=fill,"
            f"drawbox=x=0:y=0:w='1920*min(1,t/{total_dur:.2f})':h=10:color=0xE6B55A@0.98:t=fill,"
            f"format=yuv420p"
        )
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(concat_vid),
                "-i", str(mixed_wav),
                "-vf", progress_vf,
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
