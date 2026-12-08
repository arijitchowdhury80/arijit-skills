import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import study
import video


def sample(root):
    video.save(root / "study.json", {"status": "prepared", "source": {"kind": "local"}})
    for index in range(1, 3):
        folder = root / "windows" / f"{index:04d}"
        video.save(folder / "window.json", {
            "id": folder.name, "start": (index - 1) * 600, "end": index * 600,
            "speech": {"status": "pending", "records": 0},
            "visual": {"status": "pending", "frames": []},
        })


class DeliveryTests(unittest.TestCase):
    def test_collector_keeps_other_windows_after_failure(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            sample(root)
            args = argparse.Namespace(study=tmp, windows=None, track="speech",
                                      fetch_video=False, limit=None, fail_fast=False)
            with patch.object(study, "collect_speech", side_effect=[
                RuntimeError("simulated"), {"status": "no-speech-detected", "records": 0},
            ]):
                output = study.collect(args)
            self.assertEqual(output["collection_errors"][0]["window"], "0001")
            self.assertEqual(output["speech_checkpointed"], 1)

    def test_cross_window_speech_reaches_both_windows_with_context_marked(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            sample(root)
            asset = {"offset": 0, "duration": 1200, "path": root / "source.mp4", "sha256": "fixture"}
            with patch.object(study, "media_for", return_value=asset), \
                    patch.object(study, "ensure_media_unchanged"), \
                    patch.object(video, "asr", side_effect=[
                        ([{"start": 594, "end": 602, "text": "Finish the sentence."}],
                         {"language": "en", "method": "faster-whisper"}),
                        ([{"start": 594, "end": 602, "text": "Finish the sentence."},
                          {"start": 594, "end": 596, "text": "Only in the previous window."}],
                         {"language": "en", "method": "faster-whisper"}),
                    ]):
                for folder in study.selected(root):
                    task = study.read(folder / "window.json")
                    study.collect_speech({"model": "base", "language": None},
                                         folder, task, {"base": object()})
            earlier, later = [study.read(folder / "speech.json") for folder in study.selected(root)]
            self.assertNotIn("boundary_context", earlier[0])
            self.assertEqual(len(later), 1)
            self.assertTrue(later[0]["boundary_context"])
            self.assertEqual((later[0]["start"], later[0]["end"]), (594, 602))

    def test_export_requires_reviews_allows_explicit_partial(self):
        import delivery
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            sample(root)
            with self.assertRaisesRegex(ValueError, "requires reviewed"):
                delivery.export(root)
            result = delivery.export(root, allow_partial=True)
            self.assertFalse(result["coverage_complete"])
            self.assertIn("No reviewed findings", (root/"guide.md").read_text())

    def test_draft_resumes_after_failed_batch(self):
        import delivery
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            sample(root)
            folder = root / "windows/0001"
            task = study.read(folder / "window.json")
            task["end"] = 122
            task["speech"]["status"] = "captured"
            video.save(folder / "window.json", task)
            video.save(folder / "speech.json", [
                {"id": "first", "start": 1, "end": 2, "text": "First cue."},
                {"id": "second", "start": 121, "end": 122, "text": "Second cue."},
            ])
            first = {"items": [{"kind": "step", "name": "First cue",
                                "detail": "First finding", "evidence": ["first"]}]}
            second = {"items": [{"kind": "step", "name": "Second cue",
                                 "detail": "Second finding", "evidence": ["second"]}]}
            with patch.object(delivery, "request", side_effect=[first, ValueError("offline")]):
                failed = delivery.draft(root, "1", "fixture-model")
            self.assertEqual(len(failed["collection_errors"]), 1)
            self.assertTrue((folder / "draft-batches/000000.json").is_file())
            self.assertFalse((folder / "draft.json").exists())
            with patch.object(delivery, "request", return_value=second) as model:
                resumed = delivery.draft(root, "1", "fixture-model")
            self.assertEqual(model.call_count, 1)
            self.assertEqual(resumed["drafted"][0]["items"], 2)
            self.assertFalse((folder / "draft-error.json").exists())

    def test_bounded_draft_exports_successful_batches_and_records_failed_range(self):
        import delivery
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            sample(root)
            folder = root / "windows/0001"
            task = study.read(folder / "window.json")
            task["end"] = 250
            task["speech"]["status"] = "captured"
            video.save(folder / "window.json", task)
            video.save(folder / "speech.json", [
                {"id": key, "start": stamp, "end": stamp + 1, "text": key}
                for key, stamp in [("first", 1), ("middle", 121), ("last", 241)]
            ])
            def finding(key):
                return {"items": [{"kind": "step", "name": key, "detail": key, "evidence": [key]}]}
            with patch.object(delivery, "request_bounded",
                              side_effect=[finding("first"), ValueError("truncated"), finding("last")]):
                result = delivery.draft(root, "1", "fixture-model", bounded=True)
            self.assertEqual(len(result["collection_errors"]), 1)
            draft = study.read(folder / "bounded-draft.json")
            self.assertEqual(draft["state"], "partial-unreviewed-draft")
            self.assertEqual([row["name"] for row in draft["items"]], ["first", "last"])
            self.assertEqual(draft["failed_batches"][0]["start"], 120)
            self.assertFalse((folder / "draft.json").exists())

    def test_draft_retries_truncated_response_without_using_incomplete_rows(self):
        import delivery
        truncated = {"done_reason": "length", "message": {"content": "step|broken|ID|incomplete"}}
        complete = {"done_reason": "stop", "message": {"content": "step|supported|ID|finished"}}
        with patch.object(delivery, "model_response", side_effect=[truncated, complete]) as model:
            result = delivery.request({}, [], "fixture-model")
        self.assertEqual(model.call_count, 2)
        self.assertEqual([item["name"] for item in result["items"]], ["supported"])

    def test_bounded_visual_labels_must_appear_in_the_cited_frames(self):
        import delivery
        refs = {"frame-a": (7, 7, "frame"), "frame-b": (8, 8, "frame")}
        ocr = {"frame-a": ["Silver Bullet"], "frame-b": ["Support Level"]}
        raw = {"items": [
            {"kind": "visual-pattern", "name": "valid", "detail": "Box labeled 'Silver Bullet'.",
             "evidence": ["frame-a"]},
            {"kind": "visual-pattern", "name": "bad", "detail": "Line labeled 'Support Level'.",
             "evidence": ["frame-a"]},
            {"kind": "visual-pattern", "name": "apostrophe", "detail": "Shows 'Previous week's range'.",
             "evidence": ["frame-a"]},
        ]}
        result = delivery.normalize_draft(raw, refs, 0, 10, verified_ocr=ocr)
        self.assertEqual([row["name"] for row in result["items"]], ["valid"])
        self.assertEqual([row["name"] for row in result["withheld"]], ["bad", "apostrophe"])
        self.assertIn("cited frame", result["withheld"][0]["withheld_reason"])

    def test_draft_rejects_unknown_refs_and_derives_times(self):
        import delivery
        refs={"R000001": (7.5, 8.5, "speech"), "0001-F0004": (9, 9, "frame")}
        raw={"items":[{"kind":"step","name":"example","detail":"open settings","evidence":["R000001","0001-F0004"]},
                      {"kind":"step","name":"bad","detail":"made up","evidence":["R000007"]}],
             "gaps":[]}
        result=delivery.normalize_draft(raw, refs, 0, 10)
        self.assertEqual(result["items"][0]["start"], 7.5)
        self.assertEqual(result["items"][0]["end"], 9)
        self.assertEqual(len(result["withheld"]), 1)

    def test_missing_visual_frame_is_rebuilt(self):
        import subprocess
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            media = root / "source.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            "testsrc2=size=128x96:rate=10", "-t", "2", "-pix_fmt", "yuv420p", media],
                           check=True)
            work = root / "study"
            study.prepare(argparse.Namespace(out=str(work), media=str(media), media_offset=0,
                                             from_job=None, transcript=None, youtube=None, duration=None,
                                             model="base", language=None))
            args = argparse.Namespace(study=str(work), windows=None, track="vision",
                                      fetch_video=False, limit=None, ocr=False, fail_fast=False)
            self.assertEqual(study.collect(args)["visual_checkpointed"], 1)
            folder = work / "windows/0001"
            cached = study.read(folder / "window.json")["visual"]
            image = folder / cached["frames"][0]["file"]
            image.unlink()
            self.assertEqual(study.status(work)["visual_checkpointed"], 0)
            self.assertEqual(study.collect(args)["visual_checkpointed"], 1)
            self.assertTrue(image.is_file())
