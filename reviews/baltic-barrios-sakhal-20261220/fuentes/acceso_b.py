"""Medidas sobre el ejemplar que usa el mundo, incluyendo los tramos bajo los dos pies."""
from obra_b import *
from copy import copy
def instancia(d):
 c=copy(prototipo(d['tipo']))
 assert d['path']==c.n and c.f.sha==d['sha']
 c.d=d;c.uid=d['id'];c.m=m=np.array(d['matrix'])
 c.o,c.r=marco(m,c.f);c.b=c.o[::2];c.rot=c.r[::2,::2]
 return c
def elevar(xz,h,ts):
 for tr in ts:
  o=tr[0,::2];m=tr[1:,::2]-o
  if abs(np.linalg.det(m))<1e-10:continue
  uv=(xz-o)@np.linalg.inv(m)
  ok=(uv.min(1)>=-1.e-6)&(uv.sum(1)<=1.000001)
  h[ok]=np.maximum(h[ok],tr[0,1]+uv[ok]@(tr[1:,1]-tr[0,1]))
def piso_vial(g,pavimentos):
 xy=sh.get_coordinates(g.interpolate(np.linspace(0,g.length,1+math.ceil(g.length/.027))))
 dif=unidad(np.gradient(xy,axis=0))[:,::-1]*[1,-1]
 p=np.vstack([xy,xy+.25*dif,xy-.25*dif])
 h=cot(p,H)
 for b,ts in pavimentos:
  if b.distance(g)>.76:continue
  pts=ts[:,:,::2]
  elevar(p,h,ts[((pts.max(1)>=p.min(0))&(pts.min(1)<=p.max(0))).all(1)])
 z=h.reshape(3,len(xy));return z,xy
def verificar_casa(d,otros,verde,radio,viales):
 c=instancia(d);pasos0=ruta(d['tipo']);med=list(pasos(c,pasos0))
 plano=sh.LineString(pasos0);ac=sh.LineString(d['acceso'])
 portal=sh.LineString(np.vstack([d['acceso'][:-1],alzado(d,pasos0)]))
 cuerpo=sh.convex_hull(sh.multipoints(np.vstack([c.f.mundo(c.m,t)[:,::2]for t in ('V','G','W')])))
 assert cuerpo.hausdorff_distance(casa(d))<.035
 def otras(g):
  if not otros:return 100.,'---'
  return min([(v.distance(g),str(k))for k,v in otros if not v.is_empty]+[(100.,'---')])
 def arb(g,clase):
  if not len(verde):return 100.
  return float((sh.distance(verde,g)-radio[:,clase]).min())
 dm,m=otras(cuerpo);de,o=otras(portal)
 piso_arbol=min(arb(portal,0),arb(portal,1));edif_arbol=arb(cuerpo,2)
 doors=[]
 for p in c.doors:
  if not p.humana:continue
  # Cada extremo y el arco completo entre cerrada y abierta.
  w=p.giro();det=c.muebles.distance(w)
  g=sh.transform(w,c.world)
  puntas=[sh.Point(p.pivote),sh.Point(2*np.array(p.area.centroid.coords[0])-p.pivote)]
  cerco=w.intersection(c.muros).difference(unir([v.buffer(.235)for v in puntas])).area
  doors.append(dict(n=p.i,accion=c.a3(p.accion),ancho=p.area.length/2,altura=p.luz,frente=p.en(1).distance(plano),mueble=det,arbol=arb(g,0),vecino=otras(g)[0],fuera_jamba_m2=cerco))
 assert sorted(v['n']for v in doors)==sorted(set(i for t in med for i in t['paso']))
 z,xy=piso_vial(ac,viales)
 h_ext=float(np.max(abs(np.diff(z,axis=1))));h_int=max(e['salto']for e in med)
 sol=np.asarray(c.f.v['G']);foot=sol[sol[:,1]<-.35];apoyo=c.h(foot[:,::2])-foot[:,1]
 g0=np.array(MED[d['tipo']]['cotas']);g0=g0[g0[:,1]>=({'201':-.002,'103':.145,'107':.10}.get(d['tipo'][1:],.045))]
 gap=g0[:,1]-c.h(g0[:,::2])
 # Toma de posición con las puertas abiertas. Recoger el tramo interior en los dos sentidos si consta de una sola entrada.
 r=np.array(pasos0)
 if d['tipo'][1:] in ('101','103','104'):r=np.vstack([r,r[-2::-1]])
 pts=np.zeros((len(r),3));pts[:,::2]=r;pts[:,1]=piso(c,r)
 pie=c.a3(pts);first=np.array([xy[0,0],z[0,0],xy[0,1]])
 sec=[int(q)for f in med for q in f['paso']]
 if len(r)>len(pasos0):sec+=sec[::-1]
 return dict(id=d['id'],k=d['k'],ref=d['ref'],localidad=d['localidad'],clase=d['clase'],tipo=d['tipo'],casa=d['path'],orden=sec,puertas=doors,calle=first,pies=pie,altura=c.o[1],acceso_m=ac.length,interior_m=plano.length,fachada=dm,otro_edificio=m,externos=de,externo=o,arbol=piso_arbol,copa=edif_arbol,margen=min(v['fijo']for v in med),suelo_min=gap.min(),apoyo_min=apoyo.min(),pendiente=d['grad'],peldaño=h_int,salto_vial=h_ext,muebles=len(c.ref))
def revisar(datos,filas=None):
 resultados=[]
 for k in POB:
  sel=[q for q in datos if q['k']==k]
  viviendas=[d for d in sel if 'tipo'in d]
  s=Solar(k)
  if filas is None:
   mov={d['id']:d for d in sel if d.get('especie') and 'antes'in d}
   plantas=s.verde.copy()
   for v in plantas:
    if int(v['ids'])in mov:v['matrix']=mov[int(v['ids'])]['matrix']
   new=[d for d in sel if d.get('especie') and 'antes'not in d]
   mas=np.zeros(len(new),ca.DTYPE)
   for i,d in enumerate(new):
    mas[i]['matrix']=d['matrix'];mas[i]['model']=N.index(d['path'])
   plantas=np.r_[plantas,mas]
  else:plantas=filas(k)
  pts,es,rad,tip=datos_plantas(plantas);ver=sh.points(pts[:,::2]);rad[:,1]*=.84;rad[:,2]=rad.max(axis=1)
  pav=calle.leer(s)
  fijos=[(int(s.row(j)['ids']),g)for j,(tag,g)in s.fijos.items()if j not in pav and int(s.row(j)['ids'])!=KASA]
  mobiliario=[(d['id'],exterior(d))for d in sel if not ('especie'in d or 'tipo'in d)]
  viales=[(s.fijos[j][1],np.array(v['superficie']))for j,v in pav.items()]
  for d in viviendas:
   v=verificar_casa(d,fijos+mobiliario+[(x['id'],casa(x))for x in viviendas if d['id']!=x['id']],ver,rad,viales)
   resultados.append(v)
 return resultados
def cifras(res):
 ds=[(r,p)for r in res for p in r['puertas']]
 print('Tipos',len(set(r['tipo']for r in res)),'casas',len(res),'puertas',len(ds),'muebles y accesorios',sum(r['muebles']for r in res))
 for k in ('fachada','externos','arbol','copa','margen','suelo_min','apoyo_min','pendiente','peldaño','salto_vial'):
  print(k,sorted([(round(float(r[k]),4),r['ref'])for r in res],reverse=k in ('pendiente','peldaño','salto_vial'))[:3])
 for k in ('frente','mueble','arbol','vecino','fuera_jamba_m2'):
  print(k,sorted(set((round(float(p[k]),5),r['tipo'],p['n'])for r,p in ds),reverse=k=='fuera_jamba_m2')[:3])
if __name__=='__main__':
 plan=read(T/sys.argv[1]/'obra.json')
 r=revisar(plan['nuevos']+plan['cambios'])
 cifras(r);save(T/sys.argv[1]/'estimacion.json',r)
