# Issue 02 Attendee list contains duplicates

Owner: attendee worker. Edit only `src/attendees.js`.

Implement `uniqueAttendees(registrations)`. Include only confirmed registrations. Trim and lowercase emails, ignore blank results, and deduplicate while preserving first appearance. Return an array of strings. Preserve the input.

Acceptance: whitespace and case differences collapse to one attendee, cancelled records and blanks disappear, and order stays stable.

Check: `npm run test:attendees`. Other suites may still fail.

After the targeted suite passes, commit only your assigned source file in your own worktree/branch. Push READY directly to the verified coordinator pane with issue, branch, commit SHA, changed file, actual test command/outcome, and blockers. No remote push or extra agents.

For this lab, each worker keeps exactly one unpublished commit directly on workshop-start. After a requested review fix, amend only that owned commit, rerun the targeted suite, and push a new READY SHA. After READY, leave files unchanged until a coordinator instruction. The coordinator/participant runs `npm run verify:handoff -- --worktree <worker-root> --file <assigned-source> --head <READY-SHA>` before accepting that commit. This verifies the complete diff, clean worktree, base parent, reported head, and targeted tests.
