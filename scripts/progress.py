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
import sys
from contextlib import nullcontext
from datetime import date
from fractions import Fraction
from pathlib import Path

from study_plan import (
    ProgressError,
    domain_progress,
    exclusive,
    items,
    overall_progress,
    parse,
    percent,
    read,
    replace_block,
    validate,
    write_files,
)

HISTORY_LIMIT = 15
BAR_WIDTH = 20
Changes = dict[Path, tuple[bytes, bytes]]  # Path: (content when read, new content).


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


def render_files(root: Path, data: dict) -> Changes:
    """Return every generated file that would change."""
    blocks = {
        root / "README.md": {"overview": render_overview(data), "history": render_history(data)},
        root / "labs" / "README.md": {"labs": render_labs(data)},
    }
    for d in data["domains"]:
        blocks[root / "domains" / f"domain-{d['number']}.md"] = {"checklist": render_checklist(d)}
    changes = {}
    for path, sections in blocks.items():
        original = read(path)
        try:
            text = original.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ProgressError(f"cannot read {path.name}: not UTF-8") from exc
        for name, content in sections.items():
            text = replace_block(text, name, content, path.relative_to(root).as_posix())
        if text.encode() != original:
            changes[path] = (original, text.encode())
    return changes


def dump(data: dict) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


# --- Commands --------------------------------------------------------------


def apply(root: Path, changes: Changes, dry_run: bool) -> None:
    if not changes:
        print("Already up to date.")
    names = {path: path.relative_to(root).as_posix() for path in changes}
    if dry_run:
        for path, (old, new) in changes.items():
            before, after = old.decode().splitlines(), new.decode().splitlines()
            name = names[path]
            print("\n".join(difflib.unified_diff(before, after, f"a/{name}", f"b/{name}", lineterm="")))
        return
    write_files(changes)
    for name in names.values():
        print(f"Updated {name}")


def set_completed(data: dict, ids: list[str], done: str | None) -> bool:
    """Mark items complete (a date) or reopen them (None). Return True on change."""
    known = {entry["id"]: entry for d in data["domains"] for entry in items(d)}
    if unknown := [item_id for item_id in ids if item_id not in known]:
        raise ProgressError(f"unknown item: {', '.join(unknown)}")
    if done is not None and done > date.today().isoformat():
        raise ProgressError("the completion date is in the future; record only finished work")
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
    writes = args.command in {"render", "complete", "reopen"} and not args.dry_run
    try:
        # Held from reading to writing, so parallel commands cannot lose updates.
        with exclusive(root) if writes else nullcontext():
            return run(args, root, source)
    except (ProgressError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def run(args: argparse.Namespace, root: Path, source: Path) -> int:
    original = read(source)
    data = parse(original)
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
        changes: Changes = {}
        if set_completed(data, args.ids, done):
            changes[source] = (original, dump(data).encode())
        changes.update(render_files(root, data))
        apply(root, changes, args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
