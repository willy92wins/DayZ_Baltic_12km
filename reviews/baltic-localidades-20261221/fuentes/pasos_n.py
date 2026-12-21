"""Control de los dos encargos sin edificio. Trayecto a través del futuro modelo y bordes de rodadura."""
from control_n import *
def medir_equipo(root,k):
 c=Ciudad(k);s=c.s;d=equipo(k)
 altas=[e for e in read(root/'registro.json')if e['k']==k]
 movidas=[e for e in read(root/'ajustes.json')if e['k']==k]
 solidos=[exterior(e)for e in altas if 'raiz'not in e]
 solidos.extend([g for t,g in s.fijos.values()if t in ('fijo','ribera','ferro','verde')])
 prev={e['id']for e in movidas}
 vv=[(p,r)for p,r,x in zip(s.xz,s.rad,s.verde) if x['ids']not in prev]
 for e in altas+movidas:
  if 'raiz'in e:vv.append((e['raiz'][::2],tipo_veg(N.index(e['path']))*norm(e['matrix'][:3])))
 for p,r in vv:solidos.append(sh.Point(p).buffer(max(r[0],.78*r[1]),quad_segs=18))
 base=d['p'];fr=giro(d['giro'])[1];ejes={t:g for t,w,g in c.ejes}
 if k=='P13':
  v=ejes['Báscula'];ruta=tomar(v,.15);ancho=3.2
  ang=sh.LineString([base+[-5,0],base+[5,0]])
  desv=max(v.distance(sh.Point(pp))for pp in tomar(ang,.1))
  assert desv<.125
  delta=elev(tomar(ang,.2))-d['cota']
  assert max(abs(delta))<.035
  for p in (ruta[0],ruta[-1]):assert min(g.distance(sh.Point(p))for t,g in s.vias if t=='caminos')<.012
 else:
  v=ejes['Frutales'];ancho=1.30
  pt=v.interpolate(v.project(sh.Point(base+[4.,-10.])))
  ruta=np.array([pt.coords[0],base+[.85,-6.8],base-3.1*fr,base,base+3.1*fr,base+[3.7,2.6],base+[5.3,1.85],base+[5.5,-1.8],base+[4.7,-6.5],pt.coords[0]])
  assert sh.LineString(ruta[2:5]).length>=6.19 and sh.LineString(ruta[4:]).distance(sh.Polygon(d['huella']))>.65
 paso=sh.LineString(ruta)
 distancia=np.asarray(sh.distance(solidos,paso)); i=int(np.argmin(distancia))
 perfiles=tomar(paso,.21);altura=elev(perfiles)
 pendiente=max(abs(np.diff(altura))/norm(np.diff(perfiles,axis=0)))
 print(k,'libre a cada lado',round(distancia[i],4),'pendiente',round(pendiente,5),'limita',np.round(np.asarray(solidos[i].bounds)-np.tile(base,2),2))
 assert distancia[i]>ancho/2 and pendiente<.19
 med=dict(ref=d['ref'],ancho=ancho,recorrido=ruta,distancia_min=distancia[i],pendiente=pendiente)
 if k=='P13':med.update(desviacion_m=desv,desnivel_en_base_m=[min(delta),max(delta)])
 return med
def ambos(n):
 p=T/n;res=[medir_equipo(p,k)for k in EQUIPOS]
 save(p/'pasos-exteriores.json',dict(mundo=read(p/'wrp.json')['wrp'],pasos=res))
if __name__=='__main__':ambos(sys.argv[1])
