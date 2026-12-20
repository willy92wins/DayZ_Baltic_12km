from boca import *
tile=16817669
def look():
 i=tile; old=obj(i)
 print('usos',len(fijos[fijos['model']==pool[i]['model']]),model(i))
 for n in ('auto_center','bounding_center','bbox_min','bbox_max','bounding_sphere','bbox_min_visual','bbox_max_visual','geometry_center','geometry_sphere'):
  s=getattr(old.model_info,n)
  try:s=xyz(s)
  except:pass
  print(n,s)
 print('L', [xyz(v).tolist() for v in old.lods[2].vertices],pose(i))
 print('road UV',str(old.lods[3].uv_sets[0])[:320])
 print('faces',tri(old.lods[0],pose(i)).round(2)[:,:,::2].astype(int).tolist())
 print('float ctr',repr(pose(i)[3]))
 print('bordes',repr(yz(raw['agua'][raw['aguaid']==oid][:,:,::2].reshape(-1,2))))
 v=raw['vista'][raw['vistaid']==oid].reshape(-1,3)
 print('north',np.unique(np.c_[v,yz(v[:,::2])][yz(v[:,::2])[:,1]>-1],axis=0).round(8))
 print('anterior',len(near(wood,*pin,7)))
 print('bajo',[(t,round(float(sh.Polygon(t).area),3))for t in []])
 print('agua 1153',[(i,model(i))for i in np.unique(dbs[0].local('laminas',1427,1154.22,1.,ids=True)[1])])
if __name__=='__main__':look()