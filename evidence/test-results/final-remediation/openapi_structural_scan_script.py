import sys
sys.path.insert(0, '<LOCAL_PATH>')
import yaml, re, json, collections
path = sys.argv[1]
with open(path, encoding='utf-8') as f:
    doc = yaml.safe_load(f)
HTTP = {'get', 'put', 'post', 'delete', 'options', 'head', 'patch', 'trace'}
paths = doc.get('paths', {})
components = doc.get('components', {})
params = components.get('parameters', {})
schemas = components.get('schemas', {})
responses = components.get('responses', {})
issues = []
ops = []
for p, item in paths.items():
    if not isinstance(item, dict):
        continue
    path_params = set(re.findall(r'\{([^}]+)\}', p))
    path_level_decl = set()
    for pp in item.get('parameters', []) or []:
        if '$ref' in pp:
            nm = pp['$ref'].split('/')[-1]
            if nm in params:
                path_level_decl.add(params[nm].get('name'))
        else:
            path_level_decl.add(pp.get('name'))
    for method, op in item.items():
        if method not in HTTP or not isinstance(op, dict):
            continue
        oid = op.get('operationId', '(none)')
        declared = set(path_level_decl)
        idem_param = None
        for pp in op.get('parameters', []) or []:
            if '$ref' in pp:
                nm = pp['$ref'].split('/')[-1]
                if nm in params:
                    declared.add(params[nm].get('name'))
                if nm in ('IdempotencyKey', 'IdempotencyKeyRequired'):
                    idem_param = nm
            else:
                declared.add(pp.get('name'))
        missing = path_params - declared
        writes = method in {'post', 'put', 'patch', 'delete'}
        idem = op.get('x-idempotency', None)
        rb = op.get('requestBody')
        rb_ok = True
        if rb is not None and 'content' not in rb:
            rb_ok = False
        ops.append(dict(path=p, method=method, operationId=oid, write=writes,
                        x_permission=op.get('x-permission'), x_idempotency=idem,
                        idem_param=idem_param, path_params=sorted(path_params),
                        missing_path_params=sorted(missing),
                        requestBody='none' if rb is None else ('NO_CONTENT' if not rb_ok else 'OK'),
                        response_codes=sorted([k for k in op.get('responses', {}).keys()])))
        if missing:
            issues.append(f'MISSING_PATH_PARAM {method.upper()} {p} op={oid} missing={sorted(missing)}')
        if writes and not op.get('x-permission'):
            issues.append(f'MISSING_PERMISSION {method.upper()} {p} op={oid}')
        if writes and idem is None:
            issues.append(f'MISSING_X_IDEMPOTENCY {method.upper()} {p} op={oid}')
        if rb is not None and not rb_ok:
            issues.append(f'REQUESTBODY_NO_CONTENT {method.upper()} {p} op={oid}')
        if idem == 'required' and idem_param != 'IdempotencyKeyRequired':
            issues.append(f'IDEM_REQUIRED_PARAM_MISMATCH {method.upper()} {p} op={oid} param={idem_param}')
        if idem == 'optional' and idem_param not in (None, 'IdempotencyKey'):
            issues.append(f'IDEM_OPTIONAL_PARAM_MISMATCH {method.upper()} {p} op={oid} param={idem_param}')
        if idem == 'none' and idem_param is not None:
            issues.append(f'IDEM_NONE_HAS_PARAM {method.upper()} {p} op={oid} param={idem_param}')
cpath = collections.Counter(paths.keys())
for k, v in cpath.items():
    if v > 1:
        issues.append(f'DUP_PATH {k}')
coid = collections.Counter(o['operationId'] for o in ops)
for k, v in coid.items():
    if v > 1:
        issues.append(f'DUP_OPERATIONID {k}')
raw = open(path, encoding='utf-8').read()
refs = set(re.findall(r"#/components/([a-zA-Z]+)/([A-Za-z0-9_]+)", raw))
for kind, name in sorted(refs):
    if name not in components.get(kind, {}):
        issues.append(f'UNRESOLVED_REF components/{kind}/{name}')
print(json.dumps({
    'total_operations': len(ops),
    'write_operations': sum(1 for o in ops if o['write']),
    'total_paths': len(paths),
    'schemas': len(schemas), 'parameters': len(params), 'responses': len(responses),
    'issues_count': len(issues),
    'issues': issues,
    'operations': ops
}, ensure_ascii=False, indent=1))
