import compileall
import hashlib
import importlib.metadata
import json
import os
import platform
import sys
from pathlib import Path
from app import cloud_handler

assert sys.version_info[:2] == (3, 12)
assert compileall.compile_dir('/var/task/app', quiet=1)
event = {'rawPath': '/api/health', 'requestContext': {'http': {'method': 'GET'}}, 'headers': {}}
response = cloud_handler.handler(event, None)
assert response['statusCode'] == 200
assert json.loads(response['body'])['status'] == 'ok'
assert cloud_handler._store is None
result = {'python': platform.python_version(), 'architecture': platform.machine(), 'health_status': 200,
    'schema_creation_default': os.environ.get('DRYSTOCK_SESSION_SCHEMA', '2'),
    'health_accessed_storage': False,
    'packages': {name: importlib.metadata.version(name) for name in ['boto3', 'pydantic', 'ortools']},
    'application_sha256': {name: hashlib.sha256((Path('/var/task/app') / name).read_bytes()).hexdigest()
                           for name in ['dynamo.py', 'cloud_handler.py', 'engine.py']}}
print(json.dumps(result))
