"""Preserve local pre-change evidence; no AWS calls, credentials or resource changes."""
import hashlib
import json
import shutil
import subprocess
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'docs/hackathon/evidence/implementation-baseline'


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    manifest = {'captured_utc': datetime.now(timezone.utc).isoformat(), 'files': {}}
    for name, args in [('commit', ['rev-parse', 'HEAD']), ('working_tree', ['status', '--porcelain=v1', '--untracked-files=all']),
                       ('tracked_diff', ['diff', '--stat'])]:
        manifest[name] = subprocess.check_output(['git', *args], cwd=ROOT, text=True)
    # Do not overwrite the baseline if invoked after implementation.
    target = DEST / 'manifest.json'
    if target.exists():
        raise SystemExit('Baseline already preserved; refusing to overwrite')
    paths = [ROOT / 'aws-well-architected-review-report.md']
    for directory in ['aws-well-architected-review-ledger', 'docs/hackathon']:
        paths.extend(p for p in (ROOT / directory).rglob('*') if p.is_file() and DEST not in p.parents)
    with zipfile.ZipFile(DEST / 'official-review.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(set(paths)):
            name = path.relative_to(ROOT).as_posix()
            manifest['files'][name] = hashlib.sha256(path.read_bytes()).hexdigest()
            archive.write(path, name)
    for name in ['backend/app/dynamo.py', 'backend/app/cloud_handler.py', 'backend/tests/dynamo_capacity_model.py']:
        path = ROOT / name
        copy = DEST / path.name
        shutil.copyfile(path, copy)
        manifest['files'][name] = hashlib.sha256(path.read_bytes()).hexdigest()
    target.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(json.dumps({'commit': manifest['commit'].strip(), 'preserved_files': len(manifest['files']),
                      'tracked_diff': manifest['tracked_diff'], 'destination': str(DEST)}))


if __name__ == '__main__':
    main()
