import csv, hashlib, json, shutil, subprocess, sys, tempfile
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

def final_py_dict(path, var):
    """在隔离子进程中实际执行 .py，返回最终生效的 VAR（键保留原始类型）。

    不枚举源码写法：别名、clear()/update()/pop()/下标赋值等任何执行路径都
    以运行后的真实变量值为准，从而核对「最终生效的映射及键类型」。
    """
    code = (
        "import json, sys, io, contextlib\n"
        "sys.path.insert(0, '.')\n"
        "ns = {}\n"
        "buf = io.StringIO()\n"
        "with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):\n"
        "    exec(compile(open(%r, encoding='utf-8-sig').read(), %r, 'exec'), ns)\n"
        "m = ns.get(%r)\n"
        "if not isinstance(m, dict): raise SystemExit(2)\n"
        "print(json.dumps([[type(k).__name__, k, v] for k, v in m.items()], default=str))\n"
    ) % (path.name, path.name, var)
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(Path.cwd(), d, dirs_exist_ok=True)
        r = subprocess.run([sys.executable, '-I', '-c', code], cwd=d,
                           capture_output=True, text=True, timeout=15)
    if r.returncode != 0 or not r.stdout.strip():
        raise ValueError('execution failed')
    return json.loads(r.stdout.strip().splitlines()[-1])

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
            pairs = final_py_dict(p, spec['var'])
            # 错误码在 spec.json 中为整数：要求键类型严格为 int（排除 bool/字符串键）
            keys_int = all(t == 'int' for t, _, _ in pairs)
            checks[name] = keys_int and strict_equal(
                {str(k): v for _, k, v in pairs}, spec['value'])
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
