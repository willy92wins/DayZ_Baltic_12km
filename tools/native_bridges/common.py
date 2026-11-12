from pathlib import Path
import hashlib,json,math

BASE=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111')
ROOT=BASE/'native-bridges-20261112'
ROAD=BASE/'roadnet-bridges-20261112/product-r0'
DAYZ=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ')
EXP=Path('E:/SteamLibrary/steamapps/common/DayZ Exp')
MOD=DAYZ/'!Workshop/@BalticBridgeLod20261112'
MISSION=DAYZ.parent/'DayZServer/mpmissions/BalticBridgeLod20261112.BalticTrial'
H=['raw_row','center_row','raw_column','center_column']
MANIFEST_SHA='0786810f74863ff636689abafaf90e6f2b335561e938da88db5d45e1b110ad5e'

def need(v,why):
    if not v:raise ValueError(why)

def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def pin(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}

def check(row):
    p=Path(row['path']);need(p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],'PIN:'+str(p));return p

def read(p,expected=None,cap=16*1024**2):
    need(p.stat().st_size<=cap,'JSON_CAP')
    if expected:need(sha(p)==expected,'JSON_PIN')
    return json.loads(p.read_bytes())

def dump(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,allow_nan=False)

def finite(v):return type(v) in (int,float) and math.isfinite(v)
def close(a,b,tol):return isinstance(a,list) and len(a)==len(b) and all(finite(x) and finite(y) and abs(x-y)<=tol for x,y in zip(a,b))
def pose_orders(a,b):
    if not isinstance(a,list) or not isinstance(b,list) or len(a)!=12 or len(b)!=12 or not close(a[9:],b[9:],.03):return []
    orders=[]
    if close(a[:9],b[:9],1e-5):orders.append('row')
    if close(a[:9],[b[j*3+i] for i in range(3) for j in range(3)],1e-5):orders.append('column')
    return orders
def pose(a,b):return bool(pose_orders(a,b))
