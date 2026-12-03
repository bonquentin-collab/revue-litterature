#!/usr/bin/env python3
"""PostToolUse hook (Write|Edit): after a .json file is edited, check it still parses.

Exit 2 sends the error back to Claude so it fixes the file at once,
instead of leaving a corrupted data file (journal, archive, cache) for the next run.
"""
import json
import sys

try:
    payload = json.load(sys.stdin)
except Exception:
    sys.exit(0)  # not our business if the hook input itself is unreadable

path = (payload.get("tool_input") or {}).get("file_path", "")
if not path.endswith(".json"):
    sys.exit(0)

try:
    with open(path, encoding="utf-8") as fh:
        json.load(fh)
except FileNotFoundError:
    sys.exit(0)
except json.JSONDecodeError as err:
    print(f"{path} n'est plus un JSON valide (ligne {err.lineno}, colonne {err.colno} : {err.msg}). "
          "Corrige le fichier avant de continuer.", file=sys.stderr)
    sys.exit(2)
