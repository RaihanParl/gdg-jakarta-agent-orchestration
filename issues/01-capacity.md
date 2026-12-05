# Issue 01 Capacity counts seats incorrectly

GitHub issue: https://github.com/RaihanParl/gdg-jakarta-agent-orchestration/issues/1

Owner: capacity worker. Edit only `src/capacity.js`.

Implement `remainingSeats(event)`. Sum the seats of confirmed registrations, subtract that total from capacity, and clamp the result to zero. Cancelled registrations reserve no seats. Preserve the input.

Acceptance: an empty event retains all seats, group bookings consume their seat count, cancelled bookings consume zero, and overbooking never returns a negative number.

Check: `npm run test:capacity`. Other suites may still fail.

After the targeted suite passes, commit only your assigned source file in your own worktree/branch. Push READY directly to the verified coordinator pane with issue, branch, commit SHA, changed file, actual test command/outcome, and blockers. No remote push or extra agents.

Follow the one-commit and review-fix rules in `AGENTS.md`. After READY, leave your files unchanged until the coordinator replies.

This is one issue assignment. Read its acceptance criteria before editing. Include the GitHub issue URL and local issue path in READY/BLOCKED messages. Do not take another issue. Keep the shared GitHub issue unchanged and open.
