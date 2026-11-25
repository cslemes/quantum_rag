import json
from pathlib import Path
from collections import Counter
from bench.composition.planner_batch import read, digest, sha
from qcagent.nodes.planner import make_planner_node, PLANNER_SYSTEM_PROMPT
from qcagent.llm.base import LLMResponse
from qcagent.live import initial_state

root = Path('/app/results')
for name in ['composition-main-planner']:
    work = root / (name + '-workload-v1')
    out = root / (name + '-responses-v1')
    if not (out / 'summary.json').exists() or not read(out / 'summary.json')['complete']:
        print(json.dumps({'variant': name, 'complete': False}))
        continue
    manifest = read(work / 'manifest.json')
    identity = read(out / 'identity.json')
    assert identity['workload_sha256'] == sha(work / 'manifest.json')
    assert manifest['requests_sha256'] == sha(work / 'requests.jsonl')
    requests = [json.loads(s) for s in (work / 'requests.jsonl').read_text().splitlines()]
    results = []
    invalid = set(manifest.get('expected_invalid_ids', []))
    for request in requests:
        receipt = read(out / (request['id'] + '.json'))
        assert receipt['id'] == request['id']
        assert receipt['request_sha256'] == digest(request)
        assert receipt['identity_sha256'] == digest(identity)
        assert receipt['response_sha256'] == digest(receipt['response'])
        assert request['system'] == PLANNER_SYSTEM_PROMPT + manifest.get('guidance', '')
        class Replay:
            def generate(self, **kwargs):
                assert kwargs['system'] == PLANNER_SYSTEM_PROMPT
                assert {**kwargs, 'system': request['system']} == {k:v for k,v in request.items() if k != 'id'}
                return LLMResponse.model_validate(receipt['response'])
        result = make_planner_node(Replay(), max_qubits=8, seed=1)(initial_state(task_id=request['id'], spec=request['prompt']))
        results.append({'id':request['id'], 'expected_invalid':request['id'] in invalid,
                        'status':result.get('status'),
                        'requirements':[r.model_dump(mode='json') for r in result.get('requirements',[])],
                        'finish_reason':receipt['response'].get('provenance',{}).get('finish_reason')})
    report = {'variant': name, 'complete':True, 'count':len(results),
              'status_counts_valid':dict(Counter(r['status'] for r in results if not r['expected_invalid'])),
              'status_counts_invalid':dict(Counter(r['status'] for r in results if r['expected_invalid'])),
              'valid_with_explicit_gate_sets':[r['id'] for r in results if not r['expected_invalid'] and any(q['kind']=='gate_set' and q.get('value') for q in r['requirements'])],
              'results':results, 'workload_sha256':sha(work / 'manifest.json'),
              'identity_sha256':digest(identity), 'adopted':False}
    split = manifest['effective_split']
    memberships = {ident: part for part in ['train', 'validation'] for ident in split[part]}
    report['by_partition'] = {part: dict(Counter(r['status'] for r in results if memberships[r['id']] == part)) for part in ['train','validation']}
    report['explicit_gate_set_count'] = len(report['valid_with_explicit_gate_sets'])
    dest = root / (name + '-audit-v1')
    dest.mkdir(exist_ok=True)
    (dest / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ['results','valid_with_explicit_gate_sets']}))
