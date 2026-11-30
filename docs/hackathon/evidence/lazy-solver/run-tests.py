import json
import subprocess
from pathlib import Path

def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--validation-deps',type=Path,required=True)
    parser.add_argument('--output-dir',type=Path,required=True)
    args=parser.parse_args()
    root=Path.cwd()
    out=args.output_dir.resolve()
    out.mkdir(parents=True,exist_ok=True)
    deps=args.validation_deps.resolve()
    config=Path(__file__).with_name('pytest-image.ini').resolve()
    results=[]
    for mode in ['candidate','compat']:
        cmd=['docker','run','--rm','--pull','never','--network','none',
            '-e','AWS_EC2_METADATA_DISABLED=true','-e','PYTHONDONTWRITEBYTECODE=1',
            '-e','PYTHONPATH=/var/task:/validation-deps:/workspace/backend/tests:/workspace:/workspace/backend',
            '-v',str(root)+':/workspace:ro','-v',str(deps)+':/validation-deps:ro',
            '-v',str(config)+':/pytest-image.ini:ro','--entrypoint','python',
            'drystock-persistence:lazy-'+mode,'-m','pytest','-c','/pytest-image.ini','-p','no:cacheprovider','-q','/workspace/backend/tests']
        with (out/(mode+'-tests.log')).open('w',encoding='utf-8') as log:
            result=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT)
        results.append({'image':'lazy-'+mode,'exit_code':result.returncode,'suite':'complete backend suite in exact baked Python3.12 application image, network disabled'})
        (out/'test-results.json').write_text(json.dumps(results,indent=2))
        print(json.dumps(results[-1]),flush=True)
        if result.returncode: raise SystemExit(result.returncode)

if __name__=='__main__': main()
