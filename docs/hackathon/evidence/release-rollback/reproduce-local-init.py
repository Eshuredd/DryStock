"""Replay one local startup measurement; uses existing images, never pulls or calls AWS."""
import argparse
from pathlib import Path
import subprocess
import sys

parser=argparse.ArgumentParser()
parser.add_argument('image',choices=['candidate','compat'])
parser.add_argument('--instrument',action='store_true')
args=parser.parse_args()
expected={'candidate':'sha256:841e73ea3325b0dde292590d7cf6b3510c58a6d6436c543c14c83ab66fdeedaf',
          'compat':'sha256:db2936899d8aabfb9666d9fd4ad54ceb47f9fac7733793698c6139d5dc1be4c1'}
command=['docker','run','--rm','--pull','never','--network','none','--read-only','--tmpfs','/tmp:size=64m',
    '--cpus','1','--memory','2g','--pids-limit','128','-i','-e','AWS_EC2_METADATA_DISABLED=true',
    '--entrypoint','/var/lang/bin/python3.12',expected[args.image]]
if args.instrument: command+=['-X','importtime']
command+=['-']
result=subprocess.run(command,input=Path(__file__).with_name('local-probe-code.py').read_text(),text=True,timeout=90)
sys.exit(result.returncode)
