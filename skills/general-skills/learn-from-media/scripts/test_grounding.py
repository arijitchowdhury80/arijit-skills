import unittest

from grounding import build_claims


def frame(*lines, time=42):
    return {"id": "F1", "source_seconds": time,
            "ocr": {"observations": [{"text": line, "confidence": 1} for line in lines]}}


class GroundingTests(unittest.TestCase):
    def test_chart_axis_does_not_supply_order_time_or_interval(self):
        source = frame("E-mini Nasdaq-100 Futures (Dec 2026) • 1 • CME",
                       "10:15 AM", "Market order executed on", "Sell 2 at 30,698.00")
        result = build_claims([], [source])
        typed = {row["kind"]: row for row in result["items"]}
        self.assertEqual(typed["chart-context"]["interval"], "1")
        self.assertEqual(typed["order-text"]["detail"], "Sell 2 at 30,698.00")
        self.assertEqual(typed["order-text"]["start"], 42)
        self.assertNotIn("10:15", typed["order-text"]["detail"])
        self.assertTrue(any("execution time" in row.casefold() for row in result["held"]))

    def test_spoken_qualifiers_and_visual_labels_stay_separate(self):
        speech = [
            {"id": "S1", "start": 40, "end": 42, "text": "No execution this week. Hypothetically"},
            {"id": "S2", "start": 42, "end": 44, "text": "Hypothetically we're long"},
            {"id": "S3", "start": 44, "end": 46, "text": "we're long with the stop below the low."},
        ]
        result = build_claims(speech, [frame("Daily Volume Imbalance")])
        spoken = next(row for row in result["items"] if row["kind"] == "caption")
        self.assertEqual(spoken["detail"], "No execution this week. Hypothetically we're long with the stop below the low.")
        self.assertEqual(spoken["evidence"], ["S1", "S2", "S3"])
        self.assertEqual(result["relationship"], "unverified")

    def test_distant_repeated_labels_and_quotes_do_not_join(self):
        speech = [
            {"id": "S1", "start": 1, "end": 2, "text": "Check the high."},
            {"id": "S2", "start": 15, "end": 16, "text": "Check the high."},
        ]
        result = build_claims(speech, [frame("2 @ 26496.13", "01:00 PM")])
        self.assertEqual([row["start"] for row in result["items"] if row["kind"] == "caption"], [1, 15])
        marker = next(row for row in result["items"] if row["kind"] == "marker-text")
        self.assertEqual(marker["detail"], "2 @ 26496.13")
        self.assertNotIn("fill", marker)

    def test_order_notice_requires_nearby_same_column_text(self):
        source = frame()
        source["ocr"]["observations"] = [
            {"text": "Market order executed on", "confidence": 1, "x": .025, "y": .053, "height": .012},
            {"text": "Sell 2 at 30,698.00", "confidence": 1, "x": .028, "y": .023, "height": .012},
            {"text": "Buy 6 at 30,616.50", "confidence": 1, "x": .700, "y": .023, "height": .012},
        ]
        result = build_claims([], [source])
        orders = {row["detail"]: row for row in result["items"] if row["kind"] == "order-text"}
        self.assertEqual(orders["Sell 2 at 30,698.00"]["notice_heading"], "Market order executed on")
        self.assertNotIn("notice_heading", orders["Buy 6 at 30,616.50"])
        source["ocr"]["observations"][2]["x"] = .027
        ambiguous = build_claims([], [source])
        self.assertTrue(all("notice_heading" not in row for row in ambiguous["items"]))

    def test_competing_caption_tracks_are_never_stitched(self):
        primary = [{"id": "S1", "start": 40, "end": 43, "text": "Mark the high and low."}]
        alternate = [{"id": "A1", "start": 41, "end": 43, "text": "Mark the time and level."}]
        claims = build_claims(primary, [], speech_check=alternate)["items"]
        self.assertEqual([(row["track"], row["evidence"]) for row in claims],
                         [("primary", ["S1"]), ("cross-check", ["A1"])])

    def test_session_alignment_needs_exact_range_and_explicit_instruction(self):
        cues = [
            {"id": "S1", "start": 380, "end": 395, "text": "Draw lines at 7:00 a.m. and 9:00 a.m."},
            {"id": "S2", "start": 395, "end": 407,
             "text": "Inside those two vertical lines, study the highest high and the lowest low."},
            {"id": "S3", "start": 407, "end": 418, "text": "Highlight that when you do screenshots."},
        ]
        label = frame("PreMarket Session 7am ET - 9:00am ET", time=412)
        alignment, = build_claims(cues, [label])["alignments"]
        self.assertEqual(alignment["range"], "07:00–09:00 ET")
        self.assertEqual(alignment["caption_evidence"], ["S1", "S2", "S3"])
        self.assertEqual(alignment["frame_evidence"], ["F1"])
        wrong = frame("PreMarket Session 8am ET - 10:00am ET", time=412)
        self.assertEqual(build_claims(cues, [wrong])["alignments"], [])
        self.assertEqual(build_claims(cues[1:], [label])["alignments"], [])
