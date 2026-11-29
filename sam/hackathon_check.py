"""Run a named, local-only check and preserve stdout, stderr and exit status."""
import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMANDS = {
    'backend': ('backend', [str(ROOT / '.venv/Scripts/python.exe'), '-m', 'pytest', '-q']),
    'frontend': ('frontend', ['npm.cmd', 'test']),
    'typecheck': ('frontend', ['npm.cmd', 'run', 'typecheck']),
    'lint': ('frontend', ['npm.cmd', 'run', 'lint']),
    'build': ('frontend', ['npm.cmd', 'run', 'build']),
}


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['baseline', 'candidate'])
    parser.add_argument('check', choices=COMMANDS)
    args = parser.parse_args()
    folder = ROOT / f'docs/hackathon/evidence/implementation-{args.stage}'
    folder.mkdir(parents=True, exist_ok=True)
    if args.stage == 'baseline' and (folder / f'{args.check}-check.json').exists():
        raise SystemExit('Preserved baseline check already exists; use candidate for current-code checks')
    cwd, command = COMMANDS[args.check]
    started = time.perf_counter()
    with (folder / f'{args.check}-tests.txt').open('w', encoding='utf-8') as log:
        env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(ROOT), str(ROOT / 'backend')]), PYTHONIOENCODING='utf-8')
        run = subprocess.run(command, cwd=ROOT / cwd, env=env, stdout=log, stderr=subprocess.STDOUT)
    result = {'command': command, 'cwd': cwd, 'exit_code': run.returncode,
              'finished_utc': datetime.now(timezone.utc).isoformat(),
              'seconds': time.perf_counter() - started}
    (folder / f'{args.check}-check.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result))
    print((folder / f'{args.check}-tests.txt').read_text(encoding='utf-8', errors='replace')[-1200:])
    return run.returncode


if __name__ == '__main__':
    sys.exit(main())
