from pasarela_orilla import *
def costa(o,k,v):
 return o.ts[v][o.ix[v]==k]
def cross(o,k,m,v):
 a=np.unique(costa(o,k,v).reshape(-1,3),axis=0)
 b=np.unique(costa(o,m,v).reshape(-1,3),axis=0)
 d,i=cKDTree(b).query(a)
 return a[d<.0009]
def lista(o):
 return list(range(16832075,16832085)) if o.k=='S13d' else list(range(16826306,16826310))
if __name__=='__main__':
 for nombre0 in ['S13d','S14b']:
  o=Orilla(nombre0);z=lista(o)
  qs={}
  for k in range(min(z)-1,max(z)+2):
   dat=[]
   for v in ('vista','agua','gravaV','grava'):
    p=cross(o,k,k+1,v);dat.append(len(p))
    if v=='vista':s=p
    if k==min(z)-1 or k>=max(z):
     if v!='grava':print(v,len(p),np.round(p[:7],3).tolist())
   print(k,'juntas',dat,np.round(s.mean(0),2),flush=True)
  for k in (min(z),max(z)):
   u=costa(o,k,'vista');a=u.reshape(-1,3)
   mapa=np.unique(a,axis=0)
   print(k,'lamina',len(mapa),len(u),'y',np.unique(mapa[:,1]).round(3)[:11])
   print('terreno',np.round(np.percentile(mapa[:,1]-suelo(mapa[:,::2],tfin),[0,25,50,75,100]),3))
