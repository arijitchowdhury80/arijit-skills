#!/usr/bin/env python3
"""One evidence workspace for a YouTube source, local media, or transcript."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import video


def youtube_id(url: str) -> str:
    parsed = urlparse(url)
    parts = parsed.path.strip("/").split("/")
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Supply an http or https YouTube video URL")
    if parsed.hostname == "youtu.be" and len(parts) == 1:
        candidate = parts[0]
    elif parsed.hostname in {"youtube.com", "www.youtube.com", "m.youtube.com"}:
        if parts == ["watch"]:
            candidate = parse_qs(parsed.query).get("v", [""])[0]
        elif len(parts) == 2 and parts[0] in {"shorts", "live", "embed"}:
            candidate = parts[1]
        else:
            candidate = ""
    else:
        candidate = ""
    if not re.fullmatch(r"[\w-]{11}", candidate, flags=re.ASCII):
        raise ValueError("Supply a single YouTube video URL")
    return candidate


def capture(args: argparse.Namespace) -> dict:
    key = youtube_id(args.youtube)
    url = f"https://www.youtube.com/watch?v={key}"
    args.capture.mkdir(exist_ok=True)
    base = [sys.executable, "-m", "yt_dlp", "--ignore-config", "--no-plugin-dirs",
            "--js-runtimes", "node", "--no-playlist", "--retries", "1",
            "--socket-timeout", "20", "--no-progress"]
    attempts = []
    source = {"kind": "youtube", "url": url, "video_id": key, "attempts": attempts}

    def fetch(stage: str, *options: str, timeout: int = 120) -> str | None:
        try:
            output = video.run([*base, *options, "--", url], timeout=timeout)
        except (RuntimeError, subprocess.TimeoutExpired) as error:
            attempts.append({"stage": stage, "error": str(error)})
            video.save(args.capture / "source.json", source)
            return None
        attempts.append({"stage": stage, "status": "command-completed"})
        video.save(args.capture / "source.json", source)
        return output

    metadata = fetch("metadata", "--dump-single-json", "--skip-download")
    if metadata:
        info = json.loads(metadata)
        source.update({key: info[key] for key in ("title", "duration", "chapters", "uploader") if key in info})
        links = re.findall(r'https?://[^\s<>"\[\]]+', info.get("description") or "")
        source["links"] = list(dict.fromkeys(link.rstrip(").,;") for link in links))
    video.save(args.capture / "source.json", source)

    if not args.transcript:
        lang = re.escape(args.language or "en") + r"(?:-.*)?"
        for method, flag in (("manual-captions", "--write-subs"),
                             ("automatic-captions", "--write-auto-subs")):
            fetch(method, "--skip-download", flag, "--sub-langs", lang, "--sub-format", "vtt",
                  "-o", str(args.capture / (method + ".%(ext)s")))
            captions = sorted(args.capture.glob(f"{method}.*.vtt"))
            if captions:
                transcript = captions[0]
                try:
                    records, _, _ = video.parse_transcript(transcript)
                except ValueError as error:
                    attempts.append({"stage": method, "error": str(error)})
                    continue
                if records:
                    args.transcript = transcript
                    source["transcript_method"] = method
                    break
        if not args.transcript:
            try:
                from youtube_transcript_api import YouTubeTranscriptApi

                rows = YouTubeTranscriptApi().fetch(key, languages=[args.language or "en"])
                records = [
                    {"start": row.start, "end": row.start + row.duration, "text": row.text}
                    for row in rows if row.text.strip()
                ]
                if not records:
                    raise ValueError("The transcript endpoint returned no text")
                transcript = args.capture / "api-transcript.json"
                video.save(transcript, records)
                args.transcript = transcript
                source["transcript_method"] = "youtube-transcript-api"
            except Exception as error:
                attempts.append({"stage": "youtube-transcript-api", "error": str(error)})
    if not args.media and args.download_media:
        fetch("media", "-f", "bv*+ba/b", "-o", str(args.capture / "media.%(ext)s"), timeout=1800)
        candidates = [p for p in args.capture.glob("media.*") if p.suffix in {".mp4", ".webm", ".mkv"}]
        if len(candidates) == 1:
            args.media = candidates[0]
        else:
            attempts.append({"stage": "media", "error": "Expected one complete video"})
    video.save(args.capture / "source.json", source)
    return source


def ingest(args: argparse.Namespace) -> int:
    root = Path(args.out).expanduser().resolve()
    for field in ("media", "transcript"):
        path = getattr(args, field)
        if path:
            path = Path(path).expanduser().resolve(strict=True)
            if not path.is_file():
                raise ValueError(f"--{field} requires a local file")
            setattr(args, field, path)
    if args.download_media and not args.youtube:
        raise ValueError("--download-media requires --youtube")
    if not (args.youtube or args.media or args.transcript):
        raise ValueError("Supply --youtube, --media, or --transcript")
    if args.youtube:
        youtube_id(args.youtube)
    root.mkdir(parents=True, exist_ok=False)
    args.capture = root / "capture"
    args.out = root / "evidence"
    status = {"requested_output": args.output, "status": "preparing-evidence",
              "media_download_requested": args.download_media}
    video.save(root / "job.json", status)
    try:
        if args.youtube:
            status["source"] = capture(args)
        if not (args.transcript or args.media):
            raise ValueError("No transcript available. Supply a transcript or a local recording.")
        video.ingest(args)
        status["status"] = "ready-for-extraction"
        manifest = json.loads((args.out / "manifest.json").read_text())
        streams = (manifest["media"] or {}).get("streams", [])
        status["media_available"] = bool(args.media)
        status["video_available"] = any(stream["codec_type"] == "video" for stream in streams)
        status["transcript_method"] = (status.get("source", {}).get("transcript_method")
                                       or manifest["transcription"]["method"])
        status["warnings"] = []
        if args.download_media and not args.media:
            status["warnings"].append("Video download failed. Frames and clips are unavailable.")
        if args.output == "clips" and not status["video_available"]:
            status["status"] = "incomplete"
            status["warnings"].append("Clip export requires a local video source.")
    except Exception as error:
        status.update(status="failed", error=str(error))
        raise
    finally:
        video.save(root / "job.json", status)
    return 0 if status["status"] == "ready-for-extraction" else 1


def main() -> int:
    if sys.argv[1:2] == ["study"]:
        import study
        return study.main(sys.argv[2:])
    if sys.argv[1:2] == ["library"]:
        import library
        return library.main(sys.argv[2:])
    if sys.argv[1:2] in (["doctor"], ["frames"], ["clip"]):
        return video.main()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["ingest"])
    parser.add_argument("--youtube")
    parser.add_argument("--media")
    parser.add_argument("--transcript")
    parser.add_argument("--download-media", action="store_true",
                        help="Acquire a local copy when the source permits downloading")
    parser.add_argument("--output", choices=["notes", "guide", "clips"], default="guide")
    parser.add_argument("--out", required=True, help="New directory for this source")
    parser.add_argument("--minutes", type=int, default=10)
    parser.add_argument("--offset", type=float, default=0)
    parser.add_argument("--model", default="base")
    parser.add_argument("--language")
    parser.add_argument("--asr-start", type=video.sec, default=0)
    parser.add_argument("--asr-end", type=video.sec)
    args = parser.parse_args()
    try:
        return ingest(args)
    except (OSError, ValueError, RuntimeError, ImportError, subprocess.SubprocessError) as error:
        print(json.dumps({"status": "failed", "error": str(error)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
