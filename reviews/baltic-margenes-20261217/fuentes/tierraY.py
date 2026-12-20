from tierraX import *
from entrega import espacio
YROOT=D/'Y'
def preparar():
 espacio(110<<20);extiende()
 # En el arcén exterior del remanso, conservar un abanico de grava y pradera.
 centros['SU']=(5974.43,4481.68,3.54,2.77)
 fuerza['SU']=.56;bosque['SU']=.31
 result=fabricar(YROOT/'v3')
 old=read(XROOT/'v3/terreno.json')['capas']
 assert set(result)==set(old)
 nuevos=[p for p in result if result[p]['resultado']!=old[p]['resultado']]
 assert nuevos==[capa(15,20)],nuevos
 a=textura((XROOT/'v3/proyecto'/nuevos[0]).read_bytes())
 b=textura((YROOT/'v3/proyecto'/nuevos[0]).read_bytes())
 ix=np.any(a!=b,axis=2)
 r,c=np.nonzero(ix);x=c+15*384-63.5;z=12288+63.5-r-20*384
 d=zonas('SU');dist=tomar(d,'dist',x,z)
 assert np.min(dist)>.30 and not tomar(d,'wet',x,z,0).any()
 suelo=np.array([a[ix,:3],b[ix,:3]]).astype(float).sum(axis=-1)/255.
 assert np.all(np.abs(x-5974.43)<4.4)and np.all(np.abs(z-4481.68)<3.47)
 res=dict(zona='SU',ajuste=nuevos,pares=len(r),distancia_min=float(dist.min()),grava_antes_despues=(1.-suelo.mean(1)).tolist())
 print(res);save(YROOT/'playa.json',res)
if __name__=='__main__':preparar()
