import { buildSummary } from './summary.js';
import { event } from '../fixtures/event.js';
console.log(JSON.stringify(buildSummary(event), null, 2));
