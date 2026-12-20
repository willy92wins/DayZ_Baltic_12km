from estanque import *
oid=16830688
def around():
 print(pose(oid))
 for j in [0,1]:
  t,i=dbs[j].local('laminas',1428,1146,12,ids=True)
  for n in np.unique(i):
   v=t[i==n]
   if np.any((v.min(1)[:,[0,2]]<[1430,1153.8]).all(1)&(v.max(1)[:,[0,2]]>[1425,1139]).all(1)):
    print(j,n,model(n).split('/')[-1],len(v),v.min((0,1)).round(2),v.max((0,1)).round(2))
 printmeta(19397491)
 for name in ['agua','vista','grava']:
  t=raw[name][raw[name+'id']==oid];print(name,np.unique(t.reshape(-1,3),axis=0).round(3).tolist())
 for n in [16830688,19397490,19397491,19397482]:
  o=obj(n);print(n,model(n))
  for l in [o.lods[0],o.lods[-1]]:
   print(len(l.faces),[q.split(chr(92))[-1] for q in l.textures][-5:],[s.material_name.split(chr(92))[-1] for s in l.materials][-4:])
def check(x):
 z=np.arange(1137.,1155.51,.25)
 q=np.c_[np.full(len(z),x),z]
 ma=[z]
 for tag in ('agua','vista','grava'):
  t,i=dbs[1].local(tag,1428,1147,12,ids=True)
  ma += [heights(t[i==oid],q),heights(t[i!=oid],q)]
 ma += [suelo(grid,*q.T)]
 for row in np.array(ma).T[::2]:print(' '.join('-' if v<0 else str(round(float(v),3))for v in row))
if __name__=='__main__':around();check(1427.75)