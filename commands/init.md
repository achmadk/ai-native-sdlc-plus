---
description: Install the AI-native SDLC gate (scripts, CI workflows, hooks) into this project
argument-hint: "[--agents claude,cursor,copilot,codex,gemini,opencode,kilo]"
disable-model-invocation: true
---

Install the SDLC runtime bundled with this plugin into the current project. The skills need it for `scripts/lane.py` and the evidence gate. It requires Python 3.8+ and Git. If `python3` is unavailable (common on Windows), use `python`.

1. Preview the install. This writes nothing:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sdlc.py" init --root "${CLAUDE_PROJECT_DIR}" --dry-run $ARGUMENTS
```

2. Show the user the planned writes and wait for them to confirm.
3. After they confirm, install:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sdlc.py" init --root "${CLAUDE_PROJECT_DIR}" $ARGUMENTS
```

4. Report the result as printed. If there is a conflict, name the files and stop. Never overwrite them or delete `.sdlc-install.json` to force the install.

Installing only copies files. It does not activate the git hooks or protect any branch, so do not tell the user the gate is enforced.
