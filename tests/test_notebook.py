import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest import mock
from zoneinfo import ZoneInfoNotFoundError

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills/study/scripts"))
from notebook import Notebook, NotebookError, main, overview, plan_errors, today_in  # noqa: E402

PLAN = {
    "topic": "T",
    "purpose": "P",
    "sections": [
        {
            "id": "1", "title": "A", "idea": "i",
            "goals": [
                {"id": "1.1", "text": "t", "criterion": "c"},
                {"id": "1.2", "text": "t", "criterion": "c"},
            ],
            "readings": [{"reference": "r", "where": "w", "for": "1.1"}],
        },
        {"id": "2", "title": "B", "idea": "i",
         "goals": [{"id": "2.1", "text": "t", "criterion": "c"}]},
    ],
}
TODAY = date(2026, 1, 1)


class NotebookTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        (self.dir / "plan.json").write_text(json.dumps(PLAN))

    def open(self, days=0):
        return Notebook(self.dir, TODAY + timedelta(days=days))

    def test_does_not_advance_with_open_goals(self):
        self.open().record("1.1", "unaided")
        with self.assertRaisesRegex(NotebookError, "1.2"):
            self.open().advance()
        self.assertEqual(self.open().progress["current_section"], "1")

    def test_skip_leaves_goals_open(self):
        self.open().advance(skip=True)
        n = self.open()
        self.assertEqual(n.progress["current_section"], "2")
        self.assertEqual(n.progress["log"][-1]["result"], "skipped")
        self.assertIn("1.1 [not_started]", n.summary())

    def test_advances_when_all_mastered_and_finishes(self):
        for g in ("1.1", "1.2"):
            self.open().record(g, "unaided")
        self.assertEqual(self.open().advance()["id"], "2")
        self.open().record("2.1", "unaided")
        self.assertIsNone(self.open().advance())
        self.assertTrue(self.open().progress["finished"])

    def test_only_unaided_masters_a_goal(self):
        for result in ("with_hints", "missed", "shown"):
            self.open().record("1.1", result)
            self.assertNotEqual(self.open().goal_state("1.1"), "mastered")

    def test_reviews_spread_out(self):
        day = 0
        for interval in (1, 3, 7, 16, 35, 35):
            self.open(day).record("1.1", "unaided")
            self.assertEqual(self.open(day + interval - 1).reviews(), [])
            day += interval
            self.assertEqual([g["id"] for g in self.open(day).reviews()], ["1.1"])

    def test_early_answer_does_not_postpone_review(self):
        self.open().record("1.1", "unaided")
        before = self.open().progress["goals"]["1.1"]["review"]
        self.open().record("1.1", "unaided")
        self.assertEqual(self.open().progress["goals"]["1.1"]["review"], before)

    def test_missed_review_restarts(self):
        self.open().record("1.1", "unaided")
        self.open(1).record("1.1", "missed")
        self.assertEqual(self.open(9).reviews(), [])
        self.assertEqual(self.open(9).record("1.1", "unaided")["step"], 0)

    def test_advance_after_the_end_changes_nothing(self):
        self.open().advance(skip=True)
        self.open().advance(skip=True)
        before = self.open().path.read_text()
        for skip in (False, True):
            self.assertIsNone(self.open().advance(skip=skip))
            self.assertEqual(self.open().path.read_text(), before)

    def test_section_added_after_the_end_can_be_reached(self):
        self.open().advance(skip=True)
        self.open().advance(skip=True)
        plan = copy.deepcopy(PLAN)
        plan["sections"].append({"id": "3", "title": "C", "idea": "i",
                                 "goals": [{"id": "3.1", "text": "t", "criterion": "c"}]})
        (self.dir / "plan.json").write_text(json.dumps(plan))
        self.assertNotIn("Reached the end", self.open().summary())
        self.assertEqual(self.open().advance(skip=True)["id"], "3")
        self.assertFalse(self.open().progress["finished"])

    def test_date_follows_the_plan_time_zone(self):
        now = datetime(2026, 12, 26, 23, 30, tzinfo=timezone.utc)
        self.assertEqual(today_in("Europe/Paris", now), date(2026, 12, 27))
        self.assertEqual(today_in("America/Bogota", now), date(2026, 12, 26))
        plan = {**PLAN, "timezone": "Pacific/Kiritimati"}
        (self.dir / "plan.json").write_text(json.dumps(plan))
        self.assertEqual(Notebook(self.dir).today, today_in("Pacific/Kiritimati"))

    def test_without_time_zone_uses_the_local_date(self):
        self.assertEqual(today_in(None), date.today())

    def test_unknown_time_zone_is_an_error(self):
        for name in ("Paris", "../etc/passwd", 1):
            self.assertEqual(len(plan_errors({**PLAN, "timezone": name})), 1, name)

    def test_missing_time_zone_database_falls_back_to_the_local_date(self):
        with mock.patch("notebook.available_timezones", return_value=set()), \
                mock.patch("notebook.ZoneInfo", side_effect=ZoneInfoNotFoundError):
            self.assertEqual(plan_errors({**PLAN, "timezone": "Europe/Paris"}), [])
            self.assertEqual(today_in("Europe/Paris"), date.today())

    def test_notebook_from_an_earlier_version_still_works(self):
        (self.dir / "progress.json").write_text(json.dumps({
            "current_section": "1", "finished": False,
            "goals": {"1.1": {"state": "mastered", "last": "2025-12-31", "step": 0,
                              "review": "2026-01-01"},
                      "1.2": {"state": "in_focus", "last": "2025-12-31"}},
            "log": [{"date": "2025-12-31", "goal": "1.1", "result": "unaided"}],
        }))
        self.assertEqual([g["id"] for g in self.open().reviews()], ["1.1"])
        self.assertEqual(self.open().record("1.1", "unaided")["step"], 1)
        self.assertEqual(len(self.open().progress["log"]), 2)

    def test_unknown_goal(self):
        with self.assertRaises(NotebookError):
            self.open().record("9.9", "missed")

    def test_validation(self):
        self.assertEqual(plan_errors(PLAN), [])
        bad = copy.deepcopy(PLAN)
        bad["sections"][1]["goals"][0]["id"] = "1.1"
        del bad["sections"][0]["goals"][0]["criterion"]
        bad["sections"][0]["readings"][0]["for"] = "2.1"
        self.assertEqual(len(plan_errors(bad)), 3)

    def test_videos(self):
        video = {
            "title": "t", "instructor": "p", "institution": "u", "language": "English",
            "url": "https://www.youtube.com/watch?v=x", "covers": "c", "for": "1.1",
            "verified": "https://ocw.mit.edu/x",
        }
        plan = copy.deepcopy(PLAN)
        plan["sections"][0]["videos"] = [video]
        self.assertEqual(plan_errors(plan), [])
        for change in ({"institution": ""}, {"verified": ""},
                       {"url": "https://youtube.com.example.org/x"}, {"for": "2.1"}):
            plan["sections"][0]["videos"] = [{**video, **change}]
            self.assertEqual(len(plan_errors(plan)), 1, change)

    def test_examples_are_valid(self):
        plans = list((ROOT / "examples").glob("*/plan.json"))
        self.assertTrue(plans)
        for path in plans:
            self.assertEqual(plan_errors(json.loads(path.read_text(encoding="utf-8"))), [])


class SeveralSubjectsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def add(self, name, **fields):
        folder = self.root / name
        folder.mkdir()
        (folder / "plan.json").write_text(json.dumps({**PLAN, "topic": name, **fields}))
        return folder

    def overview(self, *paths, days=0):
        return overview(paths or [self.root], TODAY + timedelta(days=days))

    def test_progress_is_separate(self):
        a, b = self.add("a"), self.add("b")
        Notebook(a, TODAY).record("1.1", "unaided")
        self.assertEqual(Notebook(a, TODAY).goal_state("1.1"), "mastered")
        self.assertEqual(Notebook(b, TODAY).goal_state("1.1"), "not_started")

    def test_orders_by_exam_and_puts_past_exams_last(self):
        self.add("none")
        self.add("past", exam={"date": "2025-12-20"})
        self.add("late", exam={"date": "2026-02-01"})
        self.add("soon", exam={"date": "2026-01-10"})
        text = self.overview()
        places = [text.index(f"\n{n}\n") for n in ("soon", "late", "none", "past")]
        self.assertEqual(places, sorted(places))
        self.assertIn("exam in 9 days", text)
        self.assertIn("exam was 12 days ago", text)
        self.assertIn("Most pressing: soon", text)

    def test_most_pressing_depends_on_goals_left(self):
        soon = self.add("soon", exam={"date": "2026-01-15"})
        self.add("late", exam={"date": "2026-01-20"})
        for g in ("1.1", "1.2"):
            Notebook(soon, TODAY).record(g, "unaided")
        self.assertIn("Most pressing: late", self.overview())

    def test_pace(self):
        folder = self.add("a", exam={"date": "2026-01-15"})
        self.assertIn("3 goals left, about 2 a week", self.overview())
        self.assertIn("3 goals left, about 2 a week", Notebook(folder, TODAY).summary())
        self.assertIn("3 goals left for this exam", self.overview(days=10))
        self.assertIn("exam is today", self.overview(days=14))

    def test_reviews_due_in_each_subject(self):
        folder = self.add("a")
        self.add("b")
        Notebook(folder, TODAY).record("1.1", "unaided")
        self.assertNotIn("due", self.overview())
        self.assertEqual(self.overview(days=1).count("1 review due"), 1)

    def test_archived_subjects_are_only_counted(self):
        self.add("a")
        self.add("old", archived=True, exam={"date": "2026-01-02"})
        text = self.overview()
        self.assertNotIn("\nold\n", text)
        self.assertIn("1 archived", text)

    def test_broken_notebook_does_not_hide_the_others(self):
        self.add("good")
        self.add("bad", exam={"date": "February"})
        text = self.overview()
        self.assertIn("\ngood\n", text)
        self.assertIn("Could not read", text)

    def test_card_from_another_project(self):
        folder = self.add("remote", exam={"date": "2026-01-15"})
        Notebook(folder, TODAY).record("1.1", "unaided", "private note")
        card = Notebook(folder, TODAY).card()
        self.assertNotIn("criterion", json.dumps(card))
        self.assertNotIn("private note", json.dumps(card))
        here = self.root / "here"
        (here / "cards").mkdir(parents=True)
        (here / "cards/remote.json").write_text(json.dumps(card))
        text = self.overview(here, days=1)
        self.assertIn("1 of 3 goals mastered", text)
        self.assertIn("1 review due", text)
        self.assertIn("card from 2026-01-01", text)
        (here / "cards/broken.json").write_text("{}")
        self.assertIn("Could not read", self.overview(here))

    def test_accepts_one_notebook_folder_or_a_card_file(self):
        folder = self.add("a")
        self.assertIn("\na\n", self.overview(folder))
        path = self.root / "card.json"
        path.write_text(json.dumps(Notebook(folder, TODAY).card()))
        self.assertIn("\na\n", self.overview(path))

    def test_nothing_found(self):
        self.assertIn("No subjects", self.overview())
        self.assertIn("No subjects", self.overview(self.root / "missing"))

    def test_invalid_exam(self):
        for exam in ("2026-01-10", {}, {"date": "10/01/2026"}, {"date": 5}):
            self.assertEqual(len(plan_errors({**PLAN, "exam": exam})), 1, exam)

    def test_plan_without_exam_keeps_its_status(self):
        self.assertNotIn("xam", Notebook(self.add("a"), TODAY).summary())

    def test_commands(self):
        folder = self.add("a")
        for args in (["overview", str(self.root)], ["card", str(folder)]):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(args), 0)
            self.assertIn("a", out.getvalue())


if __name__ == "__main__":
    unittest.main()
