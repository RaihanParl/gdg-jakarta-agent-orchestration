# Full skills from the speaker’s always-on PC

These are the complete maintained skill bundles copied from the installed Codex skills on the speaker’s always-on PC. They are separate from the smaller workshop adaptation automatically discovered under `.agents/skills/herdr-orchestration/`.

```text
skills/
├── herdr-orchestration/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   └── scripts/
│       ├── notify-worker-stops.py
│       └── test_notify_worker_stops.py
└── herdr/
    ├── SKILL.md
    └── scripts/
        ├── herdr-context.py
        └── test_herdr_context.py
```

## What the scripts do

`notify-worker-stops.py` subscribes to real Herdr events for an explicitly supplied worker allowlist. It performs a single initial snapshot after subscription acknowledgement, forwards relevant stops to the verified coordinator, and suppresses repeated stopped-state notifications. It does not run a periodic status scanner. Its messages indicate a runtime stop, not successful task delivery.

`herdr-context.py` recovers and verifies the Linux Codex caller’s pane context, preventing commands from using another conversation’s inherited pane. The stop notifier imports this helper from the installed `herdr` skill.

`agents/openai.yaml` supplies the orchestration skill’s display name, description, and default prompt.

## Runtime requirements

The notifier and caller-recovery helper are **Linux/Codex-specific**. Caller recovery reads Linux `/proc`, the local Codex conversation state, and the Herdr socket. These files do not make an Antigravity session into a Codex session, and installing them is not required for the Antigravity workshop lab.

For Linux Codex use, install both complete skill directories into `${CODEX_HOME:-$HOME/.codex}/skills/`, retaining their directory names and scripts. Inspect an existing installation before replacing files. Merely running `herdr --skill` copies an instruction document; it does not install these custom helpers.

The notifier expects the paired helper at `${CODEX_HOME:-$HOME/.codex}/skills/herdr/scripts/herdr-context.py`. Run it only from a verified coordinator context with actual owned workspace/pane IDs. Keep its process handle and stderr visible, verify the `SUBSCRIBED` acknowledgement, test delivery with an owned bootstrap stop, and stop your owned listener when the team finishes. Never use a made-up `HERDR_ENV` or another conversation’s pane.

The full skill documents prefer native task messaging where available and otherwise use verified Herdr prompts. The workshop adaptation keeps direct pushed READY/BLOCKED handoffs and does not start this production notifier automatically.

## Check the bundled code locally

These checks use mocks and temporary fixtures. They do not connect to live Herdr or start agents:

```bash
python3 -B -m unittest discover -s skills/herdr/scripts -p 'test_*.py'
python3 -B -m unittest discover -s skills/herdr-orchestration/scripts -p 'test_*.py'
python3 -B skills/herdr-orchestration/scripts/notify-worker-stops.py --help
```

## Source and changes

The installed bundles were inspected on 2 December 2026. The three runtime/regression Python files copied from the machine are unchanged. Only instruction-document installation paths were made portable and a project-specific QA link/evidence comment was generalized or removed. Additional notifier regression tests were added for this repository. Credentials, local worker preferences, cached caller bindings, bytecode, runtime logs, and project-specific private links are excluded.

An older public snapshot of the speaker’s skill has separate event-subscriber, recorder, and pinger scripts. It differs from this installed version. The current installed bundle above is the source used here; those older scripts are not silently mixed into it.
