"""Fresh interpreters catch eager/indirect solver imports hidden by test collection."""
import json
import os
from pathlib import Path
import subprocess
import sys
import textwrap

import pytest


BLOCK_SOLVER = '''
import importlib.abc
import sys
class BlockSolver(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname == 'ortools' or fullname.startswith('ortools.'):
            raise ModuleNotFoundError('Solver deliberately unavailable in noncompute test')
sys.meta_path.insert(0, BlockSolver())
'''


def isolated(code, *args, block_solver=True, env=None):
    environment = {**os.environ, 'PYTHONPATH': os.pathsep.join(sys.path),
                   'AWS_EC2_METADATA_DISABLED': 'true', **(env or {})}
    result = subprocess.run([sys.executable, '-c',
                             (BLOCK_SOLVER if block_solver else '') + textwrap.dedent(code),
                             *map(str, args)], capture_output=True, text=True,
                            env=environment, timeout=60)
    assert result.returncode == 0, result.stdout + result.stderr
    return json.loads(result.stdout)


def test_health_imports_and_annotations_do_not_require_ortools(tmp_path):
    result = isolated('''
        import json, typing
        from app import cloud_handler, lambda_handler
        from app.engine import execute, ComputeRequest
        from app.optimizer import optimize
        from app.main import app
        from fastapi.testclient import TestClient
        typing.get_type_hints(optimize)
        typing.get_type_hints(execute)
        response = cloud_handler.handler({'rawPath':'/api/health',
            'requestContext':{'http':{'method':'GET'}}}, None)
        assert response['statusCode'] == 200
        assert cloud_handler._store is None
        assert TestClient(app).get('/api/health').status_code == 200
        assert lambda_handler.handler({}, None)['statusCode'] == 422
        assert not any(n == 'ortools' or n.startswith('ortools.') for n in sys.modules)
        print(json.dumps({'health':200, 'annotations_resolved':True}))
    ''', env={'DRYSTOCK_DB': str(tmp_path / 'lazy.sqlite3')})
    assert result == {'health': 200, 'annotations_resolved': True}


@pytest.mark.parametrize('schema', [1, 2], ids=['legacy', 'split'])
def test_noncompute_persistence_and_validation_without_solver(schema):
    pytest.importorskip('moto')
    fixture = Path(__file__).resolve().parents[2] / 'docs/hackathon/evidence/implementation-baseline/benchmark-fixtures.json'
    result = isolated('''
        import copy, json
        from types import SimpleNamespace
        import boto3
        from moto import mock_aws
        from app import cloud_handler as h
        from app.dynamo import DynamoStore
        from app.engine import ComputeResult, verify_result, InvalidResult
        from app.models import Scenario
        from app.scenarios import sample
        schema = int(sys.argv[1])
        with open(sys.argv[2]) as source:
            result = ComputeResult.model_validate(json.load(source)['sample']['first'])
        verify_result(sample(), result)
        invalid = result.model_copy(deep=True)
        invalid.plan.planned_saved_inr += 1
        try:
            verify_result(sample(), invalid)
        except InvalidResult:
            pass
        else:
            raise AssertionError('Independent validation accepted tampering')
        with mock_aws():
            client = boto3.client('dynamodb', region_name='ap-south-1')
            client.create_table(TableName='lazy-test',
                AttributeDefinitions=[{'AttributeName':k,'AttributeType':'S'} for k in ('pk','sk')],
                KeySchema=[{'AttributeName':'pk','KeyType':'HASH'},{'AttributeName':'sk','KeyType':'RANGE'}],
                ProvisionedThroughput={'ReadCapacityUnits':5,'WriteCapacityUnits':5})
            store = DynamoStore(client, 'lazy-test', new_session_schema=schema)
            h._store = store
            token = store.create_session()['token']
            other = store.create_session()['token']
            def call(path, body=None, method='GET'):
                response = h.handler({'rawPath':path,'requestContext':{'http':{'method':method}},
                    'headers':{'authorization':'Bearer '+token},'body':json.dumps(body or {})}, None)
                assert response['statusCode'] == 200, response
                return json.loads(response['body'])
            assert call('/api/state')['latest'] is None
            assert call('/api/plans') == []
            state = store.save_plan(store.load(token), 0, result)
            assert call('/api/state') == state
            assert call('/api/plans') == [state['latest']]
            pid = state['latest']['id']
            approved = call('/api/plans/'+pid+'/approve', {'revision':0}, 'POST')
            assert approved['latest']['state'] == 'approved'
            lot = min(state['latest']['plan']['tasks'], key=lambda t:t['end'])['lot_id']
            complete = call('/api/plans/'+pid+'/tasks/'+lot+'/complete', {'revision':0}, 'POST')
            assert complete['revision'] == 1
            assert call('/api/state') == complete
            assert call('/api/plans') == [complete['latest']]
            assert store.load(other)['state']['latest'] is None
            assert not any(n == 'ortools' or n.startswith('ortools.') for n in sys.modules)
        print(json.dumps({'schema':schema,'workflow_valid':True,'solver_imported':False}))
    ''', schema, fixture)
    assert result == {'schema': schema, 'workflow_valid': True, 'solver_imported': False}


def test_first_compute_loads_solver_preserves_determinism_and_validation():
    result = isolated('''
        import json, sys
        from app.engine import ComputeRequest, execute, verify_result
        from app.scenarios import sample
        assert 'ortools' not in sys.modules
        scenario = sample()
        first = execute(ComputeRequest(scenario=scenario), backend='aws')
        assert 'ortools.sat.python.cp_model' in sys.modules
        second = execute(ComputeRequest(scenario=scenario), backend='aws')
        for result in (first, second):
            verify_result(scenario, result)
            assert result.plan.solver_status == 'OPTIMAL'
            assert result.plan.planned_saved_inr == 35809
            for plan in [result.plan, *result.comparisons]:
                assert plan.validation.valid
                plan.solve_seconds = 0
        assert first.model_dump() == second.model_dump()
        print(json.dumps({'deterministic':True,'independently_valid':True}))
    ''', block_solver=False)
    assert result == {'deterministic': True, 'independently_valid': True}
