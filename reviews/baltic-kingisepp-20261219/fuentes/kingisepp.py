"""Capa K de Kingisepp. El soporte es el WRP leído del ZIP jugado f55bd7bc."""
from pathlib import Path
import sys,hashlib,io,os,json,struct,time,zipfile,functools,collections
PREV=Path(__file__).resolve().parents[2]/'baltic-tres-entornos-20261219'
sys.path.insert(0,str(PREV/'fuentes'))
import solar_base as base
from solar_base import *
PREV=base.R
F=Path(__file__).resolve().parent
sys.path.insert(0,str(F))
R=F.parent;E=R/'evidencia'
Z=Path('E:/codex-tmp/baltic-kingisepp-1912')
os.environ['BALTIC_SCRATCH']=str(Z)
DAT=Z/'datos';PRIV=Z/'base';MAPA=DAT/WRP
OUT=ROOT/'outputs/Baltic-Kingisepp'
MAP='f55bd7bca68c1dd9f6ffaba3a2eca93be73aa46abf2e9bff1c50d2bb2d150407'
PIN='4e86ed98646c45d85475dc8ffca80171a0ba3d7d8750149ae80212f28ce6f4f2'
IN=ARCH/MAP[:8]
NAME='Baltic-Kingisepp'
ALB=NAME+'.json'
MAN0='Baltic-Entornos.json'
ANT=read(PREV/MAN0)
assert __debug__ and sha(PREV/MAN0)==PIN and ANT['mapa']==MAP and ANT['probado_en_cliente']
assert ANT['mundo']=='b7cebdb3a78bbf5186e71333be8ff07d6b25c61a9bd1e43cbe79ba08130af515'
assert ANT['edicion']=='904d74aa6a7ee09264bf3bdbbeef479457516ed79d550dd22dda6466edfc6d24'
assert ANT['malla_sin_regenerar'] and ANT['malla']==base.OLD['malla']
assert ANT['terreno']['objetos']==2586005 and ANT['integrados']==['M01','B01','U01','U02']
vv.LARGE_MODEL_INVENTORIES.setdefault(ANT['terreno']['catalogo'],ANT['terreno']['inventario'])
KM=('K01','K02')
HITOS={'K01':(3654.,6870.),'K02':(3938.,6818.)}
@lru_cache(None)
def terreno():
 a=np.load(DAT/'suelo.npy',allow_pickle=False)
 assert code(a.tobytes())==ANT['terreno']['alturas']
 return a
def cota(p):return coords(terreno(),np.array(p,dtype=float))
def firma(f):
 with f.open('rb') as raw:return hashlib.file_digest(raw,'sha256').hexdigest()
def extraer(ar,k,h):
 p=PRIV/k
 if not p.exists():
  p.parent.mkdir(exist_ok=True,parents=True)
  with ar.open(RUTA+k)as f,p.open('xb')as g:
   while b:=f.read(1<<20):assert g.write(b)==len(b)
 assert firma(p)==h
 return p
def partir():
 assert sha(IN/MAN0)==PIN
 assert sha(IN/'Baltic-Hitos.json')==ANT['material_entrega']['Baltic-Hitos.json']['sha256']
 a=read(IN/'Baltic-Hitos.json')
 assert a['mapa']==MAP and a['entornos']==ANT['entornos']
 path=IN/ANT['fichero']
 assert path.stat().st_size==ANT['bytes']and firma(path)==MAP
 print('Leyendo mod jugado',MAP[:8],flush=True)
 with zipfile.ZipFile(path) as ar:
  assert sorted(ar.namelist())==sorted(RUTA+k for k in ANT['archivos'])
  for k,h in ANT['archivos'].items():
   p=extraer(ar,k,h)
   with p.open('rb')as f:
    hd,ta,at=pbo_table(f,p.stat().st_size)
    if k==PBO:
     assert len(ta)==12599 and at['prefix'].replace(chr(92),'/').lower()==WORLD
     ctrl={WRP:ANT['mundo'],NM:ANT['malla'],'config.bin':ANT['config']}
     for n,pin in ctrl.items():
      o=ta[n];f.seek(o.offset);b=f.read(o.size);assert code(b)==pin
      if n!=NM:grabar(DAT/n,b)
      del b
     save(DAT/'tabla.json',dict(atributos=at,archivos={k:[u.offset,u.size]for k,u in ta.items()}))
   print(k,len(ta),h[:12],flush=True)
 w=ens.Mundo(MAPA)
 assert code(w.buf)==ANT['mundo']and code(w.h.tobytes())==ANT['terreno']['alturas']
 assert len(w.obj)==2586005 and max(w.obj['ids'])==19402541 and code(w.carretera)==ANT['terreno']['red']
 buf=io.BytesIO();np.save(buf,w.h,allow_pickle=False);grabar(DAT/'suelo.npy',buf.getvalue())
 save(DAT/'nombres.json',w.n)
 save(E/'base.json',dict(mapa=MAP,mundo=ANT['mundo'],malla=ANT['malla'],edicion=ANT['edicion'],config=ctrl['config.bin'],pbo=ANT['archivos'],objetos=len(w.obj),mayor=int(max(w.obj['ids'])),modelos=len(w.n)))
 print('Mundo',len(w.obj),'objetos',len(w.n),'modelos',flush=True)
 m=w.obj['matrix']
 dest=(m[:,9]>3200)&(m[:,9]<4370)&(m[:,11]>6430)&(m[:,11]<7280)
 arr=w.obj[dest]
 buf=io.BytesIO();np.save(buf,arr,allow_pickle=False);grabar(DAT/'vecinos.npy',buf.getvalue())
 for k,xz in HITOS.items():
  rr=arr[np.linalg.norm(arr['matrix'][:,9::2]-xz,axis=1)<140]
  print(k,len(rr),'cota',cota(xz),collections.Counter(w.n[g].split('/')[-1]for g in rr['model']).most_common(10))
if __name__=='__main__':partir()
