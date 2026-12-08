"""Narrow, offline adapter for the licensed, pinned PQSB lock implementation.

No scanner, RPC client, network request or broadcast operation is imported here.
"""
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
ENGINE=ROOT/'engine'/'PQSB'
SOURCE=ENGINE/'pqai-btc-everything'/'implementation-app'
REVISION='944bc932151ea61bfd4774b6855a36a2b96b62bb'
# Updated by the reproducible build after checking every file against its upstream Git blob.
MANIFEST_SHA256='96e7410d1c982389bbcab10465623d52209f10889620a36e7a5c4a6a81313757'

def verify_engine():
    raw=(ENGINE/'engine-manifest.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=MANIFEST_SHA256:raise ValueError('PQSB integrity manifest mismatch.')
    manifest=json.loads(raw)
    if manifest['revision']!=REVISION:raise ValueError('Unexpected PQSB revision.')
    for relative,digest in manifest['sha256'].items():
        file=(ENGINE/relative).resolve()
        if not file.is_relative_to(ENGINE.resolve()):raise ValueError('Unsafe source path.')
        if hashlib.sha256(file.read_bytes()).hexdigest()!=digest:raise ValueError('PQSB source integrity check failed.')
    allowed={p for p in manifest['sha256'] if '/qsb2/' in p}
    actual={p.relative_to(ENGINE).as_posix() for p in (SOURCE/'qsb2').glob('*.py')}
    # Only included, licensed modules may be imported. Never load precompiled caches.
    if actual!=allowed or any((SOURCE/'qsb2').rglob('*.pyc')):
        raise ValueError('PQSB source or cache integrity check failed.')
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(SOURCE))

def unique_object(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('Duplicate JSON field.')
        result[key]=value
    return result

def read_lock(path,network='main'):
    from qsb2 import p2wsh_pins as pins,ecc
    raw=Path(path).read_bytes()
    if len(raw)>131072:raise ValueError('Vault file is too large.')
    data=json.loads(raw,object_pairs_hook=unique_object)
    if data.get('network')!=network or data.get('lock')!='p2wsh-pins' or data.get('spent_by') is not None:
        raise ValueError('Wrong network, lock type or already used vault.')
    limits,n,k=pins.LEVELS[80]
    if data.get('limits')!=list(limits) or type(data.get('pins')) is not int or data['pins']!=k:
        raise ValueError('Unsupported PQSB level or parameters.')
    scalars=data.get('scalars')
    if not isinstance(scalars,list) or len(scalars)!=n:raise ValueError('Invalid commitment count.')
    import re
    for value in scalars+[data.get('key')]:
        if not isinstance(value,str) or not re.fullmatch('[0-9a-f]{64}',value) or not 0<int(value,16)<ecc.N:
            raise ValueError('Invalid private scalar encoding.')
    if not isinstance(data.get('script'),str) or not re.fullmatch('[0-9a-f]{3970}',data['script']):
        raise ValueError('Invalid PQSB script encoding.')
    lock=pins.from_json(data)
    return lock

def operate(operation,path,network='main'):
    if network not in ('main','regtest'):raise ValueError('Unsupported network.')
    verify_engine()
    from qsb2 import p2wsh_pins as pins
    from qsb2.tx import p2wsh_address
    path=Path(path).resolve()
    if operation=='new':
        lock=pins.PinLock.level(80)
        data=pins.to_json(lock,network)
        # Never replace a vault, including when a file is concurrently created.
        fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w',encoding='utf-8') as file:
            json.dump(data,file,indent=2);file.flush();os.fsync(file.fileno())
    elif operation!='restore':raise ValueError('Only local creation and restoration are supported.')
    lock=read_lock(path,network)
    return p2wsh_address(network,lock.script)

if __name__=='__main__':
    if sys.argv[1:]==['--check']:
        verify_engine();print('PQSB_READY');sys.exit(0)
    if len(sys.argv)!=3:raise SystemExit('Usage: pqsb_local.py new|restore PATH')
    try:print(operate(sys.argv[1],sys.argv[2]))
    except Exception as error:
        # Private file contents and scalar values are never printed in an error.
        print('Local vault operation failed: '+type(error).__name__,file=sys.stderr);sys.exit(1)
