#!/usr/bin/env python3
"""
Biela Studio — YouTube QA Gatekeeper (`youtube-qa`) — PODER DE VETO.
Audits a candidate YouTube Short (9:16) or Devlog (16:9) before upload:
  1. Technical check (ffprobe): exact resolution, codec, fps, duration, non-silent audio.
  2. Framing & dead-border check: extracts keyframes and verifies gameplay fills the frame
     (catches Playwright scaling bugs, half-screen grey/black bars, frozen frames).
  3. Saves extracted frames to `<video_dir>/qa-frames/` for mandatory visual inspection.
  4. Emits `youtube-qa-verdict.json` (`APPROVED` or `BLOCKED`).
"""

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageStat


def ffprobe_info(video_path: Path) -> dict:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v", "error",
            "-show_format",
            "-show_streams",
            "-of", "json",
            str(video_path),
        ],
        text=True,
    )
    return json.loads(out)


def check_audio_level(video_path: Path) -> float:
    proc = subprocess.run(
        [
            "ffmpeg", "-i", str(video_path),
            "-af", "volumedetect",
            "-vn", "-sn", "-dn",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
    )
    for line in proc.stderr.splitlines():
        if "max_volume:" in line:
            try:
                return float(line.split("max_volume:")[1].strip().split()[0])
            except Exception:
                pass
    return -99.0


def extract_frames(video_path: Path, duration: float, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    timestamps = [
        ("frame_01_hook.png", min(1.5, duration * 0.1)),
        ("frame_02_mid.png", min(6.0, duration * 0.35)),
        ("frame_03_late.png", min(12.0, duration * 0.65)),
        ("frame_04_endcard.png", max(0.5, duration - 1.2)),
    ]
    paths = []
    for name, ts in timestamps:
        dest = out_dir / name
        subprocess.run(
            [
                "ffmpeg", "-y", "-ss", f"{ts:.2f}",
                "-i", str(video_path),
                "-frames:v", "1",
                str(dest),
            ],
            capture_output=True,
            check=True,
        )
        paths.append(dest)
    return paths


def inspect_framing(frame_path: Path) -> dict:
    """Detect dead uniform grey/black quadrants or letterboxing bugs."""
    img = Image.open(frame_path).convert("RGB")
    w, h = img.size

    # Check 4 quadrants + center
    regions = {
        "top_left": img.crop((0, 0, w // 2, h // 2)),
        "top_right": img.crop((w // 2, 0, w, h // 2)),
        "bottom_left": img.crop((0, h // 2, w // 2, h)),
        "bottom_right": img.crop((w // 2, h // 2, w, h)),
        "center": img.crop((w // 4, h // 4, 3 * w // 4, 3 * h // 4)),
    }

    region_stats = {}
    dead_quadrants = []
    for name, crop in regions.items():
        stat = ImageStat.Stat(crop)
        stddev = sum(stat.stddev) / 3.0
        mean = [round(m, 1) for m in stat.mean]
        region_stats[name] = {"mean_rgb": mean, "stddev": round(stddev, 2)}
        # Uniform grey (#808080) Playwright bug produces stddev ~0.0 in right half
        if name in ("top_left", "top_right", "bottom_left", "bottom_right") and stddev < 2.0:
            dead_quadrants.append(name)

    # Also check symmetry & variance of background edges (catches uniform grey/black pillarboxes without false-positiving on editorial lighting)
    left_stat = ImageStat.Stat(img.crop((0, h // 4, 24, 3 * h // 4)))
    right_stat = ImageStat.Stat(img.crop((w - 24, h // 4, w, 3 * h // 4)))
    edge_diff = sum(abs(a - b) for a, b in zip(left_stat.mean, right_stat.mean)) / 3.0
    left_flat = (sum(left_stat.stddev) / 3.0) < 2.0
    right_flat = (sum(right_stat.stddev) / 3.0) < 2.0
    has_dead_pillarbox = (left_flat or right_flat) and edge_diff > 25.0

    return {
        "file": frame_path.name,
        "dead_quadrants": dead_quadrants,
        "left_right_edge_diff": round(edge_diff, 1),
        "has_dead_pillarbox": has_dead_pillarbox,
        "center_stddev": region_stats["center"]["stddev"],
        "regions": region_stats,
    }


def check_motion_jitter(video_path: Path) -> dict:
    """Detect zoompan-style integer-pixel jitter by inspecting 12 consecutive frames (t=1.0s..1.4s)."""
    import tempfile
    from PIL import ImageChops

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        subprocess.run(
            [
                "ffmpeg", "-y", "-ss", "1.0", "-i", str(video_path),
                "-frames:v", "12", "-vf", "scale=480:-1",
                str(tmp / "f_%02d.png"),
            ],
            capture_output=True,
            check=True,
        )
        imgs = [Image.open(p).convert("L") for p in sorted(tmp.glob("f_*.png"))]
        if len(imgs) < 6:
            return {"jitter_ratio": 0.0, "passed": True}
        diffs = []
        for a, b in zip(imgs, imgs[1:]):
            d = ImageStat.Stat(ImageChops.difference(a, b)).mean[0]
            diffs.append(round(d, 4))
        # Check both sawtooth jitter AND real unique-frame rate (blocks choppy ~10fps Playwright screencasts!)
        active = [d for d in diffs if d > 0.08]
        unique_ratio = len(active) / max(1, len(diffs))
        if len(active) < 4:
            return {"diffs": diffs, "jitter_ratio": 0.0, "flip_rate": 0.0, "unique_ratio": round(unique_ratio, 2), "passed": True, "smooth_fps": unique_ratio >= 0.60}
        mean_d = sum(active) / len(active)
        var = sum((x - mean_d) ** 2 for x in active) / len(active)
        ratio = (var ** 0.5) / mean_d
        signs = [1 if (b - a) > 0 else (-1 if (b - a) < 0 else 0) for a, b in zip(active, active[1:])]
        flips = sum(1 for a, b in zip(signs, signs[1:]) if a != 0 and b != 0 and a != b)
        flip_rate = flips / max(1, len(signs) - 1)
        is_jitter = (ratio > 0.75 and flip_rate >= 0.65)
        return {
            "diffs": diffs,
            "jitter_ratio": round(ratio, 3),
            "flip_rate": round(flip_rate, 2),
            "unique_ratio": round(unique_ratio, 2),
            "passed": not is_jitter,
            "smooth_fps": unique_ratio >= 0.60,
        }


def main():
    parser = argparse.ArgumentParser(description="Biela Studio YouTube QA Gatekeeper")
    parser.add_argument("video", help="Path to candidate MP4 video")
    parser.add_argument("--format", choices=["short", "devlog"], default="short")
    parser.add_argument("--verdict-out", help="Output path for youtube-qa-verdict.json")
    args = parser.parse_args()

    video_path = Path(args.video).resolve()
    if not video_path.exists():
        print(f"ERROR: Video not found: {video_path}", file=sys.stderr)
        sys.exit(2)

    info = ffprobe_info(video_path)
    v_stream = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a_stream = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    duration = float(info["format"].get("duration", 0.0))

    width = int(v_stream["width"]) if v_stream else 0
    height = int(v_stream["height"]) if v_stream else 0
    codec = v_stream.get("codec_name", "") if v_stream else ""
    fps_parts = (v_stream.get("r_frame_rate", "0/1") if v_stream else "0/1").split("/")
    fps = float(fps_parts[0]) / max(1.0, float(fps_parts[1]))

    max_vol_db = check_audio_level(video_path) if a_stream else -99.0

    frames_dir = video_path.parent / "qa-frames"
    frames = extract_frames(video_path, duration, frames_dir)
    frame_reports = [inspect_framing(f) for f in frames]
    jitter_info = check_motion_jitter(video_path)

    # Gameplay frames are frames 0..2 (before endcard)
    gameplay_reports = frame_reports[:3]
    any_dead_quadrant = any(len(r["dead_quadrants"]) > 0 for r in gameplay_reports)
    any_asymmetric_edges = any(r.get("has_dead_pillarbox", False) for r in gameplay_reports)
    any_flat_center = any(r["center_stddev"] < 10.0 for r in gameplay_reports)

    if args.format == "short":
        expected_res = (width == 1080 and height == 1920)
        valid_duration = (12.0 <= duration <= 59.0)
    else:
        expected_res = (width == 1920 and height == 1080)
        valid_duration = (30.0 <= duration <= 900.0)

    checks = {
        "YTQA-01_resolution_aspect": expected_res,
        "YTQA-02_codec_and_fps": (codec == "h264" and fps >= 24.0),
        "YTQA-03_duration_bounds": valid_duration,
        "YTQA-04_audio_present_and_audible": (a_stream is not None and max_vol_db > -35.0),
        "YTQA-05_no_dead_quadrants": not any_dead_quadrant,
        "YTQA-06_symmetric_full_bleed_framing": not any_asymmetric_edges,
        "YTQA-07_active_center_content": not any_flat_center,
        "YTQA-08_smooth_no_jitter": jitter_info["passed"],
        "YTQA-09_real_unique_fps": jitter_info.get("smooth_fps", True),
    }

    all_passed = all(checks.values())
    tech_status = "PASSED" if all_passed else "BLOCKED"
    # Technical pass alone NEVER approves upload: an adversarial youtube-qa review (>=80/100) is required.
    status = "PENDING_EDITORIAL_QA" if all_passed else "BLOCKED"
    failed = [k for k, v in checks.items() if not v]

    verdict = {
        "status": status,
        "technical_status": tech_status,
        "format": args.format,
        "video": str(video_path),
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "metrics": {
            "width": width,
            "height": height,
            "codec": codec,
            "fps": round(fps, 2),
            "duration_sec": round(duration, 2),
            "max_audio_db": max_vol_db,
            "size_kb": round(video_path.stat().st_size / 1024.0, 1),
            "unique_frame_ratio": jitter_info.get("unique_ratio", 1.0),
        },
        "checks": checks,
        "failed_checks": failed,
        "editorial_review": None,
        "frame_analysis": frame_reports,
        "summary": (
            "Technical checks YTQA-01..09 PASSED. Awaiting adversarial youtube-qa editorial review (>=80/100) before APPROVED."
            if all_passed
            else f"BLOCKED by youtube-qa technical checks: failed {', '.join(failed)}"
        ),
    }

    verdict_path = (
        Path(args.verdict_out)
        if args.verdict_out
        else video_path.parent.parent / "youtube-qa-verdict.json"
    )
    verdict_path.write_text(json.dumps(verdict, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"status": status, "checks": checks, "verdict_file": str(verdict_path)}, indent=2))
    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
