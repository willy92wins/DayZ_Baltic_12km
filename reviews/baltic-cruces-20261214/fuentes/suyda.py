from curvas import *
railID=19400239
def sectionry():
 v=pose(railID);return points(py.P3D(io.BytesIO((F/'via01/project'/model(railID)).read_bytes())).lods[-1]).reshape(-1,2,3)+v[3]
def traza():
 q=sectionry(); ctr=q.mean(1)
 for i,v in enumerate(ctr):
  if i%2==0:print(i,v.round(2),q[i,1].round(2))
 print('terrain')
 db=dbs[0];t,b=crop('SU',db)
 w=shapearea(t);bed=shapearea(b)
 for i in [16832978,16832979]:
  l=tri(obj(i).lods[5],pose(i));u=np.unique(l.reshape(-1,3),axis=0)
  yh=lamina(b,u[:,::2]);wa=lamina(t,u[:,::2]);print(i,'puntos',len(u),'sin grava',sum(yh<0),'anclajes',sum(u[:,1]<yh),'mojados',sum(u[:,1]<wa))
  print('minimas',u[np.argsort(u[:,1])[:2]].round(2))
 for k in [19397491,16817686,16829904]:
  o=obj(k);print(k,[(int(lod.resolution),len(lod.faces),str(getattr(lod,'properties',''))[:66])for lod in o.lods],pose(k).round(2).tolist())
 print('water')
 for x in range(8413,8455,2):
  r=sh.LineString([(x,7542),(x,7584)])
  s=w.intersection(r);ax=bed.intersection(r);c=s.centroid;xy=np.array(c.coords)
  print(x,round(c.y,2),np.round((s.length,ax.length,lamina(t,xy)[0],lamina(b,xy)[0]),2),np.round(s.bounds[1::2],2))
if __name__=='__main__':traza()
