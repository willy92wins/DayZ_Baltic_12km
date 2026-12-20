from sLista import *
def gruposC():
 acts=locs()
 keys,col=np.unique(tab['model'],return_counts=True)
 valid=set(keys[col==1].tolist())
 for n in ('LYC_1','MGC_1','ZT_1','ORE3_3','ORE4_0','ORER_0','VC_0'):
  x,z=lista[n]
  ind=np.argsort(np.linalg.norm(acts['matrix'][:,9::2]-[x,z],axis=1))
  count=0;print(n)
  for t in acts[ind[:60]]:
   i=int(t['ids'])
   if t['model']not in valid:continue
   if i in hcat or str(i)in catR['modelos']:continue
   d=np.linalg.norm(t['matrix'][9::2]-[x,z])
   if d>122.:break
   a=tablaS(i);b=odol(i)
   if len(a[0]) or len(a[2]) or len(b.lods)!=4 or not np.array_equal(t['matrix'][:9].reshape(3,3),np.eye(3)):continue
   print(i,round(d,1),Path(model(i)).name,list(map(len,a)),[len(l.faces)for l in b.lods])
   count+=1
   if count==3:break
  if count==0:print('ninguno')
if __name__=='__main__':gruposC()
