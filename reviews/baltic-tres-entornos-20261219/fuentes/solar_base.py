"""Edición local de las tres inmediaciones, en marcos de edificio X derecha, Z fondo, cota."""
from pathlib import Path
import sys
FASE=Path(__file__).resolve().parents[2]/'baltic-tres-hitos-20261219'
sys.path.insert(0,str(FASE/'fuentes'))
import accesos_hitos as ant
from accesos_hitos import *
F=Path(__file__).resolve().parent
sys.path.insert(0,str(F))
R=F.parent;E=R/'evidencia'
Z=Path('E:/codex-tmp/baltic-entornos-1912')
os.environ['BALTIC_SCRATCH']=str(Z)
DAT=Z/'datos';PRIV=Z/'base';MAPA=DAT/WRP
OUT=ROOT/'outputs/Baltic-Tres-Entornos'
MAP='a24ca10d4575eb5b731280abe4b51e98a78b441afb6b0d029b1b826cea222c68'
PIN='b9b74285a2581a016a2c7e027fc90edccfa3356909b98b753acaf6f927549bb4'
IN=ARCH/MAP[:8]
NAME='Baltic-Entornos'
ALB='Baltic-Entornos.json'
MAN0='Baltic-Tres-Hitos.json'
OLD=read(FASE/MAN0)
assert sha(FASE/MAN0)==PIN and OLD['mapa']==MAP and OLD['probado_en_cliente']
assert OLD['mundo']=='ef27ffea8655d9adb227a6d56d0e30e2dae892b6c727fb5111ea0734bda90223'
assert OLD['edicion']=='cdc6c799eeb75a1f954786f53758860edf3c916314af4d7aba667d54e92d070d'
assert OLD['malla_sin_regenerar'] and OLD['malla']==ant.OLD['malla']
assert OLD['terreno']['objetos']==2586002 and OLD['integrados']==['M01',*IDS]
vv.LARGE_MODEL_INVENTORIES.setdefault(OLD['terreno']['catalogo'],OLD['terreno']['inventario'])
MAT={r['ref']:np.array(r['matrix']) for r in OLD['registros']}
GIRO={k:m[:9].reshape(3,3)[::2,::2] for k,m in MAT.items()}
def red(k,p):return np.array(p)@GIRO[k]+MAT[k][9::2]
def dentro(k,p):return (np.array(p)-MAT[k][9::2])@np.linalg.inv(GIRO[k])
def enplanta(k,g):
 a,b,c,d=GIRO[k].ravel()
 x,y=MAT[k][9::2]
 return affine_transform(g,[a,c,b,d,x,y])
def convertir(k,g):
 a,b,c,d=np.linalg.inv(GIRO[k]).ravel()
 x,y=dentro(k,[0,0])
 return affine_transform(g,[a,c,b,d,x,y])
@lru_cache(None)
def suelo():
 a=np.load(DAT/'suelo.npy',allow_pickle=False)
 assert code(a.tobytes())==OLD['terreno']['alturas']
 return a
def altura(k,p):return coords(suelo(),red(k,p))-MAT[k][10]
@lru_cache(None)
def datos(k):return read(DAT/(k+'.json'))
@lru_cache(None)
def vecinos(k):
 d=datos(k)['piezas']
 for o in d.values():
  for f in ('vis','paso','geo'):o[f]=sh.from_wkb(o[f])
 return d
@lru_cache(None)
def rutas(k):return {s:sh.LineString(q['p'])for s,q in datos(k)['rutas'].items()}
def partir():
 if not __debug__:raise RuntimeError('No desactivar los contrastes')
 assert sha(IN/MAN0)==PIN
 assert sha(IN/'Baltic-Hitos.json')==OLD['material_entrega']['Baltic-Hitos.json']['sha256']
 a=read(IN/'Baltic-Hitos.json')
 assert a['mapa']==MAP and [e['registro']for e in a['lotes'][1:]]==OLD['registros']
 bb=(IN/OLD['fichero']).read_bytes()
 assert code(bb)==MAP and len(bb)==OLD['bytes']
 print('Leyendo mod jugado',MAP[:8],flush=True)
 with zipfile.ZipFile(io.BytesIO(bb))as ar:
  assert sorted(ar.namelist())==sorted(RUTA+k for k in OLD['archivos'])
  for k,h in OLD['archivos'].items():
   path=PRIV/k
   data=ar.read(RUTA+k);assert code(data)==h
   hd,ta,at=pbo_table(io.BytesIO(data),len(data))
   if k==PBO:
    assert len(ta)==12586 and at['prefix'].replace(chr(92),'/').lower()==WORLD
    ctrl={WRP:OLD['mundo'],NM:OLD['malla'],'config.bin':OLD['config']}
    for n,pin in ctrl.items():
     o=ta[n];b=data[o.offset:o.offset+o.size];assert code(b)==pin
     if n!=NM:grabar(DAT/n,b)
     del b
    save(DAT/'tabla.json',dict(atributos=at,archivos={k:[u.offset,u.size]for k,u in ta.items()}))
   grabar(path,data)
   print(k,len(ta),h[:12],flush=True)
   del data
 del bb
 w=ens.Mundo(MAPA)
 assert code(w.buf)==OLD['mundo']and code(w.h.tobytes())==OLD['terreno']['alturas']
 assert len(w.obj)==2586002 and max(w.obj['ids'])==19402538
 assert code(w.carretera)==OLD['terreno']['red']
 buf=io.BytesIO();np.save(buf,w.h,allow_pickle=False);grabar(DAT/'suelo.npy',buf.getvalue())
 save(DAT/'nombres.json',w.n)
 save(E/'base.json',dict(mapa=MAP,mundo=OLD['mundo'],malla=OLD['malla'],edicion=OLD['edicion'],config=ctrl['config.bin'],pbo=OLD['archivos'],registro=OLD['registros'],turnos=[r['run']for r in OLD['visitas']]))
 print('Mundo',len(w.obj),'objetos',len(w.n),'modelos',flush=True)
if __name__=='__main__':partir()
