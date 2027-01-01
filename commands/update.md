---
description: Update this project's SDLC runtime to the version bundled with the plugin
disable-model-invocation: true
---

Updating the plugin does not change the scripts already copied into a project. This command does. If `python3` is unavailable, use `python`.

1. Preview the update. This writes nothing:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sdlc.py" update --root "${CLAUDE_PROJECT_DIR}" --dry-run
```

2. Show the user the planned writes and wait for them to confirm.
3. After they confirm, update:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sdlc.py" update --root "${CLAUDE_PROJECT_DIR}"
```

4. Report the result as printed. Keep locally modified files: if there is a conflict, name the files and stop.
