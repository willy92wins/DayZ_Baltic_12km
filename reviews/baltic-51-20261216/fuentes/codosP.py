from remates25 import *
from via import calc
spots={'arriba':(12215.,8170.,22.),'abajo':(12163.,8139.,21.)}
def zona(k,step=.034):
 x,z,L=spots[k];n=round(L/step)
 d=scene(x,z,L,n,actual,[*extra(x,z,L),*range(16828857,16828861)])
 return d
def radiar(k):
 d=zona(k)
 x,z,L=spots[k]
 X,Z=d['x'],d['z'];G=d['h'];W=d['w'];U=d['u'];T=d['t']
 wet=(W>G+.008)
 print(k,'límites',[(s,int(q.sum())) for s,q in belts(d).items()if q.any()],[(s,g.distance(sh.Point(x,z)))for s,g in enumerate(frag(x,z,L))if not g.is_empty])
 print('objetos',[(int(v['ids']),Path(names[v['model']]).name[:18])for v in tab[np.hypot(tab['matrix'][:,9]-x,tab['matrix'][:,11]-z)<11.]if '/streams/'not in names[v['model']]])
 for u in np.arange(x-5,x+5.25,.5):
  j=np.argmin(abs(X[0]-u));w=Z[wet[:,j],j];v=Z[W[:,j]>0,j]
  if not len(w):continue
  p=np.argmin(abs(Z[:,0]-w.min()));hop=round(.67/d['step'])
  print(u,*['%.2f'%float(a)for a in [w.min(),w.max(),v.min(),v.max(),W[p,j],G[p+hop,j],T[p+hop,j],G[p+2*hop,j]]])
if __name__=='__main__':
 fijar()
 for k in spots:radiar(k)
