"""Itinerarios en los ODOL originales, en ejes locales, del patio a cada estancia de la planta baja."""
from vivienda_b import *
from trazar_b import dibujar
# Punto sobre tierra delante de los escalones, vuelta a la misma puerta si no hay salida trasera.
RUTAS={
 '101':[(0,-6.18),(0,-1.62),(-.15,.01),(-2.51,.01),(-2.9,-1.05)],
 '102':[(.40,-5.7),(.4,-3.3),(.37,-1.51),(2.86,-1.50),(.38,-1.50),(-2.44,-1.51),(-4.085,-1.52),(-4.085,.45),(-4.085,2.15),(-4.085,4.7)],
 '103':[(4.58,-.29),(-2.14,-.27),(-2.12,-2.61),(-1.41,-3.12),(-1.24,-4.4)],
 '104':[(7.85,1.66),(5.5,1.70),(1.66,1.70),(1.666,.4),(1.68,-1.48),(1.91,-2.08),(1.92,-3.83),(.78,-3.94)],
 '107':[(-2.26,5.75),(-2.26,2.81),(-1.65,2.72),(-1.57,-1.26),(-1.29,-1.71),(.75,-1.76),(1.38,-2.25),(1.38,-5.72),(1.38,-2.25),(5.95,-2.25),(5.95,-5.95)],
 '108':[(4.78,-5.14),(4.78,.13),(2.8,.13),(.23,.05),(-3.88,.16),(-5.76,.17),(-5.76,-5.65)],
 '111':[(8.33,3.54),(4.03,3.54),(3.26,3.99),(1.39,3.94),(.78,3.64),(.78,.89),(.45,-1.98),(-4.49,-1.98),(-4.49,7.88)],
 '201':[(7.13,-5.97),(7.13,.37),(3.21,.37),(.84,.21),(-.49,.12),(-2.51,.02),(-2.9,-.35),(-3.18,-1.48),(-3.35,-2.58),(-3.06,-3.19),(3.36,-3.17),(3.36,-6.33),(3.36,-3.17),(3.36,.41),(.47,.33),(.37,1.71),(.02,2.43),(-3.84,2.43),(-3.84,5.79)]
}
FRENTE={'101':180,'102':180,'103':90,'104':90,'107':0,'108':180,'111':90,'201':180}
def ruta(tipo):
 r=RUTAS[tipo[1:]]
 if tipo=='s104':r=r[:4]+[(1.58,-1.49),(1.14,-2.14),(-1.66,-3.23)]
 if tipo=='c201':r=r[:5]+[(-3.23,.12),(-3.83,-.65),(-3.89,-1.98),(-3.51,-2.63),(-2.91,-3.13)]+r[10:]
 return r
FUERA={'c107':'Giro sobre mobiliario de origen','s108':'Falta de continuidad del piso tras la primera puerta','c201':'Estrechamiento junto a cama y armario'}
TIPOS=[k for k in FAMILIAS if k not in FUERA]
def piso(l,q):
 p=np.asarray(q);r=p.reshape(-1,2);z=l.h(r);ts=l.suelo[l.suelo[:,:,1].max(1)<l.nivel+.45]
 if len(ts):
  a,b=r.min(0),r.max(0);t=ts[:,:,::2]
  for f in ts[((t.max(1)>=a)&(t.min(1)<=b)).all(1)]:
   o=f[0,::2];mx=f[1:,::2]-o
   if abs(np.linalg.det(mx))<1e-10:continue
   uv=(r-o)@np.linalg.inv(mx)
   hit=(uv.min(1)>=-1.e-6)&(uv.sum(1)<=1.000001)
   z[hit]=np.maximum(z[hit],f[0,1]+uv[hit]@(f[1:,1]-f[0,1]))
 return z.reshape(p.shape[:-1])


def pasos(c,ruta):
 objetos={**c.solid,**c.proxies,**{'p'+str(p.i):p.en(1)for p in c.doors if p.humana}}
 for j,(a,b)in enumerate(zip(ruta,ruta[1:])):
  g=sh.LineString([a,b])
  p=np.linspace(a,b,math.ceil(g.length/.02)+1);h=piso(c,p)
  d,n=min((v.distance(g),k)for k,v in objetos.items()if not v.is_empty)
  abrir=sorted((g.project(g.intersection(x.area).centroid),x.i)for x in c.doors if x.humana and x.area.intersects(g))
  yield dict(tramo=j,fijo=d,obj=n,salto=float(np.max(abs(np.diff(h)))),desde=h[0],hasta=h[-1],paso=[k for _,k in abrir])
def resumen(tipo):
 c=prototipo(tipo)
 c.o[:]=0;c.b=c.o[::2];c.h=lambda p:np.zeros(np.asarray(p).shape[:-1])
 r=ruta(tipo);p=list(pasos(c,r))
 hueco=min(d['fijo']for d in p);salto=max(d['salto']for d in p)
 if tipo=='s108':
  print('Obstáculos',[(n,np.round(g.bounds,2))for n,g in c.solid.items()if g.intersects(sh.LineString(r))])
  q=np.linspace(r[0],r[1],501);z=piso(c,q);print(q[np.where(abs(np.diff(z))>.12)])
 print(tipo,round(hueco,3),round(salto,3),[i for d in p for i in d['paso']],[(d['tramo'],d['obj'],round(d['fijo'],2),round(d['salto'],2))for d in p if d['fijo']<.40 or d['salto']>.18],[(x.i,round(x.giro().distance(c.muebles),3))for x in c.doors if x.humana and x.giro().distance(c.muebles)<.055],flush=True)
 if len(sys.argv)>1:outdata(T/f'{sys.argv[1]}/{tipo}.svg',dibujar(c,11 if tipo.endswith('201')else 10,[r]))
if __name__=='__main__':
 for tipo in FAMILIAS:resumen(tipo)
