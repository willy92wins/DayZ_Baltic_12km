from flexion import *
from respaldo_temporal import real
from pasarelas import coords
patron='Pliussa'
# Controles entre los encuentros 297/298 y 305/306. Variación a tres escalas
# siguiendo los afloramientos reales. El siguiente arco ya es la pasarela.
controles=np.array([
 [6018.16,1338.1],[6019.81,1342.7],[6019.22,1348.0],
 [6016.42,1353.67],[6015.93,1359.65],[6013.07,1365.83],
 [6007.32,1369.06],[6002.86,1373.02],[5999.82,1380.31],
 [5994.63,1385.2],[5988.02,1388.51],[5984.15,1393.41],
 [5981.61,1399.53],[5977.42,1404.96],[5972.13,1408.21],
 [5964.37,1411.94],[5960.56,1416.07],[5958.3,1421.68],
 [5953.51,1426.14],[5948.37,1428.67],[5943.50,1433.29],
 [5940.41,1439.14],[5940.93,1446.4],[5940.05,1450.59],
 [5937.45,1455.1],[5936.21,1460.95]
])
class Vuelta(Curso):
 def __init__(self,controles=controles):
  Orilla.__init__(self,s14,221.)
  self.ids=list(range(16826298,16826306))
  self.juntas=[cross(self,i,i+1,'vista')for i in [self.ids[0]-1,*self.ids]]
  self.grava=[cross(self,i,i+1,'gravaV')for i in [self.ids[0]-1,*self.ids]]
  self.g0=np.array(self.juntas).mean(1)
  self.fijar(controles)
  self.mitad=-80.
  self.fijos()
  self.caja=D/'cauces7'
  self.prev=np.load(self.caja/'altura_prueba.npy')
  self.piedra={}
  for k in range(16832400,16832404):
   i=np.flatnonzero(ob['ids']==k)[0];n=ns[ob['model'][i]];m=ob['matrix'][i].reshape(4,3)
   assert n.startswith('dz/water/streambed/misc/stones_leaf_group_')
   buf=(ff.P/n).read_bytes();mo=od.ODOL.from_bytes(buf,strict=True)
   self.piedra[k]=(m[3],coords(mo)[0]@m[:3]+m[3],code(buf))
  self.quietos=np.array([v[0][::2]for v in self.piedra.values()])
  self.ancho=1.29;self.paso_malla=.635;self.paso_agua=.54
  self.escala_uv=160.;self.nombre='pliussa_alto'
  self.origen_uv=-2.281917;self.fin_uv=-9.252276
  self.filas=[self.L-.112]
 def cierre(self,s,d,h):
  ant=s<12.
  curva=self.L-s
  ancho=np.where(ant,1.203+.10*mix(s,1.9,3.8)+.235*mix(s,4.19,6.51),1.298+.028*mix(curva,.08,1.95))
  factor=np.where(ant,mix(s,.69,2.52)*(1.-mix(s,4.73,6.54))*(d<0),mix(curva,.0,.11)*(1.-mix(curva,1.26,2.37))*(d>0))
  meta=self.agua(s)+.408*(np.abs(d)-ancho)
  return h+np.maximum(0.,meta-h)*factor*mix(abs(d),.53,1.09)
 def fijos(self):
  with np.load(D/'D1/vegetacion.npz')as v:
   p=raices.copy()
   p[v['planta']]+=v['nuevo'].astype(float)-v['antes']
  ix=np.flatnonzero(np.max(abs(p[:,::2]-self.raw.mean(0)),1)<124)
  self.plantas=p[ix].astype(float)
  self.mi=mi[ix];self.rad=np.array([cat[str(j)]['radio']for j in self.mi])
  self.indice=ix
 def fijo(self,jj,pts):
  return (self.prev.ravel()[jj]!=tfin.ravel()[jj])|(leng(pts-self.raw[-1])<5.7)
 def conjunto(self,n,raw=None):
  rechazar=list(range(16826306,16826311))
  if raw is not None:rechazar+=self.ids
  viejo=self.ts[n][~np.isin(self.ix[n],rechazar)]
  with np.load(self.caja/'S14b-lectura.npz')as t:vecino=t[n]
  v=np.vstack([viejo,vecino])
  return v if raw is None else np.vstack([v,raw])
def detalle(o,t,v,a,r,step=.107):
 s,d,z,zh,bed=leer(o,t,v,a,r,step)
 for tag,x in [('vista',z),('contacto',zh)]:
  w=(x>0).sum(0)*.025;cen=x[120];crit=((w<1.58)|(cen<.14))
  if crit.sum():print(tag,'corta',np.round(np.c_[s[crit],w[crit],cen[crit]][::max(1,crit.sum()//9)],3))
  ang=shapely_curvas(o,s,d,x)
  print(tag,ang)
 for k,(b,p,_)in o.piedra.items():
  g=np.maximum(suelo(p[:,::2],o.prev),o.pl['gravaV'].top(p[:,::2]))
  f=np.maximum(suelo(p[:,::2],t),Plano(r).top(p[:,::2]))
  print(k,'presencia',np.round([min(p[:,1]-f),max(p[:,1]-f),np.mean(p[:,1]>f)],3),'antes',round(np.mean(p[:,1]>g),2),'delta',np.round([min(f-g),max(f-g)],3),'dist',round(cKDTree(o.raw).query(p[:,::2])[0].min(),2))
def shapely_curvas(o,s,d,m):
 datos=[]
 for i in (-1,1):
  y=np.argmax(((d[:,None]*i>=0)&(m<=0))[::i],0)
  rr=abs(d[y]);q=o.xyz(s,i*rr)
  u=np.array(sh.simplify(sh.LineString(q),.12).coords);v=unit(np.diff(u,axis=0))
  angle=np.degrees(np.arccos(np.clip(np.sum(v[1:]*v[:-1],1),-1.,1.)))
  datos.append([np.round(max(angle),2),np.round(max(leng(np.diff(u,axis=0))),2),np.round(s[cKDTree(q).query(u[1:-1][np.argmax(angle)])[1]],2)])
 return datos
def proponer(q=controles,log=True):
 o=Vuelta(q)
 v=Excava(o);t=v.calcular()
 w=t!=tfin
 if log:
  print('longitud',round(o.L,2),'rad',np.round(np.percentile(o.radio,[0,1,5]),2),'total',len(v.cols),'cambio',np.round(np.percentile((t-tfin)[w],[0,50,100]),3))
  dimension(o,t)
 assert not (w&(o.prev!=tfin)).any()
 t[~w]=o.prev[~w]
 s,w,c,vis,hid=agua_linea(o)
 r=talud(o,t)
 if log:detalle(o,t,vis,hid,r)
 return o,t,vis,hid,r
if __name__=='__main__':proponer()
