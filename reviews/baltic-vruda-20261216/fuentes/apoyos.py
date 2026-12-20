from ladera import *
def reunion(f):
 xx,zz=5211.8,5887.1;brief=[]
 a=tab[np.hypot(tab['matrix'][:,9]-xx,tab['matrix'][:,11]-zz)<112.]
 for row in a:
  i=int(row['ids']);m=names[row['model']]
  if i in f.wetids or m.startswith(('baltic_water','baltic_stream','dz/')):continue
  l=odol(i).lods[0]
  t=triangles(i,l,lambda t:True)
  if not t.size:continue
  lo,hi=t.min((0,1)),t.max((0,1));d=float(np.linalg.norm(np.maximum(0,np.maximum(lo[::2]-[xx,zz],[xx,zz]-hi[::2]))))
  if d>19:continue
  brief.append((round(d,2),i,Path(m).name,lo.round(3).tolist(),hi.round(3).tolist()))
  if d<10:
   n=641;st=.020;top=raster(t,xx,zz,st,n)
   pre=raster(f.pret,xx,zz,st,n);post=raster(f.post,xx,zz,st,n)
   delta=abs(pre-post)>.00001;hit=delta&(top>-80.)
   print('L',m,[(l.resolution,len(l.faces))for l in odol(i).lods]if hasattr(l,'resolution')else l.textures[:3],np.sum(hit),flush=True)
   if hit.any():
    print('solape',np.round(np.percentile((top-pre)[hit],[0,10,50,90,100]),3))
    for tex in l.textures:
     y=raster(triangles(i,l,lambda k:k==tex.lower()),xx,zz,st,n)
     vis=hit&(y>-80.)
     if vis.any():print(tex,vis.sum(),np.round(np.percentile((y-pre)[vis],[0,10,50,90,100]),3))
 for a in sorted(brief)[:22]:print(a)
if __name__=='__main__':reunion(Frente())
