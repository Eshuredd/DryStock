"""One stateless health GET. Never creates a session or prints an endpoint."""
import json
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    documentation = (ROOT / 'DEPLOYMENT.md').read_text(encoding='utf-8')
    endpoints = set(re.findall(r'https://[a-z0-9-]+\.execute-api\.ap-south-1\.amazonaws\.com', documentation))
    if len(endpoints) != 1:
        raise SystemExit('Expected exactly one documented regional API endpoint')
    record = {'captured_utc': datetime.now(timezone.utc).isoformat(), 'method': 'GET', 'path': '/api/health',
              'evidence_class': 'live stateless HTTP response; no diagnosis inferred'}
    try:
        response = urllib.request.urlopen(next(iter(endpoints)) + '/api/health', timeout=20)
    except urllib.error.HTTPError as error:
        response = error
    except (TimeoutError, urllib.error.URLError):
        record['http_status'] = None
        record['body'] = 'Transport timeout or connection failure; no HTTP response captured'
        destination = ROOT / 'docs/hackathon/evidence/implementation-candidate/health-probe.json'
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(record, indent=2), encoding='utf-8')
        print(json.dumps(record))
        return
    with response:
        record['http_status'] = response.code
        record['content_type'] = response.headers.get('Content-Type')
        body = response.read(4096).decode('utf-8', errors='replace')
        # Only persist known public, nonsensitive health shapes.
        if body in ('{"message":"Internal Server Error"}', '{"message": "Internal Server Error"}'):
            record['body'] = {'message': 'Internal Server Error'}
        else:
            record['body'] = 'Other response; not persisted'
    destination = ROOT / 'docs/hackathon/evidence/implementation-candidate/health-probe.json'
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(record, indent=2), encoding='utf-8')
    print(json.dumps(record))


if __name__ == '__main__':
    main()
