#!/usr/bin/env python3
"""PreToolUse hook (Write|Edit): refuse to write anything that looks like a credential.

Exit 2 blocks the tool call and tells Claude why.
"""
import json
import re
import sys

PATTERNS = {
    "clé API Anthropic": r"sk-ant-[A-Za-z0-9_\-]{20,}",
    "clé API OpenAI": r"sk-(?:proj-)?[A-Za-z0-9]{32,}",
    "jeton GitHub": r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}",
    "clé AWS": r"\bAKIA[0-9A-Z]{16}\b",
    "clé Google": r"\bAIza[0-9A-Za-z_\-]{35}\b",
    "jeton Slack": r"\bxox[abprs]-[A-Za-z0-9\-]{10,}",
    "clé privée": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
}

try:
    payload = json.load(sys.stdin)
except Exception:
    sys.exit(0)

tool_input = payload.get("tool_input") or {}
text = "\n".join(str(tool_input.get(k, "")) for k in ("content", "new_string"))
for edit in tool_input.get("edits") or []:
    text += "\n" + str(edit.get("new_string", ""))

for label, pattern in PATTERNS.items():
    if re.search(pattern, text):
        print(f"Écriture bloquée : le contenu ressemble à un(e) {label}. "
              "Ne mets jamais de secret dans un fichier du dépôt.", file=sys.stderr)
        sys.exit(2)
