#!/usr/bin/env python3
"""Track study progress. progress.json is the single source of truth.

Everything between `<!-- progress:NAME:start -->` and `<!-- progress:NAME:end -->`
in the Markdown files is generated from it; all other text is left untouched.

Exit codes: 0 success, 1 generated files are out of date, 2 invalid input.
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys
import tempfile
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path

SCHEMA_VERSION = 1
HISTORY_LIMIT = 15
BAR_WIDTH = 20


class ProgressError(Exception):
    """The input is invalid, and nothing has been written."""


# --- Loading and validation ------------------------------------------------


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ProgressError(f"progress.json: duplicate key {key!r}")
        result[key] = value
    return result


def load(path: Path) -> dict:
    try:
        text = path.read_text(encoding="utf-8")
        data = json.loads(text, object_pairs_hook=_unique_keys)
    except json.JSONDecodeError as exc:
        raise ProgressError(
            f"{path.name}: invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc
    except (OSError, UnicodeDecodeError) as exc:
        raise ProgressError(f"cannot read {path}: {exc}") from exc
    validate(data)
    return data


def _fields(value, expected: dict, where: str) -> None:
    """Require exactly the expected keys, each with the expected type."""
    if not isinstance(value, dict):
        raise ProgressError(f"{where}: expected an object")
    if missing := expected.keys() - value.keys():
        raise ProgressError(f"{where}: missing {', '.join(sorted(missing))}")
    if unknown := value.keys() - expected.keys():
        raise ProgressError(f"{where}: unknown field {', '.join(sorted(unknown))}")
    for key, kind in expected.items():
        # type() rather than isinstance(): True must not pass as an integer.
        if type(value[key]) is not kind and kind is not object:
            raise ProgressError(f"{where}.{key}: expected {kind.__name__}")
        if kind is str and (not value[key].strip() or re.search(r"[\r\n<>|]", value[key])):
            raise ProgressError(f"{where}.{key}: empty, or contains a line break, <, > or |")
        if kind is list and not value[key]:
            raise ProgressError(f"{where}.{key}: must not be empty")


def _date(value, where: str) -> date | None:
    if value is None:
        return None
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ProgressError(f"{where}: expected null or a YYYY-MM-DD date")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise ProgressError(f"{where}: {exc}") from exc
    # One day of tolerance: CI runs in UTC and may be behind the local date.
    if parsed > date.today() + timedelta(days=1):
        raise ProgressError(f"{where}: {value} is in the future")
    return parsed


def validate(data) -> None:
    _fields(
        data,
        {"schema_version": int, "certification": dict, "last_updated": object, "domains": list},
        "progress.json",
    )
    if data["schema_version"] != SCHEMA_VERSION:
        raise ProgressError(f"schema_version: expected {SCHEMA_VERSION}")
    _fields(
        data["certification"], {"name": str, "exam_code": str, "guide_url": str}, "certification"
    )
    if not re.fullmatch(r"https://[^\s()]+", data["certification"]["guide_url"]):
        raise ProgressError("certification.guide_url: expected an https URL")
    updated = _date(data["last_updated"], "last_updated")

    seen: set[str] = set()
    completed: list[date] = []

    def check_item(item: dict, pattern: str, where: str) -> None:
        if not re.fullmatch(pattern, item["id"]):
            raise ProgressError(f"{where}.id: unexpected value {item['id']!r}")
        if item["id"] in seen:
            raise ProgressError(f"{where}.id: duplicate {item['id']!r}")
        seen.add(item["id"])
        if done := _date(item["completed"], f"{item['id']}.completed"):
            completed.append(done)

    for index, domain in enumerate(data["domains"], 1):
        where = f"domains[{index}]"
        _fields(
            domain,
            {
                "number": int, "name": str, "short_name": str, "weight": int,
                "tasks": list, "labs": list,
            },
            where,
        )  # fmt: skip
        if domain["number"] != index:
            raise ProgressError(f"{where}.number: expected {index}")
        if not 0 < domain["weight"] <= 100:
            raise ProgressError(f"{where}.weight: expected 1 to 100")
        skills: set[str] = set()
        for position, task in enumerate(domain["tasks"], 1):
            task_where = f"{where}.tasks[{position}]"
            _fields(task, {"id": str, "title": str, "skills": list}, task_where)
            if task["id"] != f"{index}.{position}":
                raise ProgressError(f"{task_where}.id: expected '{index}.{position}'")
            for skill in task["skills"]:
                _fields(skill, {"id": str, "title": str, "completed": object}, task_where)
                check_item(skill, re.escape(task["id"]) + r"\.[1-9]\d*", task_where)
                skills.add(skill["id"])
        for lab in domain["labs"]:
            _fields(
                lab, {"id": str, "title": str, "skills": list, "completed": object}, f"{where}.labs"
            )
            check_item(lab, r"lab-\d{2}", f"{where}.labs")
            for ref in lab["skills"]:
                if not isinstance(ref, str) or ref not in skills:
                    raise ProgressError(f"{lab['id']}: unknown skill {ref!r} in domain {index}")

    total = sum(domain["weight"] for domain in data["domains"])
    if total != 100:
        raise ProgressError(f"domain weights add up to {total}, expected 100")
    if completed and (updated is None or updated < max(completed)):
        raise ProgressError("last_updated is older than the latest completed item")


# --- Calculation -----------------------------------------------------------


def items(domain: dict) -> list[dict]:
    return [skill for task in domain["tasks"] for skill in task["skills"]] + domain["labs"]


def domain_progress(domain: dict) -> Fraction:
    entries = items(domain)
    return Fraction(sum(entry["completed"] is not None for entry in entries), len(entries))


def overall_progress(data: dict) -> Fraction:
    return sum((d["weight"] * domain_progress(d) for d in data["domains"]), Fraction()) / 100


def percent(value: Fraction) -> str:
    """One decimal, rounded down, so 100% appears only when everything is done."""
    tenths = int(value * 1000)
    return f"{tenths // 10}%" if tenths % 10 == 0 else f"{tenths / 10:.1f}%"


def bar(value: Fraction) -> str:
    filled = int(value * BAR_WIDTH)
    return "█" * filled + "░" * (BAR_WIDTH - filled)


# --- Rendering -------------------------------------------------------------


def _box(entry: dict) -> str:
    return "x" if entry["completed"] else " "


def _suffix(entry: dict) -> str:
    return f" — {entry['completed']}" if entry["completed"] else ""


def render_overview(data: dict) -> str:
    total = overall_progress(data)
    lines = [
        f"**Study plan progress:** `{bar(total)}` **{percent(total)}**",
        "",
        "| Domain | Exam weight | Completed | Progress |",
        "| :-- | --: | --: | :-- |",
    ]
    for d in data["domains"]:
        value, entries = domain_progress(d), items(d)
        done = sum(entry["completed"] is not None for entry in entries)
        lines.append(
            f"| [{d['number']}. {d['name']}](domains/domain-{d['number']}.md) | {d['weight']}% "
            f"| {done}/{len(entries)} | `{bar(value)}` {percent(value)} |"
        )
    lines += ["", f"Last updated: {data['last_updated'] or 'not started'}"]
    return "\n".join(lines)


def render_history(data: dict) -> str:
    done = [entry for d in data["domains"] for entry in items(d) if entry["completed"]]
    if not done:
        return "_Nothing completed yet._"
    done.sort(key=lambda entry: entry["completed"], reverse=True)
    lines = ["| Date | Item |", "| :-- | :-- |"]
    lines += [f"| {e['completed']} | `{e['id']}` {e['title']} |" for e in done[:HISTORY_LIMIT]]
    if len(done) > HISTORY_LIMIT:
        lines += ["", f"_Latest {HISTORY_LIMIT} of {len(done)}. Domain pages list every date._"]
    return "\n".join(lines)


def render_checklist(domain: dict) -> str:
    value = domain_progress(domain)
    lines = [
        f"**{domain['name']}** — {domain['weight']}% of scored content",
        "",
        f"`{bar(value)}` {percent(value)}",
    ]
    for task in domain["tasks"]:
        lines += ["", f"### {task['id']} {task['title']}", ""]
        lines += [f"- [{_box(s)}] `{s['id']}` {s['title']}{_suffix(s)}" for s in task["skills"]]
    lines += ["", "### Labs", ""]
    lines += [
        f"- [{_box(lab)}] [`{lab['id']}`](../labs/README.md#{lab['id']}) {lab['title']}{_suffix(lab)}"
        for lab in domain["labs"]
    ]
    return "\n".join(lines)


def render_labs(data: dict) -> str:
    lines = ["| Lab | Topic | Skills | Status |", "| :-- | :-- | :-- | :-- |"]
    for d in data["domains"]:
        for lab in d["labs"]:
            status = f"Completed {lab['completed']}" if lab["completed"] else "Planned"
            lines.append(
                f"| [`{lab['id']}`](#{lab['id']}) | {lab['title']} "
                f"| {', '.join(lab['skills'])} | {status} |"
            )
    return "\n".join(lines)


def replace_block(text: str, name: str, content: str, where: str) -> str:
    start, end = f"<!-- progress:{name}:start -->", f"<!-- progress:{name}:end -->"
    if text.count(start) != 1 or text.count(end) != 1 or text.index(start) > text.index(end):
        raise ProgressError(f"{where}: expected exactly one ordered pair of '{name}' markers")
    before, rest = text.split(start)
    _, after = rest.split(end)
    newline = "\r\n" if "\r\n" in text else "\n"
    block = newline.join([start, *content.split("\n"), "", end])
    return f"{before}{block}{after}"


def _read(path: Path) -> str:
    # Bytes, not read_text(): universal newlines would hide CRLF and rewrite it.
    try:
        return path.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ProgressError(f"cannot read {path}: {exc}") from exc


def render_files(root: Path, data: dict) -> dict[Path, str]:
    """Return the new text of every generated file that would change."""
    blocks = {
        root / "README.md": {"overview": render_overview(data), "history": render_history(data)},
        root / "labs" / "README.md": {"labs": render_labs(data)},
    }
    for d in data["domains"]:
        blocks[root / "domains" / f"domain-{d['number']}.md"] = {"checklist": render_checklist(d)}
    changes = {}
    for path, sections in blocks.items():
        original = _read(path)
        updated = original
        for name, content in sections.items():
            updated = replace_block(updated, name, content, path.relative_to(root).as_posix())
        if updated != original:
            changes[path] = updated
    return changes


def dump(data: dict) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def write(path: Path, text: str) -> None:
    """Replace a file atomically, so an interruption cannot truncate it."""
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(text.encode("utf-8"))
        if path.exists():
            os.chmod(temporary, path.stat().st_mode)
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


# --- Commands --------------------------------------------------------------


def apply(root: Path, changes: dict[Path, str], dry_run: bool) -> None:
    if not changes:
        print("Already up to date.")
    for path, text in changes.items():
        name = path.relative_to(root).as_posix()
        if dry_run:
            diff = difflib.unified_diff(
                _read(path).splitlines(), text.splitlines(), f"a/{name}", f"b/{name}", lineterm=""
            )
            print("\n".join(diff))
        else:
            write(path, text)
            print(f"Updated {name}")


def set_completed(data: dict, ids: list[str], done: str | None) -> bool:
    """Mark items complete (a date) or reopen them (None). Return True on change."""
    known = {entry["id"]: entry for d in data["domains"] for entry in items(d)}
    if unknown := [item_id for item_id in ids if item_id not in known]:
        raise ProgressError(f"unknown item: {', '.join(unknown)}")
    changed = False
    for item_id in ids:
        entry = known[item_id]
        if (entry["completed"] is None) == (done is None):
            print(f"{item_id}: no change ({entry['completed'] or 'not completed'})")
            continue
        entry["completed"] = done
        changed = True
    if changed:
        data["last_updated"] = date.today().isoformat()
        validate(data)
    return changed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Track AWS certification study progress.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status", help="show current progress")
    commands.add_parser("validate", help="validate progress.json")
    commands.add_parser("check", help="fail if generated Markdown is out of date")
    render = commands.add_parser("render", help="regenerate Markdown from progress.json")
    complete = commands.add_parser("complete", help="mark skills or labs as completed")
    complete.add_argument("--date", default=date.today().isoformat(), help="YYYY-MM-DD")
    reopen = commands.add_parser("reopen", help="undo a completion")
    for command in (complete, reopen):
        command.add_argument("ids", nargs="+", metavar="ID", help="for example 1.1.1 or lab-01")
    for command in (render, complete, reopen):
        command.add_argument("--dry-run", action="store_true", help="show changes, write nothing")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles may default to cp1252.

    root = args.root.resolve()
    source = root / "progress.json"
    try:
        data = load(source)
        if args.command == "validate":
            print("progress.json is valid.")
        elif args.command == "status":
            for d in data["domains"]:
                value = domain_progress(d)
                print(f"{bar(value)} {percent(value):>6}  {d['number']}. {d['name']}")
            total = overall_progress(data)
            print(f"{bar(total)} {percent(total):>6}  Study plan (weighted)")
        elif args.command == "check":
            if stale := render_files(root, data):
                names = ", ".join(path.relative_to(root).as_posix() for path in stale)
                print(f"Out of date: {names}. Run: python scripts/progress.py render", file=sys.stderr)
                return 1
            print("Generated files are up to date.")
        elif args.command == "render":
            apply(root, render_files(root, data), args.dry_run)
        else:
            done = args.date if args.command == "complete" else None
            changes = {}
            if set_completed(data, args.ids, done):
                changes[source] = dump(data)
            changes.update(render_files(root, data))
            apply(root, changes, args.dry_run)
    except ProgressError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
