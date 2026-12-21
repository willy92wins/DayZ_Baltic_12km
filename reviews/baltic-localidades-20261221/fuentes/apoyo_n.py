"""Cruce independiente de los pisos y las huellas leídos de cada P3D con las caras reales del terreno."""
from obra_n import *
def medir_piso(d,m):
 if not d.get('suelo_util',True):return None
 f=forma(d['path'])
 w=f.mundo(m,'W');tri=w[f.f['W']]
 partes=np.abs(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])[:,1])*.5
 pp=tri[(partes>.17)&(np.ptp(tri[:,:,1],axis=1)<.055)&(tri[:,:,1].mean(1)>d['piso']-.075)&(tri[:,:,1].mean(1)<d['piso']+.38)]
 if not len(pp):return None
 pos=np.vstack([pp.reshape(-1,3),pp.mean(1),((np.roll(pp,1,1)+pp)*.5).reshape(-1,3)])
 return float((pos[:,1]-elev(pos[:,::2])).min())
def verificar(origen):
 data=read(T/origen/'plano.json');edif=[];objetos=[];conflictos=[];pisos=[]
 for k in BLOQUE:
  casas=read(T/data['parcela']/(k+'.json'));edif.extend(casas)
  for d in casas:
   z=medir_piso(d,d['matrix'])
   if z!=None:pisos.append(z)
   if (z==None and d.get('suelo_util',True))or (z!=None and z<-.003):print('piso',d['ref'],d['n'],z,d['piso'],d['desde_suelo'])
  todo=casas+read(T/origen/(k+'.json'));objetos.extend(todo)
 gs=[exterior(d)for d in objetos]
 a=sh.STRtree(gs)
 u,v=a.query(gs,predicate='dwithin',distance=.05)
 for i,j in zip(u,v):
  if i>=j:continue
  ar=gs[i].intersection(gs[j]).area
  if ar>.0001:conflictos.append((objetos[i]['ref'],objetos[j]['ref'],ar))
 print('intersección',len(conflictos),conflictos[:15]);print('edificios',len(edif),'portales',sum(len(q['salidas'])for q in edif),'objetos',len(objetos),'pisos',len(pisos),min(pisos),'umbral',max(q['escalon']for q in edif))
 for k in EQUIPOS:
  b=equipo(k);g=sh.Polygon(b['huella'])
  c=Ciudad(k)
  print(k,b['ref'],round(np.ptp([b['min'],b['max']]),4),'huella',g.distance(gs[a.nearest(g)]),'vías',[(t,round(g.distance(v)-RETIRO[t],2))for t,v in c.s.vias if v.distance(g)<15],[(t,round(g.distance(v)-w,2))for t,w,v in c.ejes])
if __name__=='__main__':verificar(sys.argv[1])
