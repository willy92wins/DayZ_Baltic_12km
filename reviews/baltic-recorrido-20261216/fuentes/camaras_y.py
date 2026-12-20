from relectura_y import *
import revisita_x as rv
zonasx=[
 ('CHN','Chórnaya','Meandro del norte',9036.,7944.,7.47,-117),
 ('MSH','Mshaga','Curva del sur',7986.,90.,5.58,-113),
 ('VR1','Vruda','Confluencia',5337.,6050.3,3.98,-117),
 ('VR2','Vruda','Salida de la poza',5217.2,5892.45,3.54,126),
 ('TIGX','Tigoda','Entrada desde el prado',11401.,6760.,1.79,-109),
 ('OREV','Orédezh','El codo',7504.,6534.,5.58,143),
 ('ORET','Orédezh','Junto al tren',8228.5,6697.7,3.75,-137),
 ('MGAS','Mgá','Orilla sur',11097.,8722.6,2.52,-97),
 ('TOSX','Tosna','La garganta',10098.,8531.,1.59,112),
 ('CHS','Chórnaya','El recodo sur',5418.,1942.,4.97,-34),
 ('LAGN','Lagunas','Talud norte',7441.,9813.,1.74,-92),
 ('LAGE','Lagunas','El bosque',8041.,7986.,4.12,-29)]
def buscar(root,serie,arena):
 T=np.load(D/'relieveY.npy')
 nuevos={int(i):objnew(int(i),r|dict(serie=grupo)) for grupo in [serie,arena]for i,r in read(D/grupo/'resultado.json').items()}
 ids=set(nuevos);pack=[]
 fixed=capa('fijos')
 arboles=np.array([v.startswith(('dz/plants/','dz/plants_bliss/')) and ('/t_' in v or '/b_' in v) and not any(g in v for g in ('typha','phragmites','plantpart','fallen','stump'))for v in names])
 f=todo[arboles[todo['model']]]
 tree=cKDTree(f['matrix'][:,9::2])
 for k,n,title,x,z,y,ang in zonasx:
  if k not in ("VR2","ORET"):continue
  theta,j=np.meshgrid(np.deg2rad(ang+np.arange(-178,179,3)),np.arange(9 if k not in ('CHN','MSH','CHS','ORET')else 12,24,.75))
  r=theta.ravel();ds=j.ravel()
  p=np.array([x,z]);q=p+np.c_[ds*np.cos(r),ds*np.sin(r)]
  A={}
  for key in ['vista','grava','gravaV','rail','firme','agua']:
   t,ii=zonaT(key,x,z,33,True);parts=[t[~np.isin(ii,list(ids))]]
   for i,g in nuevos.items():
    if key in g and np.linalg.norm(pose(i)[3,::2]-p)<85:parts.append(g[key])
   A[key]=np.vstack(parts)
  ground=suelo(T,*q.T);s=tree.query(q)[0]
  techo=np.maximum.reduce([lamina(t,q)for t in A.values()]);water=np.maximum(lamina(A['agua'],q),lamina(A['vista'],q))
  ok=(ground>1.17)&(techo<ground-.11)&(ground-y<7.75)&(ground>y-.59)&(s>1.08)&(water<-65)
  if ok.sum()<4:ok=(ground>1.17)&(techo<ground-.06)&(ground-y<8.9)&(ground>y-.79)&(s>.86)
  assert ok.sum()>=4,(n,k,ok.sum())
  q,ds,s,r,ground=[a[ok]for a in [q,ds,s,r,ground]]
  u=np.linspace(.09,.93,21)
  v=(q[:,None]*(1-u[:,None])+p*u[:,None]).reshape(-1,2)
  proyeccion=(ground[:,None]+1.55)*(1-u)+y*u
  h=np.maximum.reduce([suelo(T,*v.T)]+[lamina(t,v) for key,t in A.items()if key in ('gravaV','vista','rail','firme')]).reshape(-1,len(u))
  if k=='ORET':
   # El punto de mira pasa por debajo del tablero. Descartar líneas que atraviesen el estribo.
   h[(h>9.6)&(proyeccion<8.15)]=-10
  tapa=tree.query(v)[0].reshape(len(q),-1)
  dist=((proyeccion-h)-.11).min(1)
  altura=ground-y
  pref=np.cos(r-np.deg2rad(ang))
  # Evitar hablar de vistas con obstáculos cercanos. Se confirman después en el cliente.
  score=3.1*pref+np.minimum(s,3.2)*.49+np.minimum(tapa.min(1),2.6)*1.8-35*np.maximum(0,-dist)+np.clip(dist,0,.4)*2.8-abs(altura-2.15)*.47-np.abs(ds-15)*.118
  if k=='ORET':
   d=np.linalg.norm(v-[8222,6683],axis=1).reshape(len(q),-1)
   score-=50*np.maximum(0,5.-d.min(1))
   score-=12*np.maximum(0,q[:,0]-8216)
  if k=='VR2':score-=18*np.maximum(0,5898.0-q[:,1])
  sel=[]
  for k1 in range(4):
   j=int(np.argmax(score));sel.append([round(q[j,0],5),round(ground[j],7),round(q[j,1],5)])
   score-=np.where(np.linalg.norm(q-q[j],axis=1)<1.,50.,0.)
  print(k,sel[0],np.round([s[score.argmax()],max(score)],2))
  pack.append(dict(id=k,feet=sel[0],target=[x,y,z],alts=sel[1:]))
 antes=read(D/'rutaX.json');assert len(pack)==2
 for r in antes:
  if r['id'] in ['VR1','LAGE']:
   for q in [r['feet']]+r['alts']:q[1]=round(float(suelo(T,np.asarray([q[0]]),np.asarray([q[2]]))[0]),7)
   pack.append(r)
 save(D/'camarasY.json',pack)
if __name__=='__main__':
 box,tour=sys.argv[1:3]
 if tour=='plan':buscar(D/box,*sys.argv[3:])
 else:
  ruta=read(D/'camarasY.json');seq=sys.argv[3:];a=[r for r in ruta if not seq or r['id']in seq]
  assert not seq or len(a)==len(seq)
  archivo='ruta'+tour[-1]+'.json';save(D/archivo,a);rv.P=D;rv.build(box,tour,archivo)
