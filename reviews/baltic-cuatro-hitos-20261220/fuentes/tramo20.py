"""Releer las piezas vecinas tal como las vio el jugador. Caché limitada de mallas de consulta."""
from cuatro import *
from campo20 import DAT,EV,read,N,code,sha,outdata
import collections
def obtener():
 a=read(REV.parent/'baltic-kingisepp-plaza-20261219/evidencia/Baltic-Hitos.json')
 assert a['mapa']==PARENT and a['mundo']==ANT['mundo']
 paths=[q['registro']['path'] for q in a['lotes']if q['id']in ('M01','B01','U01')]+[q['path'] for q in a['entornos']if q['ref']in ('B01','U01')]
 paths+= [n for n in N if n.endswith(('baltic_m01_acceso.p3d','baltic_m01_plazoleta.p3d'))]
 ar=collections.defaultdict(list)
 for path in paths:
  ar[PBO if path.startswith(WORLD+'/')else path.split('/')[0]+'.pbo'].append(path)
 for uid,pkg in ar.items():
  if all((DAT/'apoyos'/n).exists()for n in pkg):continue
  assert uid in ANT['archivos']
  path=BASE/uid;h,ta,at=table(path)
  with path.open('rb') as f:
   for n in pkg:
    k=n[len(WORLD)+1:] if uid==PBO else n.split('/',1)[1]
    b=get(f,ta[k]);assert b[:4]==b'ODOL'
    outdata(DAT/'apoyos'/n,b)
    print(n,len(b),flush=True)
 reg=read(EV/'posiciones-07.json')
 for q in reg:
  if q['ref']in ['L0318.1','Entorno.M','Entorno.G','L2124']:
   n=q['path']
   f=(Z/'piezas05/native/output'/Path(n).name if n.startswith(WORLD)else PRO/n)
   d=DAT/'apoyos'/n
   if not d.exists():outdata(d,f.read_bytes())
   assert sha(d)==q['sha']
   print(n,flush=True)
 esc=read(Z/'terrenos07/seleccion.json')
 assert [q['id']for q in esc['nuevos']]==[q['id']for q in reg]and len(reg)==288
 outdata(DAT/'sector07.json',(Z/'terrenos07/seleccion.json').read_bytes())
 print('selección',esc['terreno'],flush=True)
if __name__=='__main__':obtener()
