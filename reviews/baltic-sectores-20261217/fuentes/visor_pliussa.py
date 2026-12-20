from pliussa_alto import Vuelta,real
from visor_pasos import *
def encuadres():
 from biomas import suelo,equi,leng,catarr,celda,campo,sector
 o=Vuelta()
 root=D/'vuelta';t=np.load(root/'altura_prueba.npy');src=np.load(root/'Pliussa-lectura.npz')
 from flexion import Plano
 v,g,ga=[Plano(o.conjunto(k,src[k]))for k in ('vista','gravaV','grava')]
 arbol=cKDTree(o.plantas[:,::2]);stone=cKDTree(np.vstack([p[:,::2]for _,p,_ in o.piedra.values()]))
 def libre(q):return np.minimum(stone.query(q)[0],arbol.query(q)[0]-2.)
 def elige(n,centro,di,arre,tit,nota):
  s,d=np.meshgrid(np.arange(centro-6.,centro+6.,.32),np.arange(3.71,11.02,.37)*di)
  s=s.ravel();d=d.ravel()
  q=o.xyz(s,d)
  a=o.eje(s+arre);y=suelo(q,t);r=leng(q-a)
  agua=o.agua(s+arre)
  top=np.maximum(g.top(q),ga.top(q))
  bien=(libre(q)>1.71)&(y>2.54)&(y>top+.13)&(v.dist(q,8)>2.0)
  alpha=np.degrees(np.arctan2(y+1.6-agua-.33,r))
  bien&=(alpha>7.)&(alpha<23.)
  k=np.flatnonzero(bien)
  assert len(k)>20
  # Cobertura de varios puntos del eje en perspectiva desde un jugador en el suelo.
  sentido=np.sign(arre);dist=np.arange(3.,43.,2.)*sentido
  vis=np.zeros(len(k));acceso=np.zeros(len(k))
  l=np.linspace(.03,.94,25)
  for ds in dist:
   e=s[k]+ds
   b=o.eje(np.clip(e,0.,o.L))
   xx=q[k,None]*(1.-l[:,None])+b[:,None]*l[:,None]
   xx=xx.reshape(-1,2)
   altura=np.maximum(suelo(xx,t),g.top(xx)).reshape(-1,len(l))
   root=(y[k,None]+1.65)*(1.-l)+o.agua(e)[:,None]*l
   claro=np.min(root-altura,1)
   ok=(claro>0.)&((e>=0.)&(e<=o.L))
   vis+=ok;acceso+=(ok&(abs(ds)<14.))
  coste=.039*abs(s[k]-centro)+.102*abs(abs(d[k])-5.25)+.144*abs(alpha[k]-14.)-.36*vis-.82*acceso
  ii=np.argsort(coste);i=k[ii[0]]
  alternas=[]
  for j in k[ii]:
   if abs(y[j]-y[i])>.33 or not .42<leng(q[i]-q[j])<2.1:continue
   if all(leng(q[j]-q[a])>.4 for a in alternas):alternas.append(j)
   if len(alternas)==3:break
  assert len(alternas)==3
  def punto(j):return np.array([q[j,0],y[j],q[j,1]]).round(6)
  ancla=dict(id=n,feet=punto(i),alts=[punto(j)for j in alternas],target=np.array([a[i,0],agua[i]+.33,a[i,1]]).round(6))
  sitio=dict(id=n,sector=sector(*q[i])+1,lugar=a[i],titulo=tit,subtitulo=nota,tipo='arroyo',coste=coste.min(),angulo=-alpha[i],libre=libre(q)[i])
  print(n,ancla['feet'],ancla['target'],vis[ii[0]],acceso[ii[0]],alpha[i],flush=True)
  return ancla,sitio
 x=elige('V28',141,1.,-11.6,'Pliussa · salida del recodo','La orilla que se ve detrás de la loma desde la pasarela corta.')
 y=elige('V29',67,-1.,11.25,'Pliussa · linde del pinar','El tramo que seguía la diagonal del terreno, visto a pie desde la otra margen.')
 for j,suf in enumerate(['','-sitios']):
  lista=[p for p in read(real/('rutaJ1'+suf+'.json'))if p['id']in ('V15','V27')]+[x[j],y[j]]
  assert [p['id']for p in lista]==['V15','V27','V28','V29']
  save(real/('rutaK1'+suf+'.json'),lista)
def kit():
 ruta=read(real/'rutaK1.json')
 assert ruta[1]==read(E/'sobre_tablas-cauces7.json')['ruta'][1]
 construir('K1','visitaK','rutaK1.json',barandillas([ruta[1]['feet']]))
