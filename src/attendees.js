// Issue 02: return unique, normalized emails of confirmed attendees.
export function uniqueAttendees(registrations) {
  return registrations.map(registration => registration.email);
}
