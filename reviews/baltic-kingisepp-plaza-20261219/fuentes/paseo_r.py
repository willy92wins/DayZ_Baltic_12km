"""Pasos complementarios usando los sólidos reales de los modelos nuevos y vecinos."""
import plaza as pk
from cotas_r import arbustos
from pasos_k import *
from traza_r import caminos,CubicSpline
def curvas(p):
 q=np.array(p)
 s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
 return CubicSpline(s,q,bc_type='natural')(np.linspace(0,s[-1],1+int(np.ceil(s[-1]/.051))))
def carriles():
 yield 'K01','Tienda oeste',[[-12.1,-16.55],[-12.1,-19.35]]
 yield 'K01','Tienda este',[[-8.55,-16.53],[-8.55,-19.32]]
 yield 'K01','Paso entre vitrinas',[[-12.1,-17.35],[-2.377,-17.351],[3.277,-17.242],[9.416,-17.177]]
 yield 'K01','Quiosco',[[4.19,-17.2],[4.19,-22.077]]
 yield 'K01','Refugio',[[9.38,-17.224],[9.38,-18.561]]
 yield 'K01','Puesto y carro',[[-1.88,-8.56],[-7.76,-8.526],[-9.855,-8.157],[-10.924,-7.988],[-14.,-8.086],[-15.426,-7.68],[-17.369,-7.18]]
 yield 'K01','Acera de la bicicleta',[[0.,-7.7],[1.682,-8.522],[2.537,-8.571],[5.483,-8.343],[8.928,-8.366],[10.551,-7.807],[10.942,-7.879],[12.156,-8.374]]
 yield 'K01','Banco del río',[[0.,10.79],[.13,11.44],[2.242,11.32],[3.077,10.64],[3.513,9.738],[4.812,9.372],[5.667,9.338]]
 yield 'K01','Tablón',[[.1,11.346],[-2.779,11.208],[-3.812,9.542],[-4.282,9.207],[-6.358,8.885]]
 yield 'K02','Andén completo',[[-23.48,-7.108],[25.681,-7.226]]
 yield 'K02','Patio de muelle',[[-22.,9.318],[-14.518,10.749],[-6.781,11.05],[5.943,11.044],[14.111,10.808],[22.303,8.534]]
 yield 'K02','Oficina de carga',[[-11.165,9.531],[-7.637,9.278],[-2.417,9.938],[.013,9.983],[3.778,9.326],[9.322,9.636],[10.682,9.847]]
 yield 'K02','Rampa del garaje',[[14.423,17.546],[14.421,18.998]]
 for k,e in ADIC.items():
  for i,(p,w) in enumerate(caminos(k)):yield e,'Rodada '+k+'-'+str(i+1),curvas(p)
def prueba(root):
 d,w=pistas(root);info=[]
 with np.load(root/'caras.npz')as f:
  for n,a in f.items():
   if n.startswith('P')and n.endswith('_geo'):d[n]=a
   # Suelo de planta baja. Evitar techos, pero conservar cierres verticales en la prueba de paso.
   if n[:4]in ('P001','P002','P003','P012')and n.endswith('_paso'):
    w[n]=a[a[:,:,2].max(1)<(4.18 if n.startswith('P012')else 5.79)]
 geo=np.concatenate(list(d.values()));nom=np.repeat(list(d),[len(v)for v in d.values()])
 suelo=np.concatenate(list(w.values()))
 ar=arbustos();centros=np.array([q[1]for q in ar]);radios=np.array([q[2]for q in ar])
 for k,n,cam in carriles():
  curva=isinstance(cam,np.ndarray)
  xy=cam if curva else muestra(cam,.024)
  p=calle(k,xy);aa=p.min(0);bb=p.max(0)
  v=suelo[((suelo.max(1)[:,:2]>=aa-.5)&(suelo.min(1)[:,:2]<=bb+.5)).all(1)]
  h=np.maximum(cota(p),pisada(v,p))
  ok=((geo.max(1)[:,:2]>=aa-1.6)&(geo.min(1)[:,:2]<=bb+1.6)).all(1)
  m,c=vecino(geo[ok],nom[ok],p,h,1.51 if curva else .835)
  tc=((centros>=aa-7)&(centros<=bb+7)).all(1)
  v=np.linalg.norm(p[:,None]-centros[tc],axis=-1)-radios[tc]
  arb=float(np.min(v,initial=9.))
  delta=abs(np.diff(h));g=delta/np.linalg.norm(np.diff(p,axis=0),axis=1)
  i=m.argmin();j=delta.argmax()
  print(n,round(m[i],3),c[i],xy[i].round(2),'salto',round(delta[j],4),xy[j].round(2),'verde',round(arb,2),flush=True)
  info.append(dict(sitio=k,ruta=n,camino=cam,muestras=len(p),radio=m[i],altura=1.966,desde=.245,cercano=c[i],punto=xy[i],delta=delta[j],salto=xy[j],p99=np.percentile(g,99),flora=arb))
 # Controles de ocupación del carro y del cobertizo (poste delantero izquierdo).
 for k,n,p in [('K01','K03',[-13.386,-5.736]),('K02','K04',[10.013,8.07])]:
  q=calle(k,[p])
  z=np.maximum(cota(q),pisada(suelo,q))
  dst,v=vecino(geo,nom,q,z)
  print('control',p,v[0],round(dst[0],3))
  assert v[0]==n+'_geo'and dst[0]<.16
 # El segmento oblicuo por delante del porche roza la columna. Se conserva de testigo.
 p=calle('K01',[[1.92,-8.19]])
 z=np.maximum(cota(p),pisada(suelo,p))
 corta,lado=vecino(geo,nom,p,z)
 assert corta[0]<.384 and lado[0]=='K11_geo'
 assert all(a['radio']>.384 and a['delta']<.04 and a['flora']>.384 for a in info)
 save(root/'paseo.json',dict(geometria=firma(root/'caras.npz'),rutas=info,controles=3,atajo=dict(limite=lado[0],radio=corta[0])))
if __name__=='__main__':prueba(pk.T/sys.argv[1])
