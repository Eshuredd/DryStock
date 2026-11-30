"""Matched local startup/first-compute experiment; existing images, no network."""
import hashlib
import json
import statistics
import subprocess
from pathlib import Path

import argparse
parser=argparse.ArgumentParser()
parser.add_argument('--output-dir',type=Path,required=True)
parser.add_argument('--validation-deps',type=Path,required=True)
args=parser.parse_args()
OUT=args.output_dir.resolve()
OUT.mkdir(parents=True,exist_ok=True)
DEPS=args.validation_deps.resolve()

PROBE='''import hashlib,json,sys,time
started=time.perf_counter()
import app.cloud_handler as h
import_ms=(time.perf_counter()-started)*1000
loaded_before=any(n=='ortools' or n.startswith('ortools.') for n in sys.modules)
t=time.perf_counter()
health=h.handler({'rawPath':'/api/health','requestContext':{'http':{'method':'GET'}}},None)
health_ms=(time.perf_counter()-t)*1000
assert health['statusCode']==200 and h._store is None
from app.engine import ComputeRequest,execute,verify_result
from app.scenarios import sample
s=sample(); request=ComputeRequest(scenario=s,solver_seconds=5)
t=time.perf_counter(); first=execute(request,backend='aws'); first_ms=(time.perf_counter()-t)*1000
cold_plus_first_ms=(time.perf_counter()-started)*1000
verify_result(s,first)
t=time.perf_counter(); second=execute(request,backend='aws'); warm_ms=(time.perf_counter()-t)*1000
verify_result(s,second)
def normalize(result):
    value=result.model_dump()
    for plan in [value['plan'],*value['comparisons']]: plan.pop('solve_seconds')
    return value
assert normalize(first)==normalize(second)
assert first.plan.solver_status=='OPTIMAL' and first.plan.planned_saved_inr==35809
assert all(p.validation.valid for p in [first.plan,*first.comparisons])
assert 'ortools.sat.python.cp_model' in sys.modules
print(json.dumps({'import_ms':import_ms,'health_ms':health_ms,'ortools_loaded_before_compute':loaded_before,
 'first_compute_ms':first_ms,'warm_compute_ms':warm_ms,'cold_init_plus_first_compute_ms':cold_plus_first_ms,
 'health_status':200,'independently_valid':True,'deterministic_first_warm':True,'python':sys.version.split()[0],
 'semantic_result_sha256':hashlib.sha256(json.dumps(normalize(first),sort_keys=True).encode()).hexdigest(),
 'objective':first.plan.planned_saved_inr,'status':first.plan.solver_status}))
'''

HANDLER='''import json,time,sys,os
from types import SimpleNamespace
import boto3
from moto import mock_aws
started=time.perf_counter()
from app import cloud_handler as h
import_ms=1000*(time.perf_counter()-started)
from app.engine import ComputeResult,verify_result
from app.models import Scenario
with mock_aws():
    os.environ['AWS_DEFAULT_REGION']='ap-south-1'
    os.environ['DRYSTOCK_TABLE']='local-lazy-lease'
    client=boto3.client('dynamodb',region_name='ap-south-1')
    client.create_table(TableName='local-lazy-lease',
        AttributeDefinitions=[{'AttributeName':k,'AttributeType':'S'} for k in ('pk','sk')],
        KeySchema=[{'AttributeName':'pk','KeyType':'HASH'},{'AttributeName':'sk','KeyType':'RANGE'}],
        ProvisionedThroughput={'ReadCapacityUnits':5,'WriteCapacityUnits':5})
    store=h.get_store()
    token=store.create_session()['token']
    schema=store.load(token)['schema']
    lease={}
    acquire=store.compute_lease; save=store.save_plan
    def owned(loaded):
        acquire(loaded)
        control=client.get_item(TableName=store.table,Key=store.control_key(loaded),ConsistentRead=True)['Item']
        lease['until']=int(control['leaseUntil']['N'])
        lease['acquired_monotonic']=time.monotonic()
    def publish(loaded,*args):
        control=client.get_item(TableName=store.table,Key=store.control_key(loaded),ConsistentRead=True)['Item']
        lease['owner_matches']=control['leaseOwner']['S']==loaded['lease_owner']
        lease['remaining_at_publish_seconds']=lease['until']-time.time()
        assert lease['owner_matches'] and lease['remaining_at_publish_seconds']>0
        return save(loaded,*args)
    store.compute_lease=owned; store.save_plan=publish
    before=any(n=='ortools' or n.startswith('ortools.') for n in sys.modules)
    request_start=time.monotonic()
    context=SimpleNamespace(aws_request_id='local-lazy',get_remaining_time_in_millis=lambda:max(0,int(30000-1000*(time.monotonic()-request_start))))
    response=h.handler({'rawPath':'/api/plans','requestContext':{'http':{'method':'POST'}},
        'headers':{'authorization':'Bearer '+token},'body':json.dumps({'revision':0})},context)
    elapsed=1000*(time.monotonic()-request_start)
    assert response['statusCode']==200, response
    state=json.loads(response['body']); latest=state['latest']
    result=ComputeResult.model_validate({**latest['execution'],'plan':latest['plan'],'comparisons':latest['comparisons']})
    verify_result(Scenario.model_validate(latest['scenario']),result)
    loaded=store.load(token)
    control=client.get_item(TableName=store.table,Key=store.control_key(loaded),ConsistentRead=True)['Item']
    assert 'leaseOwner' not in control and 'leaseUntil' not in control
    assert store.history(loaded)==[state['latest']] and loaded['state']==state
    assert elapsed+import_ms<30000 and elapsed<35000
    print(json.dumps({'schema':schema,'cold_handler_import_ms':import_ms,'first_handler_compute_ms':elapsed,
        'cold_import_plus_handler_ms':elapsed+import_ms,'ortools_loaded_before_compute':before,
        'lease_owner_matches':lease['owner_matches'],'lease_remaining_at_publish_seconds':lease['remaining_at_publish_seconds'],
        'lease_released':True,'state_history_reconciled':True,'independently_valid':True,'within_local_30s_timeout_35s_lease':True}))
'''

def run(image,code,deps=False,instrument=False):
    cmd=['docker','run','--rm','--pull','never','--network','none','--read-only','--tmpfs','/tmp:size=64m',
        '--cpus','1','--memory','2g','--pids-limit','128','-i','-e','AWS_EC2_METADATA_DISABLED=true','-e','PYTHONDONTWRITEBYTECODE=1']
    if deps: cmd+=['-e','PYTHONPATH=/var/task:/validation-deps','-v',str(DEPS)+':/validation-deps:ro']
    cmd+=['--entrypoint','/var/lang/bin/python3.12',image]
    if instrument: cmd+=['-X','importtime']
    cmd+=['-']
    result=subprocess.run(cmd,input=code,capture_output=True,text=True,timeout=90)
    if result.returncode:
        (OUT/'probe-error.log').write_text(result.stderr+result.stdout)
        raise RuntimeError('Local probe failed; see private log')
    return json.loads(result.stdout),result.stderr

def main():
    if (OUT/'measurements.json').exists(): raise RuntimeError('Measurements already complete; do not repeat')
    images={'before-candidate':'drystock-persistence:candidate','after-candidate':'drystock-persistence:lazy-candidate',
            'before-compat':'drystock-persistence:compat','after-compat':'drystock-persistence:lazy-compat'}
    metadata={k:json.loads(subprocess.check_output(['docker','image','inspect',v],text=True))[0] for k,v in images.items()}
    for kind in ['candidate','compat']:
        before,after=metadata['before-'+kind],metadata['after-'+kind]
        assert before['Config']['Env']==after['Config']['Env']
        for key in ['Cmd','Entrypoint','WorkingDir','User']: assert before['Config'].get(key)==after['Config'].get(key)
        assert after['RootFS']['Layers'][:len(before['RootFS']['Layers'])]==before['RootFS']['Layers']
    rows=[]
    order=['before-candidate','after-candidate','after-compat','before-compat',
           'after-candidate','before-candidate','before-compat','after-compat',
           'before-candidate','after-candidate','after-compat','before-compat']
    for index,key in enumerate(order):
        result,_=run(metadata[key]['Id'],PROBE)
        assert result['ortools_loaded_before_compute']==key.startswith('before-')
        rows.append({'image':key,'sequence':index+1,**result})
        (OUT/'partial-measurements.json').write_text(json.dumps(rows,indent=2))
    assert len({r['semantic_result_sha256'] for r in rows})==1
    handlers=[]
    for key in images:
        result,_=run(metadata[key]['Id'],HANDLER,deps=True)
        assert result['ortools_loaded_before_compute']==key.startswith('before-')
        handlers.append({'image':key,**result})
    # Import-only attribution is separate from uninstrumented measurements.
    for key in ['before-candidate','after-candidate']:
        code="import app.cloud_handler,sys,json; print(json.dumps({'ortools_loaded':'ortools' in sys.modules}))"
        _,stderr=run(metadata[key]['Id'],code,instrument=True)
        (OUT/('importtime-'+key+'.txt')).write_text(stderr)
    summary={key:{metric:{'median':statistics.median(r[metric] for r in rows if r['image']==key),
        'min':min(r[metric] for r in rows if r['image']==key),'max':max(r[metric] for r in rows if r['image']==key)}
        for metric in ['import_ms','health_ms','first_compute_ms','warm_compute_ms','cold_init_plus_first_compute_ms']} for key in images}
    saved={'scope':'local Docker Linux/amd64, exact shared Python3.12/dependencies, 1CPU/2GiB limits, no network; fresh Python/container, uncontrolled host caches',
        'replicates_per_image':3,'rows':rows,'summary':summary,'first_handler_workflows':handlers,
        'image_metadata':{k:{'local_id':v['Id'],'size_bytes':v['Size'],'rootfs_layers':v['RootFS']['Layers']} for k,v in metadata.items()},
        'semantic_results_identical_excluding_solve_seconds':True,'live_aws_requests':0,
        'limitations':'Small serial local samples; no AWS cold-start, tail latency, real DynamoDB network/retry or worst-case solver guarantee.'}
    (OUT/'measurements.json').write_text(json.dumps(saved,indent=2))
    print(json.dumps({'summary':summary,'handler_workflows':handlers,'semantic_results_identical':True}),flush=True)

if __name__=='__main__': main()
