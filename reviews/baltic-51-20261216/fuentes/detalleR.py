from amplioR import *
from vanilla import normal
def faltan():
 allDZ=tab[np.array([n.startswith('dz/water/')for n in names])[tab['model']]]
 missing={}
 for k,(x,z,L)in zonesR.items():
  for v in allDZ[np.max(abs(allDZ['matrix'][:,9::2]-[x,z]),axis=1)<L/2.+28.]:
   i=int(v['ids'])
   if i in catalog:continue
   missing.setdefault(i,[]).append(k)
 more={}
 for i,use in missing.items():
  a=normal(i)
  if not any(len(q)for q in a):continue
  t=np.vstack(a)
  overlap=[k for k in use if len(clipped(t,zonesR[k][0],zonesR[k][1],zonesR[k][2]*.5+11.))]
  if overlap:
   f=fold/(str(i)+'.npz')
   if not f.exists():np.savez(f,*a)
   more[str(i)]=dict(id=i,modelo=model(i),sha=code(data(model(i))),fichero=sha(f),usar=overlap)
 print('vanilla',len(missing),len(more),set(k for q in more.values()for k in q['usar']))
 save(fold/'ampliacion.json',more)
def areas():
 return {**read(D/'censoR.json'),**read(fold/'completo.json')}
def review(k,a):
 X,Z,W,G,H,U,T=[a[l]for l in ('x','z','w','h','j','u','t')];st=a['step']
 wet=W>G+.008;real=U>H+.008
 near=edt(~wet,return_distances=False,return_indices=True)
 w=W[tuple(near)]
 depth=edt(wet)*st;dp=edt(real)*st
 rel=ndi.maximum_filter(depth,size=1+int(3.55/st));proof=ndi.maximum_filter(dp,size=1+int(3.55/st))
 shore=edt(~wet)*st
 w0=a['owner'][1][tuple(near)]
 g0=a['owner'][0]
 px=areas()[k];pts=[q for q in px['angulos'] if q[2]>43.]+px['expuesto']
 blocks=frag(*zonesR[k])
 rows=[]
 for x,z,angle in pts:
  i=np.unravel_index(((X-x)**2+(Z-z)**2).argmin(),X.shape)
  m=(X-x)**2+(Z-z)**2<4.2
  box=tab[np.hypot(tab['matrix'][:,9]-x,tab['matrix'][:,11]-z)<2.7]
  objs=[(int(v['ids']),Path(names[v['model']]).name)for v in box if not names[v['model']].startswith(namespaces)]
  dist=[float(b.distance(sh.Point(x,z)))if not b.is_empty else 200. for b in blocks]
  water=sorted(set(w0[m].ravel().tolist()))
  diff=w[m].max()-w[m].min()
  rows.append(dict(x=x,z=z,angulo=angle,y=[round(float(t[i]),3)for t in (w,G,H,T,rel,proof)],agua=water,grava=int(g0[i]),salto=round(float(diff),4),cercanos=objs,protegido=dist))
 return rows
if __name__=='__main__':
 cambiar(bajo);faltan()
 out={}
 for k,a in areas().items():
  if not(a['expuesto']or any(row[-1]>43 for row in a['angulos'])):continue
  d=cuadro(k,.074)
  out[k]=review(k,d)
  print(k,len(out[k]),flush=True)
 save(fold/'sitios.json',out)
