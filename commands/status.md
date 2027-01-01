---
description: Compare this project's SDLC runtime with the plugin's copy (read-only)
---

Run this and report the ownership and drift results as printed. It does not modify files. If `python3` is unavailable, use `python`.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sdlc.py" status --root "${CLAUDE_PROJECT_DIR}"
```
