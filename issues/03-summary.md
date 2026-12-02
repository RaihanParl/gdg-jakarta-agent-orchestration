# Issue 03 Event summary needs both reviewed helpers

Dependency: issues 01 and 02 must pass their targeted suites and receive review first. Owner: coordinator, after explicit participant instruction. Edit only `src/summary.js`.

Implement `buildSummary(event)` using imports of the existing `remainingSeats` and `uniqueAttendees` helpers. Return exactly `{ eventId: event.id, remaining: remainingSeats(event), attendeeCount: uniqueAttendees(event.registrations).length }`. Preserve inputs. Reuse the helpers rather than copying their algorithms.

Check: `npm run test:summary`, then `npm test`, then `npm run demo`.

The provided fixture should produce remaining 4 and attendeeCount 2. Seat count and unique email count describe different things. Do not deduplicate bookings before calculating seats.

Visual checkpoint: with npm run web running from the coordinator checkout, refresh http://localhost:4173. The dashboard must show 4 remaining seats and 2 unique attendees from this same summary module. Keep frontend files unchanged.
