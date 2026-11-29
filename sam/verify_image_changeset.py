"""Offline, fail-closed review of saved CloudFormation JSON. Makes no AWS calls."""
import argparse
import copy
import json
import re
from pathlib import Path


def body(path):
    value = json.loads(path.read_text(encoding='utf-8'))
    value = value.get('TemplateBody', value)
    return json.loads(value) if isinstance(value, str) else value


def verify(before, after, changeset, expected_digest):
    if not re.fullmatch(r'sha256:[a-f0-9]{64}', expected_digest):
        raise ValueError('Expected an exact ECR manifest digest')
    if changeset.get('Status') != 'CREATE_COMPLETE' or changeset.get('ExecutionStatus') != 'AVAILABLE':
        raise ValueError('Change set is not ready for review')
    before, after = copy.deepcopy(before), copy.deepcopy(after)
    old = before['Resources']['CloudFunction']['Properties']['Code']['ImageUri']
    new = after['Resources']['CloudFunction']['Properties']['Code']['ImageUri']
    if old == new or not new.endswith('@'+expected_digest):
        raise ValueError('Unexpected or unchanged image')
    repository = lambda uri: uri.split('@')[0].split(':')[0]
    if repository(old) != repository(new):
        raise ValueError('Existing ECR repository must be preserved')
    after['Resources']['CloudFunction']['Properties']['Code']['ImageUri'] = old
    if before != after:
        raise ValueError('Processed template differs outside the function image URI')
    changes = changeset.get('Changes', [])
    if not changes:
        raise ValueError('No image update present')
    function_seen = False
    for entry in changes:
        change = entry['ResourceChange']
        logical = change['LogicalResourceId']
        if change.get('Action') != 'Modify' or change.get('Replacement') != 'False' or change.get('Scope') != ['Properties']:
            raise ValueError('Addition/removal/replacement/non-property change prohibited')
        if logical == 'CloudFunction' and change['ResourceType'] == 'AWS::Lambda::Function':
            expected_property = 'Code'
            function_seen = True
        elif logical == 'Api' and change['ResourceType'] == 'AWS::ApiGatewayV2::Api':
            expected_property = 'Body'  # Only unchanged SAM dependency reevaluation.
        else:
            raise ValueError('Unrelated resource change prohibited')
        details = change.get('Details', [])
        if not details or any(detail['Target'].get('Name') != expected_property or detail['Target'].get('RequiresRecreation') != 'Never' for detail in details):
            raise ValueError('Unreviewed resource property or recreation')
    if not function_seen:
        raise ValueError('Function code update missing')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--before', type=Path, required=True)
    parser.add_argument('--after', type=Path, required=True)
    parser.add_argument('--changeset', type=Path, required=True)
    parser.add_argument('--expected-digest', required=True)
    args = parser.parse_args()
    verify(body(args.before), body(args.after), json.loads(args.changeset.read_text()), args.expected_digest)
    print('PASS: exact image URI change only; no additions, deletions or replacements. No AWS calls made.')


if __name__ == '__main__':
    main()
