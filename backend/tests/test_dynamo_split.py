"""Persistence invariants against Moto; not a distributed AWS concurrency test."""
import copy
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import pytest
pytest.importorskip('moto')
from botocore.exceptions import ClientError
from test_cloud import cloud, call, session
from app.dynamo import DynamoStore, QuotaExceeded, RevisionConflict, SessionExpired, session_key
from app.engine import ComputeRequest, execute
from app.models import Scenario
from app.scenarios import sample
from dynamo_capacity_model import CapacityMeter, item_bytes


@pytest.fixture(scope='module')
def result():
    return execute(ComputeRequest(scenario=sample()), backend='aws')


def generate(store, token, result):
    return store.save_plan(store.load(token), 0, result.model_copy(deep=True))


def rows(store, token):
    return store.client.query(TableName=store.table, ConsistentRead=True,
        KeyConditionExpression='pk = :pk', ExpressionAttributeValues={':pk': {'S': session_key(token)}})['Items']


def concurrent_pair(store, actions):
    # Moto is not a distributed transaction engine. Serialize the mock's atomic
    # operation, as DynamoDB does, while both callers hold the same stale version.
    gate, atomic = threading.Barrier(2), threading.Lock()
    original = store.client.transact_write_items
    def transaction(**kwargs):
        with atomic:
            return original(**kwargs)
    def run(action):
        gate.wait(timeout=5)
        try:
            return ('success', action())
        except (RevisionConflict, QuotaExceeded) as error:
            return (type(error).__name__, None)
    with patch.object(store.client, 'transact_write_items', transaction), ThreadPoolExecutor(2) as pool:
        futures = [pool.submit(run, action) for action in actions]
        return [future.result(timeout=10) for future in futures]


@pytest.mark.parametrize('transition', ['approve', 'complete', 'reset', 'disrupt', 'generate'])
def test_same_version_concurrent_commands_have_one_atomic_winner(cloud, result, transition):
    store, _ = cloud
    token = session()
    state = generate(store, token, result)
    pid = state['latest']['id']
    if transition == 'complete':
        store.approve(store.load(token), pid, 0)
    a, b = store.load(token), store.load(token)
    lot = min(state['latest']['plan']['tasks'], key=lambda t: t['end'])['lot_id']
    def command(loaded):
        if transition == 'approve':
            return store.approve(loaded, pid, 0)
        if transition == 'complete':
            return store.complete(loaded, pid, lot, 0)
        if transition == 'reset':
            return store.reset(loaded, 0)
        if transition == 'disrupt':
            return store.disrupt(loaded, 0, deadline=35, now_minute=0, forklift_enabled=False, disabled_workers=[])
        return store.save_plan(loaded, 0, result.model_copy(deep=True))
    outcomes = concurrent_pair(store, [lambda: command(a), lambda: command(b)])
    assert sorted(status for status, _ in outcomes) == ['RevisionConflict', 'success']
    winner = next(state for status, state in outcomes if status == 'success')
    current = store.load(token)['state']
    assert current == winner
    assert len(current['events']) == len(a['state']['events']) + 1
    history = store.history(store.load(token))
    assert len(history) == (2 if transition == 'generate' else 1)
    assert sum(row['sk']['S'].startswith('RESULT#') for row in rows(store, token)) == (
        (2 if transition == 'generate' else 1) if store.new_session_schema == 2 else 0)


def test_generation_vs_reset_does_not_publish_losing_history(cloud, result):
    store, _ = cloud
    token = session()
    a, b = store.load(token), store.load(token)
    outcomes = concurrent_pair(store, [lambda: store.save_plan(a, 0, result.model_copy(deep=True)),
                                        lambda: store.reset(b, 0)])
    assert sorted(status for status, _ in outcomes) == ['RevisionConflict', 'success']
    state = store.load(token)['state']
    assert len(store.history(store.load(token))) == (1 if state['latest'] else 0)
    assert len(state['events']) == 1


def test_lease_expiry_owner_and_publish_fence(cloud, result):
    store, clock = cloud
    token = session()
    old = store.load(token)
    store.compute_lease(old)
    old_owner = old['lease_owner']
    with pytest.raises(QuotaExceeded):
        store.compute_lease(old)
    assert old['lease_owner'] == old_owner
    clock[0] += 35
    new = store.load(token)
    store.compute_lease(new)
    store.release_lease(old)
    control = store.client.get_item(TableName=store.table, Key=store.control_key(new))['Item']
    assert control['leaseOwner']['S'] == new['lease_owner']
    with pytest.raises(RevisionConflict):
        store.save_plan(old, 0, result.model_copy(deep=True))
    assert store.history(store.load(token)) == []
    state = store.save_plan(new, 0, result.model_copy(deep=True))
    assert state['latest']['state'] == 'draft'
    store.release_lease(new)
    assert 'leaseUntil' not in store.client.get_item(TableName=store.table, Key=store.control_key(new))['Item']


def test_global_quota_rejection_releases_only_owned_lease(cloud, monkeypatch):
    store, _ = cloud
    token = session()
    loaded = store.load(token)
    def reject(*args):
        raise QuotaExceeded('Test shared quota')
    monkeypatch.setattr(store, 'global_quota', reject)
    with pytest.raises(QuotaExceeded):
        store.compute_lease(loaded)
    control = store.client.get_item(TableName=store.table, Key=store.control_key(loaded))['Item']
    assert int(control['computes']['N']) == 1  # Failed admission is still charged.
    assert 'leaseUntil' not in control and 'leaseOwner' not in control


def test_quota_not_replenished_by_reset_or_replacement(cloud):
    store, _ = cloud
    token = session()
    loaded = store.load(token)
    store.compute_lease(loaded)
    store.release_lease(loaded)
    store.reset(store.load(token), 0)
    store.replace_scenario(store.load(token), 1, sample())
    current = store.load(token)
    control = store.client.get_item(TableName=store.table, Key=store.control_key(current))['Item']
    assert int(control['requests']['N']) == 4 and int(control['computes']['N']) == 1
    store.client.update_item(TableName=store.table, Key=store.control_key(current),
        UpdateExpression='SET computes = :n', ExpressionAttributeValues={':n': {'N': '20'}})
    with pytest.raises(QuotaExceeded):
        store.compute_lease(current)


def test_final_request_admission_is_conditional(cloud):
    store, _ = cloud
    token = session()
    loaded = store.load(token)
    store.client.update_item(TableName=store.table, Key=store.control_key(loaded),
        UpdateExpression='SET requests = :n', ExpressionAttributeValues={':n': {'N': '299'}})
    # Serialize the mock's conditional UpdateItem, not application reads.
    gate, atomic = threading.Barrier(2), threading.Lock()
    original = store.client.update_item
    def update(**kwargs):
        with atomic:
            return original(**kwargs)
    def request():
        gate.wait(timeout=5)
        return call('/api/state', token, method='GET')[0]
    with patch.object(store.client, 'update_item', update), ThreadPoolExecutor(2) as pool:
        futures = [pool.submit(request) for _ in range(2)]
        assert sorted(f.result(timeout=10) for f in futures) == [200, 429]


def test_lost_commit_acknowledgment_reconciles_without_replay(cloud, result, monkeypatch):
    store, _ = cloud
    token = session()
    state = generate(store, token, result)
    pid = state['latest']['id']
    original = store.client.transact_write_items
    def lost_ack(**kwargs):
        original(**kwargs)
        raise ClientError({'Error': {'Code': 'InternalServerError'}}, 'TransactWriteItems')
    monkeypatch.setattr(store.client, 'transact_write_items', lost_ack)
    assert call(f'/api/plans/{pid}/approve', token, {'revision': 0})[0] == 503
    assert call('/api/state', token, method='GET')[1]['latest']['state'] == 'approved'
    assert store.history(store.load(token))[0]['state'] == 'approved'
    assert call(f'/api/plans/{pid}/approve', token, {'revision': 0})[0] == 409


def test_new_reader_preserves_legacy_sessions_and_creation_flag(cloud, result):
    store, _ = cloud
    legacy = DynamoStore(store.client, store.table, store.clock, new_session_schema=1)
    token = legacy.create_session()['token']
    expected = generate(legacy, token, result)
    upgraded = DynamoStore(store.client, store.table, store.clock, new_session_schema=2)
    assert upgraded.load(token)['state'] == expected
    upgraded.approve(upgraded.load(token), expected['latest']['id'], 0)
    assert legacy.load(token)['state']['latest']['state'] == 'approved'
    assert all(row['sk']['S'] != 'META' for row in rows(store, token))
    split_token = upgraded.create_session()['token']
    assert legacy.load(split_token)['schema'] == 2  # Compatibility image with v1 creation reads v2.


def split_only(store):
    if store.new_session_schema != 2:
        pytest.skip('Split-schema structural invariant')


def test_split_initialization_is_atomic(cloud, monkeypatch):
    store, _ = cloud
    split_only(store)
    def fail(**kwargs):
        raise ClientError({'Error': {'Code': 'InternalServerError'}}, 'TransactWriteItems')
    monkeypatch.setattr(store.client, 'transact_write_items', fail)
    with pytest.raises(ClientError):
        store.create_session()
    assert all(not row['pk']['S'].startswith('SESSION#') for row in store.client.scan(TableName=store.table)['Items'])


@pytest.mark.parametrize('charge', [True, False])
def test_missing_control_fails_closed_without_upsert(cloud, charge):
    store, _ = cloud
    split_only(store)
    token = session()
    loaded = store.load(token)
    store.client.delete_item(TableName=store.table, Key=store.control_key(loaded))
    with pytest.raises(SessionExpired):
        store.load(token, charge=charge)
    assert 'Item' not in store.client.get_item(TableName=store.table, Key=store.control_key(loaded))
    with pytest.raises(RevisionConflict):
        store.reset(loaded, 0)
    assert json.loads(rows(store, token)[0]['data']['S'])['revision'] == 0


def test_immutable_result_never_rewritten_on_lifecycle_changes(cloud, result):
    store, _ = cloud
    split_only(store)
    token = session()
    state = generate(store, token, result)
    loaded = store.load(token)
    key = store.key(loaded['pk'], loaded['result_key'])
    before = store.client.get_item(TableName=store.table, Key=key)['Item']
    meter = CapacityMeter(store.client)
    store.client = meter
    pid = state['latest']['id']
    store.approve(store.load(token), pid, 0)
    lot = min(state['latest']['plan']['tasks'], key=lambda t: t['end'])['lot_id']
    completed = store.complete(store.load(token), pid, lot, 0)
    assert completed['latest']['scenario'] == sample().model_dump()
    assert completed['scenario'] != completed['latest']['scenario']
    store.disrupt(store.load(token), 1, deadline=60, now_minute=completed['scenario']['now_minute'],
                  forklift_enabled=False, disabled_workers=[])
    store.reset(store.load(token), 2)
    history = store.history(store.load(token))
    assert history[0]['state'] == 'superseded' and history[0]['revision'] == 1
    assert store.client.get_item(TableName=store.table, Key=key)['Item'] == before
    for record in meter.records:
        if record['wcu']:
            assert all(size < item_bytes(before) for size in record['item_bytes'])


def test_hydration_is_one_coherent_snapshot_during_concurrent_reset(cloud, result, monkeypatch):
    store, _ = cloud
    split_only(store)
    token = session()
    expected = generate(store, token, result)
    loaded = store.load(token)
    original = store.client.get_item
    fired = False
    def interleave(**kwargs):
        nonlocal fired
        if kwargs['Key']['sk']['S'].startswith('RESULT#') and not fired:
            fired = True
            store.reset(loaded, 0)
        return original(**kwargs)
    monkeypatch.setattr(store.client, 'get_item', interleave)
    assert store.load(token)['state'] == expected
    assert store.load(token)['state']['latest'] is None


def test_missing_result_is_unavailable_and_cannot_approve(cloud, result):
    store, _ = cloud
    split_only(store)
    token = session()
    state = generate(store, token, result)
    loaded = store.load(token)
    store.client.delete_item(TableName=store.table, Key=store.key(loaded['pk'], loaded['result_key']))
    assert call('/api/state', token, method='GET')[0] == 503
    assert call(f"/api/plans/{state['latest']['id']}/approve", token, {'revision': 0})[0] == 503


@pytest.mark.parametrize('padding', [0, 8192, 65536, 200000])
def test_increasing_payload_keeps_controls_small_and_results_valid(cloud, result, padding):
    store, _ = cloud
    split_only(store)
    token = session()
    expanded = result.model_copy(deep=True)
    expanded.runtime['local_size_fixture'] = 'x' * padding
    state = generate(store, token, expanded)
    loaded = store.load(token)
    assert loaded['state'] == state and state['latest']['plan']['validation']['valid']
    meta = store.client.get_item(TableName=store.table, Key=store.control_key(loaded))['Item']
    assert item_bytes(meta) <= 1024
    store.approve(loaded, state['latest']['id'], 0)
    assert store.history(store.load(token))[0]['execution']['runtime']['local_size_fixture'] == 'x' * padding


def test_stale_generation_rolls_back_payload_history_and_events(cloud, result):
    store, _ = cloud
    token = session()
    stale = store.load(token)
    store.reset(store.load(token), 0)
    before = sorted(rows(store, token), key=lambda row: row['sk']['S'])
    with pytest.raises(RevisionConflict):
        store.save_plan(stale, 0, result.model_copy(deep=True))
    assert sorted(rows(store, token), key=lambda row: row['sk']['S']) == before
    assert store.history(store.load(token)) == []


def test_failed_replacement_does_not_supersede_visible_plan(cloud, result, monkeypatch):
    store, _ = cloud
    token = session()
    generate(store, token, result)
    loaded = store.load(token)
    before = sorted(rows(store, token), key=lambda row: row['sk']['S'])
    original = store.plan_put
    def reject_new_plan(pk, sk, plan, expires, **kwargs):
        action = original(pk, sk, plan, expires, **kwargs)
        if sk != loaded['plan_key']:
            action['Put']['ConditionExpression'] = 'attribute_exists(pk)'
        return action
    monkeypatch.setattr(store, 'plan_put', reject_new_plan)
    with pytest.raises(RevisionConflict):
        store.save_plan(loaded, 0, result.model_copy(deep=True))
    assert sorted(rows(store, token), key=lambda row: row['sk']['S']) == before
    assert store.history(store.load(token))[0]['state'] == 'draft'


def test_control_version_mismatch_rolls_back_every_record(cloud, result):
    store, _ = cloud
    split_only(store)
    token = session()
    loaded = store.load(token)
    store.client.update_item(TableName=store.table, Key=store.control_key(loaded),
        UpdateExpression='SET stateVersion = :v', ExpressionAttributeValues={':v': {'N': '999'}})
    before = sorted(rows(store, token), key=lambda row: row['sk']['S'])
    with pytest.raises(RevisionConflict):
        store.save_plan(loaded, 0, result.model_copy(deep=True))
    assert sorted(rows(store, token), key=lambda row: row['sk']['S']) == before


def test_twenty_generations_preserve_bounded_history_and_quota(cloud, result, monkeypatch):
    store, _ = cloud
    split_only(store)
    token = session()
    monkeypatch.setattr('app.cloud_handler.execute', lambda *args, **kwargs: result.model_copy(deep=True))
    for _ in range(20):
        assert call('/api/plans', token, {'revision': 0})[0] == 200
    assert call('/api/plans', token, {'revision': 0})[0] == 429
    history = store.history(store.load(token))
    assert len(history) == 20 and history[0]['state'] == 'draft'
    assert all(row['state'] == 'superseded' for row in history[1:])
    assert len(store.load(token)['state']['events']) == 20
    assert len(json.dumps(history).encode()) < 6 * 1024 * 1024


def test_split_rows_share_expiry_and_do_not_restore_expired_sessions(cloud, result):
    store, clock = cloud
    split_only(store)
    token = session()
    generate(store, token, result)
    loaded = store.load(token)
    assert {int(row['expiresAt']['N']) for row in rows(store, token)} == {loaded['state']['expires_at']}
    clock[0] = loaded['state']['expires_at']
    with pytest.raises(SessionExpired):
        store.load(token)
    with pytest.raises(RevisionConflict):
        store.approve(loaded, loaded['state']['latest']['id'], 0)
