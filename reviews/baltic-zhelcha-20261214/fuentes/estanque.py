from bordes import *
prevb=Path(os.environ['PREV_O'])
pin=[1427.,1153.36]
def showzone(x,z,r):
 for tag in ('laminas','lechos'):
  t,ids=dbs[1].local(tag,x,z,r,ids=True)
  for i in np.unique(ids):
   name=model(i);v=t[ids==i]
   print(tag,i,name,len(v),v.min((0,1)).round(2),v.max((0,1)).round(2))
   if tag=='laminas' and max(v[:,:,1].ravel())>2.66:
    print('model',pose(i)[3].round(5),hashlib.sha256(data(name)).hexdigest()[:10],np.sum(fijos['model']==pool[i]['model']))
    for j,l in enumerate(obj(i).lods):print('lod',j,l.resolution,len(l.faces),[q.split(chr(92))[-1] for q in l.textures][:5],len(l.proxies))
    a=np.unique(v.reshape(-1,3),axis=0)
    print(a[np.all(abs(a[:,::2]-[x,z])<[10,10],axis=1)][:30].round(4).tolist())
 for j in [0,1]:
  t,idx=dbs[j].local('laminas',x,z,r,ids=True)
  for i in np.unique(idx):
   s=shapearea(t[idx==i])
   print(j,i,s.distance(Point(x,z)),s.intersection(sh.box(x-r,z-r,x+r,z+r)).simplify(.05).wkt[:375])
if __name__=='__main__':
 showzone(*pin,5)
 print('margen',land.distance(Point(*pin)),guard('Z1').distance(Point(*pin)))
 print(land.intersection(sh.box(1418,1140,1440,1156)).wkt[:408])
 maskgrid('Z1',1416,1441,1140,1164)
 show('Z1',grid,1427,1150,14,504,dbs[1],True).save(P/'previa_z.png')
