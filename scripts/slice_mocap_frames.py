#!/usr/bin/env python3
"""Slice Google Flow / Omni synthetic mocap clips into numbered PNG keyframe poses.

Uses OpenCV when installed, with an automatic ffmpeg fallback when cv2 is absent.
Supports accurate timestamp-based FPS sampling (no integer-step FPS drift) and a
--max-frames safety cap to prevent runaway frame dumps.

Usage:
    python3 scripts/slice_mocap_frames.py input_ads_clip.mp4 --out frames/ads --fps 12 --contact-sheet
"""
import argparse
import math
import shutil
import subprocess
import sys
from pathlib import Path


def _slice_with_cv2(video_path: Path, out_dir: Path, target_fps: float, max_frames: int) -> list[Path]:
    import cv2

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Unable to open video: {video_path}")

    src_fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    if src_fps <= 0:
        src_fps = 24.0
    interval = 1.0 / target_fps
    next_sample_t = 0.0
    saved: list[Path] = []
    frame_idx = 0

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            t = frame_idx / src_fps
            if t + 1e-6 >= next_sample_t:
                out_file = out_dir / f"pose_{len(saved):04d}.png"
                if not cv2.imwrite(str(out_file), frame):
                    raise RuntimeError(f"Failed to write frame image: {out_file}")
                saved.append(out_file)
                next_sample_t += interval
                if max_frames > 0 and len(saved) >= max_frames:
                    break
            frame_idx += 1
    finally:
        cap.release()
    return saved


def _slice_with_ffmpeg(video_path: Path, out_dir: Path, target_fps: float, max_frames: int) -> list[Path]:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError(
            "Neither Python 'cv2' (pip install opencv-python) nor 'ffmpeg' is available on PATH."
        )
    cmd = [
        ffmpeg,
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-i",
        str(video_path),
        "-vf",
        f"fps={target_fps}",
    ]
    if max_frames > 0:
        cmd.extend(["-frames:v", str(max_frames)])
    cmd.extend(["-start_number", "0", str(out_dir / "pose_%04d.png")])
    subprocess.run(cmd, check=True)
    return sorted(out_dir.glob("pose_*.png"))


def build_contact_sheet(frame_paths: list[Path], sheet_path: Path, cols: int = 6, thumb_w: int = 256) -> None:
    try:
        from PIL import Image
    except ImportError:
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            raise RuntimeError("Contact sheet requires Pillow (pip install pillow) or ffmpeg on PATH.")
        rows = math.ceil(len(frame_paths) / cols)
        cmd = [
            ffmpeg,
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-start_number",
            "0",
            "-i",
            str(frame_paths[0].parent / "pose_%04d.png"),
            "-vf",
            f"scale={thumb_w}:-1,tile={cols}x{rows}:color=#121216",
            "-frames:v",
            "1",
            str(sheet_path),
        ]
        subprocess.run(cmd, check=True)
        return

    with Image.open(frame_paths[0]) as sample:
        aspect = sample.height / max(1, sample.width)
    thumb_h = max(1, int(round(thumb_w * aspect)))
    rows = math.ceil(len(frame_paths) / cols)
    sheet = Image.new("RGB", (cols * thumb_w, rows * thumb_h), (18, 18, 22))

    for i, path in enumerate(frame_paths):
        with Image.open(path) as raw:
            img = raw.convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        x = (i % cols) * thumb_w
        y = (i // cols) * thumb_h
        sheet.paste(img, (x, y))

    sheet.save(sheet_path)


def slice_video(
    video_path: Path, out_dir: Path, target_fps: float, make_sheet: bool, max_frames: int = 120
) -> list[Path]:
    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")
    if target_fps <= 0:
        raise ValueError("target_fps must be > 0")
    if max_frames < 0:
        raise ValueError("max_frames must be >= 0")

    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        saved = _slice_with_cv2(video_path, out_dir, target_fps, max_frames)
    except ImportError:
        saved = _slice_with_ffmpeg(video_path, out_dir, target_fps, max_frames)

    if make_sheet and saved:
        build_contact_sheet(saved, out_dir / "contact_sheet.png")

    return saved


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Slice Flow/Omni animation reference clips into sequential PNG frames."
    )
    parser.add_argument("video", type=Path, help="Path to input MP4/WebM clip")
    parser.add_argument("--out", type=Path, default=Path("mocap_frames"), help="Output folder for pose PNGs")
    parser.add_argument("--fps", type=float, default=12.0, help="Target extraction rate (default: 12 fps)")
    parser.add_argument("--max-frames", type=int, default=120, help="Safety cap on extracted frames (0 = unlimited)")
    parser.add_argument("--contact-sheet", action="store_true", help="Also generate a review contact_sheet.png")
    args = parser.parse_args()

    try:
        frames = slice_video(args.video, args.out, args.fps, args.contact_sheet, max_frames=args.max_frames)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    print(f"Extracted {len(frames)} pose frames to {args.out.resolve()}")
    if args.contact_sheet and frames:
        print(f"Contact sheet written to {(args.out / 'contact_sheet.png').resolve()}")


if __name__ == "__main__":
    main()
