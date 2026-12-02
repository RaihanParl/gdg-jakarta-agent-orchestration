import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, writeFileSync, appendFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';
const verifier = resolve('scripts/verify-handoff.js');
function command(cwd, command, args) { const p=spawnSync(command,args,{cwd,encoding:'utf8'}); assert.equal(p.status,0,p.stderr);return p.stdout.trim(); }
function fixture(t) {
  const cwd=mkdtempSync(join(tmpdir(),'gdg-handoff-'));t.after(()=>rmSync(cwd,{recursive:true,force:true}));
  const git=(...args)=>command(cwd,'git',args);
  git('init','-b','main');git('config','user.name','Workshop Tool Test');git('config','user.email','workshop@example.invalid');git('config','commit.gpgsign','false');git('config','core.hooksPath','/dev/null');
  mkdirSync(join(cwd,'src'));
  writeFileSync(join(cwd,'src/capacity.js'),'export const seats = 0;\n');
  writeFileSync(join(cwd,'src/attendees.js'),'export const emails = [];\n');
  writeFileSync(join(cwd,'package.json'),JSON.stringify({scripts:{'test:capacity':'node -e "process.exit(0)"','test:attendees':'node -e "process.exit(0)"'}}));
  git('add','.');git('commit','-m','Baseline');git('tag','workshop-start');git('switch','-c','workshop/capacity');
  const commit=(file='src/capacity.js')=>{appendFileSync(join(cwd,file),'// worker change\n');git('add',file);git('commit','-m','Worker change');return git('rev-parse','HEAD');};
  const verify=(head,coordinator=cwd)=>spawnSync(process.execPath,[verifier,'--worktree',cwd,'--file','src/capacity.js','--head',head],{cwd:coordinator,encoding:'utf8'});
  return {cwd,git,commit,verify};
}
test('accepts a clean single scoped commit at the reported SHA',t=>{const f=fixture(t),head=f.commit(),p=f.verify(head);assert.equal(p.status,0,p.stderr);assert.match(p.stdout,/VERIFIED READY/);});
test('rejects a testable but uncommitted worker change',t=>{const f=fixture(t),head=f.commit();appendFileSync(join(f.cwd,'src/capacity.js'),'// uncommitted\n');const p=f.verify(head);assert.equal(p.status,1);assert.match(p.stderr,/dirty/);});
test('rejects a READY SHA that does not match HEAD',t=>{const f=fixture(t),base=f.git('rev-parse','HEAD');f.commit();const p=f.verify(base);assert.equal(p.status,1);assert.match(p.stderr,/does not match/);});
test('rejects a hidden earlier worker commit that would be missed by a single cherry-pick',t=>{const f=fixture(t);f.commit();const head=f.commit(),p=f.verify(head);assert.equal(p.status,1);assert.match(p.stderr,/exactly one worker commit/);});
test('rejects changes outside the assigned file',t=>{const f=fixture(t),head=f.commit('src/attendees.js'),p=f.verify(head);assert.equal(p.status,1);assert.match(p.stderr,/only its assigned source file/);});

test('rejects a merge even when its first parent is the baseline',t=>{const f=fixture(t);const base=f.git('rev-parse','HEAD');f.commit();const tree=f.git('rev-parse','HEAD^{tree}');const other=f.git('rev-parse','HEAD');const merge=f.git('commit-tree',tree,'-p',base,'-p',other,'-m','Merge');f.git('reset','--hard',merge);const p=f.verify(merge);assert.equal(p.status,1);assert.match(p.stderr,/exactly one worker commit/);});

test('rejects a worker in a different repository',t=>{const f=fixture(t),other=fixture(t),head=f.commit();const p=f.verify(head,other.cwd);assert.equal(p.status,1);assert.match(p.stderr,/linked worktree/);});
test('rejects the wrong worker branch',t=>{const f=fixture(t),head=f.commit();f.git('branch','-m','unexpected');const p=f.verify(head);assert.equal(p.status,1);assert.match(p.stderr,/Expected worker branch/);});
test('accepts an actual linked worker from the coordinator checkout',t=>{const f=fixture(t);f.git('branch','-m','coordinator');const worker=f.cwd+'-linked';t.after(()=>rmSync(worker,{recursive:true,force:true}));f.git('worktree','add',worker,'-b','workshop/capacity','workshop-start');appendFileSync(join(worker,'src/capacity.js'),'// worker change\n');command(worker,'git',['add','src/capacity.js']);command(worker,'git',['commit','-m','Scoped fix']);const head=command(worker,'git',['rev-parse','HEAD']);const p=spawnSync(process.execPath,[verifier,'--worktree',worker,'--file','src/capacity.js','--head',head],{cwd:f.cwd,encoding:'utf8'});assert.equal(p.status,0,p.stderr);assert.match(p.stdout,/VERIFIED READY/);});
