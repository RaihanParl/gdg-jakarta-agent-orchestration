# One Developer. One Month. A Thousand Deliveries.

Building an agent orchestration workflow with Google Antigravity and Herdr to deliver 100 issues in a day

A GDG Jakarta workshop starter for coordinating Google Antigravity CLI agents with Herdr and a reusable orchestration skill.

**This is the unfinished starting project.** It contains intentional bugs. A fresh checkout runs 11 tests: **3 pass and 8 fail**. Participants fix the project during the workshop. Facilitator solutions are not included.

## Get started

Install Node.js 22+, Git, Herdr TUI, and Antigravity CLI. Sign in to Antigravity and verify a Gemini prompt works before attending. There are no npm dependencies to install.

```bash
mkdir gdg-workshop-attempt-01 &&
cd gdg-workshop-attempt-01 &&
git clone --depth 1 --single-branch https://github.com/RaihanParl/gdg-jakarta-agent-orchestration.git &&
cd gdg-jakarta-agent-orchestration
npm test
```

Use a new outer attempt folder for each run or pair. If that name already exists, choose another unused name.

The nonzero exit from `npm test` is expected at the starting point. Read the failures as your workshop backlog.

Open **[codelab.html](codelab.html)** from the cloned folder in your browser, or read **[codelab.md](codelab.md)** directly on GitHub. You have already cloned the project: skip the codelab’s clone block and continue at “From the cloned repository root, check”. The HTML guide runs locally without a server. GitHub's file view displays its source, so clone before opening it.

## What you will learn

- Break a backlog into independent tasks and identify dependencies.
- Run Antigravity workers through Herdr in separate Git worktrees.
- Verify worker identities and the coordinator return address.
- Receive direct READY/BLOCKED handoffs instead of polling.
- Review the exact worker commits and test outcomes before local integration.
- Adapt a reusable orchestration skill for your own projects.

The session has a 15-minute opening, a 40-minute codelab, and a 5-minute discussion. Materials are in English, with Indonesian delivery.

## The project

The project implements a small event-registration calculation using synthetic data. It has three tasks:

| Issue | Assignment | Writable file |
| --- | --- | --- |
| [01 Capacity](issues/01-capacity.md) | Count confirmed seats correctly | `src/capacity.js` |
| [02 Attendees](issues/02-attendees.md) | Normalize and deduplicate confirmed attendee emails | `src/attendees.js` |
| [03 Summary](issues/03-summary.md) | Combine both reviewed helpers | `src/summary.js` |

The first two tasks can run in parallel. The summary depends on both. Each worker commits only its assigned source file in its own worktree. You review those commits before the coordinator integrates them locally. The finished exercise should pass all 11 tests.

## Full production skill bundles

The complete skills from the speaker’s installed setup are included in [`skills/`](skills/README.md):

- [`skills/herdr-orchestration/`](skills/herdr-orchestration/SKILL.md): full instructions, `agents/openai.yaml`, the native-event `notify-worker-stops.py` helper, and notifier tests.
- [`skills/herdr/`](skills/herdr/SKILL.md): the paired Herdr instructions, `herdr-context.py` caller-recovery helper, and its regression tests.

The lab uses the smaller `.agents/skills/herdr-orchestration/SKILL.md` adaptation. The production helpers are Linux/Codex-specific and are not started automatically for the Antigravity lab. Read the [runtime requirements and test commands](skills/README.md) before using them. The notifier subscribes to native events rather than polling worker status.

## Install the official Herdr skill

From the cloned project root:

```bash
mkdir -p .agents/skills/herdr &&
herdr --skill > .agents/skills/herdr/SKILL.md &&
test -s .agents/skills/herdr/SKILL.md
```

The workshop's custom `.agents/skills/herdr-orchestration/SKILL.md` is already included. Follow the codelab to create your local baseline branch and tag after installing the official release-matched skill. The local commit ensures worker worktrees also have that skill. Complete the Git identity check in prework; the codelab then verifies the baseline tag points to HEAD and contains the official skill before launching workers.

Run the coordinator inside a real Herdr pane in this repository, using Antigravity CLI with a Gemini model available to your account. The lab explicitly requests two worker sessions and isolated local worktrees. It does not require remote pushes, PRs, GitHub issue updates, deployment, or a Google Cloud project.

## Commands

```bash
npm test
npm run test:capacity
npm run test:attendees
npm run test:summary
npm run demo
```

The initial demo prints unfinished zero values. Completing the exercise produces a summary with 4 remaining seats and 2 unique confirmed attendee emails.

## References

- [Antigravity CLI quickstart](https://antigravity.google/docs/getting-started?tab=cli)
- [Herdr agent automation](https://herdr.dev/tui/docs/agent-automation/)
- [RaihanParl's public skills](https://github.com/RaihanParl/ai-skill)

## Speaker

**Raihan Parlaungan — Senior Software Engineer at Indivara.**

9+ years of engineering experience spanning production systems, engineering leadership, data platforms, and backend/cloud mentoring.

## Visual demo

Run `npm run web` from this project root and open http://localhost:4173. Keep that terminal running while using Herdr in another tab. The unfinished dashboard shows 0 remaining seats and 0 attendees. After reviewed integration, refresh it to see 4 remaining seats and 2 unique attendees. The page imports the actual summary function; the agents still edit only the three assigned source modules. No package installation is needed.
