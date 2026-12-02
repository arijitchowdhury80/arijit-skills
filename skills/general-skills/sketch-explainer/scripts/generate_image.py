"""
Generate (or edit) a raster sketch-explainer image with Gemini or OpenAI image models.

Usage:
  python generate_image.py --prompt-file prompt.txt [--provider auto|gemini|openai]
      [--aspect 3:2] [--size 2K] [--ref approved.png --ref actor.png] [--out path.png] [--n 1]

  --ref     Reference images: an approved diagram or actor sheet to stay consistent with,
            or the image to edit. Repeatable.
  --aspect  1:1, 3:2, 2:3, 4:3, 3:4, 16:9, 9:16 (default 3:2).
  --size    1K, 2K or 4K (Gemini). OpenAI picks the closest supported size.

Keys come from the environment only: GEMINI_API_KEY, OPENAI_API_KEY. Never store keys in the skill.
Model ids change often. Override with SKETCH_GEMINI_MODELS / SKETCH_OPENAI_MODELS
(comma-separated, tried in order). The defaults were current in December 2026; check the
provider's model list if every model in the chain fails with "not found".

Writes <out> plus <out>.json (prompt, provider, model, refs, sha256) so a baseline can be
reproduced and audited later.
"""

import argparse
import base64
import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path

GEMINI_MODELS = os.environ.get(
    "SKETCH_GEMINI_MODELS", "gemini-nano-banana-2.1,gemini-3-pro-image,gemini-3.1-flash-image"
).split(",")
OPENAI_MODELS = os.environ.get("SKETCH_OPENAI_MODELS", "gpt-image-2.6,gpt-image-2.5,gpt-image-2").split(",")
OPENAI_SIZES = {"1:1": "1024x1024", "3:2": "1536x1024", "4:3": "1536x1024", "16:9": "1536x1024",
                "2:3": "1024x1536", "3:4": "1024x1536", "9:16": "1024x1536"}


def is_missing_model(err: Exception) -> bool:
    s = str(err).lower()
    return any(k in s for k in ("not found", "404", "does not exist", "unsupported model", "invalid model"))


def is_quota(err: Exception) -> bool:
    s = str(err)
    return "429" in s or "RESOURCE_EXHAUSTED" in s or "rate limit" in s.lower()


def mime_of(p: Path) -> str:
    return {"jpg": "image/jpeg", "jpeg": "image/jpeg", "webp": "image/webp"}.get(p.suffix[1:].lower(), "image/png")


def gemini(prompt, refs, aspect, size):
    try:
        from google import genai
        from google.genai import types
    except ImportError:
        raise RuntimeError("google-genai is not installed: pip install -U google-genai")
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    last = None
    for model in GEMINI_MODELS:
        model = model.strip()
        try:
            print(f"Trying Gemini model: {model}", file=sys.stderr)
            if hasattr(client, "interactions"):  # current Interactions API
                inp = [{"type": "text", "text": prompt}] + [
                    {"type": "image", "data": base64.b64encode(r.read_bytes()).decode(), "mime_type": mime_of(r)} for r in refs
                ]
                res = client.interactions.create(model=model, input=inp if refs else prompt,
                    response_format={"type": "image", "mime_type": "image/png", "aspect_ratio": aspect, "image_size": size})
                return model, base64.b64decode(res.output_image.data), "image/png"
            parts = [prompt] + [types.Part.from_bytes(data=r.read_bytes(), mime_type=mime_of(r)) for r in refs]
            res = client.models.generate_content(model=model, contents=parts, config=types.GenerateContentConfig(
                response_modalities=["IMAGE"], image_config=types.ImageConfig(aspect_ratio=aspect, image_size=size)))
            for part in res.candidates[0].content.parts:
                if part.inline_data is not None:
                    return model, part.inline_data.data, part.inline_data.mime_type
            raise RuntimeError("no image in response")
        except Exception as e:  # try the next model only for missing-model or quota errors
            last = e
            if is_missing_model(e) or is_quota(e):
                print(f"  {model}: {e}", file=sys.stderr)
                continue
            raise
    raise RuntimeError(f"All Gemini models failed. Last error: {last}")


def openai_img(prompt, refs, aspect, size):
    try:
        from openai import OpenAI
    except ImportError:
        raise RuntimeError("openai is not installed: pip install -U openai")
    client = OpenAI()
    last = None
    for model in OPENAI_MODELS:
        model = model.strip()
        try:
            print(f"Trying OpenAI model: {model}", file=sys.stderr)
            kw = dict(model=model, prompt=prompt, size=OPENAI_SIZES.get(aspect, "1536x1024"), quality="high")
            if refs:
                files = [open(r, "rb") for r in refs]
                res = client.images.edit(image=files, **kw)
            else:
                res = client.images.generate(**kw)
            return model, base64.b64decode(res.data[0].b64_json), "image/png"
        except Exception as e:
            last = e
            if is_missing_model(e) or is_quota(e):
                print(f"  {model}: {e}", file=sys.stderr)
                continue
            raise
    raise RuntimeError(f"All OpenAI models failed. Last error: {last}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt", nargs="?", help="prompt text (or use --prompt-file)")
    ap.add_argument("--prompt-file")
    ap.add_argument("--provider", default="auto", choices=["auto", "gemini", "openai"])
    ap.add_argument("--aspect", default="3:2")
    ap.add_argument("--size", default="2K", choices=["1K", "2K", "4K"])
    ap.add_argument("--ref", action="append", default=[])
    ap.add_argument("--out")
    ap.add_argument("--n", type=int, default=1, help="number of candidates to generate")
    a = ap.parse_args()

    prompt = Path(a.prompt_file).read_text() if a.prompt_file else a.prompt
    if not prompt:
        ap.error("give a prompt or --prompt-file")
    refs = [Path(r) for r in a.ref]
    for r in refs:
        if not r.exists():
            ap.error(f"reference not found: {r}")

    providers = [a.provider] if a.provider != "auto" else [
        p for p, k in (("gemini", "GEMINI_API_KEY"), ("openai", "OPENAI_API_KEY")) if os.environ.get(k)]
    if not providers:
        print("ERROR: set GEMINI_API_KEY or OPENAI_API_KEY in the environment (never in the skill folder).")
        print("Fallback: render the vector version with render_sketch.mjs, or hand the prompt to an illustrator.")
        sys.exit(1)

    out = Path(a.out or f"sketch_explainer_output/sketch_{datetime.now():%Y%m%d_%H%M%S}.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    for i in range(a.n):
        target = out if a.n == 1 else out.with_name(f"{out.stem}_{i + 1}{out.suffix}")
        err = None
        for p in providers:
            try:
                model, data, mime = (gemini if p == "gemini" else openai_img)(prompt, refs, a.aspect, a.size)
                ext = {"image/jpeg": ".jpg", "image/webp": ".webp"}.get(mime, ".png")
                target = target.with_suffix(ext)
                target.write_bytes(data)
                meta = {"file": str(target), "provider": p, "model": model, "aspect": a.aspect, "size": a.size,
                        "refs": [str(r) for r in refs], "sha256": hashlib.sha256(data).hexdigest(),
                        "created": datetime.now().isoformat(timespec="seconds"), "prompt": prompt}
                target.with_suffix(target.suffix + ".json").write_text(json.dumps(meta, indent=2))
                print(f"Image saved: {target}  ({p} / {model})")
                break
            except Exception as e:
                err = e
                print(f"{p} failed: {e}", file=sys.stderr)
        else:
            print(f"ERROR: no provider produced an image. Last error: {err}")
            sys.exit(1)


if __name__ == "__main__":
    main()
