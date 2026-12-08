---
name: run-sbt-sandboxed
description: Run or smoke-test the Sisyphus Boulder Tracker REPL against a throwaway data file. Use whenever you need to execute main.py, verify a change works, or reproduce a bug in this project. Never run it against the real data file.
---

# Running Sisyphus Boulder Tracker safely

## Private data — hard rule
The data file is chosen by the `SBT_DATA_FILE` env var, falling back to
`data/boulders.json` in the repo dir. Both the fallback and whatever the user's
shell exports point at real, private todo data.
**Never read, cat, open, copy, or run the app against either**, and never run
`main.py` without setting `SBT_DATA_FILE` to a scratch file *in the same command*.
The app loads and *saves* the data file. An unset or empty variable falls back to
the real file, and the user's shell may already export their real path.

## How to run
```bash
cd <repo root>
S=<session scratchpad dir>
echo '[]' > "$S/test_boulders.json"
printf 'add Dishes\nwash\n3\n\nls\npush 0\n\n' | SBT_DATA_FILE="$S/test_boulders.json" .venv/bin/python main.py
cat "$S/test_boulders.json"
```

Use an absolute path for the scratch file. A relative one resolves against the
repo dir, not the current directory.

- Seed the test file with whatever fixture boulders you need (`[]` or hand-written
  dicts matching `Boulder.to_dict()`).
- Each line of piped stdin answers one `input()` prompt, in order. A blank line
  accepts the default for date prompts (today's date).
- When stdin runs out, `input()` raises `EOFError` and you get a traceback. That's
  expected. Only Ctrl-C is handled (pressed twice to exit), not EOF.
- readline pre-fill (`set_startup_hook`) has no effect with piped stdin, so in
  `inspect` edit mode you must type the full value, not rely on the pre-filled one.

## Environment
- `.venv` is Python 3.12 with `colorama` (the only third-party dependency).
  `main.py`'s shebang uses system `python3`, which also has colorama.
- `readline` is stdlib on Linux, so the app is not portable to Windows as-is.
