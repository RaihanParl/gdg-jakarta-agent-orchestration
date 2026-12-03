# Full skill bundles

These are copies of the skills installed on the speaker’s always-on PC on 2 December 2026. They include the scripts and tests, with installation paths made portable. The workshop instructions are in [`.agents/skills/herdr-orchestration/`](../.agents/skills/herdr-orchestration/), alongside copies of the notifier, its tests, and agent metadata. The `skills/` folder keeps the general orchestration instructions and original bundles.

**The helpers below are optional and run with Codex on Linux. The Antigravity lab does not start them.**

## Files

- `herdr-orchestration/SKILL.md`: instructions for coordinating workers.
- `herdr-orchestration/agents/openai.yaml`: the skill’s name and prompt in the agent interface.
- `herdr-orchestration/scripts/notify-worker-stops.py`: tells the coordinator when one of its workers stops. A stop notification does not mean the task succeeded.
- `herdr/scripts/herdr-context.py`: finds and verifies the pane belonging to the current Codex session. The notifier imports this helper.
- The `test_*.py` files: tests for those helpers.

The notifier listens to Herdr events rather than repeatedly checking status. It takes one initial snapshot after subscription, only watches the workers you list, and avoids repeating the same stop notification.

## If you want to run the notifier

You need Linux, Codex, and Herdr. The caller helper reads `/proc`, local Codex session state, and the Herdr socket.

For the general Codex workflow, install `skills/herdr-orchestration/` and `skills/herdr/` in `${CODEX_HOME:-$HOME/.codex}/skills/`, keeping their names and scripts. Check an existing installation before replacing it. Running `herdr --skill` only prints instructions; it does not install these helper scripts.

The notifier expects `herdr/scripts/herdr-context.py` under that skills directory. Start it from the verified coordinator pane with the real IDs of workers you created. Keep its process handle and stderr, check for the `SUBSCRIBED` acknowledgement, and test a stop notification with an owned worker before relying on it. Stop the listener when your team finishes. Do not make up `HERDR_ENV` or borrow another conversation’s pane.

Workers still need to send their READY or BLOCKED messages. The notifier is an extra check for a worker that stops without replying.

## Tests

These tests use mocks and temporary files. They do not start agents or connect to live Herdr:

```bash
python3 -B -m unittest discover -s skills/herdr/scripts -p 'test_*.py'
python3 -B -m unittest discover -s .agents/skills/herdr-orchestration/scripts -p 'test_*.py'
python3 -B skills/herdr-orchestration/scripts/notify-worker-stops.py --help
```

## Copy details

The original runtime scripts and caller-helper tests are unchanged. Additional notifier tests were added for this repository. Instruction paths were made portable, and a private project QA link and evidence comment were removed or generalized. Credentials, runtime logs, cached caller bindings, bytecode, and private links are excluded.

An older public skill version has separate subscriber, recorder, and pinger scripts. It is different from this installed version. This bundle keeps the installed version’s files together.
