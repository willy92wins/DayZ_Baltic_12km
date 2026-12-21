"""Once altas sobre Localidades. La base, el catálogo y las guías se releen sin modificarlos."""
from pathlib import Path
import sys,os,re,io,zipfile,hashlib,json,time,struct,functools
import numpy as np
F=Path(__file__).resolve().parent
REV=F.parent
FN=F.parents[1]/'baltic-localidades-20261221/fuentes'
sys.path.insert(0,str(FN))
import base_n as b
from base_n import ens,vv,q,ss,sec,sha,read,save,code,WORLD,PBO,WRP
from formas20 import Forma,mat,giro
from campo20 import cot
T=Path('E:/codex-tmp/baltic-once-2112')
E=REV/'evidencia'
PUB=Path('E:/DayZ-Baltic-Archive/entregas/2026-12-21/Once')
OUT=Path(os.environ.get('BALTIC_SALIDAS',b.OUT.parent))/'Baltic-Once'
NOM='Baltic-Once'
MAN=NOM+'.json'
ANT=b.PUB/'4fed30f7'
INICIO=ANT/'Baltic-Nucleos.json'
WP='85adc5da7b00f5cea52c055453811e816e6771bdcb8722fab790daf13fb585ef'
MP='4fed30f781148e447bc28673a0b68cfc6c08f506064c15d52c1252e36dff2035'
ED='8ba7515f3a207a120e7cbfb7e687691516db224b294e795a9cc59c774d3762d9'
assert __debug__ and sha(INICIO)=='adf809dc5478d18344e4b874855d878e08bc2701c1c88a05d248ce99b16af171'
M=read(INICIO)
A=M['terreno']
assert M['mapa']==MP and M['mundo']==A['wrp']==WP and M['malla_sin_regenerar'] and M['probado_en_cliente']
assert vv.LARGE_MODEL_INVENTORIES.setdefault(A['catalogo'],A['inventario'])==A['inventario']
assert A['objetos']==2589736 and A['clases']==8403 and A['catalogo']==17129
ORIG=b.T/'zona14'
WPFILE=ORIG/'final'/WRP
CFG=T/'config01'
REFS='TO01 KR01 PE01 SL01 SI01 PU01 NI01 VO01 SO01 GR01 AL01'.split()
EX=('GR01','AL01')
def pref(k):
 assert k in REFS
 return 'blt_once_'+k.lower()
def clase(k):return 'Land_BLT_Once_'+k
def modelo(k):return pref(k)+'/'+pref(k)+'.p3d'
def entrega(k):return OUT/k/(pref(k)+'.zip')
def hoja(k):return T/'plantillas'/k
def ficha(k):return read(hoja(k)/'Solar.json')
def cotas(k):return read(hoja(k)/'Cotas.json')
def mundo():
 a=ens.Mundo(WPFILE)
 assert code(a.buf)==WP and code(a.carretera)==A['red'] and len(a.obj)==A['objetos'] and code(a.h.tobytes())==A['alturas']
 assert ens.inventario(a.n)==A['inventario'] and len(a.n)==A['catalogo'] and len(a.atributos)==A['clases']
 return a
def poner(p,datos):
 assert (p.resolve().is_relative_to(T.resolve())or p.resolve().is_relative_to(E.resolve())or p.resolve().is_relative_to(OUT.resolve()))and not p.is_symlink()
 p.parent.mkdir(parents=True,exist_ok=True)
 if not p.exists():
  with p.open('xb')as f:f.write(datos)
 assert sha(p)==code(datos),p
 return p
def guardar(p,d):
 def conv(t):
  if isinstance(t,(np.ndarray,np.generic)):return t.tolist()
  if isinstance(t,Path):return t.as_posix()
  raise TypeError(type(t))
 return poner(p,(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False,default=conv)+'\n').encode())
def leer_base():
 a=mundo()
 assert len(set(a.obj['ids']))==len(a.obj)
 pin=sha(ANT/'Baltic-Plantillas.zip')
 assert M['edicion']==ED and pin=='6ca7547974a6ac32047873360222e8e8644290dc4faa8ac9bd754e9e1fda2094' and len(M['archivos'])==27
 print(M['edicion'],MP,WP,A['alturas'],pin,len(M['archivos']),flush=True)
 with zipfile.ZipFile(ANT/'Baltic-Plantillas.zip')as plantillas:
  resumen={}
  for k in REFS:
   assert modelo(k)not in a.n and (pref(k)+'.pbo')not in M['archivos']
   raw=plantillas.read('Nuevos/'+k+'.zip')
   with zipfile.ZipFile(io.BytesIO(raw))as z:
    assert z.testzip()is None
    for n in z.namelist():
     assert n.startswith(k+'/') and '..'not in n and (T/'plantillas'/n).is_file()
     assert code(z.read(n))==sha(T/'plantillas'/n)
    template=code(z.read(k+'/'+k+'.blend'))
    p=ficha(k);h=cotas(k)
    assert h['id']==p['ref']==k and len(p['soleras'])==len(h['pasos'])==2
    rot=mat(p['giro'])
    assert np.allclose(rot[::2,::2],[p['eje_este'],p['eje_fondo']],atol=1.e-10)
    xyz=np.array([[float(v)for v in l.split()[1:]]for l in z.read(k+'/Solar.obj').decode('utf8').splitlines()if l.startswith('v ')])[:81]
    assert xyz.shape==(81,3)
    globales=xyz@rot+p['origen']
    error=np.max(abs(cot(globales[:,::2],a.h)-globales[:,1]))
    assert error<2e-6,(k,error)
    contactos=[]
    for s,l in zip(p['soleras'],h['pasos'],strict=True):
     assert abs(l['luz']-s['ancho'])<1e-5 and np.max(np.abs(np.array(s['centro'])-l['origen']))<1e-5
     base=np.array(s['centro'])@rot+p['origen']
     offset=cot(base[np.newaxis,::2],a.h)[0]-base[1]
     assert abs(offset)<1e-5,(k,l['nombre'],offset)
     contactos.append(dict(nombre=l['nombre'],xyz=base,ancho=l['luz'],rampa=l['largo'],error=offset))
    resumen[k]=dict(titulo=p['nombre'],lugar=p['ciudad'],origen=p['origen'],giro=p['giro'],kit=code(raw),plantilla=template,huella=[p['ancho'],p['fondo']],terreno=error,contactos=contactos)
    print(k,p['ciudad'],'error máximo mm',round(float(error)*1000,5),flush=True)
 print('ID inicial',int(a.obj['ids'].max())+1,flush=True)
 guardar(E/'parcelas.json',dict(mundo=WP,base=MP,terreno=A['alturas'],plantillas=pin,entradas=resumen,primer_id=int(a.obj['ids'].max())+1))
if __name__=='__main__':leer_base()
