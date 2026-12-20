from biomas import *
from visor_fluido import construir
def localizacion(caja):
 base=D/caja;t=np.load(base/'altura_prueba.npy');src=D/read(base/'ribera.json')['carpeta']
 with np.load(src/'salida.npz')as f:bed=Plano(f['grava']);agua1=Plano(f['vista'])
 with np.load(src/'arena.npz')as f:wet=cKDTree(f['p'])
 p=xz.copy()
 with np.load(base/'vegetacion.npz')as f:
  ix=f['planta'][f['traslado']];d=f['nuevo'][f['traslado']].astype(float)-f['antes'][f['traslado']].astype(float)
  p[ix]+=d[:,::2]
 big=cKDTree(p)
 calle=Plano(fisico())
 a0=vigente();asfalto=mascara2()['vial']
 def hacer(j,fin,h0,origin,dir0=None,minPitch=-24,maxPitch=-2.,arco=False):
  dx=np.arange(-4.,4.01,.36)
  q=origin+np.stack(np.meshgrid(dx,dx),-1).reshape(-1,2)
  suelo0=suelo(q,t);dist=leng(q-fin);probe=grid(*q.T)
  libre=(dist>7.5)&(dist<15.2)&(suelo0>1.17)&(suelo0-agua1.top(q,.85)>.18)&(bed.top(q)<suelo0-.07)&(wet.query(q)[0]>2.0)
  libre&=~a0['agua'][probe]&~a0['orillas'][probe]&~asfalto[probe]&~(campo['tren'][celda(*q.T)])
  libre&=(calle.dist(q,2.1)>1.3)
  if dir0 is not None:libre&=((q-fin)@dir0>(1.95 if arco else .32))
  ij=np.asarray(big.query_ball_point(fin,31.),int)
  rad=catarr('radioV')[mi[ij]]*np.linalg.norm(ob['matrix'][sel[ij],:3],axis=1);rad=np.clip(rad,.35,2.4)
  def sep(q):
   if len(ij)==0:return np.full(len(q),10.)
   a,k=cKDTree(p[ij]).query(q,k=min(len(ij),9))
   return (a-rad[k]).reshape(len(q),-1).min(1)
  libre&=sep(q)>.91
  pitch=np.degrees(np.arctan2(h0-suelo0-1.6,dist))
  ix=np.flatnonzero(libre&(pitch>minPitch)&(pitch<maxPitch))
  if len(ix)<8:return None
  tt=np.linspace(.0,.94,23)
  pi=q[ix,None]+(fin-q[ix,None])*tt[None,:,None]
  pts=pi.reshape(-1,2)
  libres=sep(pts).reshape(len(ix),-1)
  top=np.maximum.reduce([suelo(pts,t),bed.top(pts),calle.top(pts)]).reshape(len(ix),-1)
  tapa=(suelo0[ix,None]+1.60)*(1.-tt)+h0*tt-top
  peso=leng(q[ix]-origin)*.12+.053*abs(pitch[ix]+(0. if arco else 11.5))+np.maximum(.52-libres,0).sum(1)*.92+np.sum(tapa<.065,1)*2.1
  i=ix[np.argmin(peso)]
  if libres[np.argmin(peso)].min()<-.37 or peso.min()>3.5:return None
  def punto(k):return np.array([q[k,0],suelo0[k],q[k,1]]).round(6).tolist()
  others=[]
  for k in ix[np.argsort(peso)]:
   if not .40<leng(q[i]-q[k])<1.6 or abs(suelo0[i]-suelo0[k])>.193 or peso[ix==k][0]>peso.min()+1.4:continue
   if all(leng(q[k]-q[a])>.4 for a in others):others.append(k)
   if len(others)==4:break
  if len(others)<3:return None
  iid='V%02d'%j
  return (dict(id=iid,feet=punto(i),target=[round(fin[0],5),round(h0,6),round(fin[1],5)],alts=[punto(k)for k in others]),
    dict(id=iid,sector=sector(*q[i])+1,lugar=fin,coste=peso.min(),angulo=pitch[i],libre=libres[np.argmin(peso)].min()))
 sites=[]
 for origin in [[4796.8,5396.9],[4801.2,5393.5],[4803.1,5386.9],[4786.,5396.3],[4782.,5392.]]:
  c=hacer(23,np.array([4791.68,5386.9]),1.21,np.array(origin))
  if c:sites.append(c)
 print('Saba',[(x[0]['feet'],round(x[1]['coste'],2))for x in sites],flush=True)
 assert sites
 cv=min(sites,key=lambda q:q[1]['coste'])
 cv[1].update(titulo='Saba a contracorriente',subtitulo='La confluencia vista desde aguas abajo, hacia el rápido.',tipo='ribera')
 ret=[cv]
 for arc in [True,False]:
  sites=[]
  for q in sorted(read(D/'extremos_actuales.json'),key=lambda q:-q['altura']):
   n=q['nombre']
   if not n.startswith('cal_') or q['tipo']!=('borde' if arc else 'boca-cal'):continue
   v=atlas['roads'][int(n.split('_')[1])]
   if not v['cat']or q['altura']<(2.45 if arc else .39):continue
   u,a,_=np.array(q['p']);i=u[::2];d=np.array(q['fuera']);w=unit((a-u)[::2])
   y=u[1]-min(q['altura']*.25,1.3)
   c=hacer(24 if arc else 25,i,y,i+5.4*d+8.7*w,d,-20,17. if arc else -3,arc)
   if c:
    c[1].update(titulo=('Estribo · 'if arc else 'Cruce · ')+v['name'],subtitulo='Apoyo del puente y extremo del terraplén de grava.'if arc else 'Transición entre la pista y el ensanchamiento del cruce.',tipo='carretera',modelo=n,relieve=q['altura'])
    sites.append(c)
  print('vias',[(c[1]['modelo'],round(c[1]['coste'],2),round(c[1]['relieve'],2))for c in sites[:7]],flush=True)
  assert sites
  ret.append(min(sites,key=lambda c:c[1]['coste']-min(5.,c[1]['relieve'])*(.25 if arc else 2)))
 for j,(k,s)in enumerate([('',''),('-sitios','-sitios')]):
  base0=[a for a in read(D/('rutaB1'+s+'.json'))if int(a['id'][1:])in(3,5,18,20,21,22)]
  rows=base0+[r[j]for r in ret]
  if not j:print([(p['id'],p['feet'])for p in rows[6:]])
  save(D/('ruta'+caja+k+'.json'),rows)
if __name__=='__main__':
 localizacion(sys.argv[1])
 if len(sys.argv)>2:construir(sys.argv[1],sys.argv[2],'ruta'+sys.argv[1]+'.json')
