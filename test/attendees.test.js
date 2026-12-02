import test from 'node:test';
import assert from 'node:assert/strict';
import { uniqueAttendees } from '../src/attendees.js';
test('attendees: empty list stays empty', () => assert.deepEqual(uniqueAttendees([]),[]));
test('attendees: trims and lowercases emails before deduplication', () => {
  assert.deepEqual(uniqueAttendees([{email:' Ayu@Example.com ',status:'confirmed'},{email:'ayu@example.com',status:'confirmed'}]),['ayu@example.com']);
});
test('attendees: preserves order of first appearance', () => {
  assert.deepEqual(uniqueAttendees([{email:'b@example.com',status:'confirmed'},{email:'a@example.com',status:'confirmed'},{email:'b@example.com',status:'confirmed'}]),['b@example.com','a@example.com']);
});
test('attendees: ignores cancelled registrations and blank emails', () => {
  assert.deepEqual(uniqueAttendees([{email:'cancelled@example.com',status:'cancelled'},{email:'  ',status:'confirmed'},{email:'ok@example.com',status:'confirmed'}]),['ok@example.com']);
});
