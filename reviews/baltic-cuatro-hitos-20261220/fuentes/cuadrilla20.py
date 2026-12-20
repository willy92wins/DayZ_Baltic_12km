"""Composición de los emplazamientos. Pivote de modelado, centro ODOL y centro de spawner se registran por separado."""
from solares20 import *
def asentado(s,xy,a,clavar=.012):
 # Aproxima un plano por los apoyos del modelo. Evita bascular postes y edificios.
 v=s.v['V'];an=s.aabb()
 q=v[v[:,1]<max(.07,an[0,1]+.05)][:,::2]
 if not len(q):q=np.zeros((1,2))
 q=np.unique(q.round(2),axis=0)
 q=q if len(q)<12 else np.asarray(sh.get_coordinates(sh.multipoints(q).convex_hull))
 hs=cot(xy+q@giro(a),alturas()[0])
 rot=mat(a)
 if len(q)>=3 and an[0,1]>-.18 and an[1,1]<3.:
  b,c,y=np.linalg.lstsq(np.c_[q,np.ones(len(q))],hs,rcond=None)[0]
  if np.linalg.matrix_rank(np.c_[q,np.ones(len(q))])==3:
   rot=mat(a,*np.degrees(np.arctan(np.clip([c,b],-.13,.13))))
 base=np.c_[q[:,0],np.zeros(len(q)),q[:,1]]@rot
 val=cot(xy+base[:,::2],alturas()[0])-base[:,1]
 return rot,float(np.min(val)-clavar)
def apoyo_casco(n,R,lugar,w=.055):
 # Plano inferior de la quilla sobre cada travesaño. Corta los triángulos por las dos aristas.
 s=forma(n);t=(s.v['V']@R)[s.f['V']]
 pts=t.reshape(-1,3)
 partes=[pts[(abs(pts[:,2]-lugar)<w)&(abs(pts[:,0])<.744),1]]
 u=np.roll(t,-1,axis=1)-t
 for z in (lugar-w,lugar+w):
  p=np.divide(z-t[:,:,2],u[:,:,2],out=np.full(u.shape[:2],-1.),where=abs(u[:,:,2])>1.e-7)
  ok=(p>=0)&(p<=1)
  a=t[ok]+p[ok,None]*u[ok]
  partes.append(a[abs(a[:,0])<.744,1])
 return float(min(np.concatenate(partes)))
class Brigada:
 def __init__(self):self.objs=[];self.info={}
 def pon(self,l,n,x,z,g=0,h=None,t='ambiente',R=None,ref=None,base=False,clavar=.012):
  s=forma(n);q=l.w([x,z]);a=l.a+g
  if h is None:
   assert R is None
   R,y=asentado(s,q,a,clavar)
  else:
   if R is None:R=mat(a)
   y=h+l.y
  orig=np.array([q[0],y,q[1]])
  if base:orig-=s.c@R
  m=s.matrix(orig,R);i=len(self.objs)
  obj={'id':19402633+i,'ref':ref or f'{l.n}{i:03d}','zona':l.n,'nombre':n,'uso':t,'path':s.r,'sha':s.sha,'matrix':m,'origen':orig,'local':[float(x),float(z),float(y-l.y)],'rumbo':a}
  self.objs.append(obj)
  return obj
 def recinto(self):
  # Los 32 elementos de arquitectura y control conservan la planta del ensayo.
  for i,n,e,y,g in local_k():
   s=forma(n);x,z=e;ratio=1.;a=K.a+g
   if i<32:
    if i in (12,24):
     v=(s.v['V']-s.c)@mat(g);b=v[v[:,1]<v[:,1].min()+.15]
     y=float(np.min(suelo(K,b[:,::2]+e)-b[:,1])-K.y+.019)
    if i==31:
     # El UAZ estaba apoyado en la tierra de Kamenka.
     v=(s.v['V']-s.c)@mat(g);b=v[v[:,1]<v[:,1].min()+.13]
     y=float(np.min(suelo(K,b[:,::2]+e)-b[:,1])-K.y-.023)
    self.pon(K,n,x,z,g,h=y,t='control'if i>6 else 'recinto',ref=f'P10.{i:03d}',base=True)
   else:
    # Mantener las dos orillas y los grupos originales. Los carrizos buscan el lecho estacional.
    if n=='KPR_Cana':
     z*=.43+.139*math.sin(1.71*i)
     x*=1.1+.08*math.cos(.551*i)
     ratio=.63+.12*math.sin(3.21*i)
    elif n.startswith('KPR_Roca'):
     x+=.19*math.sin(i*1.49);z+=.24*math.cos(.7*i)
     ratio=.94+.15*math.cos(i*2.83)
    elif n=='KPR_Alto'and i in (112,113,119):
     z-=2.2
    if i==106:x+=3.53;z+=1.02
    if i==108:z+=3.8
    if i==109:x-=1.39;z+=.57
    if i==115:x-=1.62;z+=.92
    if i==104:x-=3.9;z-=2.
    if i==105:x+=3.7;z-=2.3
    if i in (120,121):z-=.9
    # Matriz centrada en la raíz y altura referida al nuevo relieve.
    R=mat(a)*ratio
    u=e if i<32 else np.array([x,z])-(s.c@mat(g)*ratio)[::2]
    rocas=n.startswith('KPR_Roca')
    ent=(-.26 if rocas else -.054)
    if n=='KPR_Cana':ent=-.35
    if n=='KPR_Alto':ent=-.14
    if rocas:
     t=suelo(K,u+np.array([[.46,0],[-.46,0],[0,.46],[0,-.46]]))
     ent=-float(np.ptp(t))*.25-.08
    dep=suelo(K,u)-K.y+ent
    self.pon(K,n,*u,g,h=dep,t='rocas' if rocas else 'ribera',R=R,ref=f'P10.{i:03d}')
  assert len(self.objs)==124
 def edificios(self):
  self.pon(A,'Land_Koporie_Estacion',0.,0.,h=0,t='estación',ref='L0910.A')
  self.pon(I,'Land_Koporie_Entrada',0.,0.,h=-.034,t='entrada',ref='L0910.I')
  self.pon(T,'Land_Koporie_Memorial',0.,0.,h=-.024,t='memorial',ref='L0910.T')
  self.pon(V,'Land_Koporie_Izba',0.,0.,h=-.026,t='casa',ref='L0910.V1')
  self.pon(V,'Land_Koporie_Banya',-11.56,2.52,-45.,h=14.885-V.y,t='baño',ref='L0910.V2')
  self.pon(M,'Land_MGA_CTC',0.,0.,h=-.031,t='señales',ref='L2124')
  for i,(n,x,z,y,g)in enumerate([('Ahumadero',0,0,0,0),('Secadero',-.95,-5.62,-.003,5.72958),('Pescado',.825,0,3.069,-90)]):
   self.pon(G,'Land_BL_'+n,x,z,g,h=y,t='secado',ref=f'L0318.{i+1}')
 def varadero(self):
  f=.112 # pavimento de la carpintería
  # El conjunto de herramientas mantiene el eje de la mesa y el caldero.
  self.pon(S,'Land_BL_Vapor',3.529,-2.16,-90,h=f-.003,t='mesa de vapor',ref='P06.V')
  self.pon(S,'Land_BL_Brea',3.969,-3.56,36.6693,h=f-.001,t='caldero',ref='P06.B')
  self.pon(S,'Land_BL_Calafateo',3.529,-2.74,-90,h=f+.681,t='calafateo',ref='P06.C')
  self.pon(S,'Land_BL_Cabrestante',-.09,-7.72,1.03132,h=-.108,t='torno',ref='P06.T')
  # Se mantiene un único plano inclinado y un espaciamiento en 3D de 3,30 m.
  ang=3.218;R=mat(S.a,ang)
  s=forma('bl_varadero')
  bot=s.v['G'];bot=bot[bot[:,1]<.003]
  delta=[]
  for j in range(7):
   d=(j+.5)*3.3;z=-9.2-d*math.cos(math.radians(ang));y=2.106-d*math.sin(math.radians(ang))
   o=self.pon(S,'Land_BL_Varadero',0.,z,h=y-S.y,t='carriles',R=R,ref=f'P06.R{j+1}')
   p=o['origen']+bot@R
   delta.append(p[:,1]-cot(p[:,::2],alturas()[0]))
  self.info['traviesas']=[[float(v.min()),float(v.max())]for v in delta]
  loc=[-.97,1.09];orig=-.43
  silla='furniture/various/sawhorse_dz'
  c=forma(silla);alto=c.aabb()[1,1]-.003
  for i,z in enumerate(loc):
   self.pon(S,silla,-.36,orig+z,h=f-.003,t='caballetes',ref=f'P06.S{i}')
  n='boat_small1';R=mat(-90,19.)
  ds=[apoyo_casco(n,R,e)for e in loc]
  self.pon(S,n,-.30,orig,-90.,h=f+alto-max(ds)-.0018,t='barca en reparación',ref='P06.N',R=R@mat(S.a))
  self.info['quilla']=[d-max(ds)-.0018 for d in ds]
 def base(self):
  self.recinto();self.edificios();self.varadero()
if __name__=='__main__':
 t=Brigada();t.base();print(len(t.objs),t.info)
 for q in t.objs:
  if q['id']-19402633 in (12,24,31):print(q['ref'],q['local'])
