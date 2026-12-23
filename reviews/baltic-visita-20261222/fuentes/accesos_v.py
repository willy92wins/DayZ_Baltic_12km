"""Vuelve a medir las rampas y el itinerario sobre las colisiones ODOL abiertas y el mobiliario."""
from comprobar_v import *
import encaje_o as eo
def idx(l):
 return A([[f.vertex_indices[0],f.vertex_indices[i],f.vertex_indices[i+1]] for f in l.faces for i in range(1,len(f.vertex_indices)-1)],int)
def parte(k,r,abierto=True):
 m=modelo_k(k);l=select_lod(m,r)
 n=idx(l);v=puntos(m,l)
 if r==GEOM and abierto:
  ds,_=gj(k)
  for s in l.named_selections:
   if s.name in ds:
    i=s.selected_vertices
    v[i]=engine(transform(**ds[s.name],phase=1.))
 out=[v[n]]
 if r==GEOM:
  for name,obj,p,R in hijos(l):
   a=next((x for x in obj.lods if kind(x)==r and x.faces),None)
   assert a is not None,name
   out.append((puntos(obj,a)@R+p)[idx(a)])
 return np.vstack(out)
class Forma:
 def __init__(self,k,abierto):
  self.v={};self.f={}
  for n,m in (('G',GEOM),('W',ROAD)):
   if k=='AL01' and n=='W':continue
   t=parte(k,m,abierto)
   self.v[n]=t.reshape(-1,3)
   self.f[n]=np.arange(len(t)*3).reshape(-1,3)
 def mundo(self,mx,modo):
  return self.v[modo]@mx[:9].reshape(3,3)+mx[9:]
def comprobar(k):
 a=REG[k];d=dict(ref=k,pose=a['matrix'],modelo=read(raiz(k)/'nativo.json')['sha'])
 test=eo.medir(d,Forma(k,True),terreno())
 test.update(base=read(E/'bidones.json')['salida'],anterior=M['mundo'])
 if k=='GR01':
  g=test['rodadura']
  print('Plano',g['plano'],'max',g['maximo'])
  test['rodadura']['cota_central']=g['plano']
  test['rodadura']['desviacion']=max(abs(A(l['tablero'])[abs(g['curva_x'])<=3.59]-.024).max()for l in g['perfil'])
 # Ensayo entre el tobillo y la cabeza sobre el plano de cada cierre, sin confundir el arranque de la rampa con la puerta.
 if registro(k)['puertas']:
  g0=parte(k,GEOM,False);g1=parte(k,GEOM,True)
  cerrados=[];cache={}
  for p in registro(k)['puertas']:
   if any(x['puerta']==p['paso'] for x in cerrados):continue
   z=p['base']
   if z not in cache:cache[z]=[eo.banda(g,z+.20,z+1.78) for g in (g0,g1)]
   geo,abierta=cache[z]
   der=A([1.,0.]) if p['axis']=='x' else A([0.,1.])
   ad=der[::-1];a=der*.5*(p['lo']+p['hi'])+ad*(p['mitad'][int(der[0])])
   linea=eo.sh.LineString([a-ad*.184,a+ad*.184])
   # Una recta de grosor cero cabe entre las dos hojas. Medir a ambos lados de la junta y con radio humano.
   cortes=[]
   for dist in (-.22,.22):
    recta=eo.sh.LineString(A(linea.coords)+dist*der)
    cortes.append(bool(geo.intersects(recta)))
   cerrados.append(dict(puerta=p['paso'],radio=.30,toca=geo.intersects(linea.buffer(.30)),dos_lados=cortes,distancia=geo.distance(linea),paso_abierto=abierta.distance(linea)))
  test['centro_cerrado']=cerrados
 save(RES/(k+'-encaje.json'),test)
 assert test['radio_comprobado']>=(1.30 if k=='GR01'else .35)
 assert all(u['toca'] and all(u['dos_lados']) and u['paso_abierto']>.30 for u in test.get('centro_cerrado',[]))
 for a in test['accesos']:
  assert a['encuentro']<.015 and a['hundido']<.01 and a['inclinacion']<.135 and a['superposicion']<.01,(k,a)
  # Los postes de la puerta abierta ocupan hasta 6,2 cm en cada jamba y limitan su luz real.
  assert a['libre']>a['luz']-(.125 if registro(k)['puertas'] else .02) and a['invasion']<.001,(k,a)
 if k=='GR01':assert g['desviacion']<.001 and g['superposicion']<.001 and g['maximo']<.06
if __name__=='__main__':
 for k in (sys.argv[1:]or KS):
  comprobar(k);modelo.cache_clear()