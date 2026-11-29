"""Durable isolated demo state. No tokens are stored; all writes use CAS/transactions."""
import copy
import hashlib
import json
import re
import secrets
import time
from datetime import datetime, timezone
from uuid import uuid4
from botocore.exceptions import ClientError
from .models import Plan, Scenario
from .scenarios import sample
from .workflow import approval_valid, completed_scenario, disrupted_scenario
from .engine import verify_result


class SessionExpired(Exception):
    pass


class RevisionConflict(Exception):
    pass


class QuotaExceeded(Exception):
    pass


def encoded(value):
    return json.dumps(value, separators=(',', ':'), ensure_ascii=False)


def session_key(token):
    if not re.fullmatch(r'[A-Za-z0-9_-]{43}', token or ''):
        raise SessionExpired('Demo session is missing or expired')
    return 'SESSION#' + hashlib.sha256(token.encode()).hexdigest()


class DynamoStore:
    RESULT_FIELDS = ('plan', 'comparisons', 'scenario', 'execution')

    def __init__(self, client, table, clock=time.time, ttl=14400, new_session_schema=2):
        self.client, self.table, self.clock, self.ttl = client, table, clock, ttl
        if new_session_schema not in (1, 2):
            raise ValueError('Unsupported session schema')
        # This flag affects creation only. Existing sessions select their own schema.
        self.new_session_schema = new_session_schema

    def key(self, pk, sk='STATE'):
        return {'pk': {'S': pk}, 'sk': {'S': sk}}

    def global_quota(self, name, limit, period):
        now = int(self.clock())
        pk = f'QUOTA#{name}#{now // period}'
        try:
            self.client.update_item(TableName=self.table, Key=self.key(pk),
                UpdateExpression='SET expiresAt = :ttl ADD #count :one',
                ConditionExpression='attribute_not_exists(#count) OR #count < :limit',
                ExpressionAttributeNames={'#count': 'count'},
                ExpressionAttributeValues={':ttl': {'N': str(now + period * 2)},
                    ':one': {'N': '1'}, ':limit': {'N': str(limit)}})
        except ClientError as exc:
            if exc.response['Error']['Code'] == 'ConditionalCheckFailedException':
                raise QuotaExceeded('Shared demo quota reached; try later') from None
            raise

    def create_session(self):
        self.global_quota('sessions', 100, 3600)
        token = secrets.token_urlsafe(32)
        pk, expires = session_key(token), int(self.clock()) + self.ttl
        state = {'scenario': sample().model_dump(), 'revision': 0, 'latest': None, 'events': [],
                 'scenario_epoch': 0, 'input_source': 'sample',
                 'compute_backend': 'aws', 'persistence': 'dynamodb', 'expires_at': expires}
        item = {**self.key(pk), 'version': {'N': '0'},
            'expiresAt': {'N': str(expires)}, 'requests': {'N': '0'}, 'computes': {'N': '0'},
            'data': {'S': encoded(state)}}
        if self.new_session_schema == 1:
            self.client.put_item(TableName=self.table, Item=item, ConditionExpression='attribute_not_exists(pk)')
        else:
            control = {**self.key(pk, 'META'), 'expiresAt': item['expiresAt'],
                       'requests': item.pop('requests'), 'computes': item.pop('computes'),
                       'schema': {'N': '2'}, 'stateVersion': {'N': '0'}}
            item['schema'] = {'N': '2'}
            self.client.transact_write_items(TransactItems=[{'Put': {'TableName': self.table,
                'Item': row, 'ConditionExpression': 'attribute_not_exists(pk)'}} for row in (item, control)],
                ClientRequestToken=uuid4().hex)
        return {'token': token, 'expires_at': expires}

    def load(self, token, charge=True):
        pk = session_key(token)
        item = self.client.get_item(TableName=self.table, Key=self.key(pk), ConsistentRead=True).get('Item')
        if not item or int(item['expiresAt']['N']) <= self.clock():
            raise SessionExpired('Demo session is missing or expired')
        schema = int(item.get('schema', {'N': '1'})['N'])
        if schema not in (1, 2):
            raise RuntimeError('Unsupported stored session schema')
        control_key = self.key(pk, 'META') if schema == 2 else self.key(pk)
        if charge:
            try:
                self.client.update_item(TableName=self.table, Key=control_key,
                    UpdateExpression='ADD requests :one',
                    ConditionExpression='expiresAt > :now AND requests < :limit',
                    ExpressionAttributeValues={':one': {'N': '1'}, ':now': {'N': str(int(self.clock()))},
                                               ':limit': {'N': '300'}})
            except ClientError as exc:
                if exc.response['Error']['Code'] == 'ConditionalCheckFailedException':
                    control = self.client.get_item(TableName=self.table, Key=control_key,
                        ConsistentRead=True).get('Item')
                    if not control or int(control['expiresAt']['N']) <= self.clock():
                        raise SessionExpired('Demo session is missing or expired') from None
                    raise QuotaExceeded('Session request quota reached; start a new demo later') from None
                raise
        elif schema == 2:
            control = self.client.get_item(TableName=self.table, Key=control_key, ConsistentRead=True).get('Item')
            if not control or int(control['expiresAt']['N']) <= self.clock():
                raise SessionExpired('Demo session is missing or expired')
        state = json.loads(item['data']['S'])
        loaded = {'pk': pk, 'version': int(item['version']['N']), 'state': state,
                  'plan_key': item.get('planKey', {}).get('S', ''), 'schema': schema,
                  'result_key': item.get('resultKey', {}).get('S', '')}
        if schema == 2 and state['latest']:
            payload = self.result_payload(pk, loaded['result_key'], state['expires_at'])
            state['latest'].update(payload)
            loaded['result_payload'] = payload
        return loaded

    def result_payload(self, pk, result_key, expires):
        # The key comes only from a committed record in this session partition.
        if not re.fullmatch(r'RESULT#[a-f0-9]{12}', result_key):
            raise RuntimeError('Missing immutable result reference')
        item = self.client.get_item(TableName=self.table, Key=self.key(pk, result_key),
                                    ConsistentRead=True).get('Item')
        if not item or int(item['expiresAt']['N']) != expires or expires <= self.clock():
            raise RuntimeError('Missing or expired immutable result')
        payload = json.loads(item['data']['S'])
        if set(payload) != set(self.RESULT_FIELDS):
            raise RuntimeError('Invalid immutable result')
        return payload

    def plan_metadata(self, plan):
        return {key: value for key, value in plan.items() if key not in self.RESULT_FIELDS}

    def control_key(self, loaded):
        return self.key(loaded['pk'], 'META' if loaded['schema'] == 2 else 'STATE')

    def compute_lease(self, loaded):
        now = int(self.clock())
        owner = uuid4().hex
        try:
            self.client.update_item(TableName=self.table, Key=self.control_key(loaded),
                UpdateExpression='SET leaseUntil = :lease, leaseOwner = :owner ADD computes :one',
                ConditionExpression='expiresAt > :now AND computes < :limit AND (attribute_not_exists(leaseUntil) OR leaseUntil <= :now)',
                ExpressionAttributeValues={':now': {'N': str(now)}, ':lease': {'N': str(now + 35)},
                    ':one': {'N': '1'}, ':limit': {'N': '20'}, ':owner': {'S': owner}})
        except ClientError as exc:
            if exc.response['Error']['Code'] == 'ConditionalCheckFailedException':
                raise QuotaExceeded('Demo already computing, expired, or optimisation quota reached') from None
            raise
        loaded['lease_owner'] = owner
        # Failed attempts still consume local quota, but must not strand the owned lease.
        try:
            self.global_quota('compute', 200, 86400)
        except Exception:
            try:
                self.release_lease(loaded)
            except Exception:
                pass  # A failed cleanup still has the existing 35-second expiry.
            raise

    def release_lease(self, loaded):
        owner = loaded.get('lease_owner')
        if not owner:
            return
        try:
            self.client.update_item(TableName=self.table, Key=self.control_key(loaded),
                UpdateExpression='REMOVE leaseUntil, leaseOwner',
                ConditionExpression='attribute_exists(pk) AND leaseOwner = :owner',
                ExpressionAttributeValues={':owner': {'S': owner}})
        except ClientError as exc:
            if exc.response['Error']['Code'] != 'ConditionalCheckFailedException':
                raise

    def check(self, loaded, revision):
        if revision != loaded['state']['revision']:
            raise RevisionConflict('Yard changed. Refresh and try again.')
        return Scenario.model_validate(loaded['state']['scenario'])

    def event(self, state, kind, detail):
        events = state['events']
        eid = max([e['id'] for e in events], default=0) + 1
        events.insert(0, {'id': eid, 'at': datetime.fromtimestamp(self.clock(), timezone.utc).isoformat(),
                          'kind': kind, 'detail': detail})
        del events[30:]

    def commit(self, loaded, state, *, new_plan=False):
        pk, version = loaded['pk'], loaded['version']
        # Latest data + immutable generation snapshots remain well below DynamoDB's item limit.
        if len(encoded(state).encode()) > 300000:
            raise ValueError('Demo state exceeds its storage limit')
        plan_key = loaded['plan_key']
        split = loaded['schema'] == 2
        result_key = loaded.get('result_key', '')
        writes = []
        if new_plan or state['latest'] is None:
            if loaded['state']['latest']:
                old = copy.deepcopy(loaded['state']['latest'])
                old['state'] = 'superseded'
                writes.append(self.plan_put(pk, plan_key, old, state['expires_at'],
                                            result_key=result_key if split else None))
            plan_key = f"PLAN#{version + 1:012d}#{state['latest']['id']}" if new_plan else ''
            if split:
                result_key = f"RESULT#{state['latest']['id']}" if new_plan else ''
        if split and new_plan:
            payload = {key: state['latest'][key] for key in self.RESULT_FIELDS}
            writes.append({'Put': {'TableName': self.table, 'Item': {**self.key(pk, result_key),
                'expiresAt': {'N': str(state['expires_at'])}, 'data': {'S': encoded(payload)}},
                'ConditionExpression': 'attribute_not_exists(pk)'}})
        if state['latest']:
            writes.append(self.plan_put(pk, plan_key, state['latest'], state['expires_at'],
                                        result_key=result_key if split else None))
        persisted = copy.deepcopy(state)
        if split and persisted['latest']:
            persisted['latest'] = self.plan_metadata(persisted['latest'])
        values = {':data': {'S': encoded(persisted)}, ':next': {'N': str(version + 1)},
                  ':previous': {'N': str(version)}, ':now': {'N': str(int(self.clock()))}, ':plan': {'S': plan_key}}
        expression = 'SET #data = :data, #version = :next, planKey = :plan'
        condition = '#version = :previous AND expiresAt > :now'
        if split:
            expression += ', resultKey = :result'
            values[':result'] = {'S': result_key}
            control_condition = 'attribute_exists(pk) AND expiresAt > :now AND stateVersion = :previous'
            control_values = {':now': values[':now'], ':previous': values[':previous'], ':next': values[':next']}
            if loaded.get('lease_owner'):
                control_condition += ' AND leaseOwner = :owner AND leaseUntil > :now'
                control_values[':owner'] = {'S': loaded['lease_owner']}
            # Advance the matching control version atomically. UpdateItem is
            # already in the runtime policy; a standalone ConditionCheck would
            # require the additional ConditionCheckItem IAM action.
            writes.append({'Update': {'TableName': self.table, 'Key': self.control_key(loaded),
                'UpdateExpression': 'SET stateVersion = :next', 'ConditionExpression': control_condition,
                'ExpressionAttributeValues': control_values}})
        elif loaded.get('lease_owner'):
            condition += ' AND leaseOwner = :owner AND leaseUntil > :now'
            values[':owner'] = {'S': loaded['lease_owner']}
        writes.insert(0, {'Update': {'TableName': self.table, 'Key': self.key(pk),
            'UpdateExpression': expression,
            'ConditionExpression': condition,
            'ExpressionAttributeNames': {'#data': 'data', '#version': 'version'},
            'ExpressionAttributeValues': values}})
        try:
            self.client.transact_write_items(TransactItems=writes, ClientRequestToken=uuid4().hex)
        except ClientError as exc:
            reasons = [r.get('Code') for r in exc.response.get('CancellationReasons', [])]
            conditional = exc.response['Error']['Code'] == 'ConditionalCheckFailedException'
            cancelled = exc.response['Error']['Code'] == 'TransactionCanceledException' and reasons and all(
                code in ('None', 'ConditionalCheckFailed', 'TransactionConflict') for code in reasons)
            if conditional or cancelled:
                raise RevisionConflict('Yard changed or session expired. Refresh and try again.') from None
            raise
        return state

    def plan_put(self, pk, sk, plan, expires, *, result_key=None):
        item = {**self.key(pk, sk), 'expiresAt': {'N': str(expires)},
                'data': {'S': encoded(self.plan_metadata(plan) if result_key is not None else plan)}}
        if result_key is not None:
            item.update(schema={'N': '2'}, resultKey={'S': result_key})
        return {'Put': {'TableName': self.table, 'Item': item}}

    def save_plan(self, loaded, revision, result):
        scenario = self.check(loaded, revision)
        verify_result(scenario, result)
        state = copy.deepcopy(loaded['state'])
        pid = uuid4().hex[:12]
        state['latest'] = {'id': pid, 'revision': revision, 'state': 'draft',
                           'scenario_epoch': state.get('scenario_epoch', 0),
            'created': datetime.fromtimestamp(self.clock(), timezone.utc).isoformat(),
            'plan': result.plan.model_dump(), 'comparisons': [p.model_dump() for p in result.comparisons],
            'scenario': scenario.model_dump(), 'execution': result.model_dump(exclude={'plan', 'comparisons'})}
        self.event(state, 'plan_generated', f'{pid}: {result.plan.solver_status}, AWS Lambda')
        return self.commit(loaded, state, new_plan=True)

    def active(self, loaded, pid, expected):
        row = loaded['state']['latest']
        if not row or row['id'] != pid or row['state'] != expected:
            raise RevisionConflict('Only the current active plan permits this action')
        return row

    def approve(self, loaded, pid, revision):
        s = self.check(loaded, revision)
        row = self.active(loaded, pid, 'draft')
        if row['revision'] != revision or not approval_valid(s, Plan.model_validate(row['plan'])):
            raise RevisionConflict('Only a current independently valid draft can be approved')
        state = copy.deepcopy(loaded['state'])
        state['latest']['state'] = 'approved'
        self.event(state, 'manager_approved', pid)
        return self.commit(loaded, state)

    def complete(self, loaded, pid, lot, revision):
        s = self.check(loaded, revision)
        row = self.active(loaded, pid, 'approved')
        if lot in {t.lot_id for t in s.completed}:
            raise RevisionConflict('Lot already completed')
        updated = completed_scenario(s, Plan.model_validate(row['plan']), lot)
        state = copy.deepcopy(loaded['state'])
        state.update(scenario=updated.model_dump(), revision=revision + 1)
        state['latest']['revision'] = revision + 1
        self.event(state, 'completion_recorded', f'{lot}: simulated scheduled-time operator attestation, {pid}')
        return self.commit(loaded, state)

    def disrupt(self, loaded, revision, **changes):
        updated = disrupted_scenario(self.check(loaded, revision), **changes)
        state = copy.deepcopy(loaded['state'])
        state.update(scenario=updated.model_dump(), revision=revision + 1)
        if state['latest']:
            state['latest']['state'] = 'superseded'
        self.event(state, 'disruption_applied', f"Cutoff {updated.deadline}; clock {updated.now_minute}; resources revised")
        return self.commit(loaded, state)

    def reset(self, loaded, revision):
        self.check(loaded, revision)
        state = copy.deepcopy(loaded['state'])
        state.update(scenario=sample().model_dump(), revision=revision + 1, latest=None,
                     scenario_epoch=state.get('scenario_epoch', 0) + 1, input_source='sample')
        self.event(state, 'demo_reset', 'Only this temporary fictional session reset')
        return self.commit(loaded, state)

    def replace_scenario(self, loaded, revision, scenario):
        from .scenario_input import validate_custom
        current = self.check(loaded, revision)
        validate_custom(scenario)
        if current.completed:
            raise RevisionConflict('Reset simulated completed work before replacing scenario inputs')
        state = copy.deepcopy(loaded['state'])
        state.update(scenario=scenario.model_dump(), revision=revision + 1, latest=None,
                     scenario_epoch=state.get('scenario_epoch', 0) + 1, input_source='custom')
        self.event(state, 'scenario_entered', 'Custom operator assumptions saved only in this demo session')
        return self.commit(loaded, state)

    def history(self, loaded):
        rows = self.client.query(TableName=self.table, ConsistentRead=True,
            KeyConditionExpression='pk = :pk AND begins_with(sk, :prefix)',
            ExpressionAttributeValues={':pk': {'S': loaded['pk']}, ':prefix': {'S': 'PLAN#'}},
            ScanIndexForward=False, Limit=30).get('Items', [])
        plans = []
        for row in rows:
            expires = int(row['expiresAt']['N'])
            if expires <= self.clock():
                continue
            plan = json.loads(row['data']['S'])
            if int(row.get('schema', {'N': '1'})['N']) == 2:
                result_key = row.get('resultKey', {}).get('S', '')
                # Reuse only this request's strongly read immutable payload, never mutable authority.
                payload = loaded.get('result_payload') if result_key == loaded.get('result_key') else None
                plan.update(payload if payload is not None else self.result_payload(loaded['pk'], result_key, expires))
            plans.append(plan)
        return plans
