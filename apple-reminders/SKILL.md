---
name: apple-reminders
description: Create reminders in the Apple Reminders app from natural language. Use this skill whenever the user wants to set a reminder, add a to-do, remember something, or create a task — even if they just say "remind me to...", "don't let me forget...", "add to my reminders", or "I need to remember to...". Always use this skill for any Reminders-related request, even casual ones.
---

# Apple Reminders Skill

Create reminders in the macOS Apple Reminders app using natural language.

## Fields you can set
- **Title** — the task or thing to remember (required)
- **Due date/time** — when the reminder fires
- **List** — which Reminders list to add it to
- **Notes** — optional extra detail

## Workflow

### Step 1: Parse the request

From the user's natural language, extract:

- **Title**: the core task — strip filler phrases like "remind me to", "don't forget to", "I need to remember to"
- **Due date/time**: resolve relative expressions to an absolute datetime using today's date
  - "tomorrow at 3pm" → next day at 15:00
  - "next Friday" → upcoming Friday (if no time given, use 09:00)
  - "in 2 hours" → now + 2 hours
  - If only a date is given with no time → default to 09:00
- **List**: only if explicitly mentioned (e.g. "add to my Work list", "in Shopping")
- **Notes**: any extra detail the user provides beyond the title

### Step 2: Handle the list

**If the user specified a list:**
Run `--get-lists` first to check that it exists. If the list doesn't exist, tell the user and ask whether to use an existing list instead (show the available ones).

**If no list was mentioned:**
Run `--get-lists` to get their lists, then ask:

> "Which list should I add this to? Your default **Reminders** list, or one of these: [list the user's other lists]?"

Wait for the answer before creating the reminder.

### Step 3: Create the reminder

```bash
python3 <skill_dir>/scripts/create_reminder.py \
  --title "TITLE" \
  [--due-date "YYYY-MM-DDTHH:MM:SS"] \
  --list "LIST NAME" \
  [--notes "NOTES"]
```

`<skill_dir>` is the directory containing this SKILL.md file.

### Step 4: Confirm

After the script prints success, summarize for the user what was created: title, due date/time (if any), and which list.

## Getting available lists

```bash
python3 <skill_dir>/scripts/create_reminder.py --get-lists
```

Returns a JSON array of list names, e.g. `["Reminders", "Work", "Shopping"]`.

## Notes

- Requires macOS with the Reminders app. On first use, macOS may prompt the user to grant Reminders access — that's expected and required.
- The `--due-date` value must be ISO format: `YYYY-MM-DDTHH:MM:SS` (e.g. `2026-04-10T15:00:00`)
- Title and notes with quotes or special characters are handled automatically by the script
