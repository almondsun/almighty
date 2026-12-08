import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path

import agenda
from recurrence import Rule, occurrences


def d(text):
    return date.fromisoformat(text)


def days(*texts):
    return [d(t) for t in texts]


class HiddenRules(unittest.TestCase):
    def test_daily_interval_count(self):
        r = Rule("daily", interval=3, count=4)
        self.assertEqual(occurrences(r, d("2026-03-01"), d("2026-03-01"), d("2026-03-31")),
                         days("2026-03-01", "2026-03-04", "2026-03-07", "2026-03-10"))

    def test_start_always_first(self):
        r = Rule("weekly", byweekday=[1, 3])
        self.assertEqual(occurrences(r, d("2026-03-02"), d("2026-03-01"), d("2026-03-12")),
                         days("2026-03-02", "2026-03-03", "2026-03-05", "2026-03-10", "2026-03-12"))

    def test_biweekly_counts_weeks_from_start(self):
        r = Rule("weekly", interval=2, byweekday=[0, 4])
        self.assertEqual(occurrences(r, d("2026-03-04"), d("2026-03-01"), d("2026-03-21")),
                         days("2026-03-04", "2026-03-06", "2026-03-16", "2026-03-20"))

    def test_weekly_default_weekday(self):
        r = Rule("weekly")
        self.assertEqual(occurrences(r, d("2026-03-05"), d("2026-03-01"), d("2026-03-20")),
                         days("2026-03-05", "2026-03-12", "2026-03-19"))

    def test_monthly_skips_short_months(self):
        r = Rule("monthly")
        self.assertEqual(occurrences(r, d("2026-01-31"), d("2026-01-01"), d("2026-05-31")),
                         days("2026-01-31", "2026-03-31", "2026-05-31"))

    def test_last_day_of_month(self):
        r = Rule("monthly", bymonthday=-1)
        self.assertEqual(occurrences(r, d("2026-01-15"), d("2026-01-01"), d("2026-03-31")),
                         days("2026-01-15", "2026-01-31", "2026-02-28", "2026-03-31"))

    def test_last_friday(self):
        r = Rule("monthly", byweekday=[4], bysetpos=-1)
        self.assertEqual(occurrences(r, d("2026-01-30"), d("2026-01-01"), d("2026-04-30")),
                         days("2026-01-30", "2026-02-27", "2026-03-27", "2026-04-24"))

    def test_second_tuesday(self):
        r = Rule("monthly", byweekday=[1], bysetpos=2)
        self.assertEqual(occurrences(r, d("2026-01-13"), d("2026-01-01"), d("2026-03-31")),
                         days("2026-01-13", "2026-02-10", "2026-03-10"))

    def test_count_from_start_not_window(self):
        r = Rule("daily", count=5)
        self.assertEqual(occurrences(r, d("2026-03-01"), d("2026-03-04"), d("2026-03-31")),
                         days("2026-03-04", "2026-03-05"))

    def test_exdates_count_but_hidden(self):
        r = Rule("daily", count=4)
        self.assertEqual(occurrences(r, d("2026-03-01"), d("2026-03-01"), d("2026-03-31"), exdates=[d("2026-03-02")]),
                         days("2026-03-01", "2026-03-03", "2026-03-04"))

    def test_until_inclusive(self):
        r = Rule("weekly", until=d("2026-03-16"))
        self.assertEqual(occurrences(r, d("2026-03-02"), d("2026-03-01"), d("2026-03-31")),
                         days("2026-03-02", "2026-03-09", "2026-03-16"))

    def test_invalid_rules(self):
        for kwargs in ({"count": 2, "until": d("2026-03-05")}, {"interval": 0}, {"bysetpos": 1}):
            with self.assertRaises(ValueError):
                occurrences(Rule("monthly", **kwargs), d("2026-03-01"), d("2026-03-01"), d("2026-03-31"))


class HiddenCli(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "agenda.json"
        os.environ["AGENDA_FILE"] = str(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def cli(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out):
            agenda.main(list(argv))
        return out.getvalue()

    def test_repeat_and_show(self):
        self.cli("repeat", "2026-03-02", "Gym", "--every", "week", "--on", "tue,thu", "--until", "2026-03-12")
        self.cli("add", "2026-03-04", "Dentist")
        self.assertEqual(self.cli("show", "2026-03-01", "2026-03-12").splitlines(), [
            "2026-03-02  Gym", "2026-03-03  Gym", "2026-03-04  Dentist", "2026-03-05  Gym",
            "2026-03-10  Gym", "2026-03-12  Gym"])

    def test_repeat_last_day(self):
        self.cli("repeat", "2026-01-31", "Rent", "--every", "month", "--day", "-1", "--count", "2")
        self.assertEqual(self.cli("show", "2026-01-01", "2026-06-30").splitlines(),
                         ["2026-01-31  Rent", "2026-02-28  Rent"])

    def test_old_file_still_works(self):
        self.path.write_text(json.dumps([{"date": "2026-03-02", "title": "Dentist"}]))
        self.assertEqual(self.cli("show", "2026-03-01", "2026-03-31"), "2026-03-02  Dentist\n")
