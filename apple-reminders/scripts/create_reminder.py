#!/usr/bin/env python3
"""Create and manage Apple Reminders via AppleScript."""

import argparse
import subprocess
import json
import sys
from datetime import datetime


def get_lists():
    script = """
tell application "Reminders"
    set listNames to name of every list
    set output to ""
    repeat with n in listNames
        set output to output & n & linefeed
    end repeat
    return output
end tell
"""
    result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error getting lists: {result.stderr.strip()}", file=sys.stderr)
        sys.exit(1)
    lists = [line.strip() for line in result.stdout.strip().split("\n") if line.strip()]
    print(json.dumps(lists))


def escape_applescript(text):
    return text.replace("\\", "\\\\").replace('"', '\\"')


def create_reminder(title, due_date=None, list_name="Reminders", notes=None):
    escaped_title = escape_applescript(title)
    escaped_list = escape_applescript(list_name)

    lines = [
        'tell application "Reminders"',
        f'    set targetList to list "{escaped_list}"',
        "    set newReminder to make new reminder at end of targetList",
        f'    set name of newReminder to "{escaped_title}"',
    ]

    if due_date:
        dt = datetime.fromisoformat(due_date)
        lines += [
            "    set dueDate to current date",
            f"    set year of dueDate to {dt.year}",
            f"    set month of dueDate to {dt.month}",
            f"    set day of dueDate to {dt.day}",
            f"    set hours of dueDate to {dt.hour}",
            f"    set minutes of dueDate to {dt.minute}",
            "    set seconds of dueDate to 0",
            "    set due date of newReminder to dueDate",
            "    set remind me date of newReminder to dueDate",
        ]

    if notes:
        escaped_notes = escape_applescript(notes)
        lines.append(f'    set body of newReminder to "{escaped_notes}"')

    lines.append("end tell")

    script = "\n".join(lines)
    result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)

    if result.returncode != 0:
        print(f"Error creating reminder: {result.stderr.strip()}", file=sys.stderr)
        sys.exit(1)

    summary = f"Created reminder: '{title}'"
    if due_date:
        dt = datetime.fromisoformat(due_date)
        summary += f" — due {dt.strftime('%A, %B %-d at %-I:%M %p')}"
    summary += f" — list: '{list_name}'"
    print(summary)


def main():
    parser = argparse.ArgumentParser(description="Create Apple Reminders")
    parser.add_argument("--get-lists", action="store_true", help="List all reminder lists as JSON")
    parser.add_argument("--title", type=str, help="Reminder title")
    parser.add_argument(
        "--due-date",
        type=str,
        help="Due date in ISO format: YYYY-MM-DDTHH:MM:SS (e.g. 2026-04-10T09:00:00)",
    )
    parser.add_argument(
        "--list",
        dest="list_name",
        type=str,
        default="Reminders",
        help="Reminder list name (default: Reminders)",
    )
    parser.add_argument("--notes", type=str, help="Optional reminder notes/body text")

    args = parser.parse_args()

    if args.get_lists:
        get_lists()
    elif args.title:
        create_reminder(args.title, args.due_date, args.list_name, args.notes)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
