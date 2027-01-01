#!/usr/bin/env python3
"""Progress of study notebooks, one per subject. Uses only the standard library."""

import argparse
import json
import os
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo, available_timezones

CARD = "socratic-notebook-card"
YOUTUBE = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}
INTERVALS = [1, 3, 7, 16, 35]
STATES = {
    "unaided": "mastered",
    "with_hints": "in_focus",
    "missed": "in_focus",
    "shown": "shown",
}


class NotebookError(Exception):
    pass


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise NotebookError(f"{path} does not exist") from None
    except json.JSONDecodeError as e:
        raise NotebookError(f"{path} is not valid JSON: {e}") from None


def today_in(timezone, now=None):
    """The learner's date. The computer may run in another time zone, such as UTC."""
    # Windows may have no time zone database: use the computer's date there.
    if not timezone or not available_timezones():
        return date.today()
    zone = ZoneInfo(timezone)
    return now.astimezone(zone).date() if now else datetime.now(zone).date()


def exam_date(exam):
    try:
        return date.fromisoformat(exam["date"])
    except (KeyError, TypeError, ValueError):
        return None


def count(n, noun):
    return f"{n} {noun}" if n == 1 else f"{n} {noun}s"


def exam_lines(exam, goals_left, today):
    if not exam:
        return []
    days = (exam - today).days
    if days < 0:
        return [f"exam was {count(-days, 'day')} ago ({exam})"]
    lines = ["exam is today" if days == 0 else f"exam in {count(days, 'day')} ({exam})"]
    if goals_left and days > 7:
        per_week = -(-goals_left * 7 // days)
        lines.append(f"{count(goals_left, 'goal')} left, about {per_week} a week")
    elif goals_left:
        lines.append(f"{count(goals_left, 'goal')} left for this exam")
    return lines


def plan_errors(plan):
    if not isinstance(plan, dict):
        return ["the plan must be an object"]
    errors = []
    for field in ("topic", "purpose"):
        if not plan.get(field):
            errors.append(f"missing '{field}'")
    timezone = plan.get("timezone")
    if timezone:
        known = available_timezones()
        if known and timezone not in known:
            errors.append(f"unknown 'timezone': {timezone} (use a name such as Europe/Paris)")
    if plan.get("exam") is not None and exam_date(plan["exam"]) is None:
        errors.append("'exam' needs a 'date' such as 2027-02-04")
    sections = plan.get("sections")
    if not isinstance(sections, list) or not sections:
        return errors + ["missing 'sections'"]

    seen = set()

    def check_id(item, name):
        item_id = item.get("id")
        if not isinstance(item_id, str) or not item_id:
            errors.append(f"{name}: 'id' must be a string")
        elif item_id in seen:
            errors.append(f"duplicate id: {item_id}")
        else:
            seen.add(item_id)

    for n, section in enumerate(sections, 1):
        name = f"section {n}"
        if not isinstance(section, dict):
            errors.append(f"{name}: must be an object")
            continue
        check_id(section, name)
        for field in ("title", "idea"):
            if not section.get(field):
                errors.append(f"{name}: missing '{field}'")
        goals = section.get("goals")
        if not isinstance(goals, list) or not goals:
            errors.append(f"{name}: needs at least one goal")
            goals = []
        own_ids = {section.get("id")}
        for k, goal in enumerate(goals, 1):
            place = f"{name}, goal {k}"
            if not isinstance(goal, dict):
                errors.append(f"{place}: must be an object")
                continue
            check_id(goal, place)
            own_ids.add(goal.get("id"))
            for field in ("text", "criterion"):
                if not goal.get(field):
                    errors.append(f"{place}: missing '{field}'")

        def check_resources(key, kind, fields):
            for k, resource in enumerate(section.get(key) or [], 1):
                place = f"{name}, {kind} {k}"
                if not isinstance(resource, dict):
                    errors.append(f"{place}: must be an object")
                    continue
                for field in fields:
                    if not resource.get(field):
                        errors.append(f"{place}: missing '{field}'")
                if resource.get("for") not in own_ids:
                    errors.append(f"{place}: 'for' is neither the section nor one of its goals")
                if resource.get("url") and urlparse(str(resource["url"])).hostname not in YOUTUBE:
                    errors.append(f"{place}: 'url' is not a YouTube link")

        check_resources("readings", "reading", ("reference", "where"))
        check_resources(
            "videos", "video",
            ("title", "instructor", "institution", "url", "language", "covers", "verified"),
        )
    return errors


class Notebook:
    def __init__(self, folder, today=None):
        self.folder = Path(folder)
        self.plan = read_json(self.folder / "plan.json")
        errors = plan_errors(self.plan)
        if errors:
            raise NotebookError("plan.json has errors:\n- " + "\n- ".join(errors))
        self.today = today or today_in(self.plan.get("timezone"))
        self.sections = self.plan["sections"]
        self.goals = {g["id"]: g for s in self.sections for g in s["goals"]}
        self.path = self.folder / "progress.json"
        if self.path.exists():
            self.progress = read_json(self.path)
        else:
            self.progress = {
                "current_section": self.sections[0]["id"],
                "finished": False,
                "goals": {},
                "log": [],
            }

    def save(self):
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(
            json.dumps(self.progress, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        os.replace(temporary, self.path)

    def log(self, **entry):
        self.progress["log"].append({"date": self.today.isoformat(), **entry})

    def goal_state(self, goal_id):
        return self.progress["goals"].get(goal_id, {}).get("state", "not_started")

    def current_index(self):
        for i, section in enumerate(self.sections):
            if section["id"] == self.progress["current_section"]:
                return i
        raise NotebookError(
            f"The current section ({self.progress['current_section']}) is no longer in the plan"
        )

    def finished(self):
        # A section added after the end reopens the plan.
        return self.progress["finished"] and self.current_index() + 1 == len(self.sections)

    def open_goals(self, section):
        return [g for g in section["goals"] if self.goal_state(g["id"]) != "mastered"]

    def reviews(self):
        today = self.today.isoformat()
        return [
            self.goals[i]
            for i, p in self.progress["goals"].items()
            if i in self.goals and p.get("review") and p["review"] <= today
        ]

    def record(self, goal_id, result, note=None):
        if goal_id not in self.goals:
            raise NotebookError(f"There is no goal {goal_id}")
        previous = self.progress["goals"].get(goal_id, {})
        new = {"state": STATES[result], "last": self.today.isoformat()}
        if result == "unaided":
            review = previous.get("review")
            if review and self.today.isoformat() < review:
                # Answering before the due date does not lengthen the interval.
                new["step"], new["review"] = previous["step"], review
            else:
                step = previous["step"] + 1 if review else 0
                new["step"] = min(step, len(INTERVALS) - 1)
                days = INTERVALS[new["step"]]
                new["review"] = (self.today + timedelta(days=days)).isoformat()
        self.progress["goals"][goal_id] = new
        self.log(goal=goal_id, result=result, **({"note": note} if note else {}))
        self.save()
        return new

    def advance(self, skip=False):
        if self.finished():
            return None
        i = self.current_index()
        missing = [g["id"] for g in self.open_goals(self.sections[i])]
        if missing and not skip:
            raise NotebookError(
                f"Goals still open: {', '.join(missing)}. "
                "Use --skip if the learner prefers to move on."
            )
        is_last = i + 1 == len(self.sections)
        self.progress["finished"] = is_last
        if not is_last:
            self.progress["current_section"] = self.sections[i + 1]["id"]
        self.log(section=self.sections[i]["id"], result="skipped" if missing else "completed")
        self.save()
        return None if is_last else self.sections[i + 1]

    def card(self):
        """What an overview needs, without criteria, answers or notes."""
        section = self.sections[self.current_index()]
        log = self.progress["log"]
        exam = exam_date(self.plan.get("exam"))
        return {
            "type": CARD,
            "topic": self.plan["topic"],
            "exam": {"date": exam.isoformat()} if exam else None,
            "timezone": self.plan.get("timezone"),
            "archived": bool(self.plan.get("archived")),
            "made": self.today.isoformat(),
            "last_studied": log[-1]["date"] if log else None,
            "section": f"{section['id']}. {section['title']}",
            "finished": self.finished(),
            "goals": len(self.goals),
            "mastered": sum(self.goal_state(g) == "mastered" for g in self.goals),
            "reviews": sorted(
                p["review"] for i, p in self.progress["goals"].items()
                if i in self.goals and p.get("review")
            ),
        }

    def summary(self):
        i = self.current_index()
        mastered = sum(self.goal_state(g) == "mastered" for g in self.goals)
        lines = [f"{self.plan['topic']}: {mastered} of {len(self.goals)} goals mastered"]
        lines += exam_lines(exam_date(self.plan.get("exam")), len(self.goals) - mastered, self.today)
        finished = self.finished()
        if finished:
            lines.append("Reached the end of the plan")
        for k, section in enumerate(self.sections):
            total = len(section["goals"])
            done = total - len(self.open_goals(section))
            marker = ">" if k == i and not finished else " "
            lines.append(f"{marker} {section['id']}. {section['title']} ({done}/{total})")
            if k <= i or done:
                for goal in section["goals"]:
                    lines.append(f"    {goal['id']} [{self.goal_state(goal['id'])}] {goal['text']}")
        reviews = self.reviews()
        if reviews:
            lines.append("Reviews due today: " + ", ".join(g["id"] for g in reviews))
        return "\n".join(lines)


def read_card(path):
    card = read_json(path)
    numbers = ("goals", "mastered")
    if (
        not isinstance(card, dict)
        or card.get("type") != CARD
        or not all(isinstance(card.get(k), int) for k in numbers)
        or not all(isinstance(card.get(k), str) for k in ("topic", "section", "made"))
        or not isinstance(card.get("reviews"), list)
        or (card.get("exam") is not None and exam_date(card["exam"]) is None)
    ):
        raise NotebookError(f"{path} is not a notebook card")
    return card


def find_subjects(paths):
    """Each path is a folder of notebooks, one notebook, or a card file."""
    for path in map(Path, paths):
        if path.is_file():
            yield path
        elif (path / "plan.json").is_file():
            yield path
        elif path.is_dir():
            yield from sorted(p.parent for p in path.glob("*/plan.json"))
            yield from sorted(path.glob("cards/*.json"))


def overview(paths, today=None):
    subjects, problems, archived, seen = [], [], 0, set()
    for path in find_subjects(paths):
        if path.resolve() in seen:
            continue
        seen.add(path.resolve())
        try:
            is_card = path.is_file()
            card = read_card(path) if is_card else Notebook(path, today).card()
            day = today or today_in(card.get("timezone"))
        except (NotebookError, KeyError, TypeError, ValueError) as e:
            problems.append(f"Could not read {path}: {e}")
            continue
        if card.get("archived"):
            archived += 1
            continue
        subjects.append((card, day, is_card, path))

    def order(subject):
        card, day = subject[:2]
        exam = exam_date(card.get("exam"))
        if not exam:
            return (1, 0, card["topic"])
        days = (exam - day).days
        return (0, days, card["topic"]) if days >= 0 else (2, -days, card["topic"])

    lines = [count(len(subjects), "subject") if subjects else "No subjects found"]
    if archived:
        lines[0] += f", {archived} archived"
    pressing = None
    for card, day, is_card, path in sorted(subjects, key=order):
        exam = exam_date(card.get("exam"))
        left = card["goals"] - card["mastered"]
        due = sum(r <= day.isoformat() for r in card["reviews"])
        details = exam_lines(exam, left, day)
        details.append(f"{card['mastered']} of {card['goals']} goals mastered")
        if due:
            details.append(f"{count(due, 'review')} due")
        details.append("reached the end of the plan" if card.get("finished") else f"now in {card['section']}")
        if card.get("last_studied"):
            details.append(f"last studied on {card['last_studied']}")
        details.append(f"card from {card['made']}: {path}" if is_card else f"folder: {path}")
        lines += ["", card["topic"]] + [f"  {d}" for d in details]
        if exam and exam >= day and left:
            pace = left / max((exam - day).days, 1)
            if pressing is None or pace > pressing[0]:
                pressing = (pace, card["topic"])
    if pressing and len(subjects) > 1:
        lines += ["", f"Most pressing: {pressing[1]} (most goals left per day before its exam)"]
    if problems:
        lines += [""] + problems
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "status", "record", "advance", "reviews"):
        command = commands.add_parser(name)
        command.add_argument("folder")
        if name == "record":
            command.add_argument("goal")
            command.add_argument("result", choices=sorted(STATES))
            command.add_argument("--note")
        if name == "advance":
            command.add_argument("--skip", action="store_true")
    commands.add_parser("card").add_argument("folder")
    commands.add_parser("overview").add_argument("paths", nargs="*", default=["notebooks"])
    args = parser.parse_args(argv)

    try:
        if args.command == "overview":
            print(overview(args.paths))
            return 0
        notebook = Notebook(args.folder)
        if args.command == "validate":
            print(f"Valid plan: {len(notebook.sections)} sections, {len(notebook.goals)} goals")
        elif args.command == "card":
            print(json.dumps(notebook.card(), ensure_ascii=False, indent=2))
        elif args.command == "status":
            print(notebook.summary())
        elif args.command == "record":
            goal = notebook.record(args.goal, args.result, args.note)
            suffix = f", review on {goal['review']}" if goal.get("review") else ""
            print(f"{args.goal}: {goal['state']}{suffix}")
        elif args.command == "advance":
            following = notebook.advance(args.skip)
            if following:
                print(f"Now: {following['id']}. {following['title']}")
            else:
                print("That was the last section: the plan is finished")
        else:
            goals = notebook.reviews()
            print("\n".join(f"{g['id']} {g['text']}" for g in goals) or "Nothing to review today")
    except NotebookError as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
