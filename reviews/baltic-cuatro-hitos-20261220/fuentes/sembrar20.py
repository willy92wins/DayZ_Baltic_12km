"""Seis encargos de ambiente en el terreno construido. Conservar cotas y dejar libres los pasos."""
from banqueta20 import *
from cuadrilla20 import Brigada
from lotes20 import ORIG
from copy import deepcopy
PLAN6=[(B,0.,0.,0.),(Q,-34.21,-18.04,-56.),(G,4.85,1.63,-90.),(U,-10.20,12.77,-8.4),(M,-6.30,9.97,180.),(D,-15.27,-18.75,-35.)]
EJES6=[
 [[[-7,-6.6],[7,-6.6]]],
 [[[-19.76,-15.74],[-21.42,-18.54],[-24.35,-19.55],[-26.52,-20.14],[-28.7,-21.03],[-30.62,-20.37],[-31.37,-20.02]], [[-21.7,5.63],[-20.04,7.36],[-18.44,7.29],[19.23,7.26]]],
 [[[11.1,-.11],[6.68,-1.27],[2.43,-1.23]],[[7.27,-1.23],[7.12,-4.88],[5.03,-6.75]],[[9.47,-.4],[8.95,2.52],[7.72,5.94]]],
 [[[6.08,11.36],[6.08,5.75]],[[-6.4375,-11.36],[-6.4375,-3]],[[9.66,-11.36],[9.66,-5.7]],[[-4.,8.12],[1.5,8.85]]],
 [[[8.22,5.8],[8.22,8.65],[8.46,10.76],[7.82,13.94]],[[21.823,8.74],[20.331,9.83],[17.071,9.8],[16.18,9.8]],[[13.57,14.18],[5.21,14.41],[-7.26,13.71],[-14.2,12.56]]],
 [[[-4.9,-21.3],[-4.9,-11.11]],[[-15.53,-14.],[-10.2,-14.],[-6.19,-14.],[-4.9,-14.]]]]
def caja(s,m,l):
 return sh.convex_hull(sh.multipoints(l.inv(s.mundo(m,'V')[:,::2])))
def modelo(i):
 return next(iter(read(pieza(i))['modelos']))
def asiento(l,v,x,z,g,fondo=.003,recto=False):
 q=np.unique(np.c_[v[:,0],np.zeros(len(v)),v[:,2]].round(5),axis=0)
 xz=q[:,::2]@giro(g)+[x,z]
 rhs=piso(l,xz)
 a,b,h=np.linalg.lstsq(np.c_[q[:,::2],np.ones(len(q))],rhs,rcond=None)[0]
 if recto:a=b=0.
 assert abs(a)<.065 and abs(b)<.065
 R=mat(l.a+g,*np.degrees(np.arctan([b,a])))
 pos=q@R
 apoyo=l.inv(pos[:,::2]+l.w([x,z]))
 dy=piso(l,apoyo)-pos[:,1]
 return R,float(dy.min()-fondo)
def replanteo(reg,k):
 i=k-1;l,x,z,g=PLAN6[i];m=reg['matrix'];s=forma(modelo(k))
 assert reg['sha']==s.sha and reg['path']==s.r
 pol=caja(s,m,l)
 w=s.mundo(m);v=s.v['V']
 low=v[:,1]<=v[:,1].min()+.00015
 if k==4:low=v[:,1]<=.0041
 if k==5:low=(v[:,1]>=-.008)&(v[:,1]<=.008)
 j=w[low]
 h=piso(l,l.inv(j[:,::2]))
 d=j[:,1]-l.y-h
 dg=luz(l,pol);dv=luz(l,pol,True)
 pasos=[pol.distance(sh.LineString(ln))for ln in EJES6[i]]
 via={a:float(b.distance(l.forma(pol)))for a,b in l.red(50).items()}
 print(k,reg['ref'],np.round(d[[d.argmin(),d.argmax()]]*1000,1),'margen',np.round([dg,dv,*pasos],3),via,flush=True)
 assert dg>.46 and dv>.44 and min(pasos)>.93
 if k==1:
  suelo=w[abs(v[:,1]-.065)<.001]
  dz=suelo[:,1]-l.y-piso(l,l.inv(suelo[:,::2]))
  assert dz.min()>.025 and dz.max()<.09 and via['pistas']>4.5
 if k in (1,2,6):assert d.max()<-.049 and d.min()>-.191
 else:assert d.max()<.004 and d.min()>-.022
 if k==5:assert via['tren']>8.3
 return dict(id=reg['id'],origen=reg['origen'],rumbo=reg['rumbo'],modelo=s.r,soportes=len(h),apoyo_mm=[float(d.min()*1000),float(d.max()*1000)],pasos=pasos,separacion=[dg,dv],red=via)
def plantar():
 from cuatro import ens
 doc=deepcopy(previo()[0]);q=Brigada();q.objs=doc['nuevos']
 antiguo=next(v for v in q.objs if v['ref']=='L2124')
 nuevo=read(ORIG)['archivos']['mga_ctc']
 assert read(EV/'origen5.json')['archivos']['mga_ctc']['compilado']['mga_ctc.p3d']==antiguo['sha']
 antiguo['sha']=nuevo['compilado']['mga_ctc.p3d']
 acta={};indices=set(doc['toca'])
 for k,(l,x,z,g)in enumerate(PLAN6,1):
  n=modelo(k);s=forma(n);v=s.v['V']
  low=v[:,1]<=v[:,1].min()+.0002
  if k==4:low=v[:,1]<=.0041
  if k==5:low=(v[:,1]>=-.008)&(v[:,1]<=.008)
  R,altura=asiento(l,v[low],x,z,g,[.007,.001,.001,.002,.004,.001][k-1],k in (2,6))
  if k==6:altura=float(piso(l,[[x,z]])[0])
  r=q.pon(l,n,x,z,g,h=altura,t='oficio',R=R,ref='Oficio.%02d'%k)
  indices.add(int(ens.tile(r['matrix'])))
  if k==2:
   q.objs.pop()
   o,=[o for o in vecinos('Q',49)if o['ids']==19401527]
   assert N[o['model']].endswith('/city_stand_news1.p3d')
   r.update(id=19401527,prevpath=N[o['model']],antes=o['matrix'],distancia=float(np.linalg.norm(o['matrix'][9:]-r['matrix'][9:])),tipo='sustitucion')
   indices.add(int(ens.tile(o['matrix'])));doc['cambios'].append(r)
  acta[k]=replanteo(r,k)
 assert len(q.objs)==293 and q.objs[-1]['id']==19402633+292
 doc['toca']=sorted(indices);doc['oficios']=acta
 return doc
def grabar_plan(d,caja,control):
 from lotes20 import EST
 d.update(control_ampliado=control,paquetes=sha(ORIG),requisitos=sha(EST))
 save(Z/caja/'obra.json',d)
 print(caja,'objetos',len(d['nuevos']),'teselas',len(d['toca']),flush=True)
if __name__=='__main__':
 d=plantar()
 if len(sys.argv)>1:grabar_plan(d,*sys.argv[1:])
