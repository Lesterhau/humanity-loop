"""Offline regression for WMO-RAF ADL issue #320, pinned source only.
Usage: python 2026-12-30-adl-wis2box-skip-invalid.py /path/to/pinned/wis2box.py
No network, actual station data, credentials or storage.
"""
import ast
import hashlib
import logging
import sys
from datetime import datetime, timezone, timedelta
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import Mock
from pathlib import Path

SRC = Path(sys.argv[1]).read_text(encoding='utf-8')
assert hashlib.sha256(SRC.encode()).hexdigest() == '7bf817bbbc4093bfc138df7b5f905988ff6b7f776f25faf90df9def2d568dc6e'

def run(src, rows):
    fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == 'upload_to_wis2box')
    minio = Mock()
    channel = SimpleNamespace(storage_endpoint='fictional.invalid', storage_username='', storage_password='', secure=True, dataset_id='fictional', name='fictional')
    class S3Error(Exception):
        pass
    env = dict(get_minio_client=lambda **_: minio,
               channel_record_to_wis2box_csv=lambda ch, r: ('test\n', r['name'] + '.csv') if r['ok'] else (None, None),
               BytesIO=BytesIO, S3Error=S3Error, logger=logging.getLogger('mock'))
    exec(compile(ast.Module(body=[fn], type_ignores=[]), '<pinned fn>', 'exec'), env)
    try:
        outcome = env['upload_to_wis2box'](channel, rows)
    except AttributeError:
        outcome = 'AttributeError'
    return outcome, [c.args[1] for c in minio.put_object.call_args_list]

s = datetime(2025, 1, 1, tzinfo=timezone.utc)
def row(i, ok=True):
    return dict(name=str(i), timestamp=s + timedelta(hours=i), ok=ok)

a, b, c, d = row(1), row(2, False), row(3), row(4, False)
assert run(SRC, [a,b,c,d]) == ('AttributeError', ['fictional/1.csv'])
before = 'logger.error("Error converting record to CSV. Skipping...")'
assert SRC.count(before) == 1
fixed = SRC.replace(before, before + '\n            continue')
assert run(fixed, [a,b,c,d]) == ((2,c['timestamp']), ['fictional/1.csv','fictional/3.csv'])
assert run(fixed, [b,d]) == ((0,None), [])
assert run(fixed, [a,c]) == ((2,c['timestamp']), ['fictional/1.csv','fictional/3.csv'])
assert run(fixed, []) == ((0,None), [])
print('baseline failure verified; 4 fixed cases passed')
