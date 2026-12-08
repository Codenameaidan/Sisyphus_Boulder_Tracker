---
name: change-boulder-schema
description: Add, rename, or remove a field on the Boulder model, or change how boulders are persisted (boulder.py / boulder_store.py). Use for any change that affects the shape of the saved JSON.
---

# Changing the Boulder model or storage

## Private data — hard rule
The live JSON file (`boulder_store.DATA_FILE`, an absolute Dropbox path) is the
user's private todo data. **Never read or open it, or `data/boulders.json`, to
"check the current shape"**. The schema is fully defined by `Boulder.to_dict()`.
If you need to know something about the existing data, ask the user.

## Current model (`boulder.py`)
| field | type | notes |
|---|---|---|
| `id` | int | assigned by `BoulderStore.generate_id()` (max + 1, starting at 0) |
| `name` | str | |
| `description` | str | may be `""` |
| `interval` | int | days between completions |
| `last_completed` | str | `"YYYY/MM/DD"` |
| `completion_history` | list[str] | `"YYYY/MM/DD"` strings, appended on `push` |

## Storage (`boulder_store.py`)
- The whole list is rewritten on every `save()` (`json.dump(..., indent=4)`).
- `retrieve()` starts with an empty list only on `FileNotFoundError` (first run).
  On `JSONDecodeError` it raises `BoulderStoreLoadError`, and `main.py` prints
  the error and exits without saving. Never reintroduce a silent empty-list
  fallback for a file that exists: with save-on-every-change, the next edit
  would overwrite the user's data.
- `os.path.join(SCRIPT_DIR, <absolute path>)` just returns the absolute path.
  `SCRIPT_DIR` is effectively unused right now. Don't "fix" the path without
  asking, because the user pointed it at Dropbox on purpose for sync.

## Adding a field: must stay backward compatible
Existing saved files won't have the new key, and `from_dict` uses `data["key"]`
(KeyError → crash on startup, not the silent fallback above).
1. Add the parameter to `Boulder.__init__` **with a default** (at the end).
2. Add it to `to_dict()`.
3. In `from_dict()`, read it with `data.get("new_field", <default>)`.
4. Update every `Boulder(...)` construction (currently only `add()` in `main.py`).
5. If it should be visible/editable, update `inspect_boulder` (display + edit
   prompts) and possibly `ls`/`progress_bar`.

Renaming/removing a field is a data migration. Propose the approach to the user
before writing it (e.g. accept both keys in `from_dict` for a while).

## Known quirks (don't silently fix; mention to the user)
- In `Boulder.__init__`, the `last_completed is None` default assigns to the
  local variable *after* `self.last_completed` is set, so it has no effect.
- Legacy `*.pkl` storage was replaced by JSON (commit a164880). `.pkl` files in
  `data/` are leftovers. Don't reintroduce pickle.

## Verify
Smoke-test with the `run-sbt-sandboxed` skill, including a fixture file in the
**old** shape (without the new field) to prove old data still loads.
