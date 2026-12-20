from ribazos_s import *
from scipy.ndimage import label
def catalog(*series):
 return {int(i):r|dict(serie=name)for name in series for i,r in read(D/name/'resultado.json').items()}
def multi(obs,k):return np.vstack([v[k]for v in obs])
def lados(t,agua,bed,T):
 edges=Counter(tuple(sorted((tuple(np.round(a,5)),tuple(np.round(b,5)))))for tri in t for a,b in zip(tri,np.roll(tri,1,axis=0)))
 e=np.array([k for k,n in edges.items()if n==1])
 q=(e[:,0,None]+np.array([.18,.38,.55,.78,.96])[None,:,None]*(e[:,1,None]-e[:,0,None])).reshape(-1,3)
 norm=normal(e[:,1,::2]-e[:,0,::2])[:,::-1]*[1,-1]
 sides=.029*np.repeat(norm,5,axis=0)
 pt=q[:,::2];a,b=pt-sides,pt+sides
 w=np.minimum(lamina(agua,a),lamina(agua,b))
 top=np.maximum(suelo(T,*pt.T),lamina(bed,pt))
 jump=q[:,1]-np.maximum(w,top);sel=jump>.04
 print('borde',len(e),sel.sum(),round(float(jump.max()),4),q[sel][:3].round(2).tolist())
 return dict(bordes=len(e),expuestos=int(sel.sum()),maximo=float(jump.max()),primeros=q[sel][:10].tolist())
def tigoda(serie):
 poner();cat=catalog(serie);obs=[objnew(i,cat[i]) for i in vat];s,old,new,flow,w,e,env=plan()
 spl=CubicSpline(s,e);sample=np.arange(.06,s[-1],.12);c=spl(sample);n=normal(spl(sample,1)[:,::-1]*[1,-1]);step=.045
 q=(c[:,None]+n[:,None]*np.arange(-3.33,3.34,step)[:,None]).reshape(-1,2)
 stock=[obR(i)for i in vat]
 cambios={};j=16828130
 for k,g in [('vista','gravaV'),('agua','grava')]:
  r={}
  for a,h,tab,aux in [('base',stock,G0,obR(j)),('despues',obs,G,objnew(j,cat[j]))]:
   agua=multi(h,k);b=multi(h+[aux],g)
   d=lamina(agua,q)-np.maximum(suelo(tab,*q.T),lamina(b,q));d=d.reshape(len(c),-1)
   ok=d>.01
   ancho=ok.sum(1)*step
   paso=label(ok)[0]
   pts=(set(paso[0])&set(paso[-1]))-{0}
   valores=np.round(np.percentile(ancho,[0,10,50,90,100]),3)
   print(k,a,'pasos',len(pts),'anchos',valores,'seco',(ancho<.01).sum())
   assert pts and np.min(ancho)>.92
   vecinos=[obR(19399098),obR(19395341)]
   borde=lados(np.vstack((agua,aux[k])),np.vstack((agua,aux[k],multi(vecinos,k))),np.vstack((b,multi(vecinos,g))),tab)
   r[a]=dict(borde=borde,seco=int((ancho<.01).sum()),pasos=len(pts),perfiles=len(c),anchos=valores.tolist())
  cambios[k]=r
 save(D/serie/'control.json',cambios)
if __name__=='__main__':tigoda(sys.argv[1])
