from superficie import *
rec=w/'reviews/baltic-recorrido-20261216'
A51=read(O/'Baltic-Vruda-Fotos/indice.json')
pending={t['id']:t for t in A51['items']if not t['current']}
assert len(pending)==51
def coordenadas(t):
 fr=t['frames'][0];p=np.array(fr['feet']);q=np.array(fr['target'])
 return p,q
def anchor(x,z):return [float(x),float(alturas(np.asarray(x),np.asarray(z))),float(z)]
def entorno(t):
 p,q=coordenadas(t)
 grid=vecinos()
 dist=np.sqrt(np.sum((grid['matrix'][:,9::2]-q[::2])**2,axis=1))
 rr=grid[np.argsort(dist)[:6]]
 return [int(i)for i in rr['ids']]
def camino(order):
 result=[]
 for k in order:
  t=pending[k];p,q=coordenadas(t);x,y,z=p
  da=np.asarray(anchor(x,z));v=(q-p)[::2];v=v/np.linalg.norm(v)
  side=np.array([-v[1],v[0]])
  opts=[p[::2]+side*u+v*b for u,b in ((-.36,-.18),(.64,.02),(.15,-.98),(-1.3,-1.12),(1.6,-1.55))]
  alts=[anchor(*a)for a in opts]
  alts.sort(key=lambda t:abs(t[1]-da[1]))
  result.append(dict(id=k,feet=da.tolist(),target=q.tolist(),alts=alts[:3]))
 return result
if __name__=='__main__':
 route=camino(list(pending))
 out={}
 for r in route:
  k=r['id'];t=pending[k];p,q=coordenadas(t);ii=entorno(t)
  out[k]=dict(site=r,antes=p.tolist(),cerca=ii,modelos=[model(i)for i in ii])
  print(k,round(r['feet'][1]-p[1]+.2,3),' '.join(str(round(v,1))for v in q),' '.join(str(i)+('+' if i in hcat else '')for i in ii[:3]))
 save(D/'camaras51.json',out)
