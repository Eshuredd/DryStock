"""Render measured local benchmark evidence and verify preserved review artifacts."""
import hashlib
import json
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs/hackathon'
EVIDENCE = DOCS / 'evidence'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    raw_path = EVIDENCE / 'implementation-candidate/persistence-benchmark.json'
    data = json.loads(raw_path.read_text(encoding='utf-8'))
    assert data['candidate_sha256'] == digest(ROOT / 'backend/app/dynamo.py')
    manifest = json.loads((EVIDENCE / 'implementation-baseline/manifest.json').read_text(encoding='utf-8'))
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    assert head == manifest['commit'].strip(), 'HEAD changed since baseline preservation'
    checks = {}
    for stage, names in [('baseline', ['backend', 'frontend']),
                         ('candidate', ['backend', 'frontend', 'typecheck', 'lint', 'build'])]:
        for name in names:
            check = json.loads((EVIDENCE / f'implementation-{stage}/{name}-check.json').read_text(encoding='utf-8'))
            assert check['exit_code'] == 0, (stage, name)
            checks[f'{stage}:{name}'] = check['exit_code']
    with zipfile.ZipFile(EVIDENCE / 'implementation-baseline/official-review.zip') as archive:
        for name in archive.namelist():
            assert hashlib.sha256(archive.read(name)).hexdigest() == manifest['files'][name], name
    for path in (ROOT / 'aws-well-architected-review-ledger').rglob('*.md'):
        assert digest(path) == manifest['files'][path.relative_to(ROOT).as_posix()]
    baseline = {'evidence_class': 'frozen original source replayed locally after candidate development, not a live deployment baseline',
        'source_commit': manifest['commit'].strip(), 'source_sha256': data['baseline_sha256'],
        'fixtures_sha256': data['fixtures_sha256'], 'captured_utc': data['captured_utc'],
        'rows': [{key: value for key, value in row.items() if key != 'candidate'} for row in data['rows']]}
    (EVIDENCE / 'implementation-baseline/persistence-baseline-replay.json').write_text(json.dumps(baseline, indent=2), encoding='utf-8')
    text = ['# Persistence benchmark results', '',
        'November 29, 2026. **Local Moto execution; all capacity numbers are modeled. Actual AWS consumed capacity was not measured.**', '',
        'The original store was frozen before application edits at commit `' + manifest['commit'].strip() + '`. The original capacity audit and regression results were captured before edits. This matched matrix replays that frozen original and the candidate locally after implementation. Both use the same saved scenarios, validated solver outputs, fixed clock, workflow and API contracts.', '',
        '## Modeled units per successful 22-request workflow', '',
        '| Scenario | Synthetic added bytes/result | Baseline WU | Candidate WU | WU reduction | Baseline RU | Candidate RU | RU change |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for row in data['rows']:
        b, c = row['baseline'], row['candidate']
        text.append(f"| {row['scenario']} | {row['synthetic_padding_bytes']:,} | {b['modeled_wu']:,} | {c['modeled_wu']:,} | {100*(1-c['modeled_wu']/b['modeled_wu']):.2f}% | {b['modeled_ru']:,} | {c['modeled_ru']:,} | {100*(c['modeled_ru']/b['modeled_ru']-1):+.2f}% |")
    text += ['', 'Every comparison returned identical JSON values after normalizing random plan IDs. The workflow creates a session, enters a scenario, generates, approves, completes a task, disrupts, regenerates and resets, with state and full-history refreshes after each stage. Both generated results pass the unchanged independent validator.', '',
        'There are 6 cohorts x 2 versions x 6 replays = **72 successful local workflows / 1,584 successful handler requests / 144 validated generation outcomes**. One replay per version/cohort meters capacity; five separate uninstrumented replays measure local latency. All offered requests in this matrix succeeded; expected rejection/failure tests are separate.', '',
        'The maximum-cardinality fixture has 30 lots, 6 workers, 3 forklifts, 6 tarps and 6 bays; only two lots are exposed. It exercises input cardinality and storage, not worst-case solver complexity. Added runtime strings are synthetic size fixtures, not expected production plan growth. Saved real solver outputs are reused; every save still validates them.', '',
        '## Local latency and operation overhead', '',
        'These are medians of the sum of handler request times across five local workflows. They include Python, Moto, validation and hydration; exclude network, Lambda, cold starts, real solver execution and metering probes. Serial baseline-then-candidate ordering and tiny samples limit inference. No p95 or AWS speed claim is made.', '',
        '| Scenario / padding | Baseline median ms | Candidate median ms | Change | Storage calls baseline -> candidate |',
        '|---|---:|---:|---:|---:|']
    for row in data['rows']:
        b, c = row['baseline'], row['candidate']
        text.append(f"| {row['scenario']} / {row['synthetic_padding_bytes']:,} | {b['local_workflow_median_ms']:.2f} | {c['local_workflow_median_ms']:.2f} | {100*(c['local_workflow_median_ms']/b['local_workflow_median_ms']-1):+.2f}% | {b['api_calls']} -> {c['api_calls']} |")
    text += ['', '**Measured regression:** candidate local timings are slower in every cohort, and storage API calls increase from 64 to 82 (28.1%). Small-custom RU increases 16.7%; individual sample reads also increase at some lifecycle stages. The candidate exchanges write amplification for hydration overhead. Live latency/read-capacity acceptance remains a release gate; lower WU does not override a failed latency or correctness gate.', '',
        '## Sample route accounting', '', '| Stage | WU before | WU after | RU before | RU after |', '|---|---:|---:|---:|---:|']
    for b, c in zip(data['rows'][0]['baseline']['requests'], data['rows'][0]['candidate']['requests']):
        text.append(f"| {b['label']} | {b['modeled_wu']} | {c['modeled_wu']} | {b['modeled_ru']} | {c['modeled_ru']} |")
    maximum_meta = max(size for row in data['rows'] for request in row['candidate']['requests'] for operation in request['operations']
        for kind, size in zip(operation['item_types'], operation['item_bytes']) if kind == 'META')
    text += ['', 'Creation is more expensive (9 -> 19 WU) because STATE and META initialize atomically. Every normal split request-counter/lease write remains one modeled WU. Each lifecycle transaction also advances META.stateVersion for two WU, using the existing UpdateItem permission and preserving the atomic control/expiry/lease fence.', '',
        '## Item sizes', '', f'Maximum META observed across the entire matrix, including owned leases: **{maximum_meta} modeled bytes**, below the 1 KiB target. Numbers include key/attribute bytes; numeric encoding is approximate. Final sample records after reset:', '',
        '| Version | Record | Modeled bytes |', '|---|---|---:|']
    for version in ('baseline', 'candidate'):
        for item in data['rows'][0][version]['final_item_sizes']:
            text.append(f"| {version} | {item['type']} | {item['bytes']:,} |")
    text += ['', 'The final STATE still holds the mutable scenario and newest 30 events. It is not constant-sized. RESULT contains the unchanged plan, three baselines, original scenario and execution metadata; PLAN stores mutable lifecycle metadata only. Raw per-operation before/after sizes and transaction members are in the JSON.', '',
        '## Model and interpretation', '',
        'Writes round the larger full before/after item to 1 KiB; transactional writes use twice that amount. Strong GetItem rounds each item to 4 KiB; Query rounds aggregate bytes read. Instrumentation probe reads are excluded; calls and modeled units represent the actual adapter operations. Transaction members share a call ID so they are not counted as separate network calls. Failed-operation capacity, SDK retries, partitions, burst credit and real throttling are not modeled. No live ReturnConsumedCapacity values were collected.', '',
        'The source declares fixed provisioned capacity. Fewer WU do not directly lower that fixed capacity-hour bill. These results demonstrate lower work per correct workflow and a possible throughput benefit; they do not prove lower AWS charges, zero throttling, production latency, carbon reduction or customer savings. See [AWS accounting](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/read-write-operations.html).', '',
        'An exploratory original-store replay with 200,000 synthetic padding bytes failed at approval with a local ValidationException/503. It is preserved separately, not counted as a successful savings result, and is not evidence of a live AWS failure. The matched matrix therefore stops at 131,072 added bytes. Candidate structural tests separately pass at 200,000 bytes.', '',
        'A superseded standalone-ConditionCheck experiment is retained separately. It is not the final candidate: it required an additional IAM action and was replaced with a conditional control-version Update.', '',
        '## Reproduce and inspect', '', 'Run from the repository root with existing local test dependencies:', '', '```powershell',
        'rtk proxy .venv/Scripts/python.exe sam/hackathon_check.py candidate backend',
        'rtk proxy .venv/Scripts/python.exe sam/hackathon_check.py candidate frontend',
        'rtk proxy .venv/Scripts/python.exe sam/hackathon_benchmark.py --repeats 5 --output docs/hackathon/evidence/implementation-candidate/reproduced-benchmark.json',
        'rtk proxy .venv/Scripts/python.exe sam/hackathon_report.py', '```', '',
        'The saved baseline test log records the pre-edit run. Reproduce frozen-source storage behavior with hackathon_benchmark.py. The baseline check and preservation commands refuse to overwrite existing baseline evidence.', '',
        '- [Raw matched measurements](evidence/implementation-candidate/persistence-benchmark.json)',
        '- [Frozen-original replay extraction](evidence/implementation-baseline/persistence-baseline-replay.json)',
        '- [Saved scenarios and real solver outputs](evidence/implementation-baseline/benchmark-fixtures.json)',
        '- [Original pre-edit capacity audit](evidence/implementation-baseline/capacity-audit.json)',
        '- [Exploratory failed size point](evidence/implementation-candidate/exploratory-large-payload-failure.json)',
        '- [Pre-edit Git/source/review manifest](evidence/implementation-baseline/manifest.json)', '',
        f"Python {data['python']}; Moto {data['moto']}; boto3 {data['boto3']}. Recorded UTC: {data['captured_utc']}.", '',
        f"Frozen source SHA-256: `{data['baseline_sha256']}`.", '',
        f"Measured candidate dynamo.py SHA-256: `{data['candidate_sha256']}`.", '',
        f"Fixture SHA-256: `{data['fixtures_sha256']}`.", '']
    (DOCS / 'benchmark-results.md').write_text('\n'.join(text), encoding='utf-8')
    evidence = {'review_archive_verified': True, 'ledger_unchanged': True,
        'baseline_commit': manifest['commit'].strip(), 'candidate_dynamo_matches_measured_hash': True,
        'head_unchanged': True, 'check_exit_codes': checks,
        'official_review_archive_sha256': digest(EVIDENCE / 'implementation-baseline/official-review.zip'),
        'files': {str(path.relative_to(ROOT)): digest(path) for path in [ROOT / 'backend/app/dynamo.py',
            ROOT / 'backend/app/cloud_handler.py', ROOT / 'backend/tests/test_dynamo_split.py',
            ROOT / 'sam/Compatibility.Cloud.Dockerfile', ROOT / 'sam/hackathon_benchmark.py', raw_path]}}
    (EVIDENCE / 'implementation-candidate/verification-manifest.json').write_text(json.dumps(evidence, indent=2), encoding='utf-8')
    print(json.dumps({'review_archive_verified': True, 'ledger_unchanged': True, 'report': 'docs/hackathon/benchmark-results.md'}))


if __name__ == '__main__':
    main()
