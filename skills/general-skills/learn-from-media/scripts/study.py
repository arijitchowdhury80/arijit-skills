"""Prepare, collect, and review bounded evidence windows for deep media study."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import fcntl
import json
import math
import subprocess
from pathlib import Path
import sys
import tempfile
import time
from types import SimpleNamespace

import media
import video


WINDOW_SECONDS = 600
SPEECH_PADDING_SECONDS = 6
KINDS = {
    "lesson", "tool", "library", "asset", "method", "step", "example",
    "rule", "exception", "claim", "animation", "visual-pattern", "reference",
}
CONFIDENCE = {"named", "observed", "verified", "inferred", "uncertain"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


@contextmanager
def lock(root, wait_seconds=0):
    deadline = time.monotonic() + wait_seconds
    with (root / ".lock").open("a") as handle:
        while True:
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError as error:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise ValueError(f"Another process is writing {root}; retry when the lock is released") from error
                time.sleep(min(0.2, remaining))
        yield


def windows(duration):
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Source duration must be positive and finite")
    return [(start, min(start + WINDOW_SECONDS, duration))
            for start in range(0, math.ceil(duration), WINDOW_SECONDS)]


def assign_records(records, ranges):
    groups = [[] for _ in ranges]
    for record in records:
        start = record["start"]
        if start is None or start < 0 or start > ranges[-1][1]:
            raise ValueError(f"Record {record['id']} has no usable source time")
        groups[min(int(start // WINDOW_SECONDS), len(groups) - 1)].append(record)
    return groups


def identity(path, offset):
    path = Path(path).expanduser().resolve(strict=True)
    info = video.probe(path)
    return {"path": str(path), "offset": offset, "mtime_ns": path.stat().st_mtime_ns,
            "size_bytes": info["size_bytes"], "duration": info["duration_seconds"],
            "streams": info["streams"], "sha256": video.fingerprint(path)["sha256"]}


def source_assets(args, root, state):
    links = [value for value in (args.youtube, getattr(args, "instagram", None)) if value]
    if len(links) > 1 or (args.from_job and links):
        raise ValueError("Choose one remote source or --from-job")
    state["media"] = identity(args.media, args.media_offset) if args.media else None
    if args.from_job:
        source_job = Path(args.from_job).expanduser().resolve(strict=True)
        source = read(source_job / "capture/source.json")
        if not args.transcript:
            args.transcript = next(iter(sorted((source_job / "evidence/raw").glob("supplied.*"))), None)
            if not args.transcript and source.get("transcript_method") == "youtube-transcript-api":
                candidate = source_job / "capture/api-transcript.json"
                args.transcript = candidate if candidate.exists() else None
            if not args.transcript and source.get("transcript_method"):
                method = source["transcript_method"]
                args.transcript = next(iter(sorted((source_job / "capture").glob(f"{method}.*.vtt"))), None)
    elif args.youtube:
        capture_args = SimpleNamespace(
            youtube=args.youtube, capture=root / "capture", language=args.language,
            transcript=args.transcript, media=args.media, download_media=False,
        )
        source = media.capture(capture_args)
        args.transcript = capture_args.transcript
    elif getattr(args, "instagram", None):
        source = {"kind": "instagram", "url": instagram_source(args.instagram)}
    else:
        source = {"kind": "local"}
    state["source"] = source
    duration = args.duration if args.duration is not None else source.get("duration")
    if duration is None and state["media"]:
        duration = state["media"]["duration"] + args.media_offset
    if args.transcript:
        path = Path(args.transcript).expanduser().resolve(strict=True)
        records, _, _ = video.parse_transcript(path)
        if path.suffix.lower() == ".vtt":
            import html
            import re
            for record in records:
                raw = record["text"]
                normalized = html.unescape(re.sub(r"<[^>]+>", "", raw)).strip()
                if normalized != raw:
                    record["caption_original"] = raw
                    record["text"] = normalized
        if not records:
            raise ValueError("The supplied caption file has no usable records")
        last = max(record["end"] or record["start"] or 0 for record in records)
        if not duration:
            raise ValueError("Supply actual source duration with --duration when media or metadata is unavailable")
        # Some caption endpoints round presentation times beyond the video end.
        adjustments = []
        for record in records:
            end = record["end"]
            if (end is not None and duration < end <= duration + 2
                    and record["start"] is not None and record["start"] <= duration):
                adjustments.append({"id": record["id"], "original_end": end, "study_end": duration})
                record["end"] = duration
        video.validate_records(records, duration, offset=0)
        video.save(root / "caption-adjustments.json", adjustments)
        state["transcript"] = {"method": source.get("transcript_method", "supplied"),
                               "source": video.fingerprint(path), "records": len(records),
                               "last_caption_end": last}
    else:
        records = []
    if duration is None:
        raise ValueError("Supply media or a source duration")
    if not records and not state["media"] and source.get("kind") != "youtube":
        raise ValueError("Transcript unavailable. Supply a local recording or caption file.")
    windows(duration)  # Check the bounds before deriving a plan.
    state["duration"] = duration
    return records


def prepare(args):
    root = Path(args.out).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=False)
    state = {"schema": 1, "status": "preparing", "model": args.model,
             "language": args.language, "window_seconds": WINDOW_SECONDS,
             "speech": "pending", "media": None, "transcript": None}
    video.save(root / "study.json", state)
    try:
        records = source_assets(args, root, state)
        ranges = windows(state["duration"])
        groups = assign_records(records, ranges)
        source_mentions = state["source"].get("links", [])
        video.save(root / "source-links.json", source_mentions)
        for index, ((start, end), group) in enumerate(zip(ranges, groups), 1):
            folder = root / "windows" / f"{index:04d}"
            folder.mkdir(parents=True)
            chapters = [chapter for chapter in (state["source"].get("chapters") or [])
                        if chapter.get("start_time", 0) < end and chapter.get("end_time", end) > start]
            task = {"id": folder.name, "start": start, "end": end, "chapters": chapters}
            if state["transcript"]:
                video.save(folder / "speech.json", group)
                task["speech"] = {"status": "captured" if group else "no-caption-cues",
                                  "records": len(group), "method": state["transcript"]["method"]}
            else:
                task["speech"] = {"status": "pending", "records": 0}
            task["visual"] = {"status": "pending", "frames": []}
            video.save(folder / "window.json", task)
        state.update(status="prepared", windows=len(ranges))
    except Exception as error:
        state.update(status="failed", error=str(error))
        raise
    finally:
        video.save(root / "study.json", state)
    return status(root)


def attach(args):
    root = Path(args.study).resolve(strict=True)
    from visuals import VIDEO_TYPE

    with lock(root):
        state = read(root / "study.json")
        if state["status"] != "prepared":
            raise ValueError("Only a prepared study accepts media")
        if not math.isfinite(args.offset) or args.offset < 0:
            raise ValueError("Media offset must be finite and nonnegative")
        asset = identity(args.media, args.offset)
        if asset["offset"] >= state["duration"]:
            raise ValueError("Media starts after the study ends")
        covered = min(asset["offset"] + asset["duration"], state["duration"])
        if covered <= asset["offset"]:
            raise ValueError("Media has no overlap with this timeline")
        assets = state.get("additional_media", [])
        if any(old["sha256"] == asset["sha256"] and old["offset"] == asset["offset"]
               for old in [*assets, *([state["media"]] if state["media"] else [])]):
            return status(root)
        if not any(stream["codec_type"] == VIDEO_TYPE for stream in asset["streams"]):
            raise ValueError("Attachment requires a video stream")
        state["additional_media"] = [*assets, asset]
        video.save(root / "study.json", state)
    return status(root)


def media_for(state, task, kind):
    candidates = []
    primary = [state["media"]] if state.get("media") else []
    fetched = [task["acquired_media"]] if task.get("acquired_media") else []
    for asset in primary + state.get("additional_media", []) + fetched:
        if not any(stream["codec_type"] == kind for stream in asset["streams"]):
            continue
        overlap = min(task["end"], asset["offset"] + asset["duration"]) - max(task["start"], asset["offset"])
        if overlap > 0:
            resolution = max((stream.get("width", 0) * stream.get("height", 0)
                              for stream in asset["streams"] if stream["codec_type"] == kind), default=0)
            candidates.append((overlap, resolution, asset))
    if not candidates:
        return None
    return max(candidates, key=lambda candidate: (candidate[0], candidate[1]))[2]


def download_window(folder, task, state, high_resolution):
    source = state["source"]
    if source.get("kind") != "youtube":
        raise ValueError("Window fetching requires a YouTube study")
    key = media.youtube_id(source["url"])
    url = f"https://www.youtube.com/watch?v={key}"
    folder = folder / "source-media"
    folder.mkdir(exist_ok=True)
    checkpoint = folder / ("source-media-hd.json" if high_resolution else "source-media.json")
    if checkpoint.exists():
        asset = read(checkpoint)
        ensure_media_unchanged(asset)
        return asset
    start, end = max(0, task["start"] - 2), min(state["duration"], task["end"] + 2)
    progressive = "b[height<=720][ext=mp4]"
    separate = "bv*[height<=720][vcodec^=avc1]+ba[ext=m4a]"
    formats = f"{separate}/{progressive}" if high_resolution else f"{progressive}/{separate}"
    filename = "window-hd" if high_resolution else "window-progressive"
    command = [
        sys.executable, "-m", "yt_dlp", "--ignore-config", "--no-plugin-dirs",
        "--no-playlist", "--js-runtimes", "node", "--socket-timeout", "20",
        "--retries", "1", "--no-progress", "--download-sections", f"*{start}-{end}",
        "--force-keyframes-at-cuts", "--merge-output-format", "mp4",
        "--downloader-args", "ffmpeg_o:-preset ultrafast",
        "-f", formats,
        "--print", "after_move:filepath", "-o", str(folder / (filename + ".%(ext)s")),
        "--", url,
    ]
    result = video.run(command, timeout=1800)
    filenames = [Path(line).resolve() for line in result.splitlines()
                 if Path(line).is_file() and Path(line).resolve().parent == folder]
    if len(filenames) != 1:
        raise ValueError("Expected one completed YouTube media window")
    asset = identity(filenames[0], start)
    if abs(asset["duration"] - (end - start)) > 1.0:
        raise ValueError("Downloaded excerpt duration does not match the requested range")
    asset["source_url"] = url
    asset["requested_end"] = end
    asset["quality"] = "hd-preferred" if high_resolution else "progressive-preferred"
    video.save(checkpoint, asset)
    return asset


def ensure_media_unchanged(asset):
    stat = Path(asset["path"]).stat()
    if stat.st_mtime_ns != asset["mtime_ns"] or stat.st_size != asset["size_bytes"]:
        raise ValueError(f"Source changed since it was attached: {asset['path']}")


def collect_speech(state, folder, task, models, *, cross_check=False):
    asset = media_for(state, task, "audio")
    if not asset:
        return {"status": "unavailable", "records": 0, "reason": "No audio covers this window"}
    ensure_media_unchanged(asset)
    if state["model"] not in models:
        from faster_whisper import WhisperModel
        models[state["model"]] = WhisperModel(state["model"], device="cpu", compute_type="int8")
    offset = asset["offset"]
    start = max(0, task["start"] - offset - SPEECH_PADDING_SECONDS)
    end = min(asset["duration"], task["end"] - offset + SPEECH_PADDING_SECONDS)
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        records, info = video.asr(asset["path"], Path(temp), state["model"], start, end,
                                  state["language"], engine=models[state["model"]])
    kept = []
    for item in records:
        item["start"] += offset
        item["end"] += offset
        midpoint = (item["start"] + item["end"]) / 2
        owned = task["start"] <= midpoint < task["end"]
        overlaps = min(item["end"], task["end"]) - max(item["start"], task["start"]) > 0.1
        if owned or overlaps:
            prefix = "A" if cross_check else "R"
            item["id"] = f"{task['id']}-{prefix}{len(kept) + 1:04d}"
            if not owned:
                item["boundary_context"] = True
            kept.append(item)
    video.save(folder / ("speech-check.json" if cross_check else "speech.json"), kept)
    return {"status": "captured" if kept else "no-speech-detected", "records": len(kept),
            "method": info["method"], "language": info["language"], "padding_seconds": SPEECH_PADDING_SECONDS,
            "source_sha256": asset["sha256"],
            "covered_start": max(task["start"], offset),
            "covered_end": min(task["end"], asset["duration"] + offset)}


def selected(root, requested=None):
    folders = sorted((root / "windows").glob("[0-9]*"))
    if not requested:
        return folders
    chosen = set()
    for item in requested.split(","):
        ends = [int(number) for number in item.split("-", 1)]
        start, end = ends[0], ends[-1]
        if start < 1 or end < start or end > len(folders):
            raise ValueError(f"Window selection outside 1 to {len(folders)}")
        chosen.update(range(start, end + 1))
    return [folder for index, folder in enumerate(folders, 1) if index in chosen]


def collect(args):
    root = Path(args.study).resolve(strict=True)
    from visuals import BASELINE_SECONDS, collect_frames, frames_present

    errors = []
    fail_fast = getattr(args, "fail_fast", True)
    with lock(root, getattr(args, "lock_seconds", 0)):
        state = read(root / "study.json")
        if state["status"] != "prepared":
            raise ValueError("Study preparation did not complete")
        models = {}
        worked = 0
        for folder in selected(root, args.windows):
            path = folder / "window.json"
            task = read(path)
            audio = media_for(state, task, "audio")
            def improved_audio(prior):
                return bool(audio and prior.get("source_sha256")
                            and audio["sha256"] != prior["source_sha256"]
                            and (prior.get("covered_start", task["start"]) > task["start"] + 0.1
                                 or prior.get("covered_end", task["end"]) < task["end"] - 0.1))
            speech = task["speech"]
            speech_check = task.get("speech_check", {})
            run_speech = args.track in {"speech", "both"} and (
                speech["status"] in {"pending", "failed", "unavailable"} or improved_audio(speech))
            run_speech_check = getattr(args, "verify_speech", False) and not run_speech and (
                speech["status"] in {"captured", "no-caption-cues"}
                and speech.get("method") != "faster-whisper"
                and (speech_check.get("status") not in {"captured", "no-speech-detected"}
                     or improved_audio(speech_check))
            )
            asset = media_for(state, task, "video")
            upgrade = getattr(args, "high_resolution", False) and (
                task.get("acquired_media", {}).get("quality") != "hd-preferred")
            if args.fetch_video:
                partial = not asset or (asset["offset"] > task["start"] + 0.05
                                        or asset["offset"] + asset["duration"] < task["end"] - 0.05)
            else:
                partial = False
            visual = task["visual"]
            visual_lost = visual["status"] in {"captured", "partial"} and not frames_present(folder, visual)
            requested_interval = getattr(args, "visual_interval", None)
            current_interval = visual.get("baseline_seconds", BASELINE_SECONDS)
            interval_changed = requested_interval is not None and current_interval != requested_interval
            run_visual = args.track in {"vision", "both"} and (
                visual["status"] in {"pending", "failed", "unavailable"}
                or visual_lost
                or interval_changed
                or upgrade
                or (visual["status"] == "partial" and
                    (partial or (asset and visual.get("source_sha256") != asset["sha256"])))
            )
            if not (run_speech or run_speech_check or run_visual):
                continue
            if args.limit is not None and worked >= args.limit:
                break
            worked += 1
            review_path = folder / "review.json"
            if review_path.exists():
                review = read(review_path)
                if not review["gaps"] and not (visual_lost or interval_changed):
                    continue
                # Retain prior review when adding evidence. It must be checked
                # against the updated evidence before it counts again.
            if args.fetch_video and (partial or upgrade) and (run_speech or run_speech_check or run_visual):
                try:
                    task["acquired_media"] = download_window(folder, task, state, args.high_resolution)
                    asset = media_for(state, task, "video")
                    task.pop("fetch_error", None)
                    video.save(path, task)
                except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as error:
                    task["fetch_error"] = str(error)
                    video.save(path, task)
                    if fail_fast:
                        raise
                    errors.append({"window": task["id"], "stage": "fetch", "error": str(error)})
                    continue
            if review_path.exists():
                history = folder / "review-history"
                history.mkdir(exist_ok=True)
                review_path.rename(history / f"{len(list(history.glob('*.json'))) + 1:04d}.json")
            for stage, enabled in (("speech", run_speech), ("speech_check", run_speech_check),
                                   ("visual", run_visual)):
                if not enabled:
                    continue
                try:
                    if stage in {"speech", "speech_check"}:
                        if stage == "speech":
                            task[stage] = collect_speech(state, folder, task, models)
                        else:
                            task[stage] = collect_speech(state, folder, task, models, cross_check=True)
                    elif asset:
                        ensure_media_unchanged(asset)
                        task["visual"] = collect_frames(
                            folder, task, asset, args.ocr,
                            baseline_seconds=requested_interval or current_interval,
                        )
                    else:
                        task["visual"] = {"status": "unavailable", "frames": [],
                                          "reason": "No video covers this window"}
                except Exception as error:
                    task[stage] = {"status": "failed", "error": str(error)}
                    video.save(path, task)
                    if fail_fast:
                        raise
                    errors.append({"window": task["id"], "stage": stage, "error": str(error)})
                video.save(path, task)
    return {**status(root), "collection_errors": errors}


def focus(args):
    from visuals import collect_frames

    root = Path(args.study).resolve(strict=True)
    if not args.start < args.end <= args.start + 60:
        raise ValueError("Focus range must be longer than zero and at most 60 seconds")
    with lock(root):
        (folder,) = selected(root, str(args.window))
        path = folder / "window.json"
        task = read(path)
        state = read(root / "study.json")
        if not task["start"] <= args.start < args.end <= task["end"]:
            raise ValueError("Focus range must remain inside the selected window")
        selection = {**task, "start": args.start, "end": args.end}
        asset = media_for(state, selection, "video")
        if not asset:
            raise ValueError("No video covers the selected focus range")
        ensure_media_unchanged(asset)
        result = collect_frames(folder, selection, asset, args.ocr, sample_seconds=1 / args.fps)
        if result["status"] != "captured":
            raise ValueError("Available media covers only part of the focus range")
        if not any(entry["frames"][0]["id"] == result["frames"][0]["id"]
                   for entry in task.get("focus", [])):
            task.setdefault("focus", []).append(result)
            video.save(path, task)
        return result


def detail(args):
    from visuals import recognize

    root = Path(args.study).resolve(strict=True)
    with lock(root):
        (folder,) = selected(root, str(args.window))
        task = read(folder / "window.json")
        state = read(root / "study.json")
        if not task["start"] <= args.at < task["end"]:
            raise ValueError("Detail timestamp must remain inside the selected window.")
        selection = {**task, "start": args.at, "end": min(task["end"], args.at + .01)}
        asset = media_for(state, selection, "video")
        if asset is None:
            raise ValueError("No video covers the detail timestamp.")
        ensure_media_unchanged(asset)
        stream = next(stream for stream in asset["streams"] if stream["codec_type"] == "video")
        x, y, width, height = args.region
        if not (x >= 0 and y >= 0 and width > 0 and height > 0
                and x + width <= stream["width"] and y + height <= stream["height"]):
            raise ValueError("Crop coordinates must lie inside the source frame.")
        if width * height > 65536:
            raise ValueError("Detail OCR expects a small region of at most 65,536 source pixels.")
        output = folder / "details" / f"{args.at:.3f}-{x}-{y}-{width}-{height}"
        output.mkdir(parents=True, exist_ok=True)
        crops = []
        with tempfile.TemporaryDirectory(dir=output) as temporary:
            staged = Path(temporary)
            original = staged / "source-frame.png"
            video.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", args.at - asset["offset"],
                       "-i", asset["path"], "-map", "0:v:0", "-frames:v", "1", original], timeout=30)
            for name, filters in (("lanczos", ""), ("inverted", ",format=gray,negate"),
                                  ("contrast", ",format=gray,eq=contrast=1.4")):
                capture = staged / f"{name}.png"
                video.run(["ffmpeg", "-nostdin", "-v", "error", "-i", original,
                           "-vf", f"crop={width}:{height}:{x}:{y},scale=iw*8:ih*8:flags=lanczos{filters}",
                           "-frames:v", "1", capture], timeout=30)
                crops.append(capture)
            observations, status = recognize(crops, requested=True)
            for file in (original, *crops):
                file.replace(output / file.name)
        readings = [{"file": path.name, "observations": observations.get(path.name, {}).get("observations", [])}
                    for path in crops]
        result = {"status": "requires-visual-review", "ocr_status": status, "source_sha256": asset["sha256"],
                   "requested_seconds": args.at, "region": args.region, "source_frame": original.name, "readings": readings}
        manifest = output / "detail.json"
        video.save(manifest, result)
        return {**result, "path": str(manifest)}


def validate_review(task, review, ids):
    for key in ("speech_reviewed", "visual_reviewed"):
        if type(review.get(key)) is not bool:
            raise ValueError(f"{key} must be true or false")
    items, gaps = review.get("items"), review.get("gaps")
    if not isinstance(items, list) or not isinstance(gaps, list):
        raise ValueError("Review requires items and gaps arrays")
    if any(not isinstance(gap, str) or not gap.strip() for gap in gaps):
        raise ValueError("Each gap must explain an uncovered detail or range")
    if (not review["speech_reviewed"] or not review["visual_reviewed"]) and not gaps:
        raise ValueError("Describe each unreviewed evidence track as a gap")
    visual_status = task["visual"]["status"]
    speech_status = task["speech"]["status"]
    if review["visual_reviewed"] and visual_status not in {"captured", "partial"}:
        raise ValueError("Visual review requires actual source visuals")
    if review["speech_reviewed"] and speech_status not in {"captured", "no-caption-cues", "no-speech-detected"}:
        raise ValueError("Speech review requires a completed speech evidence pass")
    if visual_status == "partial" and review["visual_reviewed"] and not gaps:
        raise ValueError("Declare the visual range left uncovered")
    for item in items:
        if not isinstance(item, dict) or item.get("kind") not in KINDS or item.get("confidence") not in CONFIDENCE:
            raise ValueError("Review item has an unrecognized kind or confidence")
        if any(not isinstance(item.get(key), str) or not item[key].strip() for key in ("name", "detail")):
            raise ValueError("Review items require a name and detail")
        start, end = item.get("start"), item.get("end")
        if not isinstance(start, (int, float)) or not isinstance(end, (int, float)):
            raise ValueError("Item start/end must be seconds")
        if not task["start"] <= start <= end <= task["end"]:
            raise ValueError("Item time falls outside the reviewed window")
        evidence = item.get("evidence")
        if not isinstance(evidence, list) or not evidence or any(
                not isinstance(ref, str) or ref not in ids for ref in evidence):
            raise ValueError("Each item needs valid window evidence IDs")


def record_review(args):
    root = Path(args.study).resolve(strict=True)
    with lock(root):
        (folder,) = selected(root, str(args.window))
        task = read(folder / "window.json")
        speech = folder / "speech.json"
        check = folder / "speech-check.json"
        record_ids = {item["id"] for track in (speech, check) if track.exists()
                      for item in read(track)}
        visual_ids = {item["id"] for track in [task["visual"], *task.get("focus", [])]
                      for item in track.get("frames", [])}
        review = read(Path(args.input))
        validate_review(task, review, record_ids | visual_ids)
        video.save(folder / "review.json", review)
    return status(root)


def status(root):
    from visuals import frames_present

    state = read(root / "study.json")
    tasks = []
    for folder in selected(root):
        task = read(folder / "window.json")
        review = read(folder / "review.json") if (folder / "review.json").exists() else None
        speech_status = task["speech"]["status"]
        if (task["speech"].get("covered_end", task["end"]) < task["end"] - 0.1
                or task["speech"].get("covered_start", task["start"]) > task["start"] + 0.1):
            speech_status = "partial"
        visual_status = task["visual"]["status"]
        if visual_status in {"captured", "partial"} and not frames_present(folder, task["visual"]):
            visual_status = "missing-evidence"
        tasks.append({
            "id": task["id"], "start": task["start"], "end": task["end"],
            "speech": speech_status, "records": task["speech"].get("records", 0),
            "speech_check": task.get("speech_check"),
            "visual": visual_status, "frames": len(task["visual"].get("frames", [])),
            "fetch_failed": bool(task.get("fetch_error")),
            "review": "pending" if review is None or visual_status == "missing-evidence" else (
                "reviewed-with-gaps" if (review["gaps"] or not review["speech_reviewed"]
                                         or not review["visual_reviewed"]) else "reviewed"),
        })
    source = state.get("source") or {}
    summary = {
        "source": {key: source[key] for key in ("kind", "url", "title", "video_id") if key in source},
        "chapters": len(source.get("chapters") or []), "duration": state.get("duration"), "state": state["status"],
        "windows": len(tasks), "speech_records": sum(item["records"] for item in tasks),
        "speech_checkpointed": sum(task["speech"] in {"captured", "no-caption-cues", "no-speech-detected"} for task in tasks),
        "speech_checkpoints_with_second_pass": sum(
            (task["speech_check"] or {}).get("status") in {"captured", "no-speech-detected"} for task in tasks
        ),
        "visual_checkpointed": sum(task["visual"] == "captured" for task in tasks),
        "partial_visual_windows": sum(task["visual"] == "partial" for task in tasks),
        "fetch_failures": sum(task["fetch_failed"] for task in tasks),
        "reviewed_windows": sum(task["review"] == "reviewed" for task in tasks),
        "windows_reviewed_with_gaps": sum(task["review"] == "reviewed-with-gaps" for task in tasks),
    }
    video.save(root / "coverage.json", {"summary": summary, "windows": tasks})
    return summary


def inventory(args):
    root = Path(args.study).resolve(strict=True)
    items = []
    for folder in selected(root):
        if (folder / "review.json").exists():
            items.extend({"window": folder.name, **item} for item in read(folder / "review.json")["items"])
    return {"coverage": status(root), "items": items}


def instagram_source(url):
    from urllib.parse import urlparse
    import re

    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or parsed.hostname not in {
            "instagram.com", "www.instagram.com", "m.instagram.com"}:
        raise ValueError("Supply an Instagram Reel or post URL")
    match = re.fullmatch(r"/(reel|reels|p|tv)/([A-Za-z0-9_-]+)/?", parsed.path)
    if match is None:
        raise ValueError("Supply an individual Instagram Reel or post URL")
    route = "reel" if match[1] == "reels" else match[1]
    return f"https://www.instagram.com/{route}/{match[2]}/"


def main(argv):
    parser = argparse.ArgumentParser(prog="media.py study", description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    command = commands.add_parser("prepare")
    for name in ("youtube", "instagram", "media", "transcript", "from-job", "language"):
        command.add_argument(f"--{name}")
    command.add_argument("--out", required=True)
    command.add_argument("--duration", type=video.sec)
    command.add_argument("--media-offset", type=video.sec, default=0)
    command.add_argument("--model", default="base")
    command.set_defaults(handler=prepare)
    for name, handler in (("collect", collect), ("attach", attach), ("review", record_review),
                          ("status", lambda args: status(Path(args.study).resolve(strict=True))),
                          ("inventory", inventory), ("focus", focus)):
        command = commands.add_parser(name)
        command.add_argument("--study", required=True)
        command.set_defaults(handler=handler)
        if name == "collect":
            command.add_argument("--windows", help="1-based ranges, for example 1-3,7")
            command.add_argument("--limit", type=int)
            command.add_argument("--fail-fast", action="store_true", help="Stop on the first collection error")
            command.add_argument("--visual-interval", type=float,
                                 help="Override periodic visual sampling interval (0.25 to 5 seconds)")
            command.add_argument("--lock-seconds", type=video.sec, default=5,
                                 help="Wait this long for another writer before returning a retryable error")
            command.add_argument("--track", choices=["both", "speech", "vision"], default="both")
            command.add_argument("--no-ocr", action="store_false", dest="ocr")
            command.add_argument("--verify-speech", action="store_true",
                                 help="Transcribe available audio separately for comparison with captions")
            command.add_argument("--fetch-video", action="store_true",
                                 help="Fetch only requested YouTube ranges when media rights allow")
            command.add_argument("--high-resolution", action="store_true",
                                 help="Prefer separate HD picture/audio streams for small on-screen labels")
        elif name == "attach":
            command.add_argument("--media", required=True)
            command.add_argument("--offset", required=True, type=video.sec)
        elif name == "focus":
            command.add_argument("--window", required=True, type=int)
            command.add_argument("--start", required=True, type=video.sec)
            command.add_argument("--end", required=True, type=video.sec)
            command.add_argument("--fps", type=int, choices=range(1, 13), default=4)
            command.add_argument("--no-ocr", action="store_false", dest="ocr")
        elif name == "review":
            command.add_argument("--window", required=True, type=int)
            command.add_argument("--input", required=True)
    command = commands.add_parser("detail", help="Capture an enlarged source crop and comparable OCR readings")
    command.add_argument("--study", required=True)
    command.add_argument("--window", required=True, type=int)
    command.add_argument("--at", required=True, type=video.sec)
    command.add_argument("--region", required=True, type=int, nargs=4, metavar=("X", "Y", "W", "H"))
    command.set_defaults(handler=detail)
    from delivery import DRAFT_MODEL, draft, export, grounded_draft

    command = commands.add_parser("draft", help="Make a local unreviewed draft")
    command.add_argument("--study", required=True)
    command.add_argument("--windows")
    command.add_argument("--draft-model", default=DRAFT_MODEL)
    mode = command.add_mutually_exclusive_group()
    mode.add_argument("--bounded", action="store_true",
                      help="Use structured output and preserve successful segments on batch failure")
    mode.add_argument("--grounded", action="store_true",
                      help="Build separate, evidence-only caption and screen draft statements")
    command.add_argument("--focus-range", type=video.sec, nargs=2, metavar=("START", "END"),
                         help="Select an existing captured focus for a grounded draft")

    command.add_argument("--caption-lookback", type=video.sec, default=6,
                         help="Seconds of preceding captions for a grounded focus range")

    def run_draft(args):
        root = Path(args.study).resolve(strict=True)
        if args.grounded:
            if args.caption_lookback > 60:
                raise ValueError("--caption-lookback must be at most 60 seconds.")
            return grounded_draft(root, args.windows, tuple(args.focus_range) if args.focus_range else None,
                                  caption_lookback=args.caption_lookback)
        if args.focus_range is not None or args.caption_lookback != 6:
            raise ValueError("--focus-range and --caption-lookback require --grounded.")
        return draft(root, args.windows, args.draft_model, bounded=args.bounded)

    command.set_defaults(handler=run_draft)
    command = commands.add_parser("export", help="Build Markdown from recorded reviews")
    command.add_argument("--study", required=True)
    command.add_argument("--allow-partial", action="store_true")
    command.set_defaults(handler=lambda args: export(Path(args.study).resolve(strict=True),
                                                      args.allow_partial))
    args = parser.parse_args(argv)
    try:
        if getattr(args, "limit", None) is not None and args.limit < 1:
            raise ValueError("--limit must be positive")
        interval = getattr(args, "visual_interval", None)
        if interval is not None and not 0.25 <= interval <= 5:
            raise ValueError("--visual-interval must be within 0.25 to 5 seconds")
        if getattr(args, "high_resolution", False) and not args.fetch_video:
            raise ValueError("--high-resolution requires --fetch-video")
        result = args.handler(args)
    except (OSError, ValueError, RuntimeError, ImportError, subprocess.SubprocessError) as error:
        print(json.dumps({"status": "failed", "error": str(error)}), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return int(bool(result.get("collection_errors")))
