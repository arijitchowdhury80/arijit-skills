#!/usr/bin/env python3
"""
TDD tests for cost-analyzer.py v2.
Run: python3 -m pytest test_cost_analyzer.py -v
  or: python3 test_cost_analyzer.py
"""

import unittest
from datetime import datetime, timezone, timedelta

# ── Imports from the module under test ────────────────────────────────────────
# We import the pure functions only — no I/O, no ANSI side effects
import importlib, sys, types

# Dynamically load cost_analyzer without running main()
import importlib.util, pathlib
_analyzer_path = pathlib.Path(__file__).parent / "cost-analyzer.py"
_spec = importlib.util.spec_from_file_location("cost_analyzer", _analyzer_path)
_mod = types.ModuleType("cost_analyzer")
_mod.__file__ = str(_analyzer_path)  # required: old code uses Path(__file__) at module level
_spec.loader.exec_module(_mod)

api_value       = _mod.api_value
color_for_pct   = _mod.color_for_pct
make_bar        = _mod.make_bar
peak_5h_messages = _mod.peak_5h_messages
format_cost_context = _mod.format_cost_context


class TestApiValue(unittest.TestCase):
    """Unit: pure token-to-dollar math."""

    def test_api_value_zero_usage_returns_zero(self):
        usage = {"input_tokens": 0, "output_tokens": 0, "cache_creation": 0, "cache_read": 0}
        self.assertAlmostEqual(api_value(usage), 0.0)

    def test_api_value_input_only(self):
        # 1M input tokens = $3.00
        usage = {"input_tokens": 1_000_000, "output_tokens": 0, "cache_creation": 0, "cache_read": 0}
        self.assertAlmostEqual(api_value(usage), 3.0)

    def test_api_value_output_only(self):
        # 1M output tokens = $15.00
        usage = {"input_tokens": 0, "output_tokens": 1_000_000, "cache_creation": 0, "cache_read": 0}
        self.assertAlmostEqual(api_value(usage), 15.0)

    def test_api_value_cache_creation(self):
        # 1M cache creation tokens = $3.75
        usage = {"input_tokens": 0, "output_tokens": 0, "cache_creation": 1_000_000, "cache_read": 0}
        self.assertAlmostEqual(api_value(usage), 3.75)

    def test_api_value_cache_read(self):
        # 1M cache read tokens = $0.30
        usage = {"input_tokens": 0, "output_tokens": 0, "cache_creation": 0, "cache_read": 1_000_000}
        self.assertAlmostEqual(api_value(usage), 0.30)

    def test_api_value_combined(self):
        # 100K input = $0.30, 10K output = $0.15, 50K cache_read = $0.015
        usage = {"input_tokens": 100_000, "output_tokens": 10_000,
                 "cache_creation": 0, "cache_read": 50_000}
        expected = (100_000 * 3.0 + 10_000 * 15.0 + 50_000 * 0.30) / 1_000_000
        self.assertAlmostEqual(api_value(usage), expected, places=6)


class TestColorForPct(unittest.TestCase):
    """Unit: threshold-based color selection."""

    def test_color_for_pct_below_50_is_green(self):
        result = color_for_pct(0.49, no_color=False)
        self.assertIn("92", result)  # ANSI green code

    def test_color_for_pct_at_50_is_yellow(self):
        result = color_for_pct(0.50, no_color=False)
        self.assertIn("93", result)  # ANSI yellow code

    def test_color_for_pct_at_75_is_red(self):
        result = color_for_pct(0.75, no_color=False)
        self.assertIn("91", result)  # ANSI red code

    def test_color_for_pct_above_75_is_red(self):
        result = color_for_pct(0.99, no_color=False)
        self.assertIn("91", result)

    def test_color_for_pct_no_color_returns_empty(self):
        result = color_for_pct(0.99, no_color=True)
        self.assertEqual(result, "")


class TestMakeBar(unittest.TestCase):
    """Unit: ASCII bar rendering."""

    def test_make_bar_zero_pct_is_all_empty(self):
        bar = make_bar(0.0, width=10, no_color=True)
        self.assertIn("░" * 10, bar)

    def test_make_bar_full_pct_is_all_filled(self):
        bar = make_bar(1.0, width=10, no_color=True)
        self.assertIn("█" * 10, bar)

    def test_make_bar_half_pct(self):
        bar = make_bar(0.5, width=10, no_color=True)
        self.assertIn("█" * 5, bar)
        self.assertIn("░" * 5, bar)

    def test_make_bar_width_is_respected(self):
        bar = make_bar(0.3, width=20, no_color=True)
        filled = bar.count("█")
        empty = bar.count("░")
        self.assertEqual(filled + empty, 20)

    def test_make_bar_clamps_above_100_pct(self):
        bar = make_bar(1.5, width=10, no_color=True)
        self.assertEqual(bar.count("█"), 10)

    def test_make_bar_no_color_has_no_ansi(self):
        bar = make_bar(0.8, width=10, no_color=True)
        self.assertNotIn("\033[", bar)

    def test_make_bar_with_color_has_ansi(self):
        bar = make_bar(0.8, width=10, no_color=False)
        self.assertIn("\033[", bar)


class TestPeak5hMessages(unittest.TestCase):
    """Unit: rolling 5-hour window max message count."""

    def _ts(self, hours_offset: float) -> datetime:
        base = datetime(2026, 4, 1, 0, 0, 0, tzinfo=timezone.utc)
        return base + timedelta(hours=hours_offset)

    def test_peak_5h_messages_empty_returns_zero(self):
        self.assertEqual(peak_5h_messages([]), 0)

    def test_peak_5h_messages_single_message(self):
        self.assertEqual(peak_5h_messages([self._ts(0)]), 1)

    def test_peak_5h_messages_all_within_5h(self):
        # 5 messages all within 4 hours → peak = 5
        timestamps = [self._ts(i) for i in range(5)]
        self.assertEqual(peak_5h_messages(timestamps), 5)

    def test_peak_5h_messages_spread_beyond_5h(self):
        # Messages at 0h, 3h, 6h, 9h → max in any 5h window = 2
        timestamps = [self._ts(0), self._ts(3), self._ts(6), self._ts(9)]
        self.assertEqual(peak_5h_messages(timestamps), 2)

    def test_peak_5h_messages_dense_then_sparse(self):
        # 10 messages in first 4h, then 1 message at 20h → peak = 10
        dense = [self._ts(i * 0.4) for i in range(10)]  # 0, 0.4, 0.8, ... 3.6h
        sparse = [self._ts(20)]
        self.assertEqual(peak_5h_messages(dense + sparse), 10)

    def test_peak_5h_messages_window_boundary_exact(self):
        # Message at 0h and message at exactly 5h — 5h window is exclusive of end
        # [0h, 5h) → only the 0h message; [5h, 10h) → only the 5h message
        timestamps = [self._ts(0), self._ts(5.0)]
        self.assertEqual(peak_5h_messages(timestamps), 1)


class TestFormatCostContext(unittest.TestCase):
    """Unit: cost context block formatting."""

    def test_format_cost_context_contains_api_label(self):
        result = format_cost_context(10.0, months=1.0, no_color=True)
        self.assertIn("API", result)

    def test_format_cost_context_contains_max_100_label(self):
        result = format_cost_context(10.0, months=1.0, no_color=True)
        self.assertIn("$100", result)

    def test_format_cost_context_contains_max_200_label(self):
        result = format_cost_context(10.0, months=1.0, no_color=True)
        self.assertIn("$200", result)

    def test_format_cost_context_contains_dollar_amount(self):
        result = format_cost_context(23.45, months=1.0, no_color=True)
        self.assertIn("23.45", result)

    def test_format_cost_context_contains_not_a_charge_disclaimer(self):
        result = format_cost_context(10.0, months=1.0, no_color=True)
        lower = result.lower()
        self.assertTrue(
            "not a charge" in lower or "benchmark" in lower,
            "Must disclaim that Max figures are not actual charges"
        )

    def test_format_cost_context_contains_list_rates_note(self):
        result = format_cost_context(10.0, months=1.0, no_color=True)
        self.assertIn("list rates", result.lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
