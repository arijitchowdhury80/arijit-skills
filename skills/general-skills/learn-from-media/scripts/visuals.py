"""Collect timestamped scene changes and regular sample frames, with optional local OCR."""
from functools import lru_cache
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import video


VIDEO_TYPE = "video"
BASELINE_SECONDS = 5
SCENE_THRESHOLD = 0.24
FRAME_TIME = re.compile(r"\bn:\s*\d+\s+pts:\s*-?\d+\s+pts_time:\s*([\d.eE+-]+)")


@lru_cache(maxsize=1)
def ocr_binary():
    if sys.platform != "darwin" or not shutil.which("swiftc"):
        return None
    source = Path(__file__).with_name("vision_ocr.swift")
    fingerprint = video.fingerprint(source)["sha256"][:16]
    cache = Path.home() / "Library/Caches/learn-from-media"
    cache.mkdir(parents=True, exist_ok=True)
    binary = cache / f"vision-ocr-{fingerprint}"
    if not binary.exists():
        with tempfile.TemporaryDirectory(dir=cache) as temp:
            built = Path(temp) / "vision-ocr"
            video.run(["swiftc", "-O", source, "-o", built], timeout=120)
            built.replace(binary)
    return binary


def recognize(frames, requested):
    if not requested:
        return {}, "disabled"
    try:
        binary = ocr_binary()
        if binary is None:
            return {}, "unavailable"
        results = {}
        for index in range(0, len(frames), 32):
            output = video.run([binary, *frames[index:index + 32]], timeout=180)
            results.update(json.loads(output))
        return results, "with-errors" if any("error" in row for row in results.values()) else "captured"
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as error:
        return {}, f"failed: {error}"


def frames_present(folder, manifest):
    frames = manifest.get("frames", [])
    return bool(frames) and all(
        (folder / frame["file"]).is_file() and (folder / frame["file"]).stat().st_size > 0
        for frame in frames
    )


def collect_frames(folder, task, asset, requested_ocr, sample_seconds=None, baseline_seconds=BASELINE_SECONDS):
    offset = asset["offset"]
    start = max(task["start"], offset)
    end = min(task["end"], offset + asset["duration"])
    duration = end - start
    if duration <= 0:
        raise ValueError("No visual media in this window")
    output = folder / f"frames-{asset['sha256'][:12]}"
    if baseline_seconds != BASELINE_SECONDS:
        output = output.with_name(f"{output.name}-interval-{baseline_seconds:.3f}")
    if sample_seconds is not None:
        output = folder / "focus" / f"{start:012.3f}-{end:012.3f}-{sample_seconds:.3f}"
        output.parent.mkdir(parents=True, exist_ok=True)
    if (output / "visual.json").is_file():
        manifest = json.loads((output / "visual.json").read_text())
        if (manifest["source_sha256"], manifest["source_start"], manifest["source_end"]) != (
                asset["sha256"], start, end):
            raise ValueError("Visual checkpoint exists for a different source range")
        if frames_present(folder, manifest):
            return manifest
    interval = sample_seconds if sample_seconds is not None else baseline_seconds
    with tempfile.TemporaryDirectory(dir=folder) as temporary:
        staging = Path(temporary) / output.name
        staging.mkdir()
        filt = ("setpts=PTS-STARTPTS,"
                f"select='isnan(prev_selected_t)+gte(t-prev_selected_t,{interval})+gt(scene,{SCENE_THRESHOLD})',"
                "scale=w='min(1600,iw)':h=-2,showinfo")
        command = [
            "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "info", "-nostats",
            "-ss", str(start - offset), "-t", str(duration), "-i", asset["path"],
            "-map", "0:v:0", "-an", "-vf", filt, "-fps_mode", "vfr",
            "-q:v", "3", staging / "%05d.jpg",
        ]
        result = subprocess.run([str(value) for value in command], capture_output=True,
                                text=True, timeout=1800)
        if result.returncode:
            raise RuntimeError(f"FFmpeg frame extraction failed: {result.stderr[-1500:]}")
        frames = sorted(staging.glob("*.jpg"))
        times = [float(match) for match in FRAME_TIME.findall(result.stderr)]
        if not frames or len(frames) != len(times):
            raise ValueError(f"Frame timestamp count mismatch: {len(frames)} files, {len(times)} timestamps")
        ocr, ocr_status = recognize(frames, requested_ocr)
        manifest = {
            "status": "captured" if start <= task["start"] + 0.05 and end >= task["end"] - 0.05 else "partial",
            "source_sha256": asset["sha256"], "source_start": start, "source_end": end,
            "baseline_seconds": interval, "scene_threshold": SCENE_THRESHOLD,
            "ocr_status": ocr_status, "frames": [],
        }
        for index, (frame, pts) in enumerate(zip(frames, times), 1):
            manifest["frames"].append({
                "id": (f"{task['id']}-F{index:04d}" if sample_seconds is None
                       else f"{task['id']}-X{start:.3f}-{end:.3f}-{sample_seconds:.3f}-{index:04d}"),
                "file": str((output / frame.name).relative_to(folder)),
                "source_seconds": round(min(start + pts, end), 4), "ocr": ocr.get(frame.name),
            })
        video.save(staging / "visual.json", manifest)
        backup = Path(temporary) / "old-checkpoint"
        if output.exists():
            output.rename(backup)
        try:
            staging.replace(output)
        except OSError:
            if backup.exists():
                backup.rename(output)
            raise
    return manifest
