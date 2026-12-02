import test from 'node:test';
import assert from 'node:assert/strict';
import { remainingSeats } from '../src/capacity.js';
test('capacity: empty event keeps all seats', () => {
  assert.equal(remainingSeats({capacity:10, registrations:[]}),10);
});
test('capacity: counts seats rather than registration records', () => {
  assert.equal(remainingSeats({capacity:10, registrations:[{seats:3,status:'confirmed'},{seats:2,status:'confirmed'}]}),5);
});
test('capacity: cancelled registrations use no seats', () => {
  assert.equal(remainingSeats({capacity:10, registrations:[{seats:3,status:'cancelled'}]}),10);
});
test('capacity: overbooking clamps remaining seats to zero', () => {
  assert.equal(remainingSeats({capacity:1, registrations:[{seats:3,status:'confirmed'},{seats:1,status:'confirmed'}]}),0);
});
