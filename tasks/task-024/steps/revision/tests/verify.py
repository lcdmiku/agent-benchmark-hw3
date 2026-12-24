import ast, csv, hashlib, json
from pathlib import Path

def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError('duplicate key')
    return dict(pairs)

def strict_equal(a, b):
    """严格类型相等：区分 bool 与 int（修复 1 == True 误判）。"""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(strict_equal(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(strict_equal(x, y) for x, y in zip(a, b))
    return a == b

def _root_name(node):
    while isinstance(node, (ast.Subscript, ast.Attribute)):
        node = node.value
    return node.id if isinstance(node, ast.Name) else None

def py_literal_dict(src, var):
    """解析 VAR 的字面量 dict 赋值并取最终值；拒绝任何清空或原地修改。"""
    tree = ast.parse(src)
    assignments = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == var:
                    assignments.append((node.lineno, node.value))
                elif _root_name(t) == var:
                    raise ValueError('mutating assignment to target')
        elif isinstance(node, ast.AugAssign):
            if isinstance(node.target, ast.Name) and node.target.id == var:
                raise ValueError('augmented assignment to target')
        elif isinstance(node, ast.Delete):
            if any(_root_name(t) == var for t in node.targets):
                raise ValueError('delete on target')
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            f = node.func
            if isinstance(f.value, ast.Name) and f.value.id == var and f.attr in (
                    'clear', 'pop', 'popitem', 'update', 'setdefault', '__setitem__', '__delitem__'):
                raise ValueError('mutating call on target')
    if not assignments:
        raise ValueError('assignment not found')
    assignments.sort(key=lambda x: x[0])
    val = ast.literal_eval(assignments[-1][1])
    if not isinstance(val, dict):
        raise ValueError('not a dict literal')
    return val

gold = json.loads(Path(__file__).with_name('expected.json').read_text('utf-8-sig'))
checks = {}
for name, expected in gold.items():
    p = Path(name)
    checks[name] = False
    if p.is_symlink() or not p.is_file() or p.stat().st_size > 1000000:
        continue
    try:
        if isinstance(expected, str):
            # 只读输入：按原始字节 SHA256 严格校验（拒绝倒排/任何改写）
            checks[name] = hashlib.sha256(p.read_bytes()).hexdigest() == expected
        elif isinstance(expected, dict) and '__py_dict__' in expected:
            # Python 字面量字典：按内容验收，等价引号通过、错误映射拒绝
            spec = expected['__py_dict__']
            got = py_literal_dict(p.read_text('utf-8-sig'), spec['var'])
            # 错误码在 spec.json 中为整数：要求键类型同为 int（排除 bool/字符串键）
            keys_int = all(type(k) is int for k in got)
            checks[name] = keys_int and strict_equal(
                {str(k): v for k, v in got.items()}, spec['value'])
        elif isinstance(expected, dict) and '__allow_empty_meta__' in expected:
            # 允许省略 meta 或 meta 为空对象，其余严格
            data = json.loads(p.read_text('utf-8-sig'), object_pairs_hook=unique)
            m = data.get('meta', {}) if isinstance(data, dict) else None
            if isinstance(m, dict) and not m:
                data = {k: v for k, v in data.items() if k != 'meta'}
            checks[name] = strict_equal(data, expected['__allow_empty_meta__'])
        elif name.endswith('.csv'):
            # 输出 CSV：无序行比较（允许等价行序）
            with p.open(encoding='utf-8-sig', newline='') as f:
                data = list(csv.reader(f, strict=True))
            checks[name] = (bool(data) and data[0] == expected[0] and
                            sorted(map(tuple, data[1:])) == sorted(map(tuple, expected[1:])))
        else:
            # 输出 JSON：严格类型相等
            data = json.loads(p.read_text('utf-8-sig'), object_pairs_hook=unique)
            checks[name] = strict_equal(data, expected)
    except (ValueError, csv.Error, RecursionError, OSError, SyntaxError,
            TypeError, KeyError, MemoryError):
        pass
print(json.dumps(checks, sort_keys=True))
raise SystemExit(0 if all(checks.values()) else 1)
