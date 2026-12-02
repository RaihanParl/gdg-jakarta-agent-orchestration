"""Caller identity regression tests; no live Herdr controls or agents."""
import importlib.util
import json
import os
import sqlite3
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('herdr_context', Path(__file__).with_name('herdr-context.py'))
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)


class IdentityTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.environ = patch.dict(os.environ, {'CODEX_HOME': self.temporary.name}, clear=True)
        self.environ.start()
        self.addCleanup(self.environ.stop)
        self.env = {'HERDR_ENV': '1', 'HERDR_PANE_ID': 'wA:p1',
                    'HERDR_SOCKET_PATH': '/test/socket', 'HERDR_WORKSPACE_ID': 'wA'}
        self.pane = {'pane_id': 'wA:p1', 'workspace_id': 'wA'}

    def save(self):
        with patch.object(h, 'process_start', return_value='100'):
            h.save_binding('thread', self.env, '42', self.pane)

    def test_transient_discovery_failure_retries(self):
        with patch.object(h, 'context_once', side_effect=[h.ContextError('title mismatch'), self.env]) as discover, patch.object(h.time, 'sleep'):
            self.assertEqual(h.context(), self.env)
            self.assertEqual(discover.call_count, 2)

    def test_persistent_failure_stops_with_specific_diagnostic(self):
        with patch.object(h, 'context_once', side_effect=h.ContextError('foreground mismatch')) as discover, patch.object(h.time, 'sleep'):
            with self.assertRaises(SystemExit) as error:
                h.context()
            self.assertEqual(discover.call_count, 3)
            self.assertIn('foreground mismatch', str(error.exception))
            self.assertIn('does not establish', str(error.exception))
            self.assertIn('No requested command was executed', str(error.exception))

    def test_cached_binding_revalidates_without_title(self):
        self.save()
        with patch.object(h, 'process_start', return_value='100'), patch.object(h, 'validate', return_value=self.pane) as validate:
            self.assertEqual(h.cached_binding('thread', [('42', self.env)]), self.env)
            validate.assert_called_once_with(self.env, '42', 'wA')
        self.assertEqual(h.binding_path('thread').stat().st_mode & 0o777, 0o600)

    def test_pid_reuse_discards_cache(self):
        self.save()
        with patch.object(h, 'process_start', return_value='101'), patch.object(h, 'validate') as validate:
            self.assertIsNone(h.cached_binding('thread', [('42', self.env)]))
            validate.assert_not_called()
        self.assertFalse(h.binding_path('thread').exists())

    def test_missing_process_discards_cache(self):
        self.save()
        self.assertIsNone(h.cached_binding('thread', []))
        self.assertFalse(h.binding_path('thread').exists())

    def test_live_binding_failure_preserves_binding(self):
        self.save()
        with patch.object(h, 'process_start', return_value='100'), patch.object(h, 'validate', side_effect=h.ContextError('workspace changed')):
            with self.assertRaisesRegex(h.ContextError, 'workspace changed'):
                h.cached_binding('thread', [('42', self.env)])
        self.assertTrue(h.binding_path('thread').exists())

    def test_different_pane_rejected(self):
        with patch.object(h, 'query', return_value={'pane': dict(self.pane, pane_id='wB:p1')}):
            with self.assertRaisesRegex(h.ContextError, 'different pane'):
                h.validate(self.env, '42')

    def test_different_workspace_rejected(self):
        with patch.object(h, 'query', return_value={'pane': dict(self.pane, workspace_id='wB')}):
            with self.assertRaisesRegex(h.ContextError, 'workspace changed'):
                h.validate(self.env, '42')

    def test_background_process_rejected(self):
        responses = [{'pane': self.pane}, {'process_info': {'foreground_processes': [{'pid': 43}]}}]
        with patch.object(h, 'query', side_effect=responses):
            with self.assertRaisesRegex(h.ContextError, 'not in the pane foreground'):
                h.validate(self.env, '42')

    def test_foreground_process_accepted(self):
        responses = [{'pane': self.pane}, {'process_info': {'foreground_processes': [{'pid': 42}]}}]
        with patch.object(h, 'query', side_effect=responses):
            self.assertEqual(h.validate(self.env, '42'), self.pane)

    def test_cross_thread_binding_rejected(self):
        self.save()
        path = h.binding_path('thread')
        value = json.loads(path.read_text())
        value['thread'] = 'another-thread'
        path.write_text(json.dumps(value))
        with self.assertRaisesRegex(h.ContextError, 'conversation identity differs'):
            h.cached_binding('thread', [('42', self.env)])

    def discovery_fixture(self, duplicate=False):
        os.environ['CODEX_THREAD_ID'] = 'thread'
        root = Path(self.temporary.name)
        with sqlite3.connect(root / 'state_5.sqlite') as db:
            db.execute('CREATE TABLE threads (id TEXT, title TEXT, archived INTEGER)')
            db.execute('INSERT INTO threads VALUES (?, ?, 0)', ('thread', 'Initial prompt'))
        (root / 'session_index.jsonl').write_text(json.dumps({'id': 'thread', 'thread_name': 'Module coordinator'}) + '\n')
        proc = root / 'proc'
        for pid in (['42', '43'] if duplicate else ['42']):
            folder = proc / pid
            folder.mkdir(parents=True)
            (folder / 'cmdline').write_bytes(b'codex\0')
            (folder / 'environ').write_bytes(b'\0'.join((k + '=' + v).encode() for k, v in self.env.items()))
        real_path = Path
        path_patch = patch.object(h, 'Path', side_effect=lambda value: proc if str(value) == '/proc' else real_path(value))
        path_patch.start()
        self.addCleanup(path_patch.stop)
        starts = patch.object(h, 'process_start', return_value='100')
        starts.start()
        self.addCleanup(starts.stop)

    def test_fresh_discovery_then_cache_survives_title_change(self):
        self.discovery_fixture()
        title = 'Module coordinator | repo'
        def query(env, *args):
            if args[1] == 'current':
                return {'pane': dict(self.pane, terminal_title_stripped=title)}
            return {'process_info': {'foreground_processes': [{'pid': 42}]}}
        with patch.object(h, 'query', side_effect=query):
            self.assertEqual(h.context_once(), self.env)
            title = 'Different transient terminal title'
            self.assertEqual(h.context_once(), self.env)

    def test_ambiguous_discovery_never_pins_a_candidate(self):
        self.discovery_fixture(duplicate=True)
        def query(env, *args):
            if args[1] == 'current':
                return {'pane': dict(self.pane, terminal_title_stripped='Module coordinator | repo')}
            return {'process_info': {'foreground_processes': [{'pid': 42}, {'pid': 43}]}}
        with patch.object(h, 'query', side_effect=query):
            with self.assertRaisesRegex(h.ContextError, '2 caller matches'):
                h.context_once()
        self.assertFalse(h.binding_path('thread').exists())


if __name__ == '__main__':
    unittest.main()
