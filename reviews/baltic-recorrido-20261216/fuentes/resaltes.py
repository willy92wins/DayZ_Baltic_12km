from ribazos_x import *
def sector(x,z,r):
 a={k:zonaT(k,x,z,r,True) for k in ['vista','gravaV','agua','grava']}
 return a
def salientes(a,ids,T,k='gravaV',w='vista',tol=.08):
 t,ii=a[k];water=a[w][0]
 ans=[]
 for i in ids:
  raw=t[ii==i]
  if not len(raw):continue
  ar=exterior(raw)
  if not len(ar):continue
  # Posición y lado exterior de cada arista.
  q=(ar[:,0,None]+np.array([.04,.22,.5,.78,.96])[None,:,None]*(ar[:,1,None]-ar[:,0,None])).reshape(-1,3)
  d=normal(ar[:,1,::2]-ar[:,0,::2])[:,::-1]*[1,-1];d=np.repeat(d,5,axis=0)*.036
  p=np.vstack([q[:,::2]+d,q[:,::2]-d])
  sueloa=suelo(T,*p.T);h=lamina(water,p)
  base=np.maximum.reduce([lamina(t,p),h,sueloa]).reshape(2,-1)
  diff=q[:,1]-base.min(0);mask=(diff>tol)
  if np.any(mask):ans.append((i,q[mask],diff[mask]))
 return ans
zonas=[(5334,6048,11),(5214,5892,13),(8262,8928,12),(5376,7026,12),(11628,9552,12),(11400,6762,9),(12210,6366,12),(11274,6546,7),(10746,4638,6),(11346,6708,6)]
def resumen(x,z,r,T=G0):
 a=sector(x,z,r+38)
 print(x,z,nombre(x,z))
 for i,q,v in salientes(a,np.unique(zonaT('gravaV',x,z,r,True)[1]),T):
  near=abs(q[:,::2]-[x,z]).max(1)<r+1
  if not np.any(near):continue
  q,v=q[near],v[near]
  if v.max()<.12:continue
  print(int(i),model(int(i)).split('/')[-1][:16],len(v),np.round(v.max(),2),q.min(0).round(2),q.max(0).round(2))
if __name__=='__main__':
 for xyz in zonas:resumen(*xyz)
