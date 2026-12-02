#!/usr/bin/env python3
"""Forward native Herdr worker-stop events to a verified coordinator. No polling."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

WRAPPER = (Path(os.environ.get('CODEX_HOME', Path.home() / '.codex'))
           / 'skills/herdr/scripts/herdr-context.py')
STOPPED = ('done', 'idle', 'blocked', 'unknown', 'provider-error')


def notice(event, workspace, workers, states):
    data = event.get('data', {})
    pane = data.get('pane_id')
    if pane not in workers:
        return None
    if data.get('workspace_id', workspace) != workspace:
        return None
    kind = event.get('event')
    if kind == 'pane.agent_status_changed':
        state = data.get('agent_status')
        old = states.get(pane)
        states[pane] = state
        if old in STOPPED or state not in STOPPED:
            return None
        return f'Worker {pane} entered {state}. Verify its assignment outcome.'
    if kind == 'pane.output_matched':
        # Herdr supplies only the subscribed error match; never forward raw output.
        if states.get(pane) in STOPPED:
            return None
        states[pane] = 'provider-error'
        return f'Worker {pane} reported provider retry exhaustion. Inspect exact error and resume saved work with provider backoff.'
    return None


def push(wrapper, coordinator, env, message):
    command = [sys.executable, str(wrapper), 'agent', 'prompt', coordinator,
               'RUNTIME WORKER ALERT: ' + message +
               ' Check the latest handoff. Resume runnable work or record the exact '
               'prerequisite and owner. Preserve explicit holds.']
    for attempt in range(2):
        try:
            subprocess.run(command, env=env, check=True, timeout=20, capture_output=True)
            return
        except (OSError, subprocess.SubprocessError) as exc:
            print(f'Alert delivery failed ({type(exc).__name__}, attempt {attempt + 1}): '
                  f'{message}', file=sys.stderr, flush=True)
            if attempt:
                raise
            time.sleep(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', required=True)
    parser.add_argument('--coordinator', required=True)
    parser.add_argument('--workers', nargs='+', required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location('herdr_context', WRAPPER)
    context = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(context)
    recovered = context.context()
    env = dict(os.environ, **recovered)
    caller = context.query(recovered, 'pane', 'current', '--current')['pane']
    if caller['workspace_id'] != args.workspace or caller['pane_id'] != args.coordinator:
        raise SystemExit('Coordinator identity/workspace mismatch')
    workers = set(args.workers)
    for pane in workers:
        actual = context.query(recovered, 'pane', 'get', pane)['pane']
        if actual['workspace_id'] != args.workspace or actual['pane_id'] != pane:
            raise SystemExit('Worker identity/workspace mismatch')
    states = {}

    def forward(message):
        print(message, flush=True)
        push(WRAPPER, args.coordinator, env, message)
        print('DELIVERED ' + message, flush=True)

    subscriptions = []
    for pane in sorted(workers):
        subscriptions.extend([
            {'type': 'pane.agent_status_changed', 'pane_id': pane},
            {'type': 'pane.output_matched', 'pane_id': pane, 'source': 'detection',
             'match': {'type': 'substring', 'value': 'exceeded retry limit'}, 'lines': 12},
        ])
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
            client.connect(env['HERDR_SOCKET_PATH'])
            request = {'id': 'owned-worker-stop-notifier', 'method': 'events.subscribe',
                       'params': {'subscriptions': subscriptions}}
            client.sendall((json.dumps(request) + '\n').encode())
            with client.makefile() as stream:
                relay(stream, context, recovered, args.workspace, args.coordinator,
                      workers, states, forward)
        raise RuntimeError('Herdr event stream disconnected')
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        message = ('Worker-stop notifier stopped (' + type(exc).__name__ +
                   '). Recover the subscription and reconcile unfinished work.')
        print(message, file=sys.stderr, flush=True)
        try:
            forward(message)
        except (OSError, subprocess.SubprocessError):
            print('Coordinator alert also failed. Inspect this notifier log.',
                  file=sys.stderr, flush=True)
        raise SystemExit(1) from exc


def relay(stream, context, recovered, workspace, coordinator, workers, states, forward):
    subscribed = False
    for line in stream:
        event = json.loads(line)
        if 'error' in event:
            raise RuntimeError('Herdr rejected event subscription')
        if event.get('id') == 'owned-worker-stop-notifier':
            subscribed = True
            print('SUBSCRIBED ' + json.dumps({'workspace': workspace,
                  'coordinator': coordinator, 'workers': sorted(workers)}), flush=True)
            # A single snapshot after admission catches workers already stopped.
            for pane in sorted(workers):
                actual = context.query(recovered, 'pane', 'get', pane)['pane']
                initial = {'event': 'pane.agent_status_changed', 'data': actual}
                message = notice(initial, workspace, workers, states)
                if message:
                    forward(message)
        elif subscribed:
            message = notice(event, workspace, workers, states)
            if message:
                forward(message)


if __name__ == '__main__':
    main()
