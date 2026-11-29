import copy
import pytest
from sam.verify_image_changeset import verify

DIGEST = 'sha256:'+'a'*64


def fixtures():
    before = {'Resources': {'CloudFunction': {'Properties': {'Code': {'ImageUri': 'registry/repo:old'}, 'Timeout': 30}},
                            'Sessions': {'Properties': {'BillingMode': 'PROVISIONED'}}}}
    after = copy.deepcopy(before)
    after['Resources']['CloudFunction']['Properties']['Code']['ImageUri'] = 'registry/repo@'+DIGEST
    changeset = {'Status': 'CREATE_COMPLETE', 'ExecutionStatus': 'AVAILABLE', 'Changes': [{'ResourceChange': {
        'LogicalResourceId': 'CloudFunction', 'ResourceType': 'AWS::Lambda::Function', 'Action': 'Modify',
        'Replacement': 'False', 'Scope': ['Properties'], 'Details': [{'Target': {'Name': 'Code', 'RequiresRecreation': 'Never'}}]}}]}
    return before, after, changeset


def test_exact_image_update_passes():
    verify(*fixtures(), DIGEST)


@pytest.mark.parametrize('violation', ['timeout', 'billing', 'replacement', 'table', 'repository', 'digest'])
def test_changes_outside_image_scope_fail_closed(violation):
    before, after, changes = fixtures()
    if violation == 'timeout':
        after['Resources']['CloudFunction']['Properties']['Timeout'] = 60
    elif violation == 'billing':
        after['Resources']['Sessions']['Properties']['BillingMode'] = 'PAY_PER_REQUEST'
    elif violation == 'replacement':
        changes['Changes'][0]['ResourceChange']['Replacement'] = 'True'
    elif violation == 'table':
        changes['Changes'][0]['ResourceChange']['LogicalResourceId'] = 'Sessions'
    elif violation == 'repository':
        after['Resources']['CloudFunction']['Properties']['Code']['ImageUri'] = 'registry/other@'+DIGEST
    else:
        after['Resources']['CloudFunction']['Properties']['Code']['ImageUri'] = 'registry/repo@sha256:'+'b'*64
    with pytest.raises(ValueError):
        verify(before, after, changes, DIGEST)
