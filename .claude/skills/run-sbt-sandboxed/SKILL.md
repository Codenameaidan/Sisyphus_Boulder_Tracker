---
name: run-sbt-sandboxed
description: Run or smoke-test the Sisyphus Boulder Tracker REPL against a throwaway data file. Use whenever you need to execute main.py, verify a change works, or reproduce a bug in this project. Never run it against the real data file.
---

# Running Sisyphus Boulder Tracker safely

## Private data — hard rule
`boulder_store.DATA_FILE` points at the user's real, private todo data
(currently an absolute Dropbox path; also `data/boulders.json` in the repo dir).
**Never read, cat, open, copy, or run the app against either file**, and never run
`./main.py` / `python main.py` directly — it loads and *saves* that file.

## How to run
`main.py` does all its work at import time (`boulder_store = BoulderStore()` at
module level, `main()` at the bottom), and `BoulderStore.save/retrieve` read the
module-level `DATA_FILE` on each call. So patch `DATA_FILE` before importing `main`:

```bash
cd <repo root>
S=<session scratchpad dir>
echo '[]' > "$S/test_boulders.json"
printf 'add Dishes\nwash\n3\n\nls\npush 0\n\n' | .venv/bin/python -c "
import sys; sys.path.insert(0, '.')
import boulder_store; boulder_store.DATA_FILE = '$S/test_boulders.json'
import main"
cat "$S/test_boulders.json"
```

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
