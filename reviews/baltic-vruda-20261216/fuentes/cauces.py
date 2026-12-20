from superficie import *
def evaluar(n,items,x,z,r=43.,paso=.05):
 a=next(q['frames'][0]for q in read(O/'Baltic-Recorrido-Fotos/indice.json')['items'] if q['id']==n)
 other=[];bed=[];wat=[]
 for i in items:
  g,wc=getgeo(i);bed.append(g);wat.append(wc)
  other.append(triangles(i,odol(i).lods[0],lambda q:not (agua(q)or grava(q))))
 size=int(round(r/paso))//2*2+1;origin=size//2
 offset=(np.arange(size)-origin)*paso
 X,Z=np.meshgrid(x+offset,z-offset);h=alturas(X,Z)
 b,s,o=(raster(np.vstack(arr),x,z,paso,size)for arr in (bed,wat,other))
 cov=np.maximum.reduce([h,b,o]);d=s-cov
 inside=d>.01
 region,count=ndi.label(inside)
 result={'foto':a['sha'],'wrp':A['mundo'],'x':x,'z':z,'id':items,'local':int(region[origin,origin]),'resolucion':paso,'cotas_centro':dict(terreno=h[origin,origin],grava=b[origin,origin],lamina=s[origin,origin],profundidad=d[origin,origin]),'paso':[]}
 print(n,'calado centro',result['cotas_centro'],'superficie componentes m2',np.sort(np.bincount(region.ravel())[1:])[::-1][:6]*paso**2)
 if n=='TPUENTE':
  near=(X-x)**2+(Z-z)**2<.8**2
  result['radio_80cm']=dict(d_min=float(d[near].min()),d_max=float(d[near].max()),lamina_min=float(s[near].min()),lamina_max=float(s[near].max()),parte_sin_agua=float((~inside[near]).mean()))
  print(result['radio_80cm'])
 else:
  j=origin
  r0=region[j,origin]
  if not r0:
   j=np.flatnonzero(inside[:,origin])[np.argmin(abs(np.flatnonzero(inside[:,origin])-origin))]
   r0=region[j,origin]
  same=region==r0
  for delta in np.arange(-12.,14.1,1.):
   u=origin+int(round(delta/paso))
   seg=np.flatnonzero(same[:,u]);assert len(seg),delta
   groups=np.split(seg,np.flatnonzero(np.diff(seg)>1)+1)
   reach=max(groups,key=lambda a:len(a))
   vec=d[reach,u]
   row=[float(x+delta),float(np.mean(Z[reach,u])),float(len(reach)*paso),float(np.max(vec)),float((vec>vec.max()*.7).sum()*paso)]
   result['paso'].append([round(q,3)for q in row])
  print('x,z,ancho N-S,calado,ancho al 70% de la profundidad máxima');print(result['paso'][::2])
 save(D/(n+'-seccion.json'),result)
if __name__=='__main__':
 evaluar('TPUENTE',[19399096],11357.2,6719.55,r=10.,paso=.025)
 evaluar('SUYDA',list(range(16829901,16829908)),8433.,7558.)
