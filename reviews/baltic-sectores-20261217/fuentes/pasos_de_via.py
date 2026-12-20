from replantar import *
from pasarelas import ff,tablones,rodar,compilador,coords,binhash
from pasos_madera import caras_originales
propuesta=[('E1','Vuelta',1860,'Pista de Sosnovy Bor'),('E2','Interior',2851,'Camino de Gátchina'),('E3','Vuelta',3728,'Bifurcación del Neva'),('E4','Vuelta',1742,'Andén de Sosnovy Bor'),('E5','Vuelta',4908,'Andén de Tosno')]
def orientar(linea,k,c,d):
 r=rail[linea]
 c,d=np.broadcast_arrays(np.asarray(c),np.asarray(d))
 vecino=k+np.where(c>=0,1,-1)
 f=np.abs(c/(r['s'][vecino]-r['s'][k]))
 f=f[...,None]
 def seccion(idx):return r['p'][idx]+d[...,None]*r['n'][idx]
 xz=seccion(k)*(1-f)+seccion(vecino)*f
 y=r['y'][k]*(1-f[...,0])+r['y'][vecino]*f[...,0]
 return np.stack([xz[...,0],y,xz[...,1]],axis=-1)
def trazar(clave,linea,k,nombre,t=None):
 if t is None:t=definitivo()
 r=rail[linea]
 origin=r['p'][k];normal=r['n'][k];f=unit(r['p'][k+1]-r['p'][k-1])
 assert not r['steel'][k-2:k+3].any()
 ancho=1.145 if clave!='E5'else 1.034
 informe=dict(clave=clave,linea=linea,k=k,nombre=nombre,centro=origin,normal=normal,tangente=f,ancho=ancho,cota=r['y'][k])
 margenes=[]
 for lado in [-1,1]:
  paso=np.arange(4.5,12.76,.125)if clave!='E5'else np.arange(4.125,7.26,.125)
  eje=np.linspace(-ancho,ancho,21)
  q=orientar(linea,k,eje,paso[:,None]*lado)
  s=suelo(q[:,:,::2].reshape(-1,2),t).reshape(len(paso),-1)
  delta=s-q[:,:,1]
  L=np.linspace(0,1,len(eje));fin=delta[:,:1]+(delta[:,[-1]]-delta[:,:1])*L
  correct=np.clip(np.max(delta-fin,1)+.022,.031,.13)
  fin+=correct[:,None]
  rango=np.stack([(fin-delta).min(1),(fin-delta).max(1)],1)
  inclinacion=np.max(abs(fin-.232),axis=1)/(paso-1.42)
  peralte=abs(s[:,-1]-s[:,0])/(2*ancho)
  at=np.linspace(0,1,39)
  u=1.42+(paso[:,None,None]-1.42)*at[None,:,None]
  pts=orientar(linea,k,eje,u*lado)
  h0=suelo(pts[...,::2].reshape(-1,2),t).reshape(pts.shape[:-1])
  viad=pts[...,1]+.232+(fin[:,None,:]-.232)*at[None,:,None]
  despeje=(viad-h0).min(axis=(1,2))
  cerca=orientar(linea,k,0,lado*(paso[:,None]+np.array([.5,1.5,2.5])))
  g=suelo(cerca[...,::2].reshape(-1,2),t).reshape(cerca.shape[:-1])
  cambia=np.max(abs(np.diff(g)),1)
  cap=.173 if clave=='E5'else .148
  ok=(inclinacion<cap)&(peralte<.145)&(despeje>.003)&(rango[:,1]<.087)
  score=np.maximum(.087,inclinacion)*5+peralte*3.1+rango[:,1]*3+cambia*.48+paso*.074
  score+=np.where(ok,0.,20.)
  j=np.argmin(score)
  d=dict(lado=lado,largo=paso[j],canto=fin[j,[0,-1]],despeje=despeje[j],extremos=rango[j],pendiente=inclinacion[j],peralte=peralte[j],ok=ok[j],p=q[j,len(eje)//2,::2])
  print(clave,lado,*[round(float(a),3) for a in [paso[j],inclinacion[j],peralte[j],despeje[j],rango[j,1],cambia[j]]],bool(ok[j]))
  margenes.append(d)
 informe['lados']=margenes
 return informe
def disenar():
 dis={k:trazar(k,linea,n,nombre) for k,linea,n,nombre in propuesta}
 (D/'peones.json').write_bytes(enc(dis))
if __name__=='__main__':disenar()
