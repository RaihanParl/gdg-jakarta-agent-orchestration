"""Exercise worker-stop notification decisions without live Herdr sessions."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
from types import SimpleNamespace
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('worker_notifier', Path(__file__).with_name('notify-worker-stops.py'))
n = importlib.util.module_from_spec(spec)
spec.loader.exec_module(n)


class WorkerStopTests(unittest.TestCase):
    def setUp(self):
        self.workspace = 'workshop'
        self.workers = {'workshop:capacity'}
        self.states = {}

    def event(self, state, pane='workshop:capacity', workspace='workshop'):
        return {'event': 'pane.agent_status_changed', 'data': {
            'pane_id': pane, 'workspace_id': workspace, 'agent_status': state}}

    def test_only_owned_worker_transitions_emit_notifications(self):
        self.assertIsNone(n.notice(self.event('working'), self.workspace, self.workers, self.states))
        msg = n.notice(self.event('blocked'), self.workspace, self.workers, self.states)
        self.assertIn('entered blocked', msg)
        self.assertIsNone(n.notice(self.event('blocked'), self.workspace, self.workers, self.states))
        self.assertIsNone(n.notice(self.event('idle'), self.workspace, self.workers, self.states))
        self.assertIsNone(n.notice(self.event('working'), self.workspace, self.workers, self.states))
        self.assertIn('entered done', n.notice(self.event('done'), self.workspace, self.workers, self.states))

    def test_other_panes_and_workspaces_are_ignored(self):
        self.assertIsNone(n.notice(self.event('blocked', pane='other:worker'), self.workspace, self.workers, self.states))
        self.assertIsNone(n.notice(self.event('blocked', workspace='other'), self.workspace, self.workers, self.states))
        self.assertEqual(self.states, {})

    def test_provider_stop_does_not_forward_terminal_output(self):
        event = {'event': 'pane.output_matched', 'data': {
            'pane_id': 'workshop:capacity', 'workspace_id': 'workshop',
            'text': 'private terminal text'}}
        message = n.notice(event, self.workspace, self.workers, self.states)
        self.assertIn('provider retry exhaustion', message)
        self.assertNotIn('private terminal text', message)
        self.assertIsNone(n.notice(event, self.workspace, self.workers, self.states))

    def test_relay_uses_one_snapshot_after_subscription_then_events(self):
        queried = []
        def query(env, *args):
            queried.append(args)
            return {'pane': {'pane_id': 'workshop:capacity',
                'workspace_id': 'workshop', 'agent_status': 'working'}}
        context = SimpleNamespace(query=query)
        ack = {'id': 'owned-worker-stop-notifier', 'result': {'type': 'subscription_started'}}
        lines = [json.dumps(ack), json.dumps(self.event('blocked')), json.dumps(self.event('blocked'))]
        delivered = []
        with contextlib.redirect_stdout(io.StringIO()):
            n.relay(lines, context, {}, self.workspace, 'workshop:coordinator', self.workers, {}, delivered.append)
        self.assertEqual(len(queried), 1)
        self.assertEqual(len(delivered), 1)
        self.assertIn('entered blocked', delivered[0])

    def test_initial_stopped_worker_is_not_missed(self):
        context = SimpleNamespace(query=lambda env, *args: {'pane': {
            'pane_id': 'workshop:capacity', 'workspace_id': 'workshop', 'agent_status': 'idle'}})
        ack = json.dumps({'id': 'owned-worker-stop-notifier', 'result': {'type': 'subscription_started'}})
        delivered = []
        with contextlib.redirect_stdout(io.StringIO()):
            n.relay([ack], context, {}, self.workspace, 'workshop:coordinator', self.workers, {}, delivered.append)
        self.assertEqual(len(delivered), 1)

    def test_rejected_subscription_surfaces_the_failure(self):
        with self.assertRaisesRegex(RuntimeError, 'rejected event subscription'):
            n.relay([json.dumps({'error': {'message': 'unsupported'}})], None, {}, self.workspace,
                    'workshop:coordinator', self.workers, {}, lambda msg: None)

    def test_push_retries_once_and_never_uses_wait(self):
        with patch.object(n.subprocess, 'run', side_effect=[OSError('temporary'), None]) as run, \
             patch.object(n.time, 'sleep') as sleep, contextlib.redirect_stderr(io.StringIO()):
            n.push(Path('/test/herdr-context.py'), 'workshop:coordinator', {}, 'owned worker stopped')
        self.assertEqual(run.call_count, 2)
        self.assertEqual(sleep.call_count, 1)
        command = run.call_args.args[0]
        self.assertNotIn('--wait', command)
        self.assertIn('workshop:coordinator', command)

    def test_persistent_delivery_failure_is_not_reported_as_success(self):
        with patch.object(n.subprocess, 'run', side_effect=OSError('unavailable')) as run, \
             patch.object(n.time, 'sleep'), contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(OSError):
                n.push(Path('/test/herdr-context.py'), 'workshop:coordinator', {}, 'owned worker stopped')
        self.assertEqual(run.call_count, 2)


if __name__ == '__main__':
    unittest.main()
