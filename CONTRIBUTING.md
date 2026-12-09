# Contributing

This repository tests the FluxBoard keyboard. Useful changes:

- **Briefs and personas.** `AGENT_BRIEF.md` and `personas.json` decide what an agent does and on which phone. A new check
  should say what a pass looks like and what the agent can and cannot observe through `adb`.
- **Scripts.** Anything under `scripts/` runs inside the workflow. Keep new logic covered by a test in `tests/`
  (`python3 -m unittest discover -s tests`, offline, no secrets) and keep `shellcheck -S warning` clean.
- **Never loosen the keyboard guard.** The agent is denied `adb shell input text`, `ime`, `force-stop`, `pm clear` and
  uninstall on purpose: the first bypasses the keyboard, the rest unbind it.

The harness comes from [mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers) (MIT). Fixes that
are not FluxBoard-specific belong upstream as well.
