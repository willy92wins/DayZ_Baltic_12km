from reconocer import *
ns=names+mdw['terreno']['catalogo']
def principales():
 fixed=capa('fijos')
 water=np.array([('/streams/'in n or 'baltic_water' in n or n.startswith(('baltic_stream_pilot','dz/water')))for n in ns])
 h=fixed[water[fixed['model']]];pts=h['matrix'][:,9::2];bank=cKDTree(pts)
 print(len(h),Counter('/'.join(n.split('/')[:2])for n in ns if n.startswith('dz/')).most_common(10))
 rough,pend=escarpes(G0)
 q=np.argwhere(rough>1)
 xy=np.c_[q[:,1]*6,12282-q[:,0]*6];d,k=bank.query(xy)
 elig=(d<=35.)&fuera(xy)&(eTree.query(xy)[0]>30)&np.all((xy>18)&(xy<12250),axis=1)
 for a in M.values():elig&=~a[tuple(q.T)]
 q=q[elig];xy=xy[elig];k=k[elig]
 val=rough[tuple(q.T)];order=np.argsort(-val)
 print(len(q),np.percentile(val,[20,85,98,100]))
 used=[]
 for j in order:
  if any(np.linalg.norm(v-xy[j])<90 for v in used):continue
  used.append(xy[j]);i=h[k[j]]
  print(*xy[j],round(float(G0[tuple(q[j])]),1),round(float(val[j]),2),int(i['ids']),Path(ns[i['model']]).name[:23])
  if len(used)>=15:break
if __name__=='__main__':principales()
