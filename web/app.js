import { event } from './fixtures/event.js';

const status = document.querySelector('#load-state');
document.querySelector('#refresh').addEventListener('click', () => window.location.reload());
for (const registration of event.registrations) {
  const row = document.createElement('tr');
  const email = document.createElement('td'); email.className = 'email'; email.textContent = registration.email;
  const seats = document.createElement('td'); seats.textContent = registration.seats;
  const state = document.createElement('td');
  const badge = document.createElement('span'); badge.className = `booking-status ${registration.status}`; badge.textContent = registration.status;
  state.append(badge); row.append(email, seats, state); document.querySelector('#registrations').append(row);
}
try {
  const { buildSummary } = await import('./src/summary.js');
  const summary = buildSummary(event);
  document.querySelector('#remaining').textContent = summary.remaining;
  document.querySelector('#attendees').textContent = summary.attendeeCount;
  document.querySelector('#json').textContent = JSON.stringify(summary, null, 2);
  const matches = summary.eventId === event.id && summary.remaining === 4 && summary.attendeeCount === 2;
  // This checks the visible fixture target; it does not replace the Node test suite.
  status.className = matches ? 'matches' : 'needs-fix';
  status.textContent = matches ? 'Fixture matches. Run npm test to verify the full suite.' : 'The fixture is not correct yet. Complete the worker fixes and summary integration.';
  const remaining = Math.max(0, Math.min(event.capacity, Number(summary.remaining) || 0));
  const seatList = document.querySelector('#seats');
  seatList.setAttribute('aria-label', `${remaining} available seats out of ${event.capacity}, based on current summary output`);
  for (let index = 0; index < event.capacity; index++) {
    const seat = document.createElement('span'); seat.className = index < event.capacity - remaining ? 'seat reserved' : 'seat available';
    seat.setAttribute('aria-hidden', 'true'); seatList.append(seat);
  }
} catch (error) {
  status.className = 'needs-fix';
  status.textContent = 'The summary module could not load. Check src/summary.js, then refresh this page.';
  document.querySelector('#json').textContent = `${error.name}: ${error.message}`;
}
