"""Gated direct-adapter live capacity probe. Default/self-test never contact AWS.

Not an API Gateway/Lambda latency benchmark. No resources, IAM or billing changes.
Use only after explicit approval of data writes, identity, configuration and costs.
"""
import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'backend'), str(ROOT / 'backend/tests')]
METHODS = {'get_item', 'query', 'put_item', 'update_item', 'transact_write_items'}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


class CapacityClient:
    def __init__(self, client, table, records, limits, started):
        self.client, self.table, self.records, self.limits, self.started = client, table, records, limits, started
        self.last_call = 0.0
        self.label = ''

    def __getattr__(self, name):
        if name not in METHODS:
            raise AttributeError('Probe disallows operation ' + name)
        def call(**kwargs):
            if len(self.records) >= self.limits['max_dynamodb_calls'] or time.monotonic()-self.started > self.limits['max_seconds']:
                raise RuntimeError('Approved call/time ceiling reached')
            if sum(row.get('total_units') or 0 for row in self.records) >= self.limits['max_reported_units']:
                raise RuntimeError('Approved reported-unit ceiling reached')
            if name == 'transact_write_items':
                specs = []
                for action in kwargs['TransactItems']:
                    kind, spec = next(iter(action.items()))
                    if kind not in ('Put', 'Update'):
                        raise RuntimeError('Unexpected transaction action')
                    specs.append(spec)
            else:
                specs = [kwargs]
            if any(spec.get('TableName') != self.table for spec in specs):
                raise RuntimeError('Unexpected table')
            for spec in specs:
                key = ({'pk': spec.get('ExpressionAttributeValues', {}).get(':pk', {})} if name == 'query'
                       else spec.get('Key', spec.get('Item', {})))
                if not key.get('pk', {}).get('S', '').startswith(('SESSION#', 'QUOTA#')):
                    raise RuntimeError('Unexpected partition prefix')
            kwargs['ReturnConsumedCapacity'] = 'TOTAL'
            time.sleep(max(0, self.limits['spacing_seconds']-(time.monotonic()-self.last_call)))
            self.last_call = time.monotonic()
            row = {'label': self.label, 'operation': name, 'status': 'attempted', 'total_units': None}
            if name == 'transact_write_items':
                row['transaction_actions'] = [next(iter(action)) for action in kwargs['TransactItems']]
            self.records.append(row)
            started = time.monotonic()
            try:
                response = getattr(self.client, name)(**kwargs)
            except Exception as error:
                row['status'] = 'failed'
                row['error_code'] = getattr(error, 'response', {}).get('Error', {}).get('Code', type(error).__name__)
                raise  # Unknown failed-attempt capacity is never reported as zero.
            finally:
                row['sdk_ms_excluding_pacing'] = 1000*(time.monotonic()-started)
            capacities = response.get('ConsumedCapacity')
            if not capacities:
                raise RuntimeError('AWS did not report consumed capacity; stop')
            capacities = capacities if isinstance(capacities, list) else [capacities]
            row['capacity'] = [{key: value for key, value in capacity.items() if key in
                ('CapacityUnits', 'ReadCapacityUnits', 'WriteCapacityUnits')} for capacity in capacities]
            row['total_units'] = sum(capacity.get('CapacityUnits', 0) for capacity in capacities)
            row['actual_read_units'] = sum(capacity.get('ReadCapacityUnits',
                capacity.get('CapacityUnits', 0) if name in ('get_item', 'query') else 0) for capacity in capacities)
            row['actual_write_units'] = sum(capacity.get('WriteCapacityUnits',
                capacity.get('CapacityUnits', 0) if name not in ('get_item', 'query') else 0) for capacity in capacities)
            row['status'] = 'success'
            row['sdk_retry_attempts'] = response.get('ResponseMetadata', {}).get('RetryAttempts')
            return response
        return call


def normalize(value):
    if isinstance(value, dict):
        return {key: normalize(item) for key, item in value.items() if key not in ('created', 'at', 'expires_at')}
    if isinstance(value, list):
        return [normalize(item) for item in value]
    return re.sub(r'\b[a-f0-9]{12}\b', 'PLAN_ID', value) if isinstance(value, str) else value


def workflow(module, client, table, fixture):
    from app import cloud_handler
    from app.engine import ComputeResult
    store = module.DynamoStore(client, table)
    results = [ComputeResult.model_validate(fixture[key]) for key in ('first', 'second')]
    computations = iter(results)
    responses = []
    def request(label, path, token='', body=None, method='POST'):
        client.label = label
        event = {'rawPath': path, 'requestContext': {'http': {'method': method}},
            'headers': {'authorization': 'Bearer '+token} if token else {}, 'body': json.dumps(body or {})}
        response = cloud_handler.handler(event, SimpleNamespace(aws_request_id='approved-direct-capacity-probe',
            get_remaining_time_in_millis=lambda: 30000))
        if response['statusCode'] not in (200, 201):
            raise RuntimeError('Workflow stopped at '+label+'; HTTP-shaped status '+str(response['statusCode']))
        state = json.loads(response['body'])
        if label != 'create':
            responses.append(normalize(state))
        return state
    def refresh(token, label):
        state = request(label+':state', '/api/state', token, method='GET')
        history = request(label+':history', '/api/plans', token, method='GET')
        assert not state['latest'] or state['latest'] == history[0]
        return state
    with patch.object(cloud_handler, '_store', store), patch.object(cloud_handler, 'execute',
            side_effect=lambda *args, **kwargs: next(computations).model_copy(deep=True)):
        token = request('create', '/api/sessions')['token']
        request('scenario', '/api/scenario', token, {'revision': 0, 'scenario': fixture['scenario']})
        refresh(token, 'initial')
        state = request('generate', '/api/plans', token, {'revision': 1})
        assert state['latest']['plan']['validation']['valid']
        pid = state['latest']['id']
        refresh(token, 'generated')
        request('approve', f'/api/plans/{pid}/approve', token, {'revision': 1})
        refresh(token, 'approved')
        state = request('complete', f'/api/plans/{pid}/tasks/{fixture["lot"]}/complete', token, {'revision': 1})
        refresh(token, 'completed')
        request('disrupt', '/api/disruptions', token, {'revision': 2, 'deadline': state['scenario']['deadline'],
            'now_minute': state['scenario']['now_minute'], 'forklift_enabled': False})
        refresh(token, 'disrupted')
        state = request('regenerate', '/api/plans', token, {'revision': 3})
        assert state['latest']['plan']['validation']['valid']
        refresh(token, 'regenerated')
        request('reset', '/api/reset', token, {'revision': 3})
        assert refresh(token, 'reset')['latest'] is None
    return hashlib.sha256(json.dumps(responses, sort_keys=True).encode()).hexdigest()


def self_test():
    class Fake:
        def get_item(self, **kwargs):
            assert kwargs['ReturnConsumedCapacity'] == 'TOTAL'
            return {'ConsumedCapacity': {'CapacityUnits': 2}, 'ResponseMetadata': {'RetryAttempts': 0}}
    records = []
    proxy = CapacityClient(Fake(), 'test', records, {'max_dynamodb_calls': 1, 'max_seconds': 10,
        'max_reported_units': 10, 'spacing_seconds': 0}, time.monotonic())
    proxy.get_item(TableName='test', Key={'pk': {'S': 'SESSION#fake'}})
    assert records[0]['total_units'] == 2
    try:
        proxy.get_item(TableName='test', Key={'pk': {'S': 'SESSION#fake'}})
    except RuntimeError:
        pass
    else:
        raise AssertionError('Call ceiling not enforced')
    print(json.dumps({'self_test': 'passed', 'aws_calls': 0, 'capacity_values': 'fake fixture only; no AWS measurements'}))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--execute', action='store_true')
    parser.add_argument('--approval', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.execute:
        print(json.dumps({'mode': 'plan-only', 'aws_calls': 0, 'requires': 'explicit owner approval, private approval JSON, approved table data identity; see docs/hackathon/live-benchmark-procedure.md'}))
        return
    if not args.approval or not args.output:
        parser.error('Live execution requires --approval and --output')
    require(not args.approval.resolve().is_relative_to(ROOT), 'Keep private approval outside the repository')
    require(not args.output.resolve().is_relative_to(ROOT), 'Keep live raw output outside the repository')
    approval = json.loads(args.approval.read_text(encoding='utf-8'))
    require(approval['approved'] is True and approval['region'] == 'ap-south-1', 'Explicit regional approval required')
    require(approval['table'] == 'drystock-demo-sessions', 'Only the existing session table is allowed')
    require(approval['project_plan_and_spend_confirmed'] is True, 'Owner must confirm plan/spend status')
    require(approval['data_access_identity_approved'] is True, 'Data-access identity approval required')
    require(datetime.now(timezone.utc) < datetime.fromisoformat(approval['expires_utc']), 'Approval expired')
    require(0 < (datetime.now(timezone.utc)-datetime.fromisoformat(approval['configuration_verified_utc'])).total_seconds() < 3600,
            'Configuration evidence must be less than one hour old')
    require(approval['billing_mode_verified'] == 'PROVISIONED' and approval['approved_max_usd'] > 0, 'Billing/cost approval required')
    require(approval['profile'] != 'ridewatch', 'Unrelated profile is prohibited')
    limits = approval['limits']
    require(1 <= limits['repeats_per_version'] <= 2, 'At most two workflows per version')
    require(1 <= limits['max_dynamodb_calls'] <= 400 and 0 < limits['max_seconds'] <= 900, 'Call/time limits exceeded')
    require(0 < limits['max_reported_units'] <= 6000 and limits['spacing_seconds'] >= 2, 'Unit/rate limits exceeded')
    from app import dynamo
    expected = json.loads((ROOT/'docs/hackathon/evidence/implementation-candidate/persistence-benchmark.json').read_text())
    require(hashlib.sha256(Path(dynamo.__file__).read_bytes()).hexdigest() == expected['candidate_sha256'], 'Candidate source changed')
    original = ROOT/'docs/hackathon/evidence/implementation-baseline/dynamo.py'
    require(hashlib.sha256(original.read_bytes()).hexdigest() == expected['baseline_sha256'], 'Baseline source changed')
    fixture_path = ROOT/'docs/hackathon/evidence/implementation-baseline/benchmark-fixtures.json'
    require(hashlib.sha256(fixture_path.read_bytes()).hexdigest() == expected['fixtures_sha256'], 'Fixtures changed')
    fixture = json.loads(fixture_path.read_text())['sample']
    spec = importlib.util.spec_from_file_location('app._approved_original', original)
    baseline = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(baseline)
    for name in ('SessionExpired', 'RevisionConflict', 'QuotaExceeded'):
        setattr(baseline, name, getattr(dynamo, name))  # Preserve original handler exception identity.
    import boto3
    from botocore.config import Config
    session = boto3.Session(profile_name=approval['profile'], region_name=approval['region'])
    config = Config(retries={'total_max_attempts': 1, 'mode': 'standard'}, connect_timeout=5, read_timeout=15)
    identity = session.client('sts', config=config).get_caller_identity()
    require(identity['Account'] == approval['expected_project_id'], 'Wrong AWS project')
    require(':assumed-role/'+approval['expected_role_name']+'/' in identity['Arn'], 'Wrong approved role')
    records, workflows = [], []
    result = {'evidence_class': 'LIVE direct-adapter DynamoDB server-reported capacity; not Lambda/API latency',
        'started_utc': datetime.now(timezone.utc).isoformat(), 'source_commit': subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'actual_server_capacity': True, 'records': records, 'workflows': workflows, 'complete': False}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    client = CapacityClient(session.client('dynamodb', config=config), approval['table'], records, limits, time.monotonic())
    try:
        for repeat in range(limits['repeats_per_version']):
            pair = []
            for version, module in [('baseline', baseline), ('candidate', dynamo)]:
                start = len(records)
                digest = workflow(module, client, approval['table'], fixture)
                measured = records[start:]
                workflows.append({'repeat': repeat, 'version': version, 'successful': True,
                    'response_digest_normalized': digest, 'reported_units': sum(row['total_units'] for row in measured),
                    'actual_read_units': sum(row['actual_read_units'] for row in measured),
                    'actual_write_units': sum(row['actual_write_units'] for row in measured),
                    'operation_calls': len(measured), 'operation_offset': start, 'validated_generations': 2})
                pair.append(digest)
            require(pair[0] == pair[1], 'Functional response mismatch')
        result['complete'] = True
    except Exception as error:
        result['stopped_error_type'] = type(error).__name__
        raise
    finally:
        args.output.write_text(json.dumps(result, indent=2), encoding='utf-8')


def entry():
    try:
        main()
        return 0
    except Exception as error:
        print(json.dumps({'status': 'stopped', 'error_type': type(error).__name__,
            'error_code': getattr(error, 'response', {}).get('Error', {}).get('Code'),
            'details': 'Message redacted; inspect private partial output. No automatic replay.'}), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(entry())
