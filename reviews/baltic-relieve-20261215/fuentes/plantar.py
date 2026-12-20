from biomas import *
def medir(root):
 cat=grupo();rasante()
 vv,gg,ww,cc=fields(cat)
 np.savez(root/'tapiz.npz',vv=vv,gg=gg,ww=ww,cc=cc,G=G)
 pts=[];index=[]
 for i,r in cat.items():
  if not (r.get('matas') or r.get('arbustos')):continue
  h=py.P3D(io.BytesIO(arch(r,True).read_bytes())).lods[0]
  subs=[f for f in h.faces if f.texture in (rush,meadow)]
  n=len(subs);k=min(v.point_index for f in subs for v in f.vertices)
  assert n%12==0 and set(subs)==set(h.faces[-n:])
  v=points(h)[k:k+n].reshape(-1,3,4,3)
  p=pose(i)[3] if 'path'in r else origen(i)
  roots=v[:,:,:2].mean((1,2))+p
  pts.extend(roots.tolist());index.extend([i]*len(roots))
 x,y,z=np.array(pts).T
 ids=np.array(index)
 input0=np.c_[x,z]
 wet=lamina(vv,input0)
 gap=np.maximum(lamina(gg,input0),suelo1(input0))-wet
 ground=np.maximum(lamina(gg,input0),suelo1(input0))
 print('agua',len(vv),len(pts),'en fondo',sum(gap<0),'raiz bajo agua',sum(y<wet-.11),'en aire',sum(y>ground+.02))
 verdict={}
 for i in np.unique(ids):
  ok=ids==i;s=gap[ok];free=(s>.072)&(y[ok]>=wet[ok]-.095)&(y[ok]<ground[ok]-.055)&(y[ok]>ground[ok]-.30)
  verdict[int(i)]=np.flatnonzero(free).tolist()
  if sum(~free)>10 or not np.any(free):print(i,len(free),sum(free),int(sum(s<0)),round(float((y[ok]-ground[ok]).max()),2))
 save(root/'plantas.json',verdict)
if __name__=='__main__':medir(D/'roll1')
