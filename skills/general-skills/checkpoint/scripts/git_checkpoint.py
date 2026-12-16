#!/usr/bin/env python3
"""Commit an explicit file allowlist and verify a single checkpoint push."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


def git(repo, *args, check=True):
    env = dict(os.environ, GIT_TERMINAL_PROMPT='0', GCM_INTERACTIVE='Never')
    env['GIT_SSH_COMMAND'] = env.get('GIT_SSH_COMMAND', 'ssh') + ' -o BatchMode=yes -o ConnectTimeout=15'
    result = subprocess.run(['git', '-C', str(repo), *args], capture_output=True, text=True, env=env, timeout=60)
    if check and result.returncode:
        raise RuntimeError('git operation failed: ' + args[0])
    return result.stdout.strip() if check else result


def hashes(repo, paths):
    return {p: hashlib.sha256((repo / p).read_bytes()).hexdigest() if (repo / p).is_file() else None for p in paths}


def run(args):
    receipt = Path(args.receipt)
    state = {'status': 'failed', 'stage': 'preflight'}
    try:
        previous = json.loads(receipt.read_text()) if receipt.exists() else {}
        if not isinstance(previous, dict):
            raise ValueError('Receipt must be a JSON object')
        repo = Path(args.repo).resolve()
        probe = git(repo, 'rev-parse', '--show-toplevel', check=False)
        if probe.returncode:
            state.update(status='not_configured', reason='No Git repository')
            return state
        if Path(probe.stdout.strip()).resolve() != repo:
            raise ValueError('Repository must be its exact root')
        state['repo'] = str(repo)
        paths = json.loads(Path(args.paths_file).read_text())
        if not isinstance(paths, list) or not paths or any(not isinstance(p, str) for p in paths):
            raise ValueError('Paths must be a nonempty JSON list of relative files')
        if len(set(paths)) != len(paths):
            raise ValueError('Duplicate paths')
        for p in paths:
            parts = Path(p).parts
            if p != Path(p).as_posix() or not p or p.startswith(('/', '-', ':')) or '..' in parts or '.git' in parts or '\\' in p or any(c in p for c in '*?[]\n\r\0'):
                raise ValueError('Unsafe path')
            name = Path(p).name.lower()
            if name == '.env' or name.startswith('.env.') or any(s in name for s in ('credential', 'secret', 'id_rsa', 'id_ed25519')) or name.endswith(('.pem', '.key', '.p12', '.pfx')):
                raise ValueError('Sensitive filename refused')
            target = repo / p
            if target.is_symlink() or not target.resolve().is_relative_to(repo) or target.is_dir():
                raise ValueError('Symlinks, escaping paths, and directories are refused')
            if not target.exists() and git(repo, 'ls-files', '--error-unmatch', '--', p, check=False).returncode:
                raise ValueError('Path is neither a file nor a tracked deletion')
        state['paths'] = paths
        state['hashes'] = hashes(repo, paths)
        branch = git(repo, 'symbolic-ref', '--quiet', '--short', 'HEAD', check=False)
        if branch.returncode:
            raise ValueError('Detached HEAD refused')
        current = branch.stdout.strip()
        remote = args.remote or git(repo, 'config', '--get', 'branch.' + current + '.remote', check=False).stdout.strip()
        target_branch = args.branch or git(repo, 'config', '--get', 'branch.' + current + '.merge', check=False).stdout.strip().removeprefix('refs/heads/')
        remotes = git(repo, 'remote').splitlines()
        if not remote and remotes == ['origin']:
            remote = 'origin'
        target_branch = target_branch or current
        if not remotes and not args.remote:
            state.update(status='not_configured', reason='No configured remote')
            return state
        if not remote or remote not in remotes or remote == '.':
            raise ValueError('Ambiguous or invalid remote configuration; specify an existing remote explicitly')
        if remote.startswith('-') or git(repo, 'check-ref-format', 'refs/heads/' + target_branch, check=False).returncode:
            raise ValueError('Invalid remote or branch')
        state.update(remote=remote, branch=target_branch)
        ref = 'refs/heads/' + target_branch
        head = git(repo, 'rev-parse', 'HEAD')
        pending = (previous.get('repo') == str(repo) and previous.get('remote') == remote and previous.get('branch') == target_branch and previous.get('commit') == head and previous.get('paths') == paths and previous.get('hashes') == state['hashes'])
        if pending:
            state['commit'] = head
        # Preserve matching retry identity before any network operation.
        # Never expose URLs or stderr, which may contain embedded credentials.
        remote_line = git(repo, 'ls-remote', '--refs', remote, ref)
        remote_head = remote_line.split()[0] if remote_line else None
        staged = set(git(repo, 'diff', '--cached', '--name-only', '-z').split('\0'))
        if staged.intersection(paths):
            raise ValueError('Selected paths already have staged changes; resolve staging explicitly')
        if remote_head != head and not pending:
            raise ValueError('Remote must equal HEAD before a new checkpoint; unrelated unpublished history is refused')
        if pending:
            state['commit'] = head
        else:
            dirty = git(repo, 'status', '--porcelain', '--untracked-files=all', '--', *paths)
            if not dirty:
                state.update(status='completed', stage='verified', commit=head, remote_commit=remote_head, changed=False)
                return state
            state['stage'] = 'commit'
            state['staging_recovery'] = 'Commit not confirmed. Inspect git status and the selected paths in the index before retrying; no automatic reset was performed.'
            git(repo, 'add', '--', *paths)
            git(repo, 'commit', '--only', '-m', args.message, '--', *paths)
            state.pop('staging_recovery', None)
            state['commit'] = git(repo, 'rev-parse', 'HEAD')
            state['changed'] = True
            # Write ahead of push so retries can identify exactly this commit.
            receipt.parent.mkdir(parents=True, exist_ok=True)
            receipt.write_text(json.dumps(state, indent=2) + '\n')
        state['stage'] = 'push'
        if remote_head != state['commit']:
            git(repo, 'push', remote, state['commit'] + ':' + ref)
        state['stage'] = 'verify'
        actual = git(repo, 'ls-remote', '--refs', remote, ref).split()[0]
        if actual != state['commit']:
            raise ValueError('Remote verification mismatch')
        state.update(status='completed', stage='verified', remote_commit=actual)
    except (ValueError, RuntimeError, OSError, json.JSONDecodeError, IndexError, subprocess.TimeoutExpired) as exc:
        state['error'] = str(exc) if isinstance(exc, (ValueError, RuntimeError)) else type(exc).__name__
    finally:
        receipt.parent.mkdir(parents=True, exist_ok=True)
        receipt.write_text(json.dumps(state, indent=2) + '\n')
    return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('repo', 'paths-file', 'message', 'receipt'):
        parser.add_argument('--' + name, required=True)
    parser.add_argument('--remote')
    parser.add_argument('--branch')
    state = run(parser.parse_args())
    print(json.dumps(state, indent=2))
    return 0 if state['status'] in ('completed', 'not_configured') else 1


if __name__ == '__main__':
    sys.exit(main())
