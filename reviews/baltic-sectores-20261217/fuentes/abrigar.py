from reproyeccion import *
import saba_descarga as sd
def manto(t,prev):
 # El espesor se desvanece en los extremos y en las raíces. Mismos nodos y diagonales que el lecho.
 q,idx=red(4782,4824,5352,5406,1.)
 s,n=sn(q);e=n-curva(s);d=abs(e);p=q[:,0];z=q[:,1]
 g=suelo(q,t);r=g-.054
 a=np.unique(prev.reshape(-1,3),axis=0)
 error,ix=cKDTree(q).query(a[:,::2]);assert error.max()<1.e-7 and len(ix)==len(np.unique(ix))
 r[ix]=a[:,1]
 # Cubrir la franja de oleaje que antes volvía a asomar por detrás de la grava.
 # No se modifica la cara de ninguna roca, el agua, el eje o el humedal.
 rim=np.where(e>0, mix(s,7.6,10.6)*(1.-mix(s,21.5,26.8)),mix(s,10.5,14.4)*(1.-mix(s,23.2,28.6)))
 dec=.67*np.sin(.847*s+.61*e)+.33*np.cos(1.81*s-.42*e)
 capa=mix(d,1.81,2.76)*(1.-mix(d,7.+dec*.65,9.+dec*.68))
 dulce=mix(g,.699,.908)*(1.-mix(g,1.58+.11*dec,1.88+.08*dec))
 # Los apoyos secos de los árboles conservan la forma del terreno bajo la corteza.
 locales=np.where(leng(xz-[4793.,5386.])<24.)[0]
 ra=np.array(xz[locales],float)
 f={m['id']:m['pos']for m in read(D/'D1/ribera.json')['cambios']}
 for j,i in enumerate(locales):ra[j]=f.get(ob['ids'][sel[i]],ra[j])
 ds=cKDTree(ra).query(q)[0]
 radial=mix(ds,.31,1.41)
 peso=rim*capa*dulce*(.346+.654*radial)
 val=(.113+.011*dec+.008*np.sin(s+2.35*e))*peso-.046
 dif=np.maximum(0.,g+val-r)*mix(peso,.07,.45)
 h=r+np.minimum(dif,np.where(e>0,.236,.123))
 m=h-r>1.e-7
 sel0=idx[((h[idx]>g[idx]).any(1))|(np.min(abs(h[idx]-g[idx]),1)<.005)]
 assert min(ds[m])>.31 or np.max(val[ds<.31],initial=0.)<.037
 assert np.max(h[m]-np.maximum(g,r)[m])<.112
 print('nodos',m.sum(),'min/max',q[m].min(0),q[m].max(0),len(sel0),'raíces',np.min(ds[m]),flush=True)
 return np.c_[p,h,z][sel0]
def comprobar(t,antes,actual,z,rc):
 gr0=Plano(antes);gr=Plano(actual)
 q,it=red(4782,4824,5352,5406,.125);g=suelo(q,t)
 h=np.maximum(g,gr.top(q));old=np.maximum(g,gr0.top(q))
 assert np.min(h-old)>-.00001
 dif=h-old>.00001;s,n=sn(q);d=n-curva(s)
 ck=celda(*q.T)
 print('m2',dif.sum()/64.,'alturas',np.percentile((h-old)[dif],[1,50,100]),'s,d',min(s[dif]),max(s[dif]),min(abs(d[dif])))
 for k in ['navegable','humedal','reserva','apoyos','firme','tren','isla']:
  print(k,np.count_nonzero(campo[k][ck]&dif),end=' ')
 print()
 y=Plano(z).top(q,.5)
 p=Plano(np.vstack([v[ar[us]] for v,ar,us,m,i in rc])).top(q)
 for c in [.5,.65,.75,.85,1.]:
  w=np.maximum(c,y);nw=(w>h);o=w>old
  print(c,'m2',np.sum(nw!=o)/64.,'con piedras',np.sum((nw!=o)&(w>p))/64.,'libre',np.min((w-np.maximum(p,h))[(abs(d)<=1.03)&(s>=3.9)&(s<=21.95)]))
  assert not np.any(nw&~o)
 pts=np.array([[4798.35,5386.92],[4788.7,5380.93],[4784.73,5385.26],[4794.78,5397.04]])
 for pt,a1,b1 in zip(pts,np.maximum(gr.top(pts),suelo(pts,t)),np.maximum(gr0.top(pts),suelo(pts,t))):print('bajo raíz',pt,round(a1-b1,4))
 br=np.vstack([q for q,_,_,_,_ in rc])
 print('mayor',q[np.argmax(h-old)],g[np.argmax(h-old)],h[np.argmax(h-old)])
 assert min(h-old)>-.00001 and abs(h-old).max()<.12
 print('cantos',max(np.maximum(gr.top(br[:,::2]),suelo(br[:,::2],t))-np.maximum(gr0.top(br[:,::2]),suelo(br[:,::2],t))))
 ver(23,[(x,y)for x,y in [(920,411),(1010,419),(1160,432),(1220,435),(1340,449),(670,614),(816,619),(965,627),(1190,640)]],actual)
 ver(21,[(120,401),(210,410),(360,400),(525,388)],actual)
if __name__=='__main__':
 t,w,r,e,z,rc=sd.serie();f=manto(t,r);comprobar(t,r,f,z,rc)
