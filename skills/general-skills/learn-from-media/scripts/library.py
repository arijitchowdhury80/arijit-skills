"""Catalog individual Instagram references, local media, and reviewed study findings."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from study import instagram_source, lock, read, selected
import video


MEDIA_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".mp3", ".m4a", ".wav"}


def feed(root, entry, url):
    folder = root / "media" / entry["id"]
    folder.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, "-m", "yt_dlp", "--ignore-config", "--no-plugin-dirs",
               "--no-playlist", "--socket-timeout", "20", "--retries", "1",
               "--max-downloads", "1", "--print", "after_move:filepath",
               "-o", str(folder / "%(id)s.%(ext)s"), "--", url]
    result = subprocess.run(command, capture_output=True, text=True, timeout=180)
    # yt-dlp can exit 101 when its one-download limit has been reached, even
    # after writing and reporting a complete media file via after_move.
    if result.returncode in {0, 101}:
        for line in result.stdout.splitlines()[::-1]:
            candidate = Path(line)
            if candidate.is_file() and candidate.resolve().is_relative_to(folder):
                video.probe(candidate)
                return video.fingerprint(candidate)
    message = next((line.strip() for line in reversed(result.stderr.splitlines()) if line.strip()), "")
    raise ValueError(f"No complete Instagram media file was returned (exit {result.returncode}). {message}")


def add(args):
    root = Path(args.catalog).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    if not (args.url or args.media or args.folder):
        raise ValueError("Supply an Instagram URL, local media, or an exported folder")
    if args.download and not args.url:
        raise ValueError("--download applies to individually supplied Instagram URLs")
    urls = [instagram_source(url) for url in args.url]
    paths = [Path(path).expanduser().resolve(strict=True) for path in args.media]
    for folder in args.folder:
        paths.extend(path for path in Path(folder).expanduser().resolve(strict=True).rglob("*")
                     if path.is_file() and path.suffix.lower() in MEDIA_EXTENSIONS)
    if not (urls or paths):
        raise ValueError("No supported media was found")
    with lock(root):
        catalog = load(root)
        result = []
        inputs = [(url, None) for url in urls] + [(None, video.fingerprint(path)) for path in paths]
        for url, asset in inputs:
            key = hashlib.sha256(url.encode()).hexdigest() if url else asset["sha256"]
            entry = catalog.setdefault(key, {"id": key, "platform": "instagram" if url else "local",
                                             "url": url, "media": None, "items": []})
            if asset:
                entry.update(media=asset, intake="local-media")
            elif entry["media"] is None:
                entry["intake"] = "reference-only"
                if args.download:
                    try:
                        entry.update(media=feed(root, entry, url), intake="downloaded")
                        entry.pop("error", None)
                    except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as error:
                        entry.update(intake="download-failed", error=str(error))
            video.save(root / "catalog.json", catalog)
            result.append({key: value for key, value in entry.items() if key != "items"})
    return {"entries": result, "total": len(catalog)}


def load(root):
    path = root / "catalog.json"
    return read(path) if path.exists() else {}


def sync(args):
    root = Path(args.catalog).resolve(strict=True)
    study_root = Path(args.study).resolve(strict=True)
    source = read(study_root / "study.json")
    with lock(root):
        catalog = load(root)
        matches = [entry for key, entry in catalog.items() if key.startswith(args.entry)]
        if len(matches) != 1:
            raise ValueError("Use a unique library entry ID")
        entry = matches[0]
        if entry["url"] and entry["url"] != source["source"].get("url"):
            raise ValueError("Study and library entry have different source URLs")
        if entry["media"] and (not source["media"] or entry["media"]["sha256"] != source["media"]["sha256"]):
            raise ValueError("Study and library entry have different media")
        items = []
        reviewed = 0
        for folder in selected(study_root):
            review_path = folder / "review.json"
            if not review_path.is_file():
                continue
            reviewed += 1
            task = read(folder / "window.json")
            frames = {frame["id"]: str(folder / frame["file"])
                      for track in [task["visual"], *task.get("focus", [])]
                      for frame in track.get("frames", [])}
            items.extend({"window": folder.name, **item,
                          "previews": [frames[ref] for ref in item["evidence"] if ref in frames]}
                         for item in read(review_path)["items"])
        if not reviewed:
            raise ValueError("Study has no reviewed windows to index")
        entry.update(study=str(study_root), items=items, reviewed_windows=reviewed)
        if entry["media"] is None and source["media"]:
            entry["media"] = {key: source["media"][key] for key in ("path", "size_bytes", "sha256")}
            entry["intake"] = "local-media-linked-to-reference"
            entry.pop("error", None)
        video.save(root / "catalog.json", catalog)
    return {"entry": entry["id"], "reviewed_windows": reviewed, "items": len(items)}


def register_asset(args):
    root = Path(args.catalog).resolve(strict=True)
    file = Path(args.file).expanduser().resolve(strict=True)
    asset = {**video.fingerprint(file), "rights": args.rights, "source": args.source}
    with lock(root):
        catalog = load(root)
        matches = [item for key, item in catalog.items() if key.startswith(args.entry)]
        if len(matches) != 1:
            raise ValueError("Use a unique library entry ID")
        entry = matches[0]
        assets = entry.setdefault("assets", [])
        if asset not in assets:
            assets.append(asset)
        video.save(root / "catalog.json", catalog)
    return {"entry": entry["id"], "asset": asset}


def search(args):
    records = load(Path(args.catalog).resolve(strict=True)).values()
    text = args.query.casefold()
    if not text:
        return list(records)
    return [entry for entry in records if text in json.dumps(entry, ensure_ascii=False).casefold()]


def main(argv):
    parser = argparse.ArgumentParser(prog="media.py library", description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for name, handler in (("add", add), ("sync", sync), ("asset", register_asset), ("search", search)):
        sub = commands.add_parser(name)
        sub.add_argument("--catalog", required=True)
        sub.set_defaults(handler=handler)
        if name == "add":
            for field in ("url", "media", "folder"):
                sub.add_argument(f"--{field}", action="append", default=[])
            sub.add_argument("--download", action="store_true")
        elif name == "sync":
            sub.add_argument("--study", required=True)
            sub.add_argument("--entry", required=True)
        elif name == "asset":
            sub.add_argument("--entry", required=True)
            sub.add_argument("--file", required=True)
            sub.add_argument("--rights", required=True, help="Document the source license or your permission")
            sub.add_argument("--source", required=True)
        else:
            sub.add_argument("query", nargs="?", default="")
    args = parser.parse_args(argv)
    try:
        result = args.handler(args)
    except (OSError, ValueError, RuntimeError) as error:
        print(json.dumps({"status": "failed", "error": str(error)}), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 1 if isinstance(result, dict) and any(
        entry["intake"] == "download-failed" for entry in result.get("entries", [])) else 0
