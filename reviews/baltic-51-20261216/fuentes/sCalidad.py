from sCauce import *
import sIntervalos as it
import costurasR
def pico(d,field,kw,radius0):
 c,L,p,q,y,r=way()
 v=contours(d,field,radius0)
 s,u,_,_,_=perfiles(v[:,:2])
 v=v[(s>.032)&(s<L-.032)]
 return v[np.argsort(-v[:,2])[:2]].round(3).tolist()
def supports(allbed):
 out=[]
 for i in ice:
  t=piedras(i);pts=np.vstack(groups(t))
  x,z=pts[:,::2].T
  val=np.maximum(alturas(x,z),calc(allbed,pts[:,::2]))-pts[:,1]
  split=np.cumsum([len(x)for x in groups(t)])
  anch=[round(float(m.max()),5)for m in np.split(val,split[:-1])]
  print('apoyos',i,len(anch),min(anch),'mínimo',np.argmin(anch))
  out.append(dict(id=i,penetracion_m=anch))
 return out
def metric(partes,show=1,detailed=True):
 cambiar(bajo)
 def fn(i):
  if i in partes:return partes[i]
  return final(i)
 c,L,p,q,y,r=way()
 all0=[ribS[0]-1,*ribS,ribS[-1]+1,iT]
 all0=[i for i in all0 if i in catalog or i==iT]
 q0=scene(8430.5,7560.2,38.,1017,fn,all0)
 arr=[np.vstack([fn(i)[j]for i in all0])for j in range(4)]
 path=hilo()
 roof0=triangles(iT,odol(iT).lods[3],lambda t:True)
 rock=np.vstack([piedras(i)for i in ice])
 r=it.terrain(ground,8432.,7563.,31.)
 roof=it.Surface(roof0[roof0[:,:,1].max(1)>4.])
 res={'anclajes':supports(arr[0])}
 for k,kw,kg,j in [('vista','w','h',0),('contacto','u','j',2)]:
  g,w=arr[j:j+2]
  f=np.linspace(-.295,L+.485,571);m=np.linspace(-2.75,2.75,345);M=len(m)//2
  pp=c(f)[:,None,:]+eje(c,f)[:,None,:]*m[None,:,None]
  npg=calc(g,pp);wl=calc(w,pp);h=np.maximum(npg,alturas(pp[...,0],pp[...,1]));dep=wl-h
  a=dep>.008
  wmin=np.sum(a,axis=1)*(m[1]-m[0])
  widths=(dep>.147).sum(1)*(m[1]-m[0])
  raw=dep[:,M]
  spread=abs(np.diff(h[:,M]))
  wet=q0[kw]>q0[kg]+.008
  _lbl,n=ndi.label(wet)
  info=np.bincount(_lbl.ravel())[1:]*q0['step']**2
  allu=sh.union_all([sh.union_all(sh.polygons(fn(i)[j+1][:,:,::2]))for i in ribS])
  pts=sh.get_coordinates(sh.segmentize(allu.boundary,.025));st0=perfiles(pts)[0]
  pts=pts[(st0>-.36)&(st0<L+.38)]
  drop=calc(w,pts)-np.maximum(calc(g,pts),alturas(*pts.T))
  sag0=np.sort(abs(np.diff(h,axis=1)),axis=1)[:,-1]
  stats=dict(ancho_m=np.percentile(wmin,[0,50,100]).tolist(),prof_m=float(raw.min()),centro_cambio_m=float(spread.max()),picos=pico(q0,wet,kw,1.08),picos_058=pico(q0,wet,kw,.58),cambio_lateral_m=float(sag0.max()),seccion_147_m=np.percentile(widths,[0,50,100]).tolist(),expuesto_max_m=float(drop.max()),grupos_m2=info.astype(float).tolist(),toc=float(f[wmin.argmin()]))
  res[k]=stats
  print(k,'ancho',np.round(stats['ancho_m'],2),'prof',round(stats['prof_m'],3),round(f[raw.argmin()],2),'delta',round(spread.max(),3),round(f[spread.argmax()],2),'bordes',round(drop.max(),3),pts[drop.argmax()].round(2),'lagos',info.round(3)[:6])
  print('picos',stats['picos'],'cambio lateral',round(float(sag0.max()),3),'enteros',np.round(stats['seccion_147_m'],3))
  if show:
   print('estaciones',np.round(f[::30],1))
   print('ancho',wmin[::30].round(2));print('prof',raw[::30].round(2))
   print('testigos',[(float(f[e].round(1)),[round(float(z0),2)for z0 in h[e,M-80:M+81:20]])for e in [120,175,484]])
  if detailed:
   proof=it.check(path,it.Surface(w),it.Surface(np.vstack([r,rock,g])),roof)
   print('hilo',proof)
   stats['hilo']=proof
   stats['juntas']=[costurasR.medir(a,b,j+1,fn)for a,b in pairwise(ribS)]
 return res
if __name__=='__main__':
 node=formaS()
 print('invertidos')
 for i,v in node.items():
  g=v[0];area=np.abs(np.cross(g[:,1]-g[:,0],g[:,2]-g[:,0])[:,1])*.5;print(i,area.min(),np.sum(area<.000015))
 if 'base'in sys.argv:metric({},False)
 c=metric(node,'p' in sys.argv,'local'not in sys.argv)
