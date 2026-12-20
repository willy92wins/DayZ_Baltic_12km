"""Verificación sobre objetos releídos del mundo, con la vegetación y las clases de cada puesto."""
from puestos20 import *
from sembrar20 import PLAN6,replanteo
from lotes20 import activa,ORIG
from cuatro import ens,WRP
def fronda(i,l,regions,o):
 x,z,g=PLAN6[i-1][1:]if i<7 else(0.,0.,0.)
 centro=l.w([x,z])
 m=giro(l.a+g)
 def localizacion(q):return (q-centro)@m.T
 partes=[]
 for r in regions:
  s=forma(r['nombre']);v=s.mundo(r['matrix'])
  partes.append(sh.convex_hull(sh.multipoints(localizacion(v[:,::2]))))
 huella=sh.union_all(partes);a,b,c,d=huella.bounds
 frente=sh.box(max(a,-1.15),b-(2.05 if i==9 else 1.24),min(c,1.15),b)
 hmax=max(2.12,max(forma(r['nombre']).aabb()[1,1] for r in regions)+.17)
 controles=[dict(distancia=25.,id=None)for k in range(4)]
 for r in o:
  j=r['model']
  if j not in GR:continue
  p=localizacion(raiz(r)[::2])
  if min(z.distance(sh.Point(p))for z in [huella,frente])>GR[j]['copa']*np.linalg.norm(r['matrix'][:3])+2.5:continue
  s=forma(N[j]);assert s.sha==GR[j]['sha']
  for h,k in enumerate(['V','G']):
   if k not in s.v:continue
   v=s.mundo(r['matrix'],k);f=v[s.f[k]]
   f=f[(f[:,:,1].min(1)<l.y+hmax)&(f[:,:,1].max(1)>l.y-.46)]
   if not len(f):continue
   pol=sh.convex_hull(sh.multipoints(localizacion(f[:,:,::2])))
   for idx,z in enumerate([huella,frente]):
    dv=float(sh.distance(pol,z).min())
    if dv<controles[h*2+idx]['distancia']:controles[h*2+idx]=dict(distancia=dv,id=int(r['ids']),modelo=N[j])
 return dict(zip(('vista','vista_frente','colision','colision_frente'),controles))
def reunir(items,i):
 return [q for q in items if q['ref'].startswith('Oficio.%02d'%i)or (i==12 and q['ref']=='P14.alero')]
def ver(root):
 esc=read(root/'seleccion.json')
 items=read(root/'registro.json')+read(root/'sustituciones.json')
 src=ens.Mundo(root/'intervencion/nativo/output'/WRP)
 assert code(src.buf)==read(root/'intervencion/recibo.json')['salida']
 rutas=list(N)+[r for r in src.n if r not in set(N)]
 inv=ens.inventario(rutas)
 assert inv==read(root/'wrp.json')['inventario'] and set(rutas)==set(N)|{r['path']for r in items}
 assert ens.vv.LARGE_MODEL_INVENTORIES.setdefault(len(rutas),inv)==inv
 w=ens.Mundo(root/'final'/WRP)
 assert w.n==rutas
 assert code(w.buf)==read(root/'wrp.json')['wrp']and code(w.h.tobytes())==esc['terreno']
 assert w.n[:len(N)]==list(N) and sha(ORIG)==esc['paquetes']
 tabla={q[3]%0x400000:(q[0],q[1]) for q in w.atributos}
 salida={}
 for i in range(1,17):
  l=PLAN6[i-1][0]if i<=6 else DIEZ[i];d=activa(i)
  lote=reunir(items,i)
  assert len(lote)==(len(grupo(i))+(i==12))
  for r in lote:
   idx=np.flatnonzero(w.obj['ids']==r['id']);j,=idx
   o=w.obj[j];n=w.n[o['model']]
   assert r['indice']==j and n==r['path'] and np.array_equal(o['matrix'],r['matrix'])
   if n==ALERO:continue
   nom,modelo=tabla[r['id']%0x400000]
   assert nom.casefold()==r['nombre'].casefold()and modelo==n and d['modelos'][r['nombre']]==n
   assert d['paquete']['compilado'][n.split('/',1)[1]]==r['sha']
  med=replanteo(lote[0],i) if i<=6 else medir(i,lote)
  x,z=lote[0]['origen'][::2];mx=w.obj['matrix']
  sel=(abs(mx[:,9]-x)<28)&(abs(mx[:,11]-z)<28)
  entorno=fronda(i,l,lote,w.obj[sel])
  print('Banco',i,[(round(t['distancia'],2),t['id'])for t in entorno.values()],flush=True)
  salida['%02d'%i]=dict(piezas=[q['id']for q in lote],control=med,vegetacion=entorno)
 assert len(salida)==16 and sum(len(q['piezas']) for q in salida.values())==21
 assert all(v['vegetacion']['colision']['distancia']>.05 for v in salida.values())
 save(root/'oficios.json',dict(mundo=code(w.buf),grupos=salida))
if __name__=='__main__':ver(Z/sys.argv[1])
