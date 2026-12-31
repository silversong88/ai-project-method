#!/usr/bin/env python3
"""Keep requirements/TRACKER.md in step with the user stories and use cases.

Each story (### US-...) and use case (## UC-...) gets a tracker row with its status,
the tests and code that implement it, and a fingerprint of its text from when it was
last built. When a built item's text changes, it's marked "Changed": it needs
development again. Every change is written to the tracker's change log.

Commands (all take --dir, default: requirements/ next to this repo):
  sync                                   add new items, flag changed ones, log it all
  check                                  report drift; exit 1 if the tracker or the design map is out of date
  set <ID> <status>                      set a status (Not started, In progress, Deferred)
  done <ID> [--tests ...] [--code ...]   mark built: status Done, fingerprint = current text
  hook                                   UserPromptSubmit hook: sync, then tell Claude what needs development

The design map is the "Where the designs are" section of README.md: a table of the
live design files (name, file ID) and a table giving each use case's design file and page.
Every use case must be in it, mapped to a live file and a page, or to "No screen" or
"Not designed yet", so nothing is built from a retired file or a stale copy.
"""
import argparse
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

DEFAULT_DIR = Path(__file__).resolve().parents[1] / "requirements"
STATUSES = ["Not started", "In progress", "Done", "Changed", "Deferred", "Removed"]
BUILT = {"Done", "Changed"}
HEADING = re.compile(r"^(#{2,3}) ((?:US|UC)-[A-Z0-9-]+)\s*·\s*(.+?)\s*$")
COLUMNS = ["ID", "Title", "Status", "Tests", "Code", "Fingerprint"]
MAP_HEADING = "## Where the designs are"
NO_DESIGN = {"No screen", "Not designed yet"}
FILE_ID = re.compile(r"^[\w.:/-]{6,}$")  # a Paper or Figma file ID, or a folder path

INTRO = """# Requirements tracker

Living status of every user story and use case. `scripts/requirements_tracker.py` keeps
this file in step with `user-stories/` and `use-cases/`; run `sync` after editing them
(a hook also does it on every prompt). Edit statuses with the script, not by hand.

Statuses: **Not started**, **In progress**, **Done** (built and tested), **Changed** (the
text changed after it was built, so it needs development), **Deferred**, **Removed**.
The fingerprint is a hash of the item's text when it was last built (or last synced, if
it isn't built yet).
"""


def fingerprint(text):
    lines = [line.strip() for line in text.strip().splitlines() if line.strip() and line.strip() != "---"]
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()[:8]


def read_items(req_dir):
    """All stories and use cases in document order: {id: (title, fingerprint)}."""
    items = {}
    for sub in ("user-stories", "use-cases"):
        for path in sorted((req_dir / sub).glob("*.md")):
            current, level, body = None, None, []

            def finish():
                if current:
                    items[current[0]] = (current[1], fingerprint("\n".join(body)))

            for line in path.read_text().splitlines():
                match = HEADING.match(line)
                is_heading = line.startswith("#")
                if match or (current and is_heading and len(line) - len(line.lstrip("#")) <= level):
                    finish()
                    current, body = None, []
                    if match:
                        level = len(match.group(1))
                        current = (match.group(2), match.group(3))
                if current:
                    body.append(line)
            finish()
    return items


class Tracker:
    def __init__(self, req_dir):
        self.path = req_dir / "TRACKER.md"
        self.rows = {}  # id -> dict(columns)
        self.log = []   # newest first
        if self.path.exists():
            self._parse(self.path.read_text())

    def _parse(self, text):
        table, _, log = text.partition("## Change log")
        for line in table.splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if line.startswith("| ") and len(cells) == len(COLUMNS) and re.match(r"(US|UC)-", cells[0]):
                self.rows[cells[0]] = dict(zip(COLUMNS, cells))
        self.log = [line for line in log.splitlines() if line.startswith("- ")]

    def note(self, message):
        self.log.insert(0, f"- {date.today().isoformat()}: {message}")

    def save(self, items):
        order = list(items) + [i for i in self.rows if i not in items]
        lines = [INTRO, "| " + " | ".join(COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
        for item_id in order:
            row = self.rows[item_id]
            lines.append("| " + " | ".join(row[c] or "" for c in COLUMNS) + " |")
        lines += ["", "## Change log", "", *self.log, ""]
        self.path.write_text("\n".join(lines))


def sync(req_dir):
    """Bring the tracker in step with the documents. Returns ids that need development now."""
    items = read_items(req_dir)
    tracker = Tracker(req_dir)
    alerts = []
    for item_id, (title, fp) in items.items():
        row = tracker.rows.get(item_id)
        if row is None or row["Status"] == "Removed":
            tracker.rows[item_id] = {"ID": item_id, "Title": title, "Status": "Not started",
                                     "Tests": "", "Code": "", "Fingerprint": fp}
            tracker.note(f"{item_id} added: {title}")
            alerts.append(f"{item_id} is new ({title})")
            continue
        row["Title"] = title
        if row["Fingerprint"] == fp:
            continue
        if row["Status"] == "Done":
            row["Status"] = "Changed"
            tracker.note(f"{item_id} changed after it was built; needs development")
            alerts.append(f"{item_id} changed after it was built and needs development ({title})")
        elif row["Status"] != "Changed":
            row["Fingerprint"] = fp
            tracker.note(f"{item_id} updated")
    for item_id, row in tracker.rows.items():
        if item_id not in items and row["Status"] != "Removed":
            row["Status"] = "Removed"
            tracker.note(f"{item_id} removed from the requirements")
            alerts.append(f"{item_id} was removed ({row['Title']}); remove or adapt its code and tests")
    tracker.save(items)
    return alerts


def check(req_dir):
    items = read_items(req_dir)
    tracker = Tracker(req_dir)
    problems = []
    for item_id, (title, fp) in items.items():
        row = tracker.rows.get(item_id)
        if row is None or row["Status"] == "Removed":
            problems.append(f"{item_id} is missing from the tracker")
        elif row["Status"] == "Changed" or (row["Status"] == "Done" and row["Fingerprint"] != fp):
            problems.append(f"{item_id} changed after it was built and needs development")
        elif row["Fingerprint"] != fp:
            problems.append(f"{item_id} was edited since the last sync")
    for item_id, row in tracker.rows.items():
        if item_id not in items and row["Status"] != "Removed":
            problems.append(f"{item_id} is in the tracker but no longer in the requirements")
    return problems + design_map_problems(req_dir, items)


def read_design_map(req_dir):
    """The README's design map as (live files {name: file ID}, {design: [(file, page)]}), or None."""
    readme = req_dir / "README.md"
    if not readme.exists() or MAP_HEADING not in readme.read_text():
        return None
    section = readme.read_text().split(MAP_HEADING, 1)[1].split("\n## ", 1)[0]
    live, mapped, table = {}, {}, None
    for line in section.splitlines():
        if not line.startswith("|"):
            table = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if set(line) <= set("|-: "):
            continue
        if table is None:
            table = cells[0]
        elif table == "Design file" and len(cells) >= 2 and FILE_ID.match(cells[1]):
            live[cells[0]] = cells[1]
        elif table == "Design" and len(cells) >= 3:
            mapped.setdefault(cells[0], []).append((cells[1], cells[2]))
    return live, mapped


def design_map_problems(req_dir, items):
    """Use cases the README's design map doesn't place in a live design file and page."""
    if not (req_dir / "README.md").exists():
        return []
    design_map = read_design_map(req_dir)
    if design_map is None:
        return [f'README.md has no "{MAP_HEADING[3:]}" section mapping each use case to its design file']
    live, mapped = design_map
    problems = []
    for item_id in items:
        if not item_id.startswith("UC-"):
            continue
        rows = mapped.get(item_id)
        if not rows:
            problems.append(f"{item_id} isn't in the README's design map; add its design file and page")
            continue
        for file, page in rows:
            if file in NO_DESIGN:
                continue
            if file not in live:
                problems.append(f'{item_id}\'s design is mapped to "{file}", which isn\'t a live design file')
            elif not page:
                problems.append(f"{item_id}'s design map row has no page")
    return problems


def update(req_dir, item_id, status, tests=None, code=None):
    if status not in STATUSES:
        sys.exit(f"Unknown status '{status}'. Use one of: {', '.join(STATUSES)}")
    sync(req_dir)
    items = read_items(req_dir)
    tracker = Tracker(req_dir)
    if item_id not in items:
        sys.exit(f"{item_id} isn't in the requirements")
    row = tracker.rows[item_id]
    row["Status"] = status
    if tests is not None:
        row["Tests"] = tests
    if code is not None:
        row["Code"] = code
    if status == "Done":
        row["Fingerprint"] = items[item_id][1]
        tracker.note(f"{item_id} built" + (f" (tests: {row['Tests']})" if row["Tests"] else ""))
    else:
        tracker.note(f"{item_id} set to {status}")
    tracker.save(items)


def hook(req_dir):
    json.load(sys.stdin)
    if not (req_dir / "user-stories").is_dir() and not (req_dir / "use-cases").is_dir():
        return
    alerts = sync(req_dir) + design_map_problems(req_dir, read_items(req_dir))
    if not alerts:
        return
    context = (
        "Requirements changed (requirements/TRACKER.md has been updated). "
        "These items need development, test-first, per CLAUDE.md:\n- " + "\n- ".join(alerts)
    )
    json.dump({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": context}}, sys.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["sync", "check", "set", "done", "hook"])
    parser.add_argument("args", nargs="*")
    parser.add_argument("--dir", type=Path, default=DEFAULT_DIR)
    parser.add_argument("--tests")
    parser.add_argument("--code")
    opts = parser.parse_args()

    if opts.command == "hook":
        hook(opts.dir)
    elif opts.command == "sync":
        for alert in sync(opts.dir):
            print(alert)
    elif opts.command == "check":
        problems = check(opts.dir)
        for problem in problems:
            print(problem)
        sys.exit(1 if problems else 0)
    elif opts.command == "set":
        if len(opts.args) != 2:
            parser.error("usage: set <ID> <status>")
        update(opts.dir, opts.args[0], opts.args[1])
    elif opts.command == "done":
        if len(opts.args) != 1:
            parser.error("usage: done <ID> [--tests ...] [--code ...]")
        update(opts.dir, opts.args[0], "Done", opts.tests, opts.code)


if __name__ == "__main__":
    main()
