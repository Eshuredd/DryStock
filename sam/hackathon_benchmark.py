"""Matched local persistence replay. No live AWS calls or capacity measurements.

Uses the frozen pre-change store and the candidate with identical validated
fixtures, HTTP-shaped commands, quotas, and a fixed clock. Moto owns every client.
Capacity probes are excluded from operation/unit accounting; latency is measured
in separate, uninstrumented runs. Neither is evidence of AWS latency/capacity.
"""
import argparse
import hashlib
import importlib.util
import json
import platform
import re
import statistics
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'backend'), str(ROOT / 'backend/tests')]
from moto import mock_aws
import boto3
import moto
from app import cloud_handler, dynamo
from app.engine import ComputeRequest, ComputeResult, execute, verify_result, scenario_hash
from app.models import Scenario
from app.scenarios import sample
from app.workflow import completed_scenario, disrupted_scenario
from test_cloud import call
from dynamo_capacity_model import CapacityMeter, item_bytes

EVIDENCE = ROOT / 'docs/hackathon/evidence'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fixtures(path):
    if path.exists():
        return json.loads(path.read_text(encoding='utf-8'))
    initial = sample()
    small = initial.model_copy(deep=True)
    small.lots = small.lots[:1]
    for resource in small.tarps + small.storage:
        resource.categories = [small.lots[0].category]
    maximum = initial.model_copy(deep=True)
    maximum.lots = [initial.lots[i % len(initial.lots)].model_copy(update={'id': f'M{i:02d}'}, deep=True) for i in range(30)]
    maximum.workers += [initial.workers[0].model_copy(update={'id': f'W{i}'}, deep=True) for i in range(4, 7)]
    maximum.forklifts += [initial.forklifts[0].model_copy(update={'id': f'F{i}'}, deep=True) for i in range(2, 4)]
    maximum.tarps += [initial.tarps[0].model_copy(update={'id': f'T{i}'}, deep=True) for i in range(4, 7)]
    maximum.storage += [initial.storage[0].model_copy(update={'id': f'S{i}'}, deep=True) for i in range(3, 7)]
    # Exercise every cardinality bound without turning a storage benchmark into
    # a solver stress test: two exposed lots, remaining lots already protected.
    for lot in maximum.lots[2:]:
        lot.protection_status = 'already_protected'
    scenarios = {'sample': initial, 'small-custom': small, 'maximum-cardinality': maximum,
                 'disrupted': disrupted_scenario(initial, deadline=35, now_minute=12, forklift_enabled=False, disabled_workers=[])}
    output = {}
    for name, scenario in scenarios.items():
        first = execute(ComputeRequest(scenario=scenario, solver_seconds=5), backend='aws')
        lot = min(first.plan.tasks, key=lambda task: task.end).lot_id
        completed = completed_scenario(scenario, first.plan, lot)
        changed = disrupted_scenario(completed, deadline=scenario.deadline,
            now_minute=completed.now_minute, forklift_enabled=False, disabled_workers=[])
        second = execute(ComputeRequest(scenario=changed, solver_seconds=5), backend='aws')
        output[name] = {'scenario': scenario.model_dump(), 'first': first.model_dump(),
                        'second': second.model_dump(), 'lot': lot}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(output, indent=2), encoding='utf-8')
    return output


def replay(module, fixture, padding, instrument):
    scenario = Scenario.model_validate(fixture['scenario'])
    results = [ComputeResult.model_validate(fixture[key]) for key in ('first', 'second')]
    for result in results:
        if padding:
            result.runtime['synthetic_local_size_fixture'] = 'x' * padding
    with mock_aws(), patch.dict('os.environ', {'DRYSTOCK_ORIGIN': 'https://example.cloudfront.net'}):
        client = boto3.client('dynamodb', region_name='ap-south-1')
        table = 'local-persistence-benchmark'
        client.create_table(TableName=table,
            AttributeDefinitions=[{'AttributeName': key, 'AttributeType': 'S'} for key in ('pk', 'sk')],
            KeySchema=[{'AttributeName': 'pk', 'KeyType': 'HASH'}, {'AttributeName': 'sk', 'KeyType': 'RANGE'}],
            BillingMode='PROVISIONED', ProvisionedThroughput={'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5})
        meter = CapacityMeter(client) if instrument else None
        store = module.DynamoStore(meter or client, table, clock=lambda: 100000)
        requests, responses, validations = [], [], []
        def request(label, path, token='', body=None, method='POST'):
            if meter:
                meter.label = label
            start = len(meter.records) if meter else 0
            started = time.perf_counter_ns()
            status, state = call(path, token, body, method)
            elapsed = (time.perf_counter_ns() - started) / 1_000_000
            operations = meter.records[start:] if meter else []
            requests.append({'label': label, 'status': status, 'elapsed_ms': elapsed,
                'modeled_wu': sum(r['wcu'] for r in operations), 'modeled_ru': sum(r['rcu'] for r in operations),
                'api_calls': len({r['call_id'] for r in operations}), 'operations': operations})
            assert status in (200, 201), (label, status)
            if label != 'create':
                canonical = re.sub(r'\b[a-f0-9]{12}\b', 'PLAN_ID', json.dumps(state, sort_keys=True))
                responses.append({'label': label, 'sha256': hashlib.sha256(canonical.encode()).hexdigest()})
            return state
        def refresh(token, label):
            state = request(label + ':state', '/api/state', token, method='GET')
            history = request(label + ':history', '/api/plans', token, method='GET')
            assert (not state['latest']) or history[0] == state['latest']
            return state
        with patch.object(cloud_handler, '_store', store), patch.object(cloud_handler, 'execute',
                side_effect=lambda *args, **kw: results[len(validations)].model_copy(deep=True)):
            token = request('create', '/api/sessions')['token']
            request('scenario', '/api/scenario', token, {'revision': 0, 'scenario': scenario.model_dump()})
            refresh(token, 'initial')
            state = request('generate', '/api/plans', token, {'revision': 1})
            verify_result(scenario, results[0])
            validations.append(True)
            assert state['latest']['plan'] == results[0].plan.model_dump()
            pid = state['latest']['id']
            refresh(token, 'generated')
            request('approve', f'/api/plans/{pid}/approve', token, {'revision': 1})
            refresh(token, 'approved')
            state = request('complete', f'/api/plans/{pid}/tasks/{fixture["lot"]}/complete', token, {'revision': 1})
            refresh(token, 'completed')
            request('disrupt', '/api/disruptions', token, {'revision': 2, 'deadline': scenario.deadline,
                'now_minute': state['scenario']['now_minute'], 'forklift_enabled': False})
            state = refresh(token, 'disrupted')
            request('regenerate', '/api/plans', token, {'revision': 3})
            verify_result(Scenario.model_validate(state['scenario']), results[1])
            validations.append(True)
            refresh(token, 'regenerated')
            request('reset', '/api/reset', token, {'revision': 3})
            state = refresh(token, 'reset')
            assert state['latest'] is None and state['revision'] == 4
            assert len(store.history(store.load(token, charge=False))) == 2
        # Out-of-band probes do not count toward the measured workflow.
        items = client.query(TableName=table, KeyConditionExpression='pk = :pk',
            ExpressionAttributeValues={':pk': {'S': module.session_key(token)}})['Items']
        sizes = [{'type': row['sk']['S'].split('#')[0], 'bytes': item_bytes(row)} for row in items]
        return {'requests': requests, 'response_digests': responses, 'final_item_sizes': sizes,
                'successful_workflows': 1, 'independently_validated_results': len(validations),
                'scenario_sha256': scenario_hash(scenario)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--repeats', type=int, default=5)
    parser.add_argument('--output', type=Path, default=EVIDENCE / 'implementation-candidate/persistence-benchmark.json')
    parser.add_argument('--fixtures', type=Path, default=EVIDENCE / 'implementation-baseline/benchmark-fixtures.json')
    args = parser.parse_args()
    if not 1 <= args.repeats <= 20:
        parser.error('Use 1..20 bounded local timing repeats')
    baseline_path = EVIDENCE / 'implementation-baseline/dynamo.py'
    spec = importlib.util.spec_from_file_location('app._frozen_dynamo', baseline_path)
    baseline = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(baseline)
    source_fixtures = fixtures(args.fixtures)
    workloads = [(name, 0) for name in source_fixtures] + [('sample', size) for size in (65536, 131072)]
    output = {'evidence_class': 'local Moto execution; all capacity modeled, never AWS consumed capacity',
        'captured_utc': datetime.now(timezone.utc).isoformat(), 'python': platform.python_version(),
        'moto': moto.__version__, 'boto3': boto3.__version__, 'repeats': args.repeats,
        'baseline_sha256': digest(baseline_path), 'candidate_sha256': digest(Path(dynamo.__file__)),
        'fixtures_sha256': digest(args.fixtures), 'rows': [],
        'timing_scope': 'Uninstrumented Python handler + Moto + validation/hydration, precomputed real solver outputs; no Lambda/network/cold-start/solver timing. No p95 claim.',
        'capacity_scope': 'Successful calls only. 1KiB writes, 2x transactional writes, 4KiB strong reads, 2x transactional condition reads; numeric bytes approximate; excludes instrumentation probes. No indexes.'}
    for name, padding in workloads:
        matched = {}
        for version, module in [('baseline', baseline), ('candidate', dynamo)]:
            measured = replay(module, source_fixtures[name], padding, True)
            timings = [replay(module, source_fixtures[name], padding, False) for _ in range(args.repeats)]
            measured['local_latency_samples'] = [[{'label': r['label'], 'ms': r['elapsed_ms']} for r in t['requests']] for t in timings]
            measured['modeled_wu'] = sum(r['modeled_wu'] for r in measured['requests'])
            measured['modeled_ru'] = sum(r['modeled_ru'] for r in measured['requests'])
            measured['api_calls'] = sum(r['api_calls'] for r in measured['requests'])
            measured['local_workflow_median_ms'] = statistics.median(sum(r['ms'] for r in t) for t in measured['local_latency_samples'])
            measured['local_request_count'] = len(measured['requests']) * (args.repeats + 1)
            measured['unexpected_errors'] = 0  # Every offered response was asserted successful above.
            matched[version] = measured
        assert matched['baseline']['response_digests'] == matched['candidate']['response_digests'], name
        output['rows'].append({'scenario': name, 'synthetic_padding_bytes': padding, **matched, 'identical_api_responses': True})
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(output, indent=2), encoding='utf-8')
        print(json.dumps({'scenario': name, 'padding': padding, **{v: {k: matched[v][k] for k in ('modeled_wu', 'modeled_ru', 'api_calls', 'local_workflow_median_ms')} for v in matched}}))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
