# One Developer. One Month. A Thousand Deliveries.

Building an agent orchestration workflow with Google Antigravity and Herdr to deliver 100 issues in a day

This is the starter for the GDG Jakarta workshop. We’ll fix the code behind a registration dashboard using Antigravity with Gemini and Herdr.

The project starts with bugs: **3 tests pass and 8 fail**. The app shows 0 remaining seats and 0 attendees. After the fixes, it should show **4 remaining seats**, **2 attendees**, and pass all 11 tests.

## Start here

Install Node.js 22+, Git, Herdr TUI, and Antigravity CLI. Sign in to Antigravity and try a Gemini prompt before the event. No `npm install` is needed.

Use a fresh folder for each attempt:

```bash
mkdir gdg-workshop-attempt-01 &&
cd gdg-workshop-attempt-01 &&
git clone --depth 1 --single-branch https://github.com/RaihanParl/gdg-jakarta-agent-orchestration.git &&
cd gdg-jakarta-agent-orchestration
```

If that outer folder already exists, choose another name. The worker folders will be created next to the project.

Open `codelab.html` from the cloned folder, or read [codelab.md](codelab.md). You have already cloned the starter, so skip its clone block and continue with the tool checks. The [online guide](https://gdg-jakarta-agents-raihan.web.app/codelab.html) is the same workshop with a ZIP setup route.

## Open the app

```bash
npm run web
```

Open the URL printed in the terminal, normally http://localhost:4173. Leave this terminal running while you use Herdr in another tab. If port 4173 is busy, use `PORT=4174 npm run web` and open the new URL.

The page reads `src/summary.js`. Refresh after integration to see your changes. The online preview always shows the unfinished starter; your edits appear in the local app.

## Pick the issues

| GitHub issue | Allowed file |
| --- | --- |
| [#1: Count confirmed seats](https://github.com/RaihanParl/gdg-jakarta-agent-orchestration/issues/1) | `src/capacity.js` |
| [#2: Count unique confirmed emails](https://github.com/RaihanParl/gdg-jakarta-agent-orchestration/issues/2) | `src/attendees.js` |
| [#3: Combine both results](https://github.com/RaihanParl/gdg-jakarta-agent-orchestration/issues/3) | `src/summary.js` |

You select issues #1 and #2. The orchestrator checks their acceptance criteria and dependencies, then assigns exactly one issue to each worker in separate worktrees. `issues/` contains offline copies. You review each tested commit against its issue before approving issue #3, which the coordinator handles as the integration issue. Keep changes local; no PR or deployment is needed. Leave the shared GitHub issues open for other attendees.

Run `npm test` for the full suite, or `npm run test:capacity`, `npm run test:attendees`, and `npm run test:summary` for each task. `npm run demo` prints the summary as JSON.

## Skills

The active workshop skill is in [`.agents/skills/herdr-orchestration/`](.agents/skills/herdr-orchestration/). It includes `SKILL.md`, `agents/openai.yaml`, `scripts/notify-worker-stops.py`, and the notifier tests. The codelab also installs the Herdr skill from your CLI with `herdr --skill`.

The speaker’s general orchestration instructions and paired Herdr caller helper are in [skills/](skills/README.md). The native-event notifier requires Codex on Linux; the Antigravity lab uses direct READY/BLOCKED messages and does not start it.

The workshop takes one hour: 15 minutes of slides, 40 minutes of practice, and 5 minutes of questions. English materials, Indonesian delivery.

Speaker: **Raihan Parlaungan**, Senior Software Engineer at Indivara. 9+ years in engineering, since 2017. Socials: @raihan_parl. [GitHub](https://github.com/RaihanParl).
