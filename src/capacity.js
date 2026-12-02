// Issue 01: account for confirmed seats, including group registrations.
export function remainingSeats(event) {
  return Math.max(0, event.capacity - event.registrations.length);
}
