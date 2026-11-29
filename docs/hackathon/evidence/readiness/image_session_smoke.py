import json
import os
from types import SimpleNamespace
from unittest.mock import patch

import boto3
from moto import mock_aws
from app import cloud_handler
from app.dynamo import DynamoStore
from app.engine import ComputeResult


def call(path, token='', body=None, method='POST'):
    event = {'rawPath': path, 'requestContext': {'http': {'method': method}},
             'headers': {'authorization': 'Bearer ' + token} if token else {}, 'body': json.dumps(body or {})}
    response = cloud_handler.handler(event, SimpleNamespace(aws_request_id='image-smoke', get_remaining_time_in_millis=lambda: 30000))
    assert response['statusCode'] in (200, 201), (path, response['statusCode'])
    return json.loads(response['body'])


def main():
    with mock_aws():
        os.environ['AWS_DEFAULT_REGION'] = 'ap-south-1'
        os.environ['DRYSTOCK_TABLE'] = 'local-image-session-smoke'
        client = boto3.client('dynamodb', region_name='ap-south-1')
        client.create_table(TableName=os.environ['DRYSTOCK_TABLE'],
            AttributeDefinitions=[{'AttributeName': key, 'AttributeType': 'S'} for key in ('pk', 'sk')],
            KeySchema=[{'AttributeName': 'pk', 'KeyType': 'HASH'}, {'AttributeName': 'sk', 'KeyType': 'RANGE'}],
            ProvisionedThroughput={'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5})
        cloud_handler._store = None
        store = cloud_handler.get_store()
        expected = int(os.environ.get('DRYSTOCK_SESSION_SCHEMA', '2'))
        token = call('/api/sessions')['token']
        assert store.load(token)['schema'] == expected
        with open('/workspace/docs/hackathon/evidence/implementation-baseline/benchmark-fixtures.json') as fixture:
            result = ComputeResult.model_validate(json.load(fixture)['sample']['first'])
        states = []
        other = DynamoStore(client, store.table, new_session_schema=1 if expected == 2 else 2)
        alternate = other.create_session()['token']
        with patch.object(cloud_handler, 'execute', side_effect=lambda *args, **kwargs: result.model_copy(deep=True)):
            for session_token in [token, alternate]:
                before = store.load(session_token)
                state = call('/api/plans', session_token, {'revision': 0})
                pid = state['latest']['id']
                assert state['latest']['plan']['validation']['valid']
                call(f'/api/plans/{pid}/approve', session_token, {'revision': 0})
                lot = min(state['latest']['plan']['tasks'], key=lambda task: task['end'])['lot_id']
                completed = call(f'/api/plans/{pid}/tasks/{lot}/complete', session_token, {'revision': 0})
                assert completed['revision'] == 1
                assert call('/api/plans', session_token, method='GET')[0]['state'] == 'approved'
                reset = call('/api/reset', session_token, {'revision': 1})
                assert reset['latest'] is None
                assert call('/api/plans', session_token, method='GET')[0]['state'] == 'superseded'
                states.append({'schema': before['schema'], 'workflow_passed': True})
        print(json.dumps({'default_creation_schema': expected, 'sessions': states,
                          'application_module': cloud_handler.__file__, 'real_aws_calls': False}))


if __name__ == '__main__':
    main()
