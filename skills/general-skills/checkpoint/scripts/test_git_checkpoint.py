import argparse
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import subprocess
import git_checkpoint
from git_checkpoint import git, run


class GitCheckpointTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.repo = self.root / 'repo'
        self.repo.mkdir()
        git(self.repo, 'init', '-b', 'main')
        git(self.repo, 'config', 'user.email', 'test@example.invalid')
        git(self.repo, 'config', 'user.name', 'Checkpoint Test')
        (self.repo / 'chosen.md').write_text('first')
        (self.repo / 'other.md').write_text('first')
        git(self.repo, 'add', '--', 'chosen.md', 'other.md')
        git(self.repo, 'commit', '-m', 'initial')
        self.remote = self.root / 'remote.git'
        self.remote.mkdir()
        git(self.remote, 'init', '--bare')
        git(self.repo, 'remote', 'add', 'origin', str(self.remote))
        git(self.repo, 'push', '-u', 'origin', 'main')
        self.paths = self.root / 'paths.json'
        self.paths.write_text(json.dumps(['chosen.md']))
        self.args = argparse.Namespace(repo=str(self.repo), paths_file=str(self.paths), message='checkpoint', receipt=str(self.root / 'receipt.json'), remote=None, branch=None)

    def test_push_preserves_unrelated_staging_and_clean_rerun(self):
        (self.repo / 'chosen.md').write_text('next')
        (self.repo / 'other.md').write_text('staged')
        git(self.repo, 'add', '--', 'other.md')
        (self.repo / 'other.md').write_text('unstaged')
        before = git(self.repo, 'show', ':other.md')
        result = run(self.args)
        self.assertEqual(result['status'], 'completed', result)
        self.assertEqual(git(self.repo, 'show', ':other.md'), before)
        self.assertEqual((self.repo / 'other.md').read_text(), 'unstaged')
        self.assertEqual(git(self.repo, 'diff-tree', '--no-commit-id', '--name-only', '-r', 'HEAD'), 'chosen.md')
        self.assertEqual(run(self.args)['commit'], result['commit'])

    def test_push_failure_retry_no_duplicate(self):
        hook = self.remote / 'hooks' / 'pre-receive'
        hook.write_text('#!/bin/sh\nexit 1\n')
        hook.chmod(0o755)
        (self.repo / 'chosen.md').write_text('next')
        failed = run(self.args)
        self.assertEqual(failed['stage'], 'push')
        self.assertEqual(failed['status'], 'failed')
        hook.unlink()
        success = run(self.args)
        self.assertEqual(success['status'], 'completed', success)
        self.assertEqual(success['commit'], failed['commit'])

    def test_ambiguous_remote_is_failure(self):
        git(self.repo, 'branch', '--unset-upstream')
        git(self.repo, 'remote', 'add', 'second', str(self.remote))
        self.assertEqual(run(self.args)['status'], 'failed')

    def test_clean_receipt_has_verified_remote(self):
        result = run(self.args)
        self.assertEqual(result['commit'], result['remote_commit'])
        self.assertFalse(result['changed'])

    def test_commit_failure_reports_staging(self):
        hook = self.repo / '.git' / 'hooks' / 'pre-commit'
        hook.write_text('#!/bin/sh\nexit 1\n')
        hook.chmod(0o755)
        (self.repo / 'chosen.md').write_text('next')
        result = run(self.args)
        self.assertEqual(result['status'], 'failed')
        self.assertIn('staging_recovery', result)
        self.assertEqual(git(self.repo, 'show', ':chosen.md'), 'next')

    def test_retry_network_timeout_keeps_commit_identity(self):
        hook = self.remote / 'hooks' / 'pre-receive'
        hook.write_text('#!/bin/sh\nexit 1\n')
        hook.chmod(0o755)
        (self.repo / 'chosen.md').write_text('next')
        failed = run(self.args)
        original = git_checkpoint.git
        def timeout(repo, *args, **kwargs):
            if args[0] == 'ls-remote':
                raise subprocess.TimeoutExpired('git', 60)
            return original(repo, *args, **kwargs)
        with patch('git_checkpoint.git', side_effect=timeout):
            interrupted = run(self.args)
        self.assertEqual(interrupted['commit'], failed['commit'])
        self.assertEqual(interrupted['error'], 'TimeoutExpired')
        hook.unlink()
        success = run(self.args)
        self.assertEqual(success['status'], 'completed', success)
        self.assertEqual(success['commit'], failed['commit'])

    def test_subprocess_is_bounded_and_noninteractive(self):
        with patch('git_checkpoint.subprocess.run') as mocked:
            mocked.return_value = subprocess.CompletedProcess([], 0, 'ok', '')
            git(self.repo, 'status')
        options = mocked.call_args.kwargs
        self.assertEqual(options['timeout'], 60)
        self.assertEqual(options['env']['GIT_TERMINAL_PROMPT'], '0')
        self.assertIn('BatchMode=yes', options['env']['GIT_SSH_COMMAND'])

    def test_no_repo_no_remote(self):
        self.args.repo = str(self.root)
        self.assertEqual(run(self.args)['status'], 'not_configured')
        self.args.repo = str(self.repo)
        git(self.repo, 'remote', 'remove', 'origin')
        self.assertEqual(run(self.args)['status'], 'not_configured')

    def test_invalid_paths(self):
        for path in ['../outside', ':!chosen.md', '.env', 'chosen*', '/tmp/a']:
            with self.subTest(path=path):
                self.paths.write_text(json.dumps([path]))
                self.assertEqual(run(self.args)['status'], 'failed')

    def test_preexisting_unpublished_commit(self):
        (self.repo / 'other.md').write_text('unrelated')
        git(self.repo, 'add', '--', 'other.md')
        git(self.repo, 'commit', '-m', 'unrelated')
        (self.repo / 'chosen.md').write_text('next')
        self.assertEqual(run(self.args)['status'], 'failed')
        self.assertEqual(git(self.repo, 'log', '-1', '--format=%s'), 'unrelated')

    def test_selected_staging_blocked(self):
        (self.repo / 'chosen.md').write_text('staged')
        git(self.repo, 'add', '--', 'chosen.md')
        (self.repo / 'chosen.md').write_text('unstaged')
        self.assertEqual(run(self.args)['status'], 'failed')
        self.assertEqual(git(self.repo, 'show', ':chosen.md'), 'staged')

    def test_new_file_and_deletion(self):
        (self.repo / 'new.md').write_text('new')
        (self.repo / 'chosen.md').unlink()
        self.paths.write_text(json.dumps(['new.md', 'chosen.md']))
        self.assertEqual(run(self.args)['status'], 'completed')


if __name__ == '__main__':
    unittest.main(verbosity=2)
