from arenal import *
def afinar(o,t,r):
 # Replegar la parte seca de la grava hacia la línea que el agua alcanza en cada curva.
 # Proteger puntos de apoyo y árboles. No variar la primera fila ni el fondo.
 p,ix=np.unique(r.reshape(-1,3),axis=0,return_inverse=True)
 q=p[:,::2];s,e=o.localizar(q);d=abs(e);w=o.agua(s);h=p[:,1];g=suelo(q,t)
 a=.48*np.sin(.757*s+.716*e)+.33*np.cos(1.123*s-.85*e)+.19*np.sin(1.9*s+.62*e)
 b=.65*np.cos(.41*s+.27*e)+.35*np.sin(1.03*s+.64*e)
 forma=.93*a+.64*b
 centro=ancho0(o,s,np.sign(e))
 cambio=mix(d-centro,.94+.37*forma,3.54+.92*forma)
 muyseco=mix(g-w,.154,.605)*mix(h-w,.269,.585)
 ra,nn=cKDTree(o.plantas[:,::2]).query(q)
 apartar=mix(ra-o.rad[nn],1.22,2.52)
 lejos=mix(sh.distance(sh.points(q),o.tablero),.72,1.66)
 palos=mix(cKDTree(o.pies[:,::2]).query(q)[0],1.32,2.56)
 por_caminos=mix(cKDTree(equi(caminos()[o.k],.14)).query(q)[0],1.53,2.68)
 vel=mezcla(o,s)*apartar*lejos*palos*por_caminos
 protegidas=hum|rv|campo['navegable']|campo['apoyos']|campo['firme']|campo['tren']|campo['isla']
 vel[ndi.maximum_filter(protegidas,3)[celda(*q.T)]]=0.
 ideal=g-.071+.018*b
 # No bajar en la corriente ni rehacer la sección mojada, aunque la tierra subyacente esté baja.
 quedan=(vel*muyseco*cambio)*np.minimum(.298,np.maximum(0.,h-ideal))
 # Equilibrar el borde del dominio. Ningún hueco ni hilera de nodos delatada por la transición.
 base=arista(r).reshape(-1,3)
 nod=cKDTree(q).query(base[:,::2])[1]
 j=ix.reshape(-1,3)
 # Conservar también el apoyo de cualquier paño que alcance la zona de crecida.
 baja=np.min((h-w)[j],axis=1)<.212
 quedan[j[baja].ravel()]=0.
 quedan[nod]=0.
 pico=np.minimum(quedan,np.maximum(h-w-.235,0.))
 h-=pico
 f=p[ix.reshape(-1,3)]
 assert np.array_equal(f[:,:,::2],r[:,:,::2])and (f[:,:,1]<=r[:,:,1]).all()
 assert np.array_equal(base,arista(f).reshape(-1,3))
 return f
def comparar_corte(o,t,r,g):
 # Comprobar la sección seca y mojada en coordenadas mundiales, además del control métrico del cauce.
 v=Plano(r);u=Plano(g)
 q0=np.floor(r[:,:,::2].min((0,1)));q1=np.ceil(r[:,:,::2].max((0,1)))
 q,_=red(q0[0],q1[0],q0[1],q1[1],.125)
 def val(pl):return np.hstack([pl.top(y)for y in np.array_split(q,14)])
 y=suelo(q,t);r0=val(v);r1=val(u);ant=np.maximum(r0,y);nue=np.maximum(r1,y)
 dif=ant-nue
 assert min(dif)>-.00001
 grupo=dif>.0001
 s,e=o.localizar(q[grupo])
 distancia,ix=cKDTree(o.plantas[:,::2]).query(q[grupo])
 suelo0=np.min(nue[grupo]-o.agua(s));dg=distancia-o.rad[ix]
 pt=celda(*q[grupo].T)
 ctrl={k:int(campo[k][pt].sum())for k in ('humedal','reserva','navegable','apoyos','firme','tren','isla')}
 druta=cKDTree(equi(caminos()[o.k],.095)).query(q[grupo])[0].min()
 info=dict(protecciones=ctrl,m2=grupo.sum()/64.,cambio_m=np.percentile(dif[grupo],[0,50,95,100]),resguardo_m=suelo0,raices=min(dg),paso=druta,
    grava_previa_m2=np.sum(r0>y)/64.,grava_actual_m2=np.sum(r1>y)/64.)
 print(o.k,info,flush=True)
 assert not sum(ctrl.values()) and suelo0>.16 and min(dg)>.11 and druta>.82
 for k in ('vista','agua'):
  ref=np.load(D/'cauces3'/(o.k+'-lectura.npz'))[k]
  assert not np.any(Plano(ref).top(q[grupo])>nue[grupo]-.005)
 return info
def calculo(k):
 o=Curso(k)
 raw=np.load(D/'cauces3'/(k+'-fuente.npz'))
 t=tfin.copy();t.ravel()[raw['idx']]=raw['z']
 return o,t,raw['v'],raw['a'],raw['r']
if __name__=='__main__':
 for k in [s13,s14]:
  o,t,v,a,r=calculo(k);g=afinar(o,t,r)
  comparar_corte(o,t,r,g)
  if k==s13:ver(26,[(130,335),(69,402),(284,336),(450,322),(234,312),(186,412),(224,512),(412,477),(557,381)],g)
  else:ver(27,[(377,537),(310,677),(400,476),(410,390),(1136,330),(1120,367)],g)
