#!/usr/bin/env python3
"""Evidence/preservation checks for agent-authored checkpoints. Not a semantic judge."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import sys
import yaml

REQUIRED = ['local', 'vault', 'tasks', 'tracker', 'memory', 'cleanup', 'git', 'recency', 'infrastructure']
OPTIONAL = {'git', 'recency', 'infrastructure'}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def snapshot(spec):
    result = []
    for row in spec:
        p = Path(row['path'])
        if not p.is_absolute():
            raise ValueError('Snapshot paths must be absolute')
        mode = row['mode']
        if mode not in ['append', 'immutable', 'update']:
            raise ValueError('Invalid snapshot mode')
        data = p.read_bytes() if p.exists() else None
        result.append({'path': str(p), 'mode': mode, 'existed': data is not None,
                       'sha256': digest(data) if data is not None else None,
                       'data': base64.b64encode(data).decode() if data is not None else None})
    return result

def verify(receipt, before):
    errors = []
    artifacts = {}
    snapshots = {r['path']: r for r in before}
    for r in before:
        p = Path(r['path'])
        if not r['existed']:
            continue
        old = base64.b64decode(r['data'])
        if not p.is_file():
            errors.append(f'Missing preserved file: {p}')
            continue
        new = p.read_bytes()
        if r['mode'] == 'append' and not new.startswith(old):
            errors.append(f'Append-only history modified: {p}')
        if r['mode'] == 'immutable' and new != old:
            errors.append(f'Immutable source modified: {p}')
    for a in receipt.get('artifacts', []):
        p = Path(a['path'])
        if not p.is_absolute() or not p.is_file():
            errors.append(f'Missing or nonabsolute artifact: {p}')
            continue
        data = p.read_bytes()
        if not data.strip():
            errors.append(f'Empty artifact: {p}')
        if a.get('sha256') != digest(data):
            errors.append(f'Artifact hash mismatch: {p}')
        if a.get('frontmatter'):
            try:
                s = data.decode()
                if not s.startswith('---\n'):
                    raise ValueError('Missing frontmatter')
                meta = yaml.safe_load(s.split('---', 2)[1])
                keys = a.get('required_keys', ['title','type','status','created','updated','aliases','tags'])
                if not isinstance(meta, dict) or any(k not in meta for k in keys):
                    raise ValueError('Missing required metadata')
            except Exception:
                errors.append(f'Invalid frontmatter: {p}')
        if a.get('word_limit') and len(data.decode().split()) > a['word_limit']:
            errors.append(f'Word limit exceeded: {p}')
        artifacts[str(p)] = a
    stages = receipt.get('stages', {})
    for name in REQUIRED:
        stage = stages.get(name)
        if not stage:
            errors.append(f'Missing stage: {name}')
            continue
        status = stage.get('status')
        if status not in ['pass','unchanged','not_applicable','failed']:
            errors.append(f'Invalid status: {name}')
        if status == 'failed':
            errors.append(f'Failed stage: {name}')
        if status == 'not_applicable':
            if name not in OPTIONAL or not stage.get('reason') or not stage.get('evidence'):
                errors.append(f'Unsupported skip: {name}')
        elif status in ['pass','unchanged']:
            if not stage.get('evidence') or not stage.get('summary'):
                errors.append(f'No supporting evidence: {name}')
        for f in stage.get('evidence', []):
            if f not in artifacts:
                errors.append(f'Unverified evidence for {name}: {f}')
        if status == 'unchanged':
            for f in stage.get('evidence', []):
                row = snapshots.get(f)
                if not row or not row['existed'] or not Path(f).is_file() or digest(Path(f).read_bytes()) != row['sha256']:
                    errors.append(f'Unchanged claim not supported: {f}')
    git_stage = stages.get('git', {})
    if git_stage.get('status') in ['pass', 'unchanged']:
        git_receipts = receipt.get('git_receipts', [])
        if not git_receipts:
            errors.append('Git success requires helper receipts')
        for f in git_receipts:
            try:
                if f not in artifacts:
                    raise ValueError('Unhashed Git receipt')
                gr = json.loads(Path(f).read_text())
                if gr.get('status') != 'completed' or not gr.get('commit') or gr.get('remote_commit') != gr.get('commit'):
                    raise ValueError('Git success not verified')
            except Exception:
                errors.append(f'Invalid successful Git receipt: {f}')
    for f in receipt.get('required_paths', []):
        if not Path(f).is_absolute() or not Path(f).exists():
            errors.append(f'Missing referenced path: {f}')
    semantic = receipt.get('semantic_review', {})
    for key in ['objective','constraints','decisions','completed','blockers','next_action']:
        if not semantic.get(key):
            errors.append(f'Missing semantic review: {key}')
    return {'passed': not errors, 'errors': errors,
            'scope': 'Artifact hashes, metadata, evidence references and preservation; semantic review is agent-authored, not independently proven.'}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('snapshot'); p.add_argument('--spec', required=True); p.add_argument('--out', required=True)
    p = sub.add_parser('verify'); p.add_argument('--receipt', required=True); p.add_argument('--before', required=True); p.add_argument('--out', required=True)
    a = parser.parse_args()
    if a.command == 'snapshot':
        result = snapshot(json.loads(Path(a.spec).read_text()))
    else:
        result = verify(json.loads(Path(a.receipt).read_text()), json.loads(Path(a.before).read_text()))
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2)+'\n'); out.chmod(0o600)
    if a.command == 'verify':
        print(json.dumps(result, indent=2))
        return 0 if result['passed'] else 1
    print(f'Snapshotted {len(result)} files')
    return 0

if __name__ == '__main__':
    sys.exit(main())
