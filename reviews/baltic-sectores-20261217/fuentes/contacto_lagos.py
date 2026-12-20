from revision_orilla import *
def posibles(t,p):
 # Consultar todas las raíces sobre polígonos y sobre el mar, incluso donde el lago bordea la última celda seca.
 h0=suelo(p,t)
 jj=np.flatnonzero((vigente()['agua'][grid(*p.T)]| (h0<.99))&(tipos!='carrizo'))
 c=p[jj];y=hidrografia().top(c,.75);u=plano_agua()[0].top(c)
 s=(u>y);y=np.maximum(u,y)
 a=h0[jj].copy()
 with np.load(D/'saba3/salida.npz')as f:lamina=f['vista'];cuenca=np.vstack([f['gravaV'],f['piedras']])
 m=leng(c-[4800,5376])<53
 y[m]=np.maximum(y[m],Plano(lamina).top(c[m]))
 a[m]=np.maximum(a[m],Plano(cuenca).top(c[m]))
 g=(y-a)>-.1
 a[g]=np.maximum(a[g],plano_agua('gravaV')[0].top(c[g]))
 return jj,a-y,y
def inspeccion():
 t=np.load(C/'hu.npy');p,ix=posiciones();j,d,y=posibles(t,p)
 k=j[d<0]
 print('incluidos',len(j),'mojados',len(k),'por tipo',Counter(tipos[k]),'recolocaciones',np.intersect1d(ix,k).size,flush=True)
 if len(k):
  print('diferencia',np.round(np.percentile(d[d<0],[0,10,50,90,100]),3))
  print('naturaleza',Counter(ns[m].split('/')[-1][0:10]for m in mi[k]).most_common(10),'niveles',Counter(y[d<0].round(2)).most_common(8),flush=True)
 for lugar in [13,17]:
  u=np.array(read(D/'rutaB1.json')[lugar-1]['feet'])[::2];sel0=(leng(p[j]-u)<23)
  print('foto',lugar,[(i,round(dd,3),round(w,3))for i,dd,w in zip(j[sel0].tolist(),d[sel0].tolist(),y[sel0].tolist())if dd<.08])
 np.savez(D/'C1/pies.npz',j=j,d=d,y=y)
if __name__=='__main__':inspeccion()
