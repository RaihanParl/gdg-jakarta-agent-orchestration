author: GDG Jakarta Workshop
summary: Coordinate Antigravity agents with Herdr and a reusable orchestration skill
id: one-developer-many-agents
categories: ai, developer-tools
status: Draft
environments: Web

# One Developer. One Month. A Thousand Deliveries.

Building an agent orchestration workflow with Google Antigravity and Herdr to deliver 100 issues in a day

## Start here: your mission and setup
Duration: 0:00

<div class="step-brief"><p><strong>GOAL</strong> Install the tools, test Antigravity with Gemini, and prepare a fresh starter project before the workshop.</p><p><strong>WHERE</strong> Read this page; run prework commands in your TERMINAL.</p><p><strong>LOOK FOR</strong> A working Gemini prompt and a fresh unfinished project.</p></div>


<div class="mission">
<p class="eyebrow">YOUR MISSION</p>
<h2>Fix the registration dashboard with two AI workers.</h2>
<p>You will run a registration dashboard in your browser, watch its broken counts, then refresh it after the agents fix the code. The GDG team needs two answers: <strong>How many seats are left?</strong> and <strong>How many different people registered?</strong> The starter gets these wrong. You will ask an Antigravity coordinator to assign two fixes to separate workers, review their results, then combine them.</p>
<div class="outcomes"><div><span>STARTING DEMO</span><strong>0 seats left · 0 attendees</strong><small>11 tests: 3 pass, 8 fail</small></div><div><span>YOUR FINISHED RESULT</span><strong>4 seats left · 2 attendees</strong><small>11 tests: all passing</small></div></div>
<p><strong>Start the frontend:</strong> run <code>npm run web</code> in your project root and open <strong>http://localhost:4173</strong>. Follow <a href="codelab.html#step-2">the dashboard setup step</a> for the full sequence.</p>
<p><strong>You leave with:</strong> a visible registration dashboard backed by your fixed JavaScript code, experience coordinating agents, and an orchestration skill you can adapt to your own project.</p>
</div>

### The workflow you will practise

<div class="workflow" aria-label="You brief the coordinator, which delegates to capacity and attendee workers, then integrates after your review"><div><b>1. You</b><span>Choose the work</span></div><i aria-hidden="true">→</i><div><b>2. Coordinator</b><span>Assigns and relays</span></div><i aria-hidden="true">→</i><div><b>3. Two workers</b><span>Fix separate files</span></div><i aria-hidden="true">→</i><div><b>4. You review</b><span>Then integrate</span></div></div>

**What the tools do:** Antigravity CLI runs the AI conversations with Gemini. Herdr keeps those conversations in separate terminal panes and lets them send messages to each other. The orchestration skill is the coordinator’s reusable set of instructions: who owns each file, how to report results, and when to ask for your review.

**Your job during the lab:** paste the supplied prompts into the coordinator, watch the workers, read their evidence, and decide when to integrate. The coordinator creates and briefs the workers for you.

### Know where to type

| Label in this guide | Where it goes |
| --- | --- |
| **TERMINAL** | Your normal shell prompt, for commands such as `git` and `npm test` |
| **COORDINATOR CHAT** | The Antigravity input inside Herdr, for the supplied English prompts |
| **EDITOR** | Open the named file in your usual code editor |

A **pane** is one terminal area in Herdr. A **worktree** is a separate checkout so a worker can edit its own file safely. A **READY handoff** is a worker’s message containing its commit and actual test result. A **commit SHA** is the revision ID you review and integrate.

### How to use the images

The Antigravity input screenshot was captured from a real Herdr pane; its account details are redacted. The output captures below come from the verified Antigravity rehearsal and its independent test run. They are formatted excerpts for readability, with long paths shortened. The skill image shows the actual workshop file. Use them to recognize each checkpoint; your pane IDs, paths and commit SHAs will differ.

### Prepare before event day

Complete this preparation before the one-hour session. The opening takes 15 minutes, this lab takes 40 minutes, and discussion takes 5 minutes. Materials are in English. The instructor delivers the session in Indonesian.

### Prerequisites

You should be comfortable opening a terminal, reading JavaScript, and inspecting a Git diff. Use macOS or Linux for the commands below, or an instructor-tested WSL environment on Windows. Native PowerShell needs different shell syntax.

Install Node.js 22 or newer, Git, Herdr TUI, and the **Antigravity CLI** before arriving. The Antigravity desktop app alone does not provide the terminal sessions used in this lab. Follow the official [Antigravity quickstart](https://antigravity.google/docs/getting-started?tab=cli) and [Herdr install guide](https://herdr.dev/tui/docs/install/). Sign in to Antigravity, select a Gemini model available to your account, and successfully complete a small test prompt. You need network access and sufficient agent quota for one coordinator and two worker sessions. No Google Cloud project or deployment is required.

Clone the unfinished workshop starter into a fresh directory:

**TERMINAL — run this command block:**

```bash
mkdir gdg-workshop-attempt-01 &&
cd gdg-workshop-attempt-01 &&
git clone --depth 1 --single-branch https://github.com/RaihanParl/gdg-jakarta-agent-orchestration.git &&
cd gdg-jakarta-agent-orchestration
```

This repository contains the unfinished project and the codelab. It has no facilitator solutions. Keep your workshop changes local.

From the cloned repository root, check:

**TERMINAL — run this command block:**

```bash
node --version
git --version
herdr --version
agy --help
```

Before the workshop, confirm Git can create a local commit with your preferred identity:

**TERMINAL — run this command block:**

```bash
git var GIT_AUTHOR_IDENT && git var GIT_COMMITTER_IDENT
```

If either command fails, configure your preferred `user.name` and `user.email` in this project, then repeat the check. Use your own author identity, including a GitHub noreply email if preferred. Finish this before the timed lab.

Use a new outer directory for every attempt or pair: both sibling worker worktrees will be created inside it. If `gdg-workshop-attempt-01` already exists, choose a new unused name. Do not reuse an existing worker directory.

Install the release-matched official Herdr skill into this project:

**TERMINAL — run this command block:**

```bash
mkdir -p .agents/skills/herdr &&
herdr --skill > .agents/skills/herdr/SKILL.md &&
test -s .agents/skills/herdr/SKILL.md
```

The custom `.agents/skills/herdr-orchestration/SKILL.md` is already in the repository. The official Herdr skill supplies tool mechanics. The custom skill supplies this workshop's coordination policy. See [Herdr skill documentation](https://herdr.dev/tui/docs/agent-skill/) and [Antigravity skills](https://antigravity.google/docs/skills).

**Ready check:** `agy` opens, you can get a response using Gemini, and both skill files are nonempty. Stop and fix any failed setup command before proceeding. Exit the test agent before beginning the lab. If setup is incomplete, pair with a prepared attendee so you can still practise coordination within the time limit.

## What you will build
Duration: 3:00

<div class="step-brief"><p><strong>GOAL</strong> Understand why this project needs two independent fixes.</p><p><strong>WHERE</strong> Read the fixture and the task table below.</p><p><strong>LOOK FOR</strong> Explain why 6 reserved seats can belong to 2 attendees.</p></div>


### The concrete problem

The fixture in `fixtures/event.js` represents an event with **10 seats**. Confirmed bookings reserve **2 + 1 + 3 = 6 seats**. Two bookings belong to Ayu with differently formatted versions of the same email; another belongs to Budi. A cancelled booking uses no seats.

| Question | Correct answer | Why |
| --- | --- | --- |
| How many seats remain? | **4** | 10 seats minus 6 confirmed seats |
| How many unique attendees? | **2** | Ayu and Budi, after normalizing emails |

The project includes a small registration dashboard. It imports the actual backend summary code and displays the seat count, unique attendees, booking rows, and JSON response. After the agents fix and integrate the three source modules, refresh the page to see the result. The frontend, fixture, and tests are already provided; workers keep their existing source-file ownership.

### Your route through the lab

1. **Open the dashboard:** run `npm run web`, see 0 seats / 0 attendees, then launch the coordinator.
2. **Make a plan:** split seat counting and attendee counting into independent tasks.
3. **Read the rules:** find how the skill controls ownership and result delivery.
4. **Delegate:** the coordinator launches two workers and receives their READY messages.
5. **Move context:** relay why 6 reserved seats can represent 2 attendees.
6. **Review, combine, and refresh:** inspect the worker commits, approve integration, run all 11 tests, then refresh the dashboard to see 4 seats / 2 attendees.
7. **Take it home:** change one coordination rule for your own workflow.

Your visible deliverable is the GDG registration dashboard showing the correct results from its JavaScript backend. One agent fixes capacity calculations while another fixes attendee deduplication. You coordinate their work, review the results, and then connect the reviewed functions in an event summary.

By the end, you can assign separate work to agents, relay a result between them, distinguish an agent's state from evidence of success, and adapt a reusable orchestration skill.

### The roles

| Role | Responsibility |
| --- | --- |
| You | Choose tasks, inspect evidence, and accept the result |
| Antigravity coordinator | Delegate through Herdr, read responses, relay context, and track dependencies |
| Capacity worker | Edit only `src/capacity.js` |
| Attendee worker | Edit only `src/attendees.js` |

The coordinator implements the summary only after you request the integration phase. Each worker uses its own Git worktree and branch. The coordinator keeps the starting checkout intact until you accept the two fixes. Workers push result or blocker messages directly to the verified coordinator pane. This mirrors the current workflow on the speaker’s always-on PC, without requiring remote infrastructure.

**Checkpoint:** you can explain why issues 01 and 02 can run together and issue 03 must wait for their reviewed results.

## Open the dashboard and start the coordinator
Duration: 5:00

<div class="step-brief"><p><strong>GOAL</strong> Open the broken registration dashboard, see the failing tests, and start your coordinator.</p><p><strong>WHERE</strong> TERMINAL first; then Antigravity inside a Herdr pane.</p><p><strong>LOOK FOR</strong> 3 passing / 8 failing tests, a dashboard showing 0 / 0, then an Antigravity input prompt.</p></div>

From the cloned repository root, create your own local workshop branch. The official Herdr skill was installed in prework, so commit that release-matched file into your local baseline before creating worker worktrees:

**TERMINAL — run this command block:**

```bash
git switch -c workshop/local &&
git add .agents/skills/herdr/SKILL.md &&
git commit -m "Install release-matched Herdr skill for workshop" &&
git tag workshop-start &&
test "$(git rev-parse workshop-start)" = "$(git rev-parse HEAD)" &&
git cat-file -e workshop-start:.agents/skills/herdr/SKILL.md
```

The `workshop-start` tag is local to your fresh clone. Leave it on this starting revision. Do not force-update an existing tag or reuse a previous participant run; use a fresh clone instead.

Stop if the Git block reports any error. Do not create worker worktrees until the tag equals the current HEAD and `git cat-file` confirms the official Herdr skill exists in that baseline. Do not force-update an existing tag; use a fresh copy or clone for a new participant run.

After those Git checks succeed, run the intentionally failing baseline:

**TERMINAL — run this command block:**

```bash
npm test
```

Git needs your name and email configured. If the commit asks for them, set your preferred identity locally in this new repository and repeat the commit. There are no package dependencies, so `npm install` is unnecessary.

**Expected baseline: 11 tests, 3 passing and 8 failing.** These failures are the backlog, not setup problems. The starter's demo returns zero values until you complete the lab.

<figure class="lesson-figure"><a href="codelab-assets/01-baseline.png" target="_blank" rel="noopener" aria-label="Enlarge Starting test output"><img src="codelab-assets/01-baseline.png" alt="Starting test output" loading="lazy"></a><figcaption>The real rehearsal starts with 3 passing and 8 failing tests. This is the intended backlog, so continue to the planning step. <span>Click the image to enlarge.</span></figcaption></figure>



### See the broken result in your browser

Open a second normal terminal tab, enter this same workshop project directory, and start the frontend:

**TERMINAL — run this command block:**

```bash
npm run web
```

Open **http://localhost:4173** in your browser. Keep this server terminal running. The first view shows **0 remaining seats**, **0 unique attendees**, and an amber message saying the fixture is not correct yet. These values come from the unfinished `buildSummary` function.

The booking list shows why the correct answers will be **4 remaining seats** and **2 unique attendees**. The target labels are the fixture expectations; the large numbers are your current code’s actual output.

<figure class="lesson-figure"><a href="codelab-assets/07-frontend-before.png" target="_blank" rel="noopener" aria-label="Enlarge the unfinished registration dashboard"><img src="codelab-assets/07-frontend-before.png" alt="Registration dashboard before fixes: 0 remaining seats, 0 unique attendees, amber warning and four booking records" loading="lazy"></a><figcaption><strong>Before the fixes.</strong> This screenshot comes from the unfinished starter running locally. Keep the browser open while the agents work; refresh after integration. <span>Click the image to enlarge.</span></figcaption></figure>

Return to your first terminal tab to start Herdr below. Later, run review commands from a third normal terminal tab in the project root; leave both the web server and the coordinator running.

Keep the codelab and registration dashboard open in your browser. Use separate terminal tabs for the web server, Herdr/coordinator, and your later review commands.

Start Herdr:

**TERMINAL — run this command block:**

```bash
herdr
```

If Herdr attaches to an existing session, open a fresh shell pane for this lab and enter the cloned repository directory there. Before launching the coordinator, check in that pane:

**TERMINAL — run this command block:**

```bash
pwd
printenv HERDR_ENV
herdr --help
herdr agent start --help
```

`pwd` must show your workshop repository and `HERDR_ENV` must be `1`. Use this shell for the coordinator:

**TERMINAL — run this command block:**

```bash
agy
```

Choose a Gemini model available to your account. Keep the normal permission settings and read any prompts that need your decision.

<figure class="lesson-figure"><a href="codelab-assets/00-antigravity-input.png" target="_blank" rel="noopener" aria-label="Enlarge the Antigravity input screenshot"><img src="codelab-assets/00-antigravity-input.png" alt="Actual Antigravity CLI screen with a Gemini model selected and an empty greater-than input prompt between horizontal lines" loading="lazy"></a><figcaption><strong>This is COORDINATOR CHAT.</strong> Paste the next step’s English prompt at the <code>&gt;</code> input between the horizontal lines. Use your separate normal terminal for shell commands. Actual Herdr terminal capture; account details redacted. Your CLI version and theme may differ. <span>Click the image to enlarge.</span></figcaption></figure>

**Checkpoint:** the coordinator runs inside a Herdr pane in the correct directory. You can see its state in Herdr.

## Plan the backlog
Duration: 4:00

<div class="step-brief"><p><strong>GOAL</strong> Ask the coordinator to divide the work before coding.</p><p><strong>WHERE</strong> COORDINATOR CHAT — copy the prompt below.</p><p><strong>LOOK FOR</strong> Two independent workers proposed; summary waits for your review.</p></div>

Paste this into the coordinator:

**COORDINATOR CHAT — copy this prompt:**

```text
Use the herdr-orchestration skill in plan-only mode.
Read AGENTS.md and issues/01-capacity.md, issues/02-attendees.md,
and issues/03-summary.md. Explain the dependencies, file ownership,
and test evidence required for each task.
Do not start agents or edit files yet.
```

Check the plan against this contract:

| Issue | Writable file | Test command | Dependency |
| --- | --- | --- | --- |
| 01 Capacity | `src/capacity.js` | `npm run test:capacity` | None |
| 02 Attendees | `src/attendees.js` | `npm run test:attendees` | None |
| 03 Summary | `src/summary.js` | `npm run test:summary` | Review 01 and 02 first |

Confirmed registrations consume their **seat count**, including repeated bookings by the same email. The attendee list counts **unique normalized emails**. These are different measures.

**Checkpoint:** the coordinator proposes two independent workers and keeps issue 03 for later. Correct the plan before launching if it gives both workers the same file.

## Inspect the orchestration skill
Duration: 5:00

<div class="step-brief"><p><strong>GOAL</strong> Find the instructions that make the coordinator behave predictably.</p><p><strong>WHERE</strong> EDITOR to read the skill; COORDINATOR CHAT to ask about it.</p><p><strong>LOOK FOR</strong> A brief with a task, one writable file, a test, and a return address.</p></div>

Open `.agents/skills/herdr-orchestration/SKILL.md` in your editor. Its frontmatter makes the skill discoverable:

```yaml
---
name: herdr-orchestration
description: Coordinate the GDG workshop backlog through isolated Antigravity workers in Herdr and direct pushed handoffs. Use when assigned the coordinator role for the capacity and attendee issues. Worker assignments do not activate this skill.
---
```

Read the Establish push delivery, Isolate and dispatch, Handoffs, and Review and integrate sections. Find the instructions that:

1. Verify a worker bootstrap receipt before launching the rest of the team.
2. Give coding workers separate branches and worktrees.
3. Require direct READY or BLOCKED pushes instead of polling.
4. Pause for your review before integrating the dependent summary task.

Ask the coordinator:

**COORDINATOR CHAT — copy this prompt:**

```text
Explain which instructions come from the official herdr skill and
which come from herdr-orchestration. Show the worker assignment and
return format you will use. Keep this plan-only.
```


<figure class="lesson-figure"><a href="codelab-assets/02-skill.png" target="_blank" rel="noopener" aria-label="Enlarge Orchestration skill excerpt"><img src="codelab-assets/02-skill.png" alt="Orchestration skill excerpt" loading="lazy"></a><figcaption>Open this file in your editor. Find the first-worker receipt and direct READY/BLOCKED push rules. <span>Click the image to enlarge.</span></figcaption></figure>

Herdr provides the control surface. The skill tells the coordinator how to use it for this task. Separate conversations need explicit context handoffs.

If the skill does not appear, restart the coordinator from the repository after checking its path. You can also explicitly ask the agent to read the two `SKILL.md` files. Current Antigravity CLI versions expose skills as slash commands, but natural-language invocation keeps this exercise independent of command-menu changes.

**Checkpoint:** the worker assignment includes issue path, writable file, acceptance criteria, targeted test command, and expected response.

## Run two workers in parallel
Duration: 8:00

<div class="step-brief"><p><strong>GOAL</strong> Let the coordinator launch and assign the two independent fixes.</p><p><strong>WHERE</strong> COORDINATOR CHAT — paste the execution prompt once.</p><p><strong>LOOK FOR</strong> Two worker panes and two READY messages, each with 4 passing tests.</p></div>

Paste this into the coordinator:

**COORDINATOR CHAT — copy this prompt:**

```text
Execute the plan using herdr-orchestration and the official herdr skill.
Verify this coordinator pane and workspace as the worker push target.
Create two isolated worktrees from workshop-start:
../gdg-capacity on workshop/capacity and
../gdg-attendees on workshop/attendees.
Create sibling worker panes here, preserving my focus, with each
worker in its own worktree. Use Antigravity CLI and Gemini.
Bootstrap the first worker and require a pushed identity/cwd/route
receipt before launching the second. Keep the team allowlist current.
Then brief both independent workers without waiting for either result.
Capacity owns issue 01; attendees owns issue 02. Each may commit only
its assigned source file after the targeted suite passes.
Workers must push READY or BLOCKED directly to this verified pane.
Yield when workers have the work. No polling, agent wait, --wait,
watchers, extra helpers, remote pushes, or GitHub writes.
On both READY handoffs, inspect the exact commits and test evidence,
then pause for my review. Do not integrate or implement issue 03 yet.
```

New worker folders may trigger Antigravity’s workspace trust dialog. Read the exact path and approve only the workshop worktree you intend to use. The coordinator can pause to request this decision; it must not send blind confirmation keys.

You should see two additional agent panes. They may finish at different times. Observe how the coordinator uses the Herdr control surface.

<details class="optional"><summary>Optional: understand the commands the coordinator runs</summary>

The following are **command patterns** for reading the transcript, not another set of commands you must run:

**REFERENCE ONLY — the coordinator runs commands like these. Do not paste this example:**

```bash
git worktree add ../gdg-capacity -b workshop/capacity workshop-start
herdr pane split --current --direction right --cwd <worker-worktree> --no-focus
herdr agent start <unique-name> --kind agy --pane <returned-pane-id>
herdr agent prompt <worker> "<bounded assignment and verified return address>"
# From the worker, send its result directly to the coordinator:
herdr agent prompt <verified-coordinator-pane> "READY <issue, head, test evidence>"
```

The coordinator should parse actual pane IDs from JSON and choose split directions that fit your screen. Names and IDs shown in angle brackets are placeholders in this explanation only. The installed binary's help is the command authority.



</details>

<figure class="lesson-figure"><a href="codelab-assets/03-bootstrap.png" target="_blank" rel="noopener" aria-label="Enlarge First worker bootstrap receipt"><img src="codelab-assets/03-bootstrap.png" alt="First worker bootstrap receipt" loading="lazy"></a><figcaption>In the coordinator conversation, look for the first worker’s incoming message confirming its pane, directory, branch and return route. <span>Click the image to enlarge.</span></figcaption></figure>

<figure class="lesson-figure"><a href="codelab-assets/04-ready.png" target="_blank" rel="noopener" aria-label="Enlarge Two READY handoffs from the real rehearsal"><img src="codelab-assets/04-ready.png" alt="Two READY handoffs from the real rehearsal" loading="lazy"></a><figcaption>Each READY message must identify one issue, one source file, a tested commit SHA and 4 passing tests. Your IDs and SHAs will differ; use your own READY messages during review. <span>Click the image to enlarge.</span></figcaption></figure>

**Checkpoint:** each worker pushes a READY handoff with its commit SHA. The capacity suite passes 4 tests in its worktree and the attendee suite passes 4 tests in its worktree. The coordinator checkout is still unchanged. Its full suite remains at 3 passing and 8 failing until you integrate the worker commits.

## Relay context between agents
Duration: 5:00

<div class="step-brief"><p><strong>GOAL</strong> Make one worker’s result useful to another worker.</p><p><strong>WHERE</strong> COORDINATOR CHAT — paste the contract question.</p><p><strong>LOOK FOR</strong> Capacity says 6 reserved / 4 left; attendees explains 2 unique people.</p></div>

The fixture has two confirmed bookings under differently formatted versions of Ayu's email. Ask the coordinator to reconcile the meaning of the two workers' results:

**COORDINATOR CHAT — copy this prompt:**

```text
Relay a contract question to the capacity worker: should the repeated
Ayu email reduce the reserved-seat total? Ask for the fixture's reserved
seats and remaining seats, with a reason based on the issue contract.
Then pass that result to the attendee worker and ask it to explain why
the same fixture has a different unique-attendee count.
Ask each worker to push its answer to this verified coordinator pane.
Summarize those handoffs. Keep code unchanged and do not poll.
```

Expected explanation: the fixture reserves **6 seats**, leaves **4 seats**, and contains **2 unique confirmed attendee emails**. Deduplicating emails does not cancel confirmed bookings. The coordinator supplies the relevant context to the second worker through another prompt.

Inspect one pushed READY handoff. It should state the issue, worktree/branch, tested commit SHA, changed file, actual test command/outcome, and blockers. Ask for missing evidence if necessary.

**No polling:** the coordinator should yield while workers act, then resume on a direct pushed message. A report file or idle state is insufficient as a notification. If a delivery error or worker-reported failure occurs, inspect that specific problem once before retrying. If startup or an approval blocks an agent, inspect the actual dialog. Do not send blind confirmation keys.


<figure class="lesson-figure"><a href="codelab-assets/05-relay.png" target="_blank" rel="noopener" aria-label="Enlarge Actual cross-worker contract answers"><img src="codelab-assets/05-relay.png" alt="Actual cross-worker contract answers" loading="lazy"></a><figcaption>The capacity worker says 6 seats reserved and 4 left. After the coordinator relays that context, the attendee worker explains 2 unique emails. <span>Click the image to enlarge.</span></figcaption></figure>

**Checkpoint:** you can identify the message the coordinator relayed and explain why the second worker needed that context.

## Integrate fixes and refresh the dashboard
Duration: 7:00

<div class="step-brief"><p><strong>GOAL</strong> Accept the two fixes, then combine them into the summary.</p><p><strong>WHERE</strong> TERMINAL for your review; COORDINATOR CHAT for integration approval.</p><p><strong>LOOK FOR</strong> 11 passing tests and a refreshed dashboard with 4 remaining seats / 2 attendees.</p></div>

Open a third terminal tab and enter your workshop repository root (the coordinator checkout, not either worker folder). Keep the Antigravity coordinator open in Herdr. In this normal shell, review the two worker commits and run their targeted checks:

**TERMINAL — run this command block:**

```bash
git -C ../gdg-capacity show --stat HEAD
git -C ../gdg-capacity show HEAD -- src/capacity.js
npm run verify:handoff -- --worktree ../gdg-capacity --file src/capacity.js
git -C ../gdg-attendees show --stat HEAD
git -C ../gdg-attendees show HEAD -- src/attendees.js
npm run verify:handoff -- --worktree ../gdg-attendees --file src/attendees.js
```

Each verifier asks you to paste the SHA from that worker’s READY message. It rejects a dirty worktree, a different repository or branch, a different head, multiple commits or merge parents, an out-of-scope file, or failing targeted tests. The agent uses the same command with `--head` set to the actual reported SHA. Stop on any rejected handoff.

Compare the current worker heads with the SHAs in the READY handoffs. Each commit should change only its assigned source file. Read the code and confirm the input arrays stay intact, cancelled registrations have no effect, and capacity counts seats rather than unique emails. If another file changed, ask why before accepting it. Do not automatically discard unfamiliar changes.

When you accept both fixes, send the coordinator:

**COORDINATOR CHAT — copy this prompt:**

```text
I reviewed both worker commits and their targeted tests.
Verify their heads still match the reviewed READY handoffs, then
cherry-pick those two commits into this coordinator checkout.
Implement issue 03 now. You alone may edit src/summary.js.
Reuse both helpers through imports, without duplicating their algorithms.
Run summary tests, the complete suite, and the demo.
Report actual outputs and remaining concerns. Leave the summary
uncommitted for my final review. Preserve worktrees. No remote writes.
```

After the two cherry-picks, the full suite should have 8 passing tests and 3 failing summary tests. After the summary implementation, all 11 should pass.

Then independently run:

**TERMINAL — run this command block:**

```bash
npm test
npm run demo
git diff --stat workshop-start
git diff -- src/summary.js
```

**Expected final check: 11 tests passing.** The demo prints:

```json
{
  "eventId": "gdg-jakarta",
  "remaining": 4,
  "attendeeCount": 2
}
```


<figure class="lesson-figure"><a href="codelab-assets/06-final.png" target="_blank" rel="noopener" aria-label="Enlarge Final independent test and demo output"><img src="codelab-assets/06-final.png" alt="Final independent test and demo output" loading="lazy"></a><figcaption>After integration, run your own checks in the review terminal. Expect 11 tests passing and the JSON values shown here. <span>Click the image to enlarge.</span></figcaption></figure>


### Watch the result change

Return to **http://localhost:4173** and click **Refresh current code**. The page reloads your current modules: it should now show **4 remaining seats**, **2 unique attendees**, four bright available-seat blocks, and the matching JSON response. The status changes to “Fixture matches.”

<figure class="lesson-figure"><a href="codelab-assets/08-frontend-after.png" target="_blank" rel="noopener" aria-label="Enlarge the completed registration dashboard"><img src="codelab-assets/08-frontend-after.png" alt="Registration dashboard after integration: 4 remaining seats, 2 unique attendees, green fixture status and four available seat blocks" loading="lazy"></a><figcaption><strong>After integration.</strong> Browser-verified against the reference implementation in a separate local check. Your page uses your integrated source modules. The visual fixture check accompanies the full 11-test verification. <span>Click the image to enlarge.</span></figcaption></figure>

If the view is still wrong, confirm the web server is running from the coordinator checkout, then refresh after saving the integration. Do not edit the frontend to force the expected numbers. If port 4173 is already in use, stop the previous workshop server or choose another port with the `PORT` environment variable.

Inspect the summary imports. Passing tests alone could hide copied algorithms that violate the reuse requirement. The diff against `workshop-start` should contain exactly three source files. Two reviewed worker commits are already in your local history. If you want to keep the integrated result, commit `src/summary.js` after final review. Preserve the worktrees. No remote push, PR merge, or issue closure is required.

**Checkpoint:** you can explain what each worker changed, what the coordinator integrated, and what evidence you personally reviewed.

## Adapt the skill for your own project
Duration: 3:00

<div class="step-brief"><p><strong>GOAL</strong> Carry one useful rule into your own workflow.</p><p><strong>WHERE</strong> EDITOR to add a rule; COORDINATOR CHAT to explain its effect.</p><p><strong>LOOK FOR</strong> One reusable instruction and a clear explanation of how it changes assignments.</p></div>

Choose one coordination rule you want to carry into your own repository. Examples include requiring a reproduction before fixing a bug, defining ownership before parallel edits, or requiring a reviewer to check a contract that tests do not cover.

Add one task-specific instruction to `.agents/skills/herdr-orchestration/SKILL.md`. Ask the coordinator to explain how that instruction would change its next assignment. You do not need to start another agent.

Use these questions for the final discussion:

- Which tasks were independent, and where did the dependency matter?
- Which message helped another agent make a correct decision?
- What evidence did you need beyond an idle state?
- How did separate worktrees make integration easier to review?

Your result is a reviewed local change and a reusable orchestration skill. Scaling this approach to a larger backlog adds prioritization, resource limits, repository-specific verification, and review capacity. On the speaker's setup, Amp and Codex Cloud are additional agent surfaces; this workshop keeps its hands-on focus on Antigravity and Herdr. The month in the title is the speaker's case study, not a promised workshop throughput.

<details class="optional"><summary>Optional after the lab: explore the full production skill bundle</summary>

### A skill is a bundle, not just one Markdown file

Open `skills/herdr-orchestration/` in the project. This is the full installed production bundle, separate from the smaller lab adaptation:

**COORDINATOR CHAT — copy this prompt:**

```text
skills/herdr-orchestration/
  SKILL.md
  agents/openai.yaml
  scripts/notify-worker-stops.py
  scripts/test_notify_worker_stops.py
```

The paired `skills/herdr/` bundle includes `scripts/herdr-context.py` and its regression tests. The production notifier subscribes to native Herdr stop events and alerts a verified coordinator. It does not periodically scan worker status. Its caller-context dependency is Linux/Codex-specific, so this Antigravity lab keeps direct task handoffs and does not start the production notifier automatically. Read `skills/README.md` for the full setup and compatibility notes.



</details>

### References

- [Google Antigravity quickstart](https://antigravity.google/docs/getting-started?tab=cli)
- [Antigravity agent skills](https://antigravity.google/docs/skills)
- [Herdr agent automation](https://herdr.dev/tui/docs/agent-automation/)
- [Herdr agent state and supported agents](https://herdr.dev/tui/docs/agents/)
- [Herdr official skill](https://herdr.dev/tui/docs/agent-skill/)
