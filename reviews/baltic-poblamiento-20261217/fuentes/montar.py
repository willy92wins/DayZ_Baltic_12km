from replantar import *
from calzada import cargar,CARPETA
def xyzp(p,y):return np.array([p[0],y,p[1]])
def apoyada(a,uv):
 dx,dz=uv
 horiz=loc3(a)
 x=un(horiz[0]+np.array([0.,dx,0.]))
 z=un(horiz[2]+np.array([0.,dz,0.]))
 n=un(np.cross(z,x))
 return np.stack([x,n,un(np.cross(x,n))])
def ajuste(q,h,g):
 r=loc3(q.a);esc=q.escala
 if q.uso=='cerca':
  w=max(abs(pt[0])for pt in q.q['puntos'])
  y1,y2=coords(h,[q.rel(-w,0.),q.rel(w,0.)])
  dx=(y2-y1)/(2*w)
  esc=math.hypot(1.,dx)
  r=apoyada(q.a,(dx,0.))
  y=(y1+y2)*.5-.023
 elif q.uso=='verde':
  y=coords(h,q.p)-.034
 elif q.k.startswith(('lamp_','power_pole')):
  y=coords(h,q.p)-.034
 elif q.uso=='calle':
  y=g[clave(q)]-.009
 elif q.uso in ('vivienda','negocio','taller','servicio') or (q.uso=='anexo' and q.q['visual'][0][1]<-.23):
  y=g[clave(q)]
  if q.k.startswith('houseblock_'):y+=.035
  if q.k=='shed_m1':y-=.016
 else:
  # Ajuste rígido del plano de apoyo, incluidas ruedas, patas y los laterales del casco.
  s=q.cuerpo
  puntos=sh.get_coordinates(sh.segmentize(s,.59))[:-1]
  p=np.vstack([q.p,puntos])
  local=q.a_local(p)
  valores=coords(h,p)
  coef=np.linalg.lstsq(np.c_[local,np.ones(len(p))],valores,rcond=None)[0]
  maximo=.225 if q.uso=='barca' or q.k.startswith(('wreck_','misc_timbers','misc_wood'))else (.085 if q.uso=='anexo'else .15)
  # Los objetos ligeros pueden seguir la cuesta. Los verticales se ajustan solo en altura.
  if q.k.startswith(('misc_notice','busstop_','misc_postbox','misc_advert','misc_well')):maximo=0.
  inc=coef[:2]*min(1.,maximo/max(norm(coef[:2]),.00001))
  r=apoyada(q.a,inc)
  dif=valores-local@inc
  sep=-.014
  if q.k.startswith(('wreck_','misc_timbers','container_')):sep=-.024
  if q.uso=='barca':sep=-.054
  if q.k.startswith(('misc_well','misc_sandbox','misc_greenhouse')):sep=0.
  y=np.quantile(dif,.27)+sep
  if q.k=='misc_pallets3':y-=.02
 y=float(y+q.nivel);r=r*esc
 assert np.max(abs(r@r.T-np.eye(3)*esc**2))<.00001 and np.linalg.det(r)>0.
 pivot=xyzp(q.p,y)+(matriz(q.q['centro'])-q.c)@r
 return np.r_[r.ravel(),pivot].astype('f'),y
def mundo(q,mat,v):
 r=matriz(mat[:9]).reshape(3,3)
 return (matriz(v)-q.q['centro'])@r+mat[9:]
def montar(li,h,g):
 pro=[]
 for o in li:
  if o.futuro:continue
  mat,y=ajuste(o,h,g)
  row=dict(ref=o.ref,loc=o.loc,uso=o.uso,matrix=mat,height=y,path=o.q['path'],sha=o.q['sha'])
  assert norm(mundo(o,mat,o.c)-xyzp(o.p,y))<.0013
  pro.append(row)
 pro+=cargar(TALLER/CARPETA,h)
 for i,o in enumerate(pro):o['id']=sitios()['ma']+i+1
 return pro
def diagnostico(li,items,h):
 d={o.ref:o for o in li}
 bad=[];suelo0=[]
 for t in items:
  if t['uso']=='rodadura':continue
  o=d[t['ref']];mat=t['matrix'];row=None
  if o.uso=='cerca':
   p=mundo(o,mat,o.q['puntos'])
   dif=p[:,1]-coords(h,xz(p))
   assert np.max(abs(dif+.023))<.0075,(t['ref'],dif)
  elif o.uso in ('servicio','vivienda','negocio','anexo','taller','detalle','carga','barca','calle'):
   if o.k.startswith(('lamp_','power_pole')):continue
   v=sh.get_coordinates(sh.segmentize(o.cuerpo,.68))
   aux=o.a_local(v)+o.c[::2]
   y=max(o.q['visual'][0][1],-.07)
   p=mundo(o,mat,np.column_stack([aux[:,0],np.full(len(aux),y),aux[:,1]]))
   dif=p[:,1]-coords(h,xz(p))
   row=(float(max(dif)),o.ref,o.k,float(min(dif)),o.uso)
   if dif.max()>.027 and o.q['visual'][0][1]>-.23:bad.append(row)
   suelo0.append(row)
 assert len(items)==len(li)-4+len([q for q in items if q['uso']=='rodadura'])
 print('contactos cortos',len(bad),[(j[1],j[2],round(j[0],3),round(j[3],3))for j in sorted(bad,reverse=True)[:11]])
 print('enterrados',[(j[1],j[2],round(j[3],3))for j in sorted(suelo0,key=lambda j:j[3])[:9]])
 return suelo0
def trabajo():
 li=traer()
 h,g=firme()
 items=montar(li,h,g)
 print('altas',len(items),'modelos',len(set(t['path'] for t in items)),Counter(t['uso'] for t in items))
 res=diagnostico(li,items,h)
 (D0/'implantar.json').write_bytes(enc(items))
 (D0/'apoyos.json').write_bytes(enc(res))
if __name__=='__main__':trabajo()
