#!/usr/bin/env node
import { parseArgs } from 'node:util';
import { resolve } from 'node:path';
import { realpathSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { createInterface } from 'node:readline/promises';

const assignments = { 'src/capacity.js': 'test:capacity', 'src/attendees.js': 'test:attendees' };
function fail(message) { throw new Error(message); }
function git(cwd, ...args) {
  const result = spawnSync('git', args, { cwd, encoding: 'utf8' });
  if (result.error || result.status !== 0) fail(`Git check failed: ${args.join(' ')}. ${result.error?.message || result.stderr.trim()}`);
  return result.stdout.trim();
}
function clean(cwd) {
  if (git(cwd, 'status', '--porcelain=v1', '--untracked-files=all')) fail('Worker worktree is dirty. Ask the worker to explain and finish its scoped commit. Do not discard unfamiliar changes.');
}
async function main() {
  const { values } = parseArgs({ options: { worktree: { type: 'string' }, file: { type: 'string' }, head: { type: 'string' } } });
  if (!values.worktree || !assignments[values.file]) fail('Usage: npm run verify:handoff -- --worktree WORKTREE --file src/capacity.js|src/attendees.js [--head READY_SHA]');
  let reported = values.head;
  if (!reported) {
    if (!process.stdin.isTTY) fail('Pass --head with the commit SHA from the READY handoff, or run interactively to paste it.');
    const input = createInterface({ input: process.stdin, output: process.stdout });
    try { reported = await input.question('Paste the commit SHA from this worker’s READY handoff: '); }
    finally { input.close(); }
  }
  reported = reported.trim();
  if (!/^[0-9a-f]{7,64}$/i.test(reported)) fail('Expected a Git commit SHA from READY. Do not enter a branch name or example placeholder.');
  const cwd = realpathSync(resolve(values.worktree));
  const top = git(cwd, 'rev-parse', '--show-toplevel');
  if (realpathSync(top) !== cwd) fail('The supplied path is not the worker worktree root.');
  const coordinator = realpathSync(process.cwd());
  const common = root => realpathSync(resolve(root, git(root, 'rev-parse', '--git-common-dir')));
  if (common(cwd) !== common(coordinator)) fail('Worker must be a linked worktree of this coordinator repository.');
  const branch = values.file === 'src/capacity.js' ? 'workshop/capacity' : 'workshop/attendees';
  if (git(cwd, 'branch', '--show-current') !== branch) fail(`Expected worker branch ${branch}.`);
  clean(cwd);
  const head = git(cwd, 'rev-parse', 'HEAD');
  if (git(cwd, 'rev-parse', '--verify', `${reported}^{commit}`) !== head) fail('Worker HEAD does not match the READY handoff. Review the updated head and obtain a fresh READY message.');
  const base = git(cwd, 'rev-parse', '--verify', 'workshop-start^{commit}');
  if (git(cwd, 'show', '-s', '--format=%P', 'HEAD') !== base) fail('Expected exactly one worker commit directly on workshop-start. Ask the worker to keep its own unpublished fix in one commit, then review its new SHA.');
  const files = git(cwd, 'diff', '--name-only', base, head).split('\n').filter(Boolean);
  if (files.length !== 1 || files[0] !== values.file) fail('The complete worker diff must change only its assigned source file. Review the full range before proceeding.');
  console.log(`Checking ${values.file} at ${head}`);
  const result = spawnSync('npm', ['run', assignments[values.file]], { cwd, stdio: 'inherit' });
  if (result.error || result.status !== 0) fail('The targeted tests failed at the reported worker revision. Return the finding to the worker.');
  clean(cwd);
  if (git(cwd, 'rev-parse', 'HEAD') !== head) fail('Worker HEAD changed during verification. Reconcile and review the new READY handoff.');
  console.log(`VERIFIED READY: ${head} | ${values.file} | clean worktree | one scoped commit | targeted tests passed`);
}
main().catch(error => { console.error(`HANDOFF NOT ACCEPTED: ${error.message}`); process.exitCode = 1; });
