# Issue 01 Capacity counts seats incorrectly

Owner: capacity worker. Edit only `src/capacity.js`.

Implement `remainingSeats(event)`. Sum the seats of confirmed registrations, subtract that total from capacity, and clamp the result to zero. Cancelled registrations reserve no seats. Preserve the input.

Acceptance: an empty event retains all seats, group bookings consume their seat count, cancelled bookings consume zero, and overbooking never returns a negative number.

Check: `npm run test:capacity`. Other suites may still fail.

After the targeted suite passes, commit only your assigned source file in your own worktree/branch. Push READY directly to the verified coordinator pane with issue, branch, commit SHA, changed file, actual test command/outcome, and blockers. No remote push or extra agents.

For this lab, each worker keeps exactly one unpublished commit directly on workshop-start. After a requested review fix, amend only that owned commit, rerun the targeted suite, and push a new READY SHA. After READY, leave files unchanged until a coordinator instruction. The coordinator/participant runs `npm run verify:handoff -- --worktree <worker-root> --file <assigned-source> --head <READY-SHA>` before accepting that commit. This verifies the complete diff, clean worktree, base parent, reported head, and targeted tests.
