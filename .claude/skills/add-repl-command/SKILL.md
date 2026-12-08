---
name: add-repl-command
description: Add or change a command in the Sisyphus Boulder Tracker REPL (main.py). Use when the user asks for a new command like "snooze", "history", "rename", or changes to ls/add/push/letgo/inspect/clear/help.
---

# Adding a REPL command

All commands live in `main.py`. Reuse the existing helpers. Don't add new
input/printing/date utilities when one already exists.

## Checklist
1. **Write the handler** as `def my_command(args):`. `args` is a list of the
   whitespace-split words after the command name (`input_str.split(" ")`, so double
   spaces produce empty-string args). `ls` is called as `ls(None)` at startup, so
   handlers that might be called internally should tolerate `None`.
2. **Register it** in the `commands` dict (name → function).
3. **Document it** in `help_command`, matching the dotted column alignment:
   `" name <arg> .... Description"` (the descriptions line up at column 17).

## Patterns to reuse
- **Requires an ID:**
  ```python
  if(len(args) == 0):
      print_error("Please provide a boulder ID.")
      return
  boulder_id = args[0]
  boulder = get_boulder(boulder_id)   # validates digits + existence, prints its own errors
  if not boulder:
      return
  ```
- **Prompting:** `get_question_input("Prompt: ")`, never bare `input()` (that's
  only for the main `⛰` prompt via `get_input()`).
- **Pre-filled editable prompt** (used for dates and inspect-edit):
  ```python
  readline.set_startup_hook(lambda: readline.insert_text(default_value))
  try:
      value = get_question_input("Prompt: ")
  finally:
      readline.set_startup_hook()
  ```
  Always clear the hook in `finally`, or the pre-fill leaks into the next prompt.
- **Dates** are strings in `"%Y/%m/%d"` format. Use `current_date_str()` for today.
  Validate with `datetime.datetime.strptime(value, "%Y/%m/%d")` in try/except
  ValueError → `print_error("Invalid date format: must be YYYY/MM/DD. Please try again.")`.
- **Integers:** `if not value.isdigit(): print_error(...); return`.
- **Confirmation:** `get_question_input("... (y/n): ")`, and anything other than `"y"` aborts.
- **Output:** `print_error(msg)` (red `!`), `print_success(msg)` (green `✔`).
  Success messages follow `f"Boulder (id={id}, name={name}) <verb>."`.
- **Persisting:** mutate the `Boulder` object(s) in `boulder_store.boulders`, then
  call `boulder_store.save()`. Use `boulder_store.add(b)` for new boulders, since it
  saves for you. IDs come from `boulder_store.generate_id()`.
- **Due-date math / display** lives in `progress_bar(boulder)`. Reuse its
  calculation rather than recomputing days-left elsewhere (or extract a helper
  from it if a second caller needs it, and ask the user first).

## Conventions
- Validation failure = print an error and `return`. No exceptions, no retries.
- Keep the existing code style (parenthesized `if(...)`, f-strings).
- If the change also needs a new field on `Boulder`, follow the
  `change-boulder-schema` skill.

## Verify
Smoke-test with the `run-sbt-sandboxed` skill. Never run against the real data file.
