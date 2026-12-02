#!/usr/bin/env python3
"""Run Herdr with caller context retained by this Codex conversation's TUI."""
import os
from pathlib import Path
import shutil
import sqlite3
import json
import subprocess
import sys
import hashlib
import time


class ContextError(RuntimeError):
    pass


def query(recovered, *args):
    result = subprocess.run(['herdr', *args], env=dict(os.environ, **recovered),
                            capture_output=True, text=True, timeout=5, check=True)
    return json.loads(result.stdout)['result']


def process_start(pid):
    # comm may contain spaces or parentheses; starttime is field 22.
    return (Path('/proc') / str(pid) / 'stat').read_text().rsplit(')', 1)[1].split()[19]


def validate(recovered, pid=None, workspace=None):
    pane = query(recovered, 'pane', 'current', '--current')['pane']
    if pane.get('pane_id') != recovered.get('HERDR_PANE_ID'):
        raise ContextError('socket returned a different pane')
    expected = workspace or recovered.get('HERDR_WORKSPACE_ID')
    if expected and pane.get('workspace_id') != expected:
        raise ContextError('workspace changed; caller binding must be re-established')
    if pid is not None:
        info = query(recovered, 'pane', 'process-info', '--current')['process_info']
        if not any(str(item.get('pid')) == str(pid) for item in info.get('foreground_processes', [])):
            raise ContextError('matching Codex process is not in the pane foreground')
    return pane


def binding_path(thread):
    root = Path(os.environ.get('CODEX_HOME', str(Path.home() / '.codex')))
    return root / 'herdr-context' / (hashlib.sha256(thread.encode()).hexdigest() + '.json')


def save_binding(thread, recovered, pid, pane):
    path = binding_path(thread)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    value = dict(thread=thread, env=recovered, pid=str(pid), start=process_start(pid),
                 workspace=pane['workspace_id'])
    temporary = path.with_name(path.name + '.' + str(os.getpid()) + '.tmp')
    try:
        with open(temporary, 'x', opener=lambda name, flags: os.open(name, flags, 0o600)) as stream:
            json.dump(value, stream)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def cached_binding(thread, candidates):
    path = binding_path(thread)
    if not path.exists():
        return None
    value = json.loads(path.read_text())
    if value.get('thread') != thread:
        raise ContextError('cached conversation identity differs')
    if (value['pid'], value['env']) not in candidates or process_start(value['pid']) != value['start']:
        # Stale process or PID reuse: discard identity, then perform fresh discovery.
        path.unlink(missing_ok=True)
        return None
    validate(value['env'], value['pid'], value['workspace'])
    return value['env']


def context_once():
    diagnostics = []
    if os.environ.get('HERDR_ENV') == '1' and not os.environ.get('CODEX_THREAD_ID'):
        # Without a thread ID, validate an explicitly inherited pane before use.
        # With a thread ID, always match the conversation's live TUI below:
        # a shared app-server may inherit another, still-live pane's context.
        try:
            validate(dict(os.environ))
            return {}
        except (OSError, ValueError, KeyError, ContextError, subprocess.SubprocessError) as exc:
            diagnostics.append('inherited pane validation: ' + type(exc).__name__)
    thread = os.environ.get('CODEX_THREAD_ID')
    matches = []
    candidates = []
    if thread:
        for proc in Path('/proc').iterdir():
            if not proc.name.isdigit():
                continue
            try:
                if proc.stat().st_uid != os.getuid():
                    continue
                args = (proc / 'cmdline').read_bytes().split(b'\0')
                if not args or os.path.basename(os.fsdecode(args[0])) != 'codex':
                    continue
                env = dict(item.split(b'=', 1) for item in (proc / 'environ').read_bytes().split(b'\0') if b'=' in item)
                recovered = {os.fsdecode(k): os.fsdecode(v) for k, v in env.items() if k.startswith(b'HERDR_')}
                if all(recovered.get(k) for k in ('HERDR_PANE_ID', 'HERDR_SOCKET_PATH')) and recovered.get('HERDR_ENV') == '1':
                    candidates.append((proc.name, recovered))
                    if b'resume' in args and os.fsencode(thread) in args:
                        matches.append((proc.name, recovered))
            except (OSError, ValueError):
                continue
    if thread:
        try:
            cached = cached_binding(thread, candidates)
            if cached is not None:
                return cached
        except (OSError, ValueError, KeyError, ContextError, subprocess.SubprocessError) as exc:
            # Never silently switch away from a live cached caller after an API failure.
            raise ContextError('cached caller revalidation failed: ' + str(exc)) from exc
    if not matches and thread and candidates:
        # Fresh TUI clients have no thread UUID in argv. Cross-check the stored
        # title with a unique live pane and its exact foreground process.
        try:
            root = Path(os.environ.get('CODEX_HOME', str(Path.home() / '.codex')))
            with sqlite3.connect(f'file:{root / "state_5.sqlite"}?mode=ro', uri=True) as db:
                row = db.execute('SELECT title FROM threads WHERE id=?', (thread,)).fetchone()
                title = row[0] if row else None
                count = db.execute('SELECT count(*) FROM threads WHERE title=? AND archived=0', (title,)).fetchone()[0]
            index = root / 'session_index.jsonl'
            names = {}
            if index.exists():
                for line in index.read_text().splitlines():
                    entry = json.loads(line)
                    names[entry['id']] = entry.get('thread_name')
            if names.get(thread):
                title = names[thread]
                count = sum(value == title for value in names.values())
            if title and count == 1:
                for pid, recovered in candidates:
                    try:
                        pane = validate(recovered)
                        # Idle title is exact; working titles may have a spinner prefix.
                        live_title = pane.get('terminal_title_stripped', '')
                        titles = (live_title, live_title[2:])
                        if not any(value == title or value.startswith(title + ' | ') for value in titles):
                            diagnostics.append('live pane title does not match stored conversation title')
                            continue
                        validate(recovered, pid)
                        matches.append((pid, recovered))
                    except (OSError, ValueError, KeyError, ContextError, subprocess.SubprocessError) as exc:
                        diagnostics.append('candidate validation: ' + type(exc).__name__ + ': ' + str(exc))
                        continue
            else:
                diagnostics.append('stored conversation title is missing or not unique')
        except (OSError, ValueError, KeyError, sqlite3.Error, subprocess.SubprocessError) as exc:
            diagnostics.append('title lookup: ' + type(exc).__name__ + ': ' + str(exc))
    unique = {(pid, tuple(sorted(env.items()))) for pid, env in matches}
    if len(unique) != 1:
        detail = '; '.join(dict.fromkeys(diagnostics)) or 'no matching live Codex process'
        raise ContextError(f'{len(unique)} caller matches; {detail}')
    pid, items = unique.pop()
    recovered = dict(items)
    pane = validate(recovered, pid)
    if thread:
        save_binding(thread, recovered, pid, pane)
    return recovered


def context(attempts=3):
    failures = []
    for attempt in range(attempts):
        try:
            return context_once()
        except (ContextError, OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
            failures.append(str(exc))
            if attempt + 1 < attempts:
                time.sleep(0.25 * (attempt + 1))
    detail = '; '.join(dict.fromkeys(failures))
    raise SystemExit(
        f'Caller identity could not be verified after {attempts} attempts: {detail}. '
        'This does not establish that the terminal is outside Herdr. '
        'No requested command was executed. Do not use the focused pane or another session.')


if __name__ == '__main__':
    recovered = context()
    env = dict(os.environ, **recovered)
    binary = shutil.which('herdr')
    if not binary or not sys.argv[1:]:
        sys.exit('Usage: python3 herdr-context.py <herdr command and arguments>')
    os.execve(binary, [binary, *sys.argv[1:]], env)
