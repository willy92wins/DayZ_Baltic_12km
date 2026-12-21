"""Objetos de uso a escala humana. Se respeta la silueta y se ajustan las patas a los triángulos."""
from parcelas_n import *
from puestos_n import REG
from ambiente_n import detalles
OBJ=REG|read(T/'datos/objetos.json')
FONDO={'misc_pallets3','misc_well_pump_blue','misc_sandbox','misc_greenhouse'}
ANEXO=('city_stand','shed_','misc_greenhouse','misc_toilet','container_','busstop_village','workshop_box','power_transformerstation','quarry_hammermill','misc_feed','ruin_','castle_','mil_fortified','cabin')
def forma_obj(n,p,a):
 d=OBJ[n];pie=np.array(d['pie']);v=np.array(d['pol'])
 grupo=n.startswith('wall_')
 enraiz=n.startswith(('lamp_','power_pole','sign_','misc_notice','busstop_village_sign'))
 local=n.startswith(ANEXO) and not enraiz
 soporte=pie[:,::2]if not grupo else np.vstack([v*.88,np.zeros(2)])
 muestra=np.unique(np.vstack([soporte,[0.,0.],v*.78]),axis=0)
 ang=giro(a);w=elev(p+muestra@ang)
 plano=np.linalg.lstsq(np.c_[muestra,np.ones(len(w))],w,rcond=None)[0]
 cv=float(np.ptp(w));pen=norm(plano[:2])
 if n in REG and n.startswith(('boat_small','misc_fishinggear')):
  # Embarcaciones varadas, nunca objetos móviles ni apoyados en la lámina navegable.
  if cv>.18 or pen>.063:return
  r=mat(a,*np.degrees(np.arctan(plano[1::-1])));h=float(plano[2])-.026
 elif enraiz:
  r=mat(a);h=elev(p+soporte.mean(0)@ang)-.016
 elif n in REG and n.startswith(('ruin_','castle_','mil_fortified','power_transformer','farm_straw','misc_feed','power_pole')):
  if cv>min(.45,abs(d['base'])*.5):return
  r=mat(a);h=float(plano[2])-.018
 elif grupo or local or n in FONDO or n.startswith(('misc_well','misc_hutch','misc_chickencoop','misc_advert')):
  if cv>(.28 if grupo else .16):return
  r=mat(a);h=float(plano[2])-(.019 if grupo else .006)
  if local:
   if d['base']>-.09:
    if cv>.073:return
    h=float(np.min(w))-.008
   if n.startswith('city_stand'):
    if cv>.095:return
    h=max(h,float(np.max(w))-.041)
 elif n.startswith('wreck_'):
  if pen>.093 or cv>.48:return
  r=mat(a,*np.degrees(np.arctan(plano[1::-1])));h=plano[2]-.038
  if n.startswith('wreck_caravan'):h-=.028
 else:
  if pen>.106 or cv>.31:return
  r=mat(a,*np.degrees(np.arctan(plano[1::-1])))
  rot=pie@r
  apoyo=elev(p+rot[:,::2])-rot[:,1]
  h=float(apoyo.max()-.012)
  if abs(h-plano[2])>.086:return
  # Una silla con dos patas claramente en el aire se recoloca en otro punto.
  bajos=pie[:,1]-pie[:,1].min()<.012
  if np.ptp(apoyo[bajos])>.055:return
 o=np.array([p[0],h,p[1]])-np.array(d['cen'])@r
 m=np.r_[r.flatten(),o+np.asarray(d['c'])@r].astype('<f4')
 extra=0 if np.allclose(r[1,::2],[0,0]) else pen*(abs(d['base'])+d['h'])+.02
 g=sh.Polygon(p+v@ang)
 if extra:g=g.buffer(extra)
 l=[]
 if local:
  for x,y,z in d['salidas']:
   if n.startswith('city_stand'):e=np.array([0.,1.])
   elif n=='misc_greenhouse':e=np.array([-1.,0.])
   else:
    j=np.argmax(abs(np.array([x,z])/np.array(d['bb'])[::2]));e=np.eye(2)[j]*np.sign([x,z][j])
   base=p+np.array([x,z])@ang
   t=np.array([base,base+(e@ang)*2.34])
   if not l or norm(t[0]-l[-1][0])>.81:l.append(t)
  if n.startswith('city_stand'):
   l.append(np.array([p+[0,-d['bb'][2]*.5]@ang,p+[0,-d['bb'][2]*.5-2.]@ang]))
 return dict(path=d['path'],sha=d['sha'],matrix=m,p=p,y=h,a=a,uso=n,clase_urbana='cierre'if grupo else 'anexo'if local else 'servicios'if enraiz else 'patio',casco=sh.to_wkb(g,hex=True),puertas=l,pendiente=float(pen),variacion=cv)
def salidas_obj(d):return [sh.LineString(q).buffer(.87)for q in d.get('puertas',())]
class Decorar(Ciudad):
 def __init__(self,k,source):
  super().__init__(k);self.det=[];self.labels=[];self.h=read(T/source/(k+'.json'))
  self.pasos=[g for d in self.h for g in paso(d,1.14)]+[sh.LineString(q['p']).buffer(.91 if j==0 else .805)for d in self.h for j,q in enumerate(d['accesos'])]
  self.prot=obstaculos(self.s,False)+[self.solar.buffer(.55)]+[g.buffer(.50)for g in self.franjas]+[casco(d).buffer(.48)for d in self.h]+self.pasos
  self.exc=especial(k)
  from atraque_n import eje_agua
  self.prot+=self.exc+[g.buffer(1.37)for g in eje_agua(k)]
  if k=='SI':
   # El sauce nace en la misma lengua de la lámina. Alejar el tendido y las luminarias de su copa.
   j=int(np.flatnonzero(self.s.verde['ids']==17611416)[0])
   self.prot.append(sh.Point(self.s.xz[j]).buffer(self.s.rad[j].max()+.31))
  self.test=sh.STRtree(self.prot)
  self.sol=sh.STRtree([self.solar]+[casco(d)for d in self.h]+[g for j,(t,g)in self.s.fijos.items()if t=='fijo'])
  self.inicio=sh.STRtree([]);self.duro=sh.STRtree([])
  self.sombra=sh.union_all(self.plazas)
  self.peaton=[g.buffer(.4)for g in self.franjas]
 def agregar(self,tag,origin,a,grupo,radio=.0,giros=(0,),verbose=False):
  # Se mantiene la composición de un grupo aun si ha de moverse por una puerta.
  i=np.arange(min(round(radio**2*5.2),125)+1)
  t=i*2.39996323+.602
  ps=np.array(origin)+np.stack([np.cos(t),np.sin(t)],1)*np.sqrt(i/max(len(i)-1,1))[:,None]*radio
  for p in ps:
   for da in giros:
    lista=[];g0=[];g1=[];vale=True
    for n,x,z,b in grupo:
     np0=p+np.array([x,z])@giro(a+da)
     if not limpio(sh.Point(np0),self.test)or not limpio(sh.Point(np0),self.inicio):
      vale=False;break
     d=forma_obj(n,np0,a+b+da)
     if not d:vale=False;break
     g=casco(d);sld=salidas_obj(d)
     if not limpio(g,self.test)or not limpio(g,self.inicio)or any(g.intersects(u)for u in g0+g1):
      vale=False;break
     if any(not limpio(u,self.sol)or not limpio(u,self.duro)or any(u.intersects(b)for b in g0) for u in sld):
      vale=False;break
     if d['clase_urbana']=='anexo'and (g.intersects(self.sombra)or self.sol.query(g,predicate='dwithin',distance=.98).size):
      vale=False;break
     d.update(ref=self.k+'-D%03d'%(len(self.det)+len(lista)+1),k=self.k,grupo=tag)
     lista.append(d);g0.append(g.buffer(.009));g1.extend(sld)
    if vale and self.k=='P23' and not all(interior_paso(self.o,h)for h in g0):vale=False
    if vale:
     self.det.extend(lista);self.labels.append(tag)
     self.inicio=sh.STRtree([casco(o).buffer(.155 if o['clase_urbana']!='anexo'else .67,quad_segs=3)for o in self.det]+[q for o in self.det for q in salidas_obj(o)])
     self.duro=sh.STRtree([casco(o)for o in self.det])
     return True
  if verbose:print('no encaja',self.k,tag)
  return False
 def grupo(self,tag,x,z,a,grupo,radio=2.2,giros=(0,)):
  return self.agregar(tag,self.o+[x,z],a,grupo,radio,giros,True)
 def uno(self,tag,n,x,z,a=0,radio=2.2,giros=(0,)):
  return self.grupo(tag,x,z,a,[(n,0,0,0)],radio,giros)
# Las colmenas y la báscula son dos encargos de equipo, no nuevas viviendas.
EQUIPOS={
 'P25':[('AL01',-6,9,10,7.8,3.8)],
 'P13':[('GR01',30,-8.7,0,10.,3.45)]}
def especial(k):
 return [rect(O[k]+[x,z],a,w+1.50,l+1.50)for ref,x,z,a,w,l in EQUIPOS.get(k,[])]
def interior_paso(o,g):
 return sh.box(*(o-4),*(o+4)).contains(g) and not sh.box(o[0]-4,o[1]+1.8,o[0]-1.5,o[1]+4).intersects(g)
def escenas(c):
 perdidas=[]
 for etiqueta,ubi,a,grupo,r,giros in detalles(c.k):
  if not c.agregar(etiqueta,c.o+ubi,a,grupo,r,giros):perdidas.append(etiqueta)
 return perdidas
