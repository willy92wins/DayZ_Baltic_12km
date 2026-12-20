"""Pasos abiertos desde la red de calles y el patio de giro. Desgaste y controles comparten la misma traza."""
from entorno_hitos import *
def curva(x):
 p=np.array(x,float)
 for _ in range(2):
  d=np.diff(p,axis=0)
  p=np.r_[p[:1],np.stack([p[:-1]+d*.19,p[1:]-d*.19],1).reshape(-1,2),p[-1:]]
 return sh.LineString(p).simplify(.015)
def rutas(k):
 b=bordes(k,ubicar(k))
 def u(n):return b[n].mean(0)
 if k=='B01':
  return {
   'Parada y escalera':(.99,curva([(5716.7,8110.9),(5717.8,8114.3),(5718.2,8116.5),u('escala')])),
   'Bomba a plaza':(.78,curva([(5696.4,8104.6),(5700.5,8112.7),(5704.6,8115.6),(5709.4,8116.8),(5717.8,8116.4),(5724.2,8116.25),(5730.4,8115.7),(5735,8111.0)])),
   'Servicio este':(.83,curva([(5735.,8114.),(5737.6,8116.5),(5738.85,8123.2),(5738.42,8127.2),u('este')])),
   'Linde':(.56,curva([(5738.73,8127.2),(5740.3,8130.4),(5740.75,8135.4),(5741.2,8141.9),(5740.5,8148.15),(5738,8151.9),(5734.5,8152.8),(5724.6,8153.1),(5713.5,8151),(5705,8150.55),(5702,8146.9),(5698.4,8140.6),(5698.5,8135.0),(5700.7,8129.8),(5701.25,8121.2),(5703.,8119.3)]))}
 if k=='U01':
  return {
   'Baliza':(.62,curva([(3054,8577.6),(3052.7,8583.7),(3052.1,8590.4),(3054.62,8596.45),(3055.75,8598.5),(3055.7,8601.1),(3055.95,8605.95),(3052.26,8609.72),(3051.65,8611.73),(3051.01,8612.45),(3050.21,8612.94),(3045.4,8613.6),(3039.2,8615.0),(3032,8624.1)])),
   'Este':(.59,curva([(3055.68,8605.1),u('lateral')])),
   'Varadero':(.75,curva([(3045.4,8613.6),(3038,8613.78),(3031.3,8612.6),(3023.4,8610),(3017.9,8608.85),(3011.65,8602.57),(3005.69,8599.78),(3005.96,8595.46),(3005.96,8593.68),(3005.1,8591.65),(2997.,8592.8)])),
   'Observación':(.89,curva([(3032.3,8612.7),u('mar')])),
   'Escalera de mar':(.81,curva([(3017.9,8608.85),u('torre')])),
   'Redes':(.64,curva([(3052.1,8588.1),(3048.6,8588.9),(3041.7,8589.3),(3037,8588.6),(3031.7,8585.7),(3028.5,8585.15),(3026.3,8584.23),(3022.3,8580.6),(3016.,8583.86),(3010.83,8583.75),(3009.88,8585.14),(3008.2,8590.97),(3005.1,8591.65)])),
   'Patio':(.89,curva([(3028.5,8585.15),u('patio')]))}
 return {
   'Acceso norte':(.81,curva([(3178.55,8821.9),(3171.8,8822.08),(3166,8822.78),(3158.4,8827.8),(3151.4,8829.96),(3146.4,8831.14),(3142.85,8831.7),u('norte')])),
   'Puesto y patio':(.86,curva([(3179.,8787.6),(3174,8790.3),(3167.3,8791.2),(3159.3,8791.9),(3149.7,8795.22),(3142.7,8794.55),u('sur')])),
   'Trasera':(.73,curva([(3142.7,8794.55),(3136.35,8796.5),(3133.6,8799.46),(3133.7,8808.5),(3133.13,8814.55),(3133.47,8823.7),(3136.,8829.93),(3142.85,8831.7)])),
   'Puesto oeste':(.65,curva([(3133.13,8814.55),u('trasera')])),
   'Acceso al golfo':(1.225,senda()),
   'Patio a playa':(.76,curva([(3149.7,8795.22),(3153.,8790.4),(3154.5,8786),(3154.4,8782.83)]))}
TERMINOS={'B01':{'Parada y escalera','Servicio este'},'U01':{'Observación','Escalera de mar','Patio','Este'},'U02':{'Acceso norte','Puesto y patio','Puesto oeste'}}
def chequeo(k,v,ter,noverde=True):
 data={}
 for n,(w,r) in rutas(k).items():
  inicio=n in TERMINOS[k]
  a=linea(r,.12)
  b=coords(ter,a)
  risas=np.abs(np.diff(b))/np.linalg.norm(np.diff(a,axis=0),axis=1)
  dist=[]
  for s,q in v.items():
   t=q['tipo']
   if t in ('calle','agua','tren')or (s==k and inicio)or(noverde and t in TIPOS):continue
   g=q['paso']
   if g.distance(r)>w+3.0:continue
   dist.append((g.distance(r),s))
  dist.sort()
  data[n]=dict(formacion=r.length,radio=w,libre=dist[0][0]if dist else None,proximo=dist[0][1]if dist else None,rasante=[b.min(),b.max()],pendiente=risas.max())
  print(n,round(r.length,1),'máx',round(risas.max(),2),'Mín.',[(round(d,2),q)for d,q in dist[:3]],'OBJ',w)
 return data
if __name__=='__main__':
 for k in IDS:
  ter,inf,res=rasar(k,ubicar(k))
  v=disponer(k,ter)
  diagnostico(k,v,ter)
  chequeo(k,v,ter)
