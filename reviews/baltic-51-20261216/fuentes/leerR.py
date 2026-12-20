from cauceR import *
def limitesR(parts):
 d=scene(12158.,8139.,26.,811,lambda i:parts[i]if i in newIds else originalN(i),[*newIds,id_prev])
 G=d['h'];W=d['w'];st=d['step']
 wet=W>G+.008
 shore=ndi.distance_transform_edt(~wet)*st
 sel=(shore<6.2)&(shore>.01)&(G>d['t']+.001)&np.isin(d['owner'][0],newIds)
 grad=np.hypot(*np.gradient(G,st))
 def report(mask):
  ix=np.flatnonzero(mask);j=ix[np.argmax(grad.ravel()[ix])]
  a=lambda k:float(d[k].ravel()[j])
  print(*(round(a(k),2)for k in ('x','z','t','g')),int(d['owner'][0].ravel()[j]),'max',round(grad.ravel()[j],3),'area>.6',round(np.sum((grad>.6)&mask)*st**2,3))
  return j
 for i in newIds:report(sel&(d['owner'][0]==i))
 if __name__=='__main__':return
if __name__=='__main__':
 parts=molde();medidas(parts);limitesR(parts)
