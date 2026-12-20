"""Cruce bajo hacia la tienda y desembarco del frente. Control sobre las caras leídas de ODOL."""
from pasos_k import *
def medir(obra):
 d,w=pistas(obra)
 with np.load(obra/'caras.npz')as f:
  for k in f.files:
   if k.startswith('P')and k.endswith('_geo'):d[k]=f[k]
 ge=np.concatenate(list(d.values()));nom=np.repeat(list(d),[len(v)for v in d.values()])
 suelo=np.concatenate(list(w.values()))
 registros=[]
 for n,camino in [('Principal',[[0,-12],[0,-5.7]]),('Tienda',[[-8.75,-17.65],[-8.75,-8.56],[-1.88,-8.56],[0,-7.75],[0,-5.7]])]:
  loc=muestra(camino,.026)
  p=calle('K01',loc);h=np.maximum(cota(p),pisada(suelo,p))
  delta=abs(np.diff(h));g=delta/np.linalg.norm(np.diff(p,axis=0),axis=1)
  m,c=vecino(ge,nom,p,h)
  i=np.argmin(m);j=np.argmax(delta)
  print(n,obra.name,'paso',m[i],c[i],loc[i].round(2),'salto',delta[j],loc[j].round(3),'p99',np.percentile(g,99),flush=True)
  registros.append(dict(ruta=n,muestras=len(p),camino=camino,radio=m[i],cercano=c[i],punto=loc[i],delta=delta[j],p99=np.percentile(g,99)))
 return registros,w,d
def revisar_calle(actual,anterior):
 negativo,_,_=medir(anterior)
 nuevo,w,d=medir(actual)
 assert negativo[0]['delta']>.32
 assert min(v['radio']for v in nuevo)>.384 and max(v['delta']for v in nuevo)<.04
 # Muestrear la costura desde el canto del ODOL 1939561[34], sin usar el generador del pavimento.
 tr=np.concatenate([w[str(i)+'_paso']for i in [19395613,19395614]])
 p=taller('K01',tr[:,:,:2].reshape(-1,2))
 l=np.unique(p[p[:,1]>-13],axis=0)
 xx=np.linspace(-2.39,2.39,193)
 local=np.stack([xx,np.interp(xx,l[:,0],l[:,1])-.010],1)
 Q=calle('K01',local)
 dif=pisada(w['K01_paso'],Q)-pisada(tr,Q)
 print('labio calle',len(dif),dif.min(),dif.max(),flush=True)
 assert np.isfinite(dif).all()and abs(dif).max()<.01
 sitio=np.array([[3642.83,6877.33]])
 z=float(pisada(tr,sitio)[0]);base=float(cota(sitio)[0])
 assert abs(z-5.00379)<.003 and abs(base-4.40740)<.003
 # El pretil no invade el firme entre los bordes de la calzada.
 geo=d['K03_geo']
 baranda=geo[geo[:,:,2].max(axis=1)>4.95]
 assert len(baranda)>0
 banda=sh.intersection(unir(tr),unir(baranda))
 print('intrusión de sólidos sobre calzada, m2',banda.area)
 assert banda.area<.003
 col=sh.intersection(unir(tr),unir(w['K03_paso']))
 print('solape de las losas de las dos aceras con calzada, m2',col.area)
 assert col.area<.30
 save(actual/'vereda.json',dict(geometria=firma(actual/'caras.npz'),calzada=firma(DAT/'calzada_k.npz'),prueba_anterior=negativo,rutas=nuevo,muestras=len(dif),min_m=dif.min(),max_m=abs(dif).max(),delta=max(v['delta']for v in nuevo),V02=dict(terreno=base,asfalto=z,medido=5.00379)))
if __name__=='__main__':revisar_calle(*(Z/s for s in sys.argv[1:]))
