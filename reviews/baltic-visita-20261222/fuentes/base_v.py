"""Edición posterior a la visita presencial. La entrada b0ae11b9 es de solo lectura."""
import sys,os,re,hashlib,io,json,zipfile,functools,subprocess,shutil,struct,math
from pathlib import Path
import numpy as np
F=Path(__file__).resolve().parent
REV=F.parent
F0=REV.parent/'baltic-once-20261221/fuentes'
DZ=Path(os.environ.get('DAYZ_PROJECTS',Path.home()/'OneDrive/Documentos/DayZ Projects'))
OD=Path(os.environ.get('BALTIC_LECTOR',Path.home()/'Documents/Codex/2026-12-12/rev/work/ferrocarril/lector'))
P3=Path(os.environ.get('PU01_PY3D',Path.home()/'DayZ-Modding-Knowledge-Pack/tools/py3d'))
BIN=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ Tools/Bin')
T=Path('E:/codex-tmp/baltic-visita-2212')
T0=T.parent/'baltic-once-2112'
B=Path('E:/DayZ-Baltic-Archive/entregas/2026-12-21/Once/b0ae11b9')
OUT=OD.parents[2]/'outputs/Baltic-Visita'
AUT=T/'autores'
E=REV/'evidencia'
RES=T/'resultados'
sys.path[:0]=[str(F0),str(P3),str(OD),str(T/'deps')]
def sha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def code(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(Path(p).read_bytes())
def conv(x):
 if isinstance(x,(np.generic,np.ndarray)):return x.tolist()
 if isinstance(x,Path):return x.as_posix()
 if isinstance(x,set):return sorted(x)
 raise TypeError(type(x))
def output(p,data):
 assert p.resolve()==p and any(p.is_relative_to(r) for r in (T,E,OUT)) and not p.is_symlink() and (not p.exists() or p.stat().st_nlink==1),p
 p.parent.mkdir(parents=True,exist_ok=True)
 if isinstance(data,str):data=data.encode()
 if not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
 return p
def save(p,x):return output(p,json.dumps(x,default=conv,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def logrun(cmd,wd,log,env=None):
 assert wd.resolve().is_relative_to(T) and log.resolve().is_relative_to(T)
 log.parent.mkdir(parents=True,exist_ok=True)
 with open(log,'wb')as dst:
  r=subprocess.run(cmd,cwd=wd,stdout=dst,stderr=subprocess.STDOUT,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
 if r.returncode:raise RuntimeError((str(log),r.returncode,log.read_text('utf8','replace')[-1650:]))
MP='b0ae11b927da60a5634f47f301d0b1eb6871c6f43e054169ac22dddc39037fd2'
assert __debug__ and sha(B/'Baltic-Once.json')=='69b8393ddaad114e4320634fcc1724f77f8cd393d5d85e61dd1f834f04a3e4e2'
M=read(B/'Baltic-Once.json')
assert M['mapa']==MP and M['malla_sin_regenerar']
REG={x['ref']:x for x in read(B/'registro_once.json')}
KS=list(REG)
assert KS=='TO01 KR01 PE01 SL01 SI01 PU01 NI01 VO01 SO01 GR01 AL01'.split()
def pref(k):return 'blt_once_'+k.lower()
def extraer():
 p=B/'Baltic-Modelos.zip'
 assert sha(p)=='611e0d2ecb328966b74f0c34dbb5b2c58c89f1d9503ce53d260b008bf6f5e16b'
 with zipfile.ZipFile(p)as z:
  for k,o in REG.items():
   raw=z.read(k+'/'+o['archivo']);assert code(raw)==o['zip']
   with zipfile.ZipFile(io.BytesIO(raw)) as j:
    names=[n for n in j.namelist() if n.startswith(('Scripts/','Fuentes/','Proceso/','Construccion/','Arte/','Fuente/')) and not n.endswith('/')]
    for n in names:
     r=AUT/k/n
     assert not re.search(r'[\\:]',n) and r.resolve().is_relative_to(AUT/k)
     raw=j.read(n);assert not r.exists() or code(raw)==sha(r)
     if not r.exists():output(r,raw)
    print(k,len(names),[n for n in names if n.endswith('json')][:5])
def mundo():
 import fusion_o as o
 w=o.final('zona02')
 assert code(w.buf)==M['mundo']
 return w
if __name__=='__main__':extraer()
