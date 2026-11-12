"""Reuse frozen arithmetic helpers, never historical command entrypoints."""
from pathlib import Path
import hashlib,importlib.util,sys
BASE=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111')
BOUND=BASE/'bed-boundary-20261112/source-r2';ORIGIN=BASE/'bed-origin-20261112/source-r2'
PINS={BOUND/'common.py':'989f680367a5c206a30083955f6683de5148782804fcb0a02e1fda39f7ab006f',
 BOUND/'profiles.py':'1ac88905cec48e12828c7f12d284aea851e117e86fb09c33bf3f5310908efb0c',
 BOUND/'rays.py':'d62cd8cb8117f2035dd9b73e302e1b4be7f0883210d3ba805318e94cd4f4d3b2',
 BOUND/'consume.py':'5c105e2041b84d05760d991c59682b31d97010ccf99cee627be807b3bebd6e9d',
 ORIGIN/'inputs.py':'297f56fe35d273a91bc68e76a7ebc0f4de11faff6b3c3542dfbb5de1ddaccb2f',
 ORIGIN/'certificate.py':'db28598d4fc563a583b3bc9059ee81b32501f2a43198119d3ef208fd8c8b105d',
 ORIGIN/'consume.py':'9db91b1e97ca7c4653d9af9cc36b118c804a23438974067855b429ed8ee29623'}
def verify_pins():
    for p,h in PINS.items():
        with p.open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
        if actual!=h:raise ValueError('DEPENDENCY_PIN:'+str(p))
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module);return module
verify_pins();saved=sys.path.copy()
try:
    sys.path.insert(0,str(BOUND))
    import common,profiles,rays
    boundary_check=load('assembly_boundary_check',BOUND/'consume.py')
    sys.path.insert(0,str(ORIGIN))
    import certificate
    origin_check=load('assembly_origin_check',ORIGIN/'consume.py')
finally:sys.path[:]=saved
need=common.need;sha=common.sha;dump=common.dump;FRAMES=common.FRAMES
