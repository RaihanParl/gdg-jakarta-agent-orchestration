# Issue 02 Attendee list contains duplicates

Owner: attendee worker. Edit only `src/attendees.js`.

Implement `uniqueAttendees(registrations)`. Include only confirmed registrations. Trim and lowercase emails, ignore blank results, and deduplicate while preserving first appearance. Return an array of strings. Preserve the input.

Acceptance: whitespace and case differences collapse to one attendee, cancelled records and blanks disappear, and order stays stable.

Check: `npm run test:attendees`. Other suites may still fail.

After the targeted suite passes, commit only your assigned source file in your own worktree/branch. Push READY directly to the verified coordinator pane with issue, branch, commit SHA, changed file, actual test command/outcome, and blockers. No remote push or extra agents.

Follow the one-commit and review-fix rules in `AGENTS.md`. After READY, leave your files unchanged until the coordinator replies.
