from __future__ import annotations

import json
import math
import signal
import sys
import time
from pathlib import Path
from typing import Iterable

import cv2
import numpy as np
import SpoutGL


APP_DIR = Path(__file__).resolve().parent
DEFAULT_CONFIG_NAME = "sender_config.json"

VIDEO_EXTENSIONS = [".mp4", ".mov", ".webm", ".mkv", ".avi", ".m4v", ".wmv"]
IMAGE_EXTENSIONS = [".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"]

DEFAULT_CONFIG = {
    "sender_name": "JejuToon_Dance",
    "target_width": 4320,
    "target_height": 1200,
    "scale_mode": "stretch",
    "fps_override": 0,
    "image_duration_seconds": 10,
    "image_fps": 30,
    "loop": True,
    "reload_folder_between_loops": True,
    "status_frame_when_empty": True,
    "video_folder": ".",
    "file_extensions": VIDEO_EXTENSIONS + IMAGE_EXTENSIONS,
    "image_extensions": IMAGE_EXTENSIONS,
}

running = True


def stop(_signum=None, _frame=None) -> None:
    global running
    running = False


def resolve_config_path(config_arg: str | None) -> Path:
    name = config_arg or DEFAULT_CONFIG_NAME
    path = Path(name)
    if not path.is_absolute():
        path = (APP_DIR / path).resolve()
    return path


def load_config(config_path: Path) -> dict:
    if not config_path.exists():
        print(f"[warn] Config not found, using defaults: {config_path}", flush=True)
        return DEFAULT_CONFIG.copy()
    with config_path.open("r", encoding="utf-8") as f:
        user_config = json.load(f)
    config = DEFAULT_CONFIG.copy()
    config.update(user_config)
    for key in ("file_extensions", "image_extensions"):
        config[key] = [
            ext.lower() if ext.startswith(".") else f".{ext.lower()}"
            for ext in config[key]
        ]
    return config


def media_dir(config: dict) -> Path:
    folder = str(config.get("media_folder") or config.get("video_folder", ".") or ".")
    path = Path(folder)
    if not path.is_absolute():
        path = (APP_DIR / path).resolve()
    return path


def find_media(config: dict) -> list[Path]:
    extensions = set(config["file_extensions"])
    folder = media_dir(config)
    if not folder.is_dir():
        return []
    return sorted(
        path
        for path in folder.iterdir()
        if path.is_file()
        and path.suffix.lower() in extensions
        and not path.name.startswith(".")
    )


def is_image(path: Path, config: dict) -> bool:
    return path.suffix.lower() in set(config.get("image_extensions", IMAGE_EXTENSIONS))


def fit_frame(frame: np.ndarray, width: int, height: int, mode: str) -> np.ndarray:
    src_h, src_w = frame.shape[:2]
    if src_w == width and src_h == height:
        return np.ascontiguousarray(frame)

    mode = mode.lower().strip()
    if mode == "stretch":
        return cv2.resize(frame, (width, height), interpolation=resize_interpolation(src_w, src_h, width, height))

    scale = max(width / src_w, height / src_h) if mode == "cover" else min(width / src_w, height / src_h)
    new_w = max(1, int(round(src_w * scale)))
    new_h = max(1, int(round(src_h * scale)))
    resized = cv2.resize(frame, (new_w, new_h), interpolation=resize_interpolation(src_w, src_h, new_w, new_h))

    if mode == "cover":
        x0 = max(0, (new_w - width) // 2)
        y0 = max(0, (new_h - height) // 2)
        return np.ascontiguousarray(resized[y0 : y0 + height, x0 : x0 + width])

    canvas = np.zeros((height, width, 3), dtype=np.uint8)
    x0 = (width - new_w) // 2
    y0 = (height - new_h) // 2
    canvas[y0 : y0 + new_h, x0 : x0 + new_w] = resized
    return canvas


def resize_interpolation(src_w: int, src_h: int, dst_w: int, dst_h: int) -> int:
    return cv2.INTER_AREA if dst_w * dst_h < src_w * src_h else cv2.INTER_LINEAR


def send_frame(sender: SpoutGL.SpoutSender, frame: np.ndarray, width: int, height: int) -> bool:
    frame = np.ascontiguousarray(frame)
    return bool(sender.sendImage(frame, width, height, SpoutGL.enums.GL_BGR_EXT, False, 0))


def make_status_frame(width: int, height: int, message: str) -> np.ndarray:
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = max(1.0, min(width / 1600.0, height / 450.0))
    thickness = max(2, int(round(scale * 2)))
    lines = ["Spout sender is running", message]
    line_height = int(46 * scale)
    y = height // 2 - line_height
    for line in lines:
        size = cv2.getTextSize(line, font, scale, thickness)[0]
        x = max(30, (width - size[0]) // 2)
        cv2.putText(frame, line, (x, y), font, scale, (220, 220, 220), thickness, cv2.LINE_AA)
        y += line_height + int(18 * scale)
    return frame


def playback_interval(cap: cv2.VideoCapture, config: dict) -> float:
    fps_override = float(config.get("fps_override", 0) or 0)
    fps = fps_override if fps_override > 0 else float(cap.get(cv2.CAP_PROP_FPS) or 0)
    if not math.isfinite(fps) or fps <= 1:
        fps = 30.0
    return 1.0 / fps


def image_interval(config: dict) -> float:
    fps = float(config.get("image_fps", 30) or 30)
    if not math.isfinite(fps) or fps <= 1:
        fps = 30.0
    return 1.0 / fps


def normalize_image_frame(frame: np.ndarray) -> np.ndarray:
    if frame.ndim == 2:
        return cv2.cvtColor(frame, cv2.COLOR_GRAY2BGR)
    if frame.ndim != 3:
        raise ValueError("Unsupported image dimensions")
    channels = frame.shape[2]
    if channels == 4:
        return cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
    if channels == 3:
        return frame
    if channels == 1:
        return cv2.cvtColor(frame[:, :, 0], cv2.COLOR_GRAY2BGR)
    raise ValueError(f"Unsupported image channel count: {channels}")


def image_duration(config: dict) -> float:
    duration = float(config.get("image_duration_seconds", 10) or 10)
    if not math.isfinite(duration) or duration <= 0:
        duration = 10.0
    return duration


def play_video(sender: SpoutGL.SpoutSender, path: Path, config: dict) -> None:
    width = int(config["target_width"])
    height = int(config["target_height"])
    mode = str(config.get("scale_mode", "stretch"))

    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        print(f"[skip] Cannot open: {path.name}", flush=True)
        return

    interval = playback_interval(cap, config)
    fps_label = "source fps" if not config.get("fps_override") else f"{config['fps_override']} fps"
    print(f"[play] {path.name} -> {width}x{height}, {mode}, {fps_label}", flush=True)

    next_frame_time = time.perf_counter()
    while running:
        ok, frame = cap.read()
        if not ok:
            break

        frame = fit_frame(frame, width, height, mode)
        if not send_frame(sender, frame, width, height):
            print("[warn] Spout sendImage returned false", flush=True)

        next_frame_time += interval
        delay = next_frame_time - time.perf_counter()
        if delay > 0:
            time.sleep(delay)
        elif delay < -1.0:
            next_frame_time = time.perf_counter()

    cap.release()


def show_image(sender: SpoutGL.SpoutSender, path: Path, config: dict) -> None:
    width = int(config["target_width"])
    height = int(config["target_height"])
    mode = str(config.get("scale_mode", "stretch"))

    frame = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if frame is None:
        print(f"[skip] Cannot open image: {path.name}", flush=True)
        return

    try:
        frame = normalize_image_frame(frame)
    except ValueError as exc:
        print(f"[skip] {path.name}: {exc}", flush=True)
        return

    frame = fit_frame(frame, width, height, mode)
    duration = image_duration(config)
    interval = image_interval(config)
    print(f"[show] {path.name} -> {width}x{height}, {mode}, {duration:g}s", flush=True)

    next_frame_time = time.perf_counter()
    end_time = next_frame_time + duration
    while running and time.perf_counter() < end_time:
        if not send_frame(sender, frame, width, height):
            print("[warn] Spout sendImage returned false", flush=True)

        next_frame_time += interval
        delay = next_frame_time - time.perf_counter()
        if delay > 0:
            time.sleep(delay)
        elif delay < -1.0:
            next_frame_time = time.perf_counter()


def play_media(sender: SpoutGL.SpoutSender, path: Path, config: dict) -> None:
    if is_image(path, config):
        show_image(sender, path, config)
        return
    play_video(sender, path, config)


def idle_until_media(sender: SpoutGL.SpoutSender, config: dict) -> None:
    width = int(config["target_width"])
    height = int(config["target_height"])
    status = bool(config.get("status_frame_when_empty", True))
    folder = media_dir(config)
    frame = make_status_frame(width, height, "Drop a video or image file into this folder") if status else np.zeros((height, width, 3), dtype=np.uint8)

    print(f"[wait] No media files found. Waiting in: {folder}", flush=True)
    while running and not find_media(config):
        send_frame(sender, frame, width, height)
        time.sleep(1.0 / 30.0)


def print_startup(config: dict, config_path: Path, media_files: Iterable[Path]) -> None:
    media_names = [path.name for path in media_files]
    print("MediaSync Spout Media Sender", flush=True)
    print(f"Config      : {config_path}", flush=True)
    print(f"Media folder: {media_dir(config)}", flush=True)
    print(f"Sender name : {config['sender_name']}", flush=True)
    print(f"Resolution  : {config['target_width']}x{config['target_height']}", flush=True)
    print(f"Scale mode  : {config.get('scale_mode', 'stretch')}", flush=True)
    print(f"Media files : {', '.join(media_names) if media_names else '(none)'}", flush=True)
    print("Press Ctrl+C to stop.", flush=True)


def parse_config_arg(argv: list[str]) -> str | None:
    for i, arg in enumerate(argv):
        if arg == "--config" and i + 1 < len(argv):
            return argv[i + 1]
        if arg.startswith("--config="):
            return arg.split("=", 1)[1]
    return None


def main() -> int:
    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)

    config_path = resolve_config_path(parse_config_arg(sys.argv[1:]))
    config = load_config(config_path)
    if "--self-test" in sys.argv:
        return self_test(config)

    sender = SpoutGL.SpoutSender()
    if not sender.createOpenGL():
        print("[error] Failed to create OpenGL context for Spout.", file=sys.stderr, flush=True)
        return 1

    sender.setSenderName(str(config["sender_name"]))
    media_files = find_media(config)
    print_startup(config, config_path, media_files)

    try:
        while running:
            media_files = find_media(config)
            if not media_files:
                idle_until_media(sender, config)
                continue

            for media_file in media_files:
                if not running:
                    break
                play_media(sender, media_file, config)

            if not config.get("loop", True):
                break
            if not config.get("reload_folder_between_loops", True):
                time.sleep(0.1)
    finally:
        sender.releaseSender()
        try:
            sender.closeOpenGL()
        except Exception:
            pass
        print("[stop] Sender closed.", flush=True)

    return 0


def self_test(config: dict) -> int:
    width = int(config["target_width"])
    height = int(config["target_height"])
    sender = SpoutGL.SpoutSender()
    if not sender.createOpenGL():
        print("[error] Failed to create OpenGL context for Spout.", file=sys.stderr, flush=True)
        return 1

    sender.setSenderName(str(config["sender_name"]))
    frame = make_status_frame(width, height, "Self-test frame")
    ok = send_frame(sender, frame, width, height)
    sender.releaseSender()
    try:
        sender.closeOpenGL()
    except Exception:
        pass
    print(f"[self-test] sendImage={ok}, sender={config['sender_name']}, resolution={width}x{height}", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
