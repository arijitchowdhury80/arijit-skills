import unittest

import study


class StudyTests(unittest.TestCase):
    def test_duration_never_changes_checkpoint_resolution(self):
        self.assertEqual(study.windows(45), [(0, 45)])
        ranges = study.windows(113781)
        self.assertEqual(ranges[:2], [(0, 600), (600, 1200)])
        self.assertEqual(ranges[-1], (113400, 113781))
        self.assertEqual(len(ranges), 190)

    def test_rolling_cues_have_one_owner(self):
        cues = [
            {"id": "R1", "start": 599, "end": 605, "text": "one"},
            {"id": "R2", "start": 600, "end": 606, "text": "two"},
        ]
        self.assertEqual([[r["id"] for r in group] for group in
                          study.assign_records(cues, study.windows(620))], [["R1"], ["R2"]])

    def test_review_requires_timestamped_visual_evidence(self):
        task = {"start": 0, "end": 60, "id": "0001",
                "speech": {"records": 1, "status": "captured"}, "visual": {"status": "captured", "frames": [{"source_seconds": 5}]}}
        review = {"speech_reviewed": True, "visual_reviewed": True, "items": [
            {"start": 5, "end": 6, "kind": "tool", "name": "Example",
             "detail": "An icon appears", "evidence": ["O001"], "confidence": "observed"}
        ], "gaps": []}
        with self.assertRaises(ValueError):
            study.validate_review(task, review, {"R001"})

    def test_instagram_reel_and_profile(self):
        self.assertEqual(study.instagram_source("https://www.instagram.com/reel/DEMO123/?igsh=x"),
                         "https://www.instagram.com/reel/DEMO123/")
        with self.assertRaises(ValueError):
            study.instagram_source("https://www.instagram.com/creator/")

    def test_youtube_vtt_blank_before_inline_payload(self):
        from video import parse_captions

        cues, _ = parse_captions([
            "WEBVTT", "", "00:00:00.080 --> 00:00:02.430", "",
            "One <00:00:00.320><c> cue</c>", "",
            "00:00:02.430 --> 00:00:03.000", "Next cue",
        ])
        self.assertEqual([cue["start"] for cue in cues], [0.08, 2.43])

    def test_resume_retries_only_unfinished_windows(self):
        import json
        from pathlib import Path
        import tempfile
        from types import SimpleNamespace
        from unittest.mock import patch

        import video

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video.save(root / "study.json", {"status": "prepared", "duration": 1200, "source": {"kind": "local"}})
            for i in (1, 2):
                window = root / "windows" / f"{i:04d}"
                video.save(window / "window.json", {
                    "id": window.name, "start": (i - 1) * 600, "end": i * 600,
                    "speech": {"status": "pending"}, "visual": {"status": "pending"},
                })
            args = SimpleNamespace(study=str(root), windows=None, limit=None,
                                   track="speech", fetch_video=False, ocr=False)
            captured = {"status": "captured", "records": 2}
            with patch.object(study, "collect_speech", side_effect=[captured, RuntimeError("interrupted")]):
                with self.assertRaisesRegex(RuntimeError, "interrupted"):
                    study.collect(args)
            with patch.object(study, "collect_speech", return_value=captured) as mocked:
                result = study.collect(args)
                self.assertEqual(result["speech_checkpointed"], 2)
                self.assertEqual(mocked.call_count, 1)
                self.assertEqual(mocked.call_args.args[2]["id"], "0002")
            checkpoint = json.loads((root / "windows/0001/window.json").read_text())
            self.assertEqual(checkpoint["speech"], captured)
