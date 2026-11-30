"""CSV epoch fixtures must select the same rows on every host timezone."""

from datetime import timedelta
import unittest

import dateutil.parser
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

    def test_window_keeps_all_original_fixture_rows(self):
        params = self.params()
        start = dateutil.parser.parse(params["start_time"]).timestamp()
        end = dateutil.parser.parse(params["end_time"]).timestamp()
        selected = fixture.new_a[(fixture.new_a["t"] >= start) & (fixture.new_a["t"] < end)]
        self.assertEqual(selected.size, fixture.new_a.size)
        self.assertEqual(selected["t"][0], fixture.new_a["t"][0])
        self.assertEqual(selected["t"][-1], fixture.new_a["t"][-1])
