import sys, re, json, collections
sys.path.insert(0, '<LOCAL_PATH>')
import yaml
from openapi_spec_validator import validate as osv_validate
from openapi_spec_validator.readers import read_from_filename

path = sys.argv[1]
raw = open(path, encoding='utf-8').read()
results = []

def rec(num, name, ok, detail=''):
    results.append({'check': num, 'name': name, 'result': 'PASS' if ok else 'FAIL', 'detail': detail})

# 1 YAML syntax parse
try:
    doc = yaml.safe_load(raw)
    rec('V1', 'YAML 语法解析', True, 'PyYAML safe_load OK')
except Exception as e:
    rec('V1', 'YAML 语法解析', False, str(e)[:300])
    print(json.dumps(results, ensure_ascii=False, indent=1))
    sys.exit(2)

# 2 OpenAPI 3.0.3 spec validation
try:
    spec, base = read_from_filename(path)
    osv_validate(spec)
    rec('V2', 'OpenAPI 3.0.3 规范验证', True,
        'openapi-spec-validator 0.7.1 validate() OK; version=%s' % spec.get('openapi'))
except Exception as e:
    rec('V2', 'OpenAPI 3.0.3 规范验证', False, type(e).__name__ + ': ' + str(e)[:500])

HTTP = {'get','put','post','delete','options','head','patch','trace'}
paths = doc.get('paths', {})
comp = doc.get('components', {})
schemas = comp.get('schemas', {})
params = comp.get('parameters', {})
responses = comp.get('responses', {})

# 3 all $ref resolve
refs = re.findall(r"\$re<LOCAL_PATH>'\"]?#/components/([A-Za-z]+)/([A-Za-z0-9_]+)", raw)
bad_refs = [f"{k}/{n}" for k, n in refs if n not in comp.get(k, {})]
rec('V3', '所有 $ref 解析', len(bad_refs) == 0,
    'total_refs=%d unresolved=%d %s' % (len(refs), len(bad_refs), bad_refs[:10]))

# 4 duplicate paths & operationIds
oplist = []
for p, item in paths.items():
    for m, op in (item.items() if isinstance(item, dict) else []):
        if m in HTTP and isinstance(op, dict):
            oplist.append((p, m, op.get('operationId')))
dup_oid = [k for k, v in collections.Counter(x[2] for x in oplist).items() if v > 1]
rec('V4', '重复路径/operationId', len(dup_oid) == 0,
    'paths=%d operations=%d dup_operationId=%s' % (len(paths), len(oplist), dup_oid))

# 5 request schema refs
req_bad = []
for p, item in paths.items():
    for m, op in (item.items() if isinstance(item, dict) else []):
        if m in HTTP and isinstance(op, dict) and 'requestBody' in op:
            rb = op['requestBody']
            if 'content' not in rb:
                req_bad.append(f'{m.upper()} {p} no-content')
                continue
            for mt, media in rb['content'].items():
                sch = media.get('schema', {})
                rr = sch.get('$ref')
                if rr and rr.split('/')[-1] not in schemas:
                    req_bad.append(f'{m.upper()} {p} bad-ref {rr}')
rec('V5', 'Request Schema 引用', len(req_bad) == 0,
    'write_ops_with_rb=%d bad=%s' % (sum(1 for x in oplist if x[1] in {'post','put','patch'}), req_bad[:10]))

# 6 response schema refs
resp_bad = []
for p, item in paths.items():
    for m, op in (item.items() if isinstance(item, dict) else []):
        if m not in HTTP or not isinstance(op, dict):
            continue
        for code, r in (op.get('responses') or {}).items():
            if isinstance(r, dict) and '$ref' in r:
                if r['$ref'].split('/')[-1] not in responses:
                    resp_bad.append(f'{m.upper()} {p} {code}')
rec('V6', 'Response Schema 引用', len(resp_bad) == 0, 'bad=%s' % resp_bad[:10])

# 7 path parameters defined
missing_pp = []
for p, item in paths.items():
    declared = set()
    for pp in (item.get('parameters', []) if isinstance(item, dict) else []) or []:
        if '$ref' in pp:
            declared.add(params.get(pp['$ref'].split('/')[-1], {}).get('name'))
        else:
            declared.add(pp.get('name'))
    for m, op in (item.items() if isinstance(item, dict) else []):
        if m not in HTTP or not isinstance(op, dict):
            continue
        d = set(declared)
        for pp in op.get('parameters', []) or []:
            if '$ref' in pp:
                d.add(params.get(pp['$ref'].split('/')[-1], {}).get('name'))
            else:
                d.add(pp.get('name'))
        for token in re.findall(r'\{(\w+)\}', p):
            if token not in d:
                missing_pp.append(f'{m.upper()} {p} {{{token}}}')
rec('V7', 'Path 参数定义', len(missing_pp) == 0, 'missing=%s' % missing_pp[:10])

# 8 HTTP methods legal
illegal = [f'{p} {m}' for p, item in paths.items()
           for m in (item.keys() if isinstance(item, dict) else [])
           if m not in HTTP and m != 'parameters' and not m.startswith('x-')]
rec('V8', 'HTTP 方法合法性', len(illegal) == 0, 'illegal=%s' % illegal[:10])

# 9 security scheme
ss = comp.get('securitySchemes', {})
gsec = doc.get('security', [])
ok_sec = len(ss) > 0 and len(gsec) > 0 and all(
    any(list(s.keys())[0] in ss for s in gsec) for _ in [0])
rec('V9', 'Security Scheme', ok_sec,
    'schemes=%s global_security=%s' % (list(ss.keys()), gsec))

# 10 idempotency consistency
idem_bad = []
for p, item in paths.items():
    for m, op in (item.items() if isinstance(item, dict) else []):
        if m not in HTTP or not isinstance(op, dict):
            continue
        idm = op.get('x-idempotency')
        if m in {'post','put','patch','delete'}:
            refs_here = [pp.get('$ref','').split('/')[-1] for pp in op.get('parameters',[]) if isinstance(pp,dict)]
            has_req = 'IdempotencyKeyRequired' in refs_here
            has_opt = 'IdempotencyKey' in refs_here
            if idm == 'required' and not has_req:
                idem_bad.append(f'{m.upper()} {p} required-but-no-required-param')
            if idm == 'optional' and not has_opt:
                idem_bad.append(f'{m.upper()} {p} optional-but-no-optional-param')
            if idm == 'none' and (has_req or has_opt):
                idem_bad.append(f'{m.upper()} {p} none-but-has-param')
rec('V10', '幂等规则一致性', len(idem_bad) == 0, 'bad=%s' % idem_bad[:10])

# 11 write ops permission tag
noperm = [f'{m.upper()} {p} {op.get("operationId")}' for p, item in paths.items()
          for m, op in (item.items() if isinstance(item, dict) else [])
          if m in {'post','put','patch','delete'} and isinstance(op, dict) and not op.get('x-permission')]
rec('V11', '写操作权限标记', len(noperm) == 0,
    'write_ops=%d missing=%s' % (sum(1 for p,it in paths.items() for m in (it if isinstance(it,dict) else []) if m in {'post','put','patch','delete'}), noperm[:10]))

# 12 traceability DEFINED vs actual paths
trace = doc.get('x-api-traceability', {}).get('domains', {})
trace_bad = []
# Exact (METHOD, full_path) set from paths
actual = set()
for p, item in paths.items():
    for m in (item.keys() if isinstance(item, dict) else []):
        if m in HTTP:
            actual.add((m.upper(), p))
defined_entries = []
for dom, dval in trace.items():
    for entry in dval.get('DEFINED', []) or []:
        parts = entry.strip().split()
        if len(parts) < 2:
            trace_bad.append(f'{dom}: malformed DEFINED entry "{entry}"')
            continue
        mm, pp = parts[0], parts[1]
        defined_entries.append((mm, pp))
        if (mm, pp) not in actual:
            trace_bad.append(f'{dom}: DEFINED "{entry}" not found in paths')
# Also ensure every actual operation is covered by exactly one domain
uncovered = [f'{m} {p}' for (m, p) in actual if (m, p) not in defined_entries]
dup_defined = [f'{m} {p}' for (m, p), c in collections.Counter(defined_entries).items() if c > 1]
if uncovered:
    trace_bad.append('UNCOVERED: ' + '; '.join(uncovered))
if dup_defined:
    trace_bad.append('DUPLICATED_IN_TRACE: ' + '; '.join(dup_defined))
rec('V12', 'API Traceability 一致性', len(trace_bad) == 0,
    'domains=%d actual_ops=%d defined_entries=%d uncovered=%d dup=%d %s' % (
        len(trace), len(actual), len(defined_entries), len(uncovered), len(dup_defined), trace_bad[:10]))

passed = sum(1 for r in results if r['result'] == 'PASS')
print(json.dumps({'summary': {'total': len(results), 'passed': passed, 'failed': len(results)-passed},
                  'checks': results}, ensure_ascii=False, indent=1))
sys.exit(0 if passed == len(results) else 3)
