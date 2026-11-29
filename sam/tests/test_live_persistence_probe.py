"""Local harness checks. Capacity values below are fake test fixtures, not AWS."""
import importlib.util
import json
import time
from pathlib import Path
from unittest.mock import Mock

import pytest
from sam.live_persistence_probe import CapacityClient, require, workflow


def proxy(client=None, **overrides):
    limits = dict(max_dynamodb_calls=1000, max_seconds=100, max_reported_units=10000, spacing_seconds=0)
    limits.update(overrides)
    return CapacityClient(client or Mock(), 'test', [], limits, time.monotonic())


def test_total_capacity_and_separate_read_write_units():
    fake = Mock()
    fake.get_item.return_value = {'ConsumedCapacity': {'CapacityUnits': 2}}
    fake.transact_write_items.return_value = {'ConsumedCapacity': [{'CapacityUnits': 6, 'ReadCapacityUnits': 0, 'WriteCapacityUnits': 6}]}
    client = proxy(fake)
    client.get_item(TableName='test', Key={'pk': {'S': 'SESSION#fake'}})
    client.transact_write_items(TransactItems=[{'Put': {'TableName': 'test', 'Item': {'pk': {'S': 'SESSION#fake'}}}}])
    assert fake.get_item.call_args.kwargs['ReturnConsumedCapacity'] == 'TOTAL'
    assert fake.transact_write_items.call_args.kwargs['ReturnConsumedCapacity'] == 'TOTAL'
    assert [(r['actual_read_units'], r['actual_write_units']) for r in client.records] == [(2, 0), (0, 6)]


@pytest.mark.parametrize('change', [{'TableName': 'other'}, {'Key': {'pk': {'S': 'unrelated'}}}])
def test_wrong_target_is_rejected_before_sdk_call(change):
    client = proxy()
    with pytest.raises(RuntimeError):
        client.get_item(**(dict(TableName='test', Key={'pk': {'S': 'SESSION#fake'}}) | change))
    assert not client.client.get_item.called


def test_failed_and_unreported_capacity_are_not_zero():
    fake = Mock()
    fake.get_item.side_effect = RuntimeError('fake transport failure')
    client = proxy(fake)
    with pytest.raises(RuntimeError):
        client.get_item(TableName='test', Key={'pk': {'S': 'SESSION#fake'}})
    assert client.records[0]['total_units'] is None
    fake.get_item.side_effect = None
    fake.get_item.return_value = {}
    with pytest.raises(RuntimeError, match='did not report'):
        client.get_item(TableName='test', Key={'pk': {'S': 'SESSION#fake'}})
    assert client.records[-1]['total_units'] is None


def test_call_budget_and_explicit_require_cannot_be_optimized_away():
    client = proxy(max_dynamodb_calls=0)
    with pytest.raises(RuntimeError):
        client.get_item(TableName='test', Key={'pk': {'S': 'SESSION#fake'}})
    assert not client.client.get_item.called
    with pytest.raises(RuntimeError):
        require(False, 'approval missing')


def test_default_mode_never_creates_aws_session(monkeypatch, capsys):
    import boto3
    from sam import live_persistence_probe as probe
    session = Mock(side_effect=AssertionError('No AWS client allowed'))
    monkeypatch.setattr(boto3, 'Session', session)
    monkeypatch.setattr('sys.argv', ['probe'])
    probe.main()
    assert json.loads(capsys.readouterr().out)['aws_calls'] == 0
    session.assert_not_called()


def test_execute_without_approval_stops_before_authentication(monkeypatch):
    import boto3
    from sam import live_persistence_probe as probe
    session = Mock(side_effect=AssertionError('No AWS client allowed'))
    monkeypatch.setattr(boto3, 'Session', session)
    monkeypatch.setattr('sys.argv', ['probe', '--execute'])
    with pytest.raises(SystemExit) as error:
        probe.main()
    assert error.value.code == 2
    session.assert_not_called()


def test_both_frozen_workflows_match_with_capacity_wrapper_locally():
    from moto import mock_aws
    import boto3
    from app import dynamo
    root = Path(__file__).resolve().parents[2]
    fixture = json.loads((root/'docs/hackathon/evidence/implementation-baseline/benchmark-fixtures.json').read_text())['sample']
    spec = importlib.util.spec_from_file_location('app._probe_test_original', root/'docs/hackathon/evidence/implementation-baseline/dynamo.py')
    baseline = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(baseline)
    with mock_aws():
        native = boto3.client('dynamodb', region_name='ap-south-1')
        native.create_table(TableName='test', AttributeDefinitions=[{'AttributeName': x, 'AttributeType': 'S'} for x in ('pk', 'sk')],
            KeySchema=[{'AttributeName': 'pk', 'KeyType': 'HASH'}, {'AttributeName': 'sk', 'KeyType': 'RANGE'}],
            ProvisionedThroughput={'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5})
        class FakeCapacity:
            def __getattr__(self, name):
                def call(**kwargs):
                    result = getattr(native, name)(**kwargs)
                    result['ConsumedCapacity'] = {'CapacityUnits': 1}  # Intentional fake fixture.
                    return result
                return call
        client = proxy(FakeCapacity())
        assert workflow(baseline, client, 'test', fixture) == workflow(dynamo, client, 'test', fixture)
