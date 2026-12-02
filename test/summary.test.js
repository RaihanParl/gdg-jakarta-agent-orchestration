import test from 'node:test';
import assert from 'node:assert/strict';
import { buildSummary } from '../src/summary.js';
import { event } from '../fixtures/event.js';
test('summary: combines seat capacity with unique confirmed attendees', () => {
  assert.deepEqual(buildSummary(event),{eventId:'gdg-jakarta',remaining:4,attendeeCount:2});
});
test('summary: empty event retains capacity and has zero attendees', () => {
  assert.deepEqual(buildSummary({id:'empty',capacity:20,registrations:[]}),{eventId:'empty',remaining:20,attendeeCount:0});
});
test('summary: overbooked event still reports unique attendee count', () => {
  assert.deepEqual(buildSummary({id:'full',capacity:1,registrations:[{email:'x@example.com',seats:3,status:'confirmed'}]}),{eventId:'full',remaining:0,attendeeCount:1});
});
