"""Búsqueda del entronque de menor resalto. Sólo el cauce seco del paseo pasa junto a la línea del lago.
La lámina, su altura, la sonda de aproximación y el terreno permanecen en la revisión original."""
from trama_n import *
def prote(p):
 with np.load(TB/'datos/protecciones.npz')as r:
  blind=r['situacion_apoyos'].astype(bool)|r['situacion_reserva'].astype(bool)|r['zonasv_orillas'].astype(bool)|r['hum'].astype(bool)
 i=np.rint(p/6).astype(int);return blind[2047-i[...,1],i[...,0]]
def opciones():
 s=Solar("P26");o=s.p;g=ca.RIB['puntos']['P26']
 marca=np.array(g['agua']);agua=g['nivel']
 bote=sh.LineString([g['plano'][-1],marca,g['fin']])
 acceso=sh.LineString(g['plano'])
 with np.load(TB/'datos/protecciones.npz')as r:
  blind=r['situacion_apoyos'].astype(bool)|r['situacion_reserva'].astype(bool)|r['zonasv_orillas'].astype(bool)|r['hum'].astype(bool)
  def prote(p):
   i=np.rint(p/6).astype(int);return blind[2047-i[...,1],i[...,0]]
 lo=np.array(np.meshgrid(np.arange(94.4,97.31,.1),np.arange(-.5,4.,.1))).reshape(2,-1).T
 v=o+lo
 dist=norm(v-marca)
 y=elev(v)
 v=v[(dist<21)&(y>=2.30)&(y<2.87)&(~prote(v))]
 sel=norm(s.xz-marca)<45
 pt=sh.points(s.xz[sel]);rad=s.rad[sel];arbol=calidad(s.xz[sel])>0
 bases=np.array(np.meshgrid([-1.57,-1,0,1,1.57],np.linspace(0,16,40))).reshape(2,-1).T
 ans=[];data=collections.Counter();best=[]
 for a in range(72,123,2):
  u,f=giro(a)
  pp=v[:,None,:]+bases@giro(a)
  yy=elev(pp).reshape(len(v),-1,5)
  cara=yy[:,0]
  techo=np.maximum(np.max(yy,axis=(1,2))+.016,agua+.33)
  dif=techo-cara.min(1);cal=agua-yy[:,-1].max(1)
  valid=(dif<.16)&(cal>.85)&(~np.any(prote(pp),axis=1))
  data['cotas']+=((dif<.16)&(cal>.85)).sum();data['sinhum']+=int(valid.sum())
  for j in np.flatnonzero(valid):
   p=v[j];sol=rect(p+f*8,a,3.3,16)
   if sol.distance(bote)<3.6:continue
   data['bote']+=1
   tol=sh.distance(pt,sol)-np.maximum(rad[:,0],rad[:,1]*.82)
   best.append((round(float(tol[arbol].min()),2),(p-o).round(2).tolist(),a,round(float(techo[j]),2),round(float(dif[j]),2)))
   if tol[arbol].min(initial=20)<.37:continue
   data['arb']+=1
   pp0=nearest_points(sh.Point(o+[89.,-2]),acceso)[1];z=np.array(pp0.coords[0])
   h=sh.LineString([p,o+[95.12,-.57],o+[93.15,-1.74],z])
   if h.intersection(sol).length>.01 or escalon(h)>.15:continue
   data['h']+=1
   l=tomar(h,.39)
   if elev(l).min()<agua+.052 or np.any(prote(l)):continue
   data['lib']+=1
   ar=sh.distance(pt,h)-np.maximum(rad[:,0],rad[:,1]*.82)
   data['cont']+=1
   if ar[arbol].min(initial=15)<.98:continue
   q=float(13*dif[j]+.19*h.length+.018*abs(a-110)+np.sum(tol<.28)*.55+.01*norm(p-marca)+np.sum(ar<1.38)*.6)
   ans.append((round(q,3),np.round(p-o,2).tolist(),a,round(float(techo[j]),3),round(float(dif[j]),3),round(float(cal[j]),3),round(sol.distance(bote),2),round(h.length,1),round(float(tol.min()),1),round(float(ar.min()),2)))
 print(data);print(sorted(best,reverse=True)[:3]);print('posibles',len(ans));print(sorted(ans)[:5])

def rampa():
 o=O['P26'];ancla=sh.Point(o+[89.,-2])
 llegada=sh.LineString(ca.RIB['puntos']['P26']['plano'])
 l=nearest_points(ancla,llegada)[1]
 return sh.LineString([l.coords[0],o+[93.15,-1.74],o+[95.12,-.57],o+[96.6,1.5]])
def eje_agua(k):
 if k not in ('P01','P22','P26'):return []
 g=sh.LineString(ca.RIB['puntos'][k]['plano'])
 return [g]+([rampa()]if k=='P26'else [])
def colocar():
 n='dz/structures_sakhal/industrial/harbour/pier_wooden3_16m.p3d'
 f=forma(n);a=96.;u,fr=giro(a);r=mat(a)
 w=f.v['W'][f.f['W']]
 assert np.ptp(w[:,:,1])<.001 and 15.99<np.ptp(w[:,:,2])<16.01
 borde=float(w[:,:,2].min());h=float(w[:,:,1].mean())
 p=O['P26']+[96.6,1.5]-borde*fr;o=np.array([p[0],2.455-h,p[1]])
 mi=f.matrix(o,r);v=np.vstack([f.mundo(mi,l)for l in ('V','G')])
 g=sh.convex_hull(sh.multipoints(v[:,::2])).simplify(.005)
 return dict(ref='P26-M01',k='P26',path=n,sha=f.sha,uso='muelle',clase_urbana='atraque',grupo='Atraque del Ilmen',
      matrix=mi,p=p,y=o[1],a=a,puertas=[],variacion=0.,pendiente=0.,casco=sh.to_wkb(g,hex=True))
def medir_muelle(m):
 s=Solar('P26');f=forma(colocar()['path']);assert np.array_equal(m,colocar()['matrix'])
 w=f.mundo(m,'W');v=f.mundo(m,'G')
 q=f.mundo(m,'V')
 g=sh.convex_hull(sh.multipoints(np.vstack([v,q])[:,::2]))
 # Se obtiene el perímetro real a partir del tablero y no del centro de la caja de geometría profunda.
 w0,w1=sorted([w[f.v['W'][:,2]<0],w[f.v['W'][:,2]>0]],key=lambda t:np.mean(norm(t[:,::2]-s.p)))
 ancho=np.ptp(f.v['W'][:,0]);largo=np.ptp(f.v['W'][:,2])
 ini=w0.mean(0);fin=w1.mean(0)
 e=un(fin-ini)[::2];lado=np.array([e[1],-e[0]])
 q0=ini[::2]+np.linspace(-ancho/2,ancho/2,31)[:,None]*lado
 puntos=q0[None,:]+np.linspace(0,largo,171)[:,None,None]*e
 y=elev(puntos)
 a=ca.RIB['puntos']['P26'];agua=a['nivel']
 sonda=sh.LineString([a['plano'][-1],a['agua'],a['fin']])
 paso=rampa()
 top=float(w[:,1].mean())
 hum=int(prote(np.vstack([puntos.reshape(-1,2),tomar(paso,.21)])).sum())
 print('muelle',ini.round(3),fin.round(3),round(top,4),'entra',np.round([top-y.max(),top-y[0].min()],4),'libre',g.distance(sonda),'humedal o reserva',hum)
 assert g.distance(sonda)>4.1 and np.ptp(w[:,1])<.002 and y.max()<=top+.008 and top-y[0].min()<.105
 assert agua-y[-1].max()>.95 and hum==0 and norm(ini[::2]-np.array(paso.coords[-1]))<.01 and escalon(paso)<.15
 return dict(modelo=f.n,tabla=[ini,fin],ancho=ancho,largo=largo,rasante=top,lamina=agua,altura_sobre_agua=top-agua,desnivel_maximo=top-y[0].min(),
  humedal_apoyo_reserva=hum,margen_lancha=g.distance(sonda),calado_punta=agua-y[-1].max(),eje_lancha=sh.get_coordinates(sonda),rampa=sh.get_coordinates(paso))
if __name__=='__main__':
 if 'buscar'in sys.argv:opciones()
 else:print(medir_muelle(colocar()['matrix']))
