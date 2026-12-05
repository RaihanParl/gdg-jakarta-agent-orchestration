---
name: herdr-orchestration
description: Coordinate the GDG workshop backlog through isolated Antigravity workers in Herdr and direct pushed handoffs. Use when assigned the coordinator role for the capacity and attendee issues. Worker assignments do not activate this skill.
---

# Herdr orchestration for the workshop

This teaching version follows the speaker’s always-on PC workflow: isolated coding worktrees, verified team addresses, and push-only result or blocker messages. Use the installed herdr skill for current CLI syntax and caller verification. Require a real Herdr-managed pane and the correct workshop repository before terminal control. Never manufacture environment or caller identity.

## Plan

Start with the issues selected by the participant; do not turn a vague file assignment into invented work. Read AGENTS.md and all three issue briefs in issues/. They link to the corresponding GitHub issues. Use the checked-in briefs as the fixed workshop baseline. Create an explicit issue-to-owner mapping: #1 to the capacity worker, #2 to the attendee worker, and #3 to the coordinator only after participant review and approval. Assign exactly one issue to each coding worker; workers do not take a second issue or expand their scope. Identify dependencies, writable source files, base revision, targeted tests, and the participant's review point. In plan-only mode, report the plan without creating agents, worktrees, or edits.

## Establish push delivery

Verify the coordinator's actual workspace and pane using the installed Herdr skill. This pane is the return address. Record the current team members and add only workers you create and verify in this workspace. Never infer IDs from UI focus or reuse unrelated panes.

The workshop uses direct Herdr prompts as its push transport. Give the first worker a bootstrap-only assignment. Require it to push one receipt to the verified coordinator address, confirming identity, cwd, and notification route, before you launch the second worker or assign coding work. A submitted prompt alone is not a receipt. If receipt delivery fails, surface that exact prerequisite; do not invent polling or pretend a team ran.

Workers send a message with `herdr agent prompt <verified-coordinator-pane> "<bounded handoff>"` without --wait. The full installed CLI help governs syntax. No timers, status loops, watchers, heartbeat prompts, agent wait, or prompt --wait for coordination. When only workers have actionable work, yield the coordinator turn with an honest running status. React to their direct handoffs.

## Isolate and dispatch

On the participant's execute instruction, create two local branches and sibling Git worktrees from the recorded workshop-start revision: ../gdg-capacity on workshop/capacity, and ../gdg-attendees on workshop/attendees. If either path or branch already exists, explain the collision instead of reusing or deleting it. These local worktrees and the two worker sessions are explicitly requested by the workshop prompt. Keep the coordinator checkout intact.

Start at most two named Antigravity CLI workers in sibling panes, using their own worktree as cwd and preserving participant focus. Use a Gemini model available to the participant. The configured agent kind for this lab is agy; inspect installed help before launch. Do not copy a saved worker preference from the presenter's machine.

After the first bootstrap receipt and verification of both worker addresses, send both independent substantive briefs without waiting for either result. Include the GitHub issue URL, local issue path, acceptance criteria, writable source file, exact worktree/branch, coordinator push target and team allowlist, targeted test, and endpoint. Worker 01 owns src/capacity.js. Worker 02 owns src/attendees.js. They may commit only their assigned source file on their own branch after tests pass. No remote push or GitHub writes.

## Handoffs

Workers push only a bootstrap receipt, actionable BLOCKED, READY, REVIEW/FIX, or COMPLETE. A READY or BLOCKED handoff identifies the GitHub issue URL and local issue path. A READY handoff includes worktree, branch, commit SHA, changed file, actual test command/outcome, and blockers. If more detail needs a durable file, push its path as well. A report file alone is not a notification.

Resolve contract questions from the issue or ask the participant when the contract is ambiguous. Relay only relevant context to the other worker. One-time prerequisite inspection, diagnosis of a reported failure, and post-action verification are allowed. Routine status reads and lifecycle waits are not the notification mechanism. A quiet or idle agent does not prove a completed deliverable.

## Review and integrate

On READY, inspect the exact worker revision and evidence. Request scoped fixes if needed and obtain a fresh READY handoff for the new head. Do not weaken tests or discard unrelated changes. Once both fixes are ready, give the participant their commits and review instructions, then pause. Do not cherry-pick or implement summary until the participant requests integration.

After that instruction, verify the reported heads still match, cherry-pick the two reviewed worker commits into the coordinator checkout, then edit only src/summary.js to reuse both helpers. Run summary tests, the complete suite, and the demo. Report the actual outcome and remaining limits. The participant owns final review and any summary commit. Preserve worker worktrees and existing panes. No automatic cleanup, remote issue closure, push, merge, or deployment is part of this lab.

For this lab, each worker keeps exactly one unpublished commit directly on workshop-start. After a requested review fix, amend only that owned commit, rerun the targeted suite, and push a new READY SHA. After READY, leave files unchanged until a coordinator instruction. The coordinator/participant runs `npm run verify:handoff -- --worktree <worker-root> --file <assigned-source> --head <READY-SHA>` before accepting that commit. This verifies the linked repository, expected branch, complete diff, clean worktree, single base parent, reported head, and targeted tests.

## Included files and optional helpers

This folder contains the workshop instructions, [agent metadata](agents/openai.yaml), the [native-event stop notifier](scripts/notify-worker-stops.py), and its [tests](scripts/test_notify_worker_stops.py). The scripts are copies of the speaker’s installed helpers.

The Antigravity lab uses the direct READY/BLOCKED handoffs described above. It does not start the notifier. That helper requires Codex on Linux and the paired [Herdr caller-context helper](../../../skills/herdr/scripts/herdr-context.py). Read [the runtime requirements and installation steps](../../../skills/README.md) before using it. Do not start the helper merely because it is bundled here.

For the speaker’s general orchestration instructions beyond this lab, read [skills/herdr-orchestration/SKILL.md](../../../skills/herdr-orchestration/SKILL.md). That folder also retains the original helper bundle. The production notifier subscribes to native events; it is distinct from the polling loops prohibited above.
