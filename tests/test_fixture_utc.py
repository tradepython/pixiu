"""CSV epoch fixtures must select the same rows on every host timezone."""

from datetime import timedelta
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import dateutil.parser
import numpy as np
import test_pixiu as fixture


class FixtureUTCTests(unittest.TestCase):
    def params(self):
        case = fixture.PiXiuTests("test_ea_tester_func_indicators")
        case.setUp()
        return case.eat_params

    def test_bounds_are_explicit_utc_and_derived_from_fixture_epochs(self):
        params = self.params()
        start = dateutil.parser.parse(params["start_time"])
        end = dateutil.parser.parse(params["end_time"])
        self.assertEqual(start.utcoffset(), timedelta(0))
        self.assertEqual(end.utcoffset(), timedelta(0))
        self.assertEqual(start.timestamp(), float(fixture.new_a["t"][0]))
        self.assertEqual(end.timestamp(), float(fixture.new_a["t"][-1]) + 60)

    def test_window_keeps_all_fixture_rows(self):
        params = self.params()
        start = dateutil.parser.parse(params["start_time"]).timestamp()
        end = dateutil.parser.parse(params["end_time"]).timestamp()
        selected = fixture.new_a[(fixture.new_a["t"] >= start) & (fixture.new_a["t"] < end)]
        self.assertEqual(selected.size, fixture.new_a.size)
        self.assertEqual(selected["t"][0], fixture.new_a["t"][0])
        self.assertEqual(selected["t"][-1], fixture.new_a["t"][-1])

    def test_bundled_quotes_match_the_deterministic_generator(self):
        source = fixture.SYNTHETIC_QUOTES
        with tempfile.TemporaryDirectory() as folder:
            generated = Path(folder) / "fixture.csv"
            subprocess.run([sys.executable, str(source.with_name("generate_synthetic_quotes.py")),
                            "--output", str(generated)], check=True)
            self.assertEqual(generated.read_bytes(), source.read_bytes())

    def test_synthetic_prices_preserve_quote_and_gap_coverage(self):
        rows = fixture.new_a
        deltas = np.diff(rows["t"])
        self.assertTrue(np.all(deltas > 0))
        self.assertTrue(np.any((deltas > 60) & (deltas < 86400)))
        self.assertTrue(np.any(deltas >= 2 * 86400))
        self.assertTrue(np.all(rows["a"] > rows["b"]))
        self.assertTrue(np.all(rows["h"] >= np.maximum(rows["o"], rows["c"])))
        self.assertTrue(np.all(rows["l"] <= np.minimum(rows["o"], rows["c"])))
        for side in ("a", "b"):
            self.assertLess(rows[1][side], rows[0][side])
            self.assertGreater(rows[2][side], rows[0][side])
