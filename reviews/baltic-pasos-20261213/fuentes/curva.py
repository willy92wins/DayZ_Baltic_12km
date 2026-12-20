from geo import *
from shapely.ops import nearest_points
def before(k):
 if k!='P':return baseg.copy()
 h=baseg.copy()
 for z,p in [(5304,{2034:2.85,2046:2.85}),(5298,{2034:2.415,2046:2.56}),(5292,{2034:2.41,2040:2.097,2052:2.97}),(5286,{2034:2.68,2040:2.91}),(5280,{2034:3.17}),(5268,{2028:2.91,2034:2.855,2040:2.68}),(5262,{2040:2.75}),(5256,{2034:2.86,2052:3.03}),(5250,{2034:2.92,2046:2.223})]:
  for x,y in p.items():h[where(x,z)]=y
 for x,z,y in [(2046,5268,2.14),(2040,5268,2.995),(2040,5256,2.06),(2040,5250,1.94),(2034,5304,2.95),(2040,5286,2.70),(2040,5280,2.78),(2040,5274,2.65),(2034,5292,2.528)]:
  h[where(x,z)]=y
 return rootsafe(h)
def rootsafe(h):
 c,v,b=data('P');rr=near(wood,*win['P'])[:,::2];floor=np.minimum(suelo(grid,*rr.T),np.maximum(heights(c,rr),heights(v,rr))+.08)
 ids,wt=stencil(rr)
 for a,u,y in zip(ids,wt,floor):
  delta=y-np.dot(h.ravel()[a],u)
  if delta>0:
   strength=u*(~freeze.ravel()[a])*(.28+np.maximum(0,grid.ravel()[a]-h.ravel()[a]))
   h.ravel()[a]+=strength*(delta+.0001)/np.dot(u,strength)
 return h
def angle(h):
 l=(2041,5273,67);w=river(dbs[1],'P',grid=h,win=l)
 b=components(w)[0].exterior
 q=np.arange(0.,b.length,.5)
 p0,p,p1=[sh.get_coordinates(sh.line_interpolate_point(b,(q+di)%b.length)) for di in [-6,0,6]]
 keep=(np.max(abs(p-[2041,5273]),axis=1)<=53)
 def uni(q):return q/np.maximum(np.linalg.norm(q,axis=1)[:,None],1e-8)
 vals=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',uni(p-p0),uni(p1-p)),-1.,1.)))
 bad=keep&(vals>60)
 print('giro',keep.sum(),round(100*bad.sum()/keep.sum(),3),round(vals[keep].mean(),2),'aisladas',[round(s.area,2)for s in components(w)[1:6]],'maximos',np.unique((p[bad]/3).round(),axis=0)*3 if False else p[bad][::6].round().astype(int).tolist())
 return w
def limits(k,h):
 c,v,b=data(k);x,z,r=win[k]
 ch=(h!=grid)
 print('nodos',ch.sum(),'fijos',np.sum(ch&freeze),'pend',np.sum((pisos(h)>6*np.tan(np.deg2rad(35)))&(pisos(grid)<=6*np.tan(np.deg2rad(35)))))
 rr=near(wood,x,z,r)[:,::2]
 for t in (c,v):
  l=lamina(t,rr);height=suelo(h,*rr.T)
  bad=height<np.minimum(suelo(grid,*rr.T),l+.07)-.00002
  if bad.any():print('raiz',rr[bad].round(1),height[bad].round(2))
  q=samples(boundary(t).boundary.intersection(sh.box(x-r+4,z-r+4,x+r-4,z+r-4)))
  loss=heights(t,q)-suelo(h,*q.T);hit=(loss>-.05)&(suelo(h,*q.T)<suelo(grid,*q.T)-.00001)
  if hit.any():print('borde',q[hit][::30].round(1),np.max(loss[hit]))
def drawp(g,name):
 from colores import vista_web
 w=106
 sheet=Image.new('RGB',(960,480))
 for i,h in enumerate([grid,g]):
  im=vista_web(dbs[1],h,(2041,5273,53),701)
  sheet.paste(im.resize((480,480),Image.Resampling.LANCZOS),(i*480,0))
 sheet.save(P/f'{name}.png')
def candidates():
 for k,(x,z,r)in win.items():
  pool=fijos[np.array([n.startswith('baltic_water_v30') for n in names])[fijos['model']]]
  dist=np.linalg.norm(pool['matrix'][:,[9,11]]-[x,z],axis=1)
  print(k,[(int(pool[i]['ids']),np.round(pool[i]['matrix'][9:].astype(float),2).tolist(),int(dist[i])) for i in np.argsort(dist)[:4]])
if __name__=='__main__':
 g=before('P')
 angle(grid);angle(g);limits('P',g);drawp(g,'ajusteP')
