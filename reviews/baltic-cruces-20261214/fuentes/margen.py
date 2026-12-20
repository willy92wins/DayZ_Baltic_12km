from control_local import *
from vecino import west
def add(db,bed,k,water=None):
 raw2=db.db.copy()
 for key,t in ([('gravaV' if db.visible else 'grava',bed)] + ([] if water is None else [('vista'if db.visible else'agua',water)])):
  raw2[key]=np.vstack([raw2[key],t])
  raw2[key+'id']=np.r_[raw2[key+'id'],np.full(len(t),k)]
 return DB(raw2,db.visible)
def zWest():
 g=west()
 # All three free nodes are north and west of the actual island. The four support nodes stay locked.
 addcells=[]
 for x,z in [(1416,1152),(1416,1158),(1416,1164),(1422,1158),(1422,1164),(1428,1164)]:
  quad=np.array([[x,2.65,z+6],[x+6,2.65,z+6],[x,2.65,z],[x+6,2.65,z]])
  addcells.extend(quad[[[0,1,3],[0,2,3]]])
 extra=np.array(addcells)
 # Cap the pair of shoulders exactly on the previous ground grade along the protected edge.
 panels=[]
 for x0,z0,x1,z1 in [(1423,1151,1429,1157),(1429,1157,1435,1163)]:
  i,j=np.mgrid[z1:z0-1:-1,x0:x1+1:1]
  p=np.c_[j.ravel(),i.ravel()]
  original=suelo(grid,*p.T);current=suelo(g,*p.T)
  X,Z=p.T
  dist=np.maximum(np.maximum(x0+2-X,Z-(z1-2)),0)
  alpha=np.clip(dist/1.82,0,1)
  top=np.minimum(original,original-alpha*(original-current+.26))
  # Leave a submerged seam on the interior rim where both heights meet.
  top=np.where((original-current<.0002)&(dist>0),original-.06,top)
  coords=np.c_[X,top,Z];idx=np.arange(len(X)).reshape(i.shape)
  a=idx[:-1,:-1].ravel()
  tri=coords[(a[:,None]+[0,1,len(idx[0])+1,0,len(idx[0]),len(idx[0])+1]).reshape(-1,3)]
  panels.extend(tri[np.any((tri[:,:,1]-suelo(g,tri[:,:,0],tri[:,:,2]))>.0001,axis=1)])
 return g,np.array(panels),extra
def suGeo():
 g=np.load(P/'su0.npy')
 g[:,:(8412//6+1)]=grid[:,:(8412//6+1)]
 g[:,(8454//6):]=grid[:,(8454//6):]
 return g
def strips(q):
 t=[]
 for j in range(q.shape[1]-1):
  a,b=q[:-1,j],q[1:,j]
  c,d=q[:-1,j+1],q[1:,j+1]
  t.extend([np.stack([a,b,d],1),np.stack([a,c,d],1)])
 return np.vstack(t)
def sleeves(g):
 # Fit a continuous shelf around both edges of the graded streambed. X increases downstream.
 w,pair=openwater()
 ts=[crop('SU',db)[0]for db in dbs]
 outline=[shapearea(t) for t in ts]
 x=np.unique(np.r_[np.arange(8410.5,8455.6,.66),[8411.9,8423.7,8424.5,8427.6,8429.94,8430.35,8436.55,8436.76,8453.55,8455.8]])
 x=x[np.r_[True,np.diff(x)>.08]]
 z=np.array([[sh.LineString([(a,7545),(a,7584)]).intersection(o).bounds[1::2] for a in x]for o in outline])
 mid=np.mean(z,axis=(0,2))
 pts=np.c_[x,mid]
 y=np.maximum.reduce([heights(t,pts)for t in ts]);assert min(y)>2
 y=nd.maximum_filter1d(y,3)
 banks=[]
 for s in [-1,1]:
  j=0 if s<0 else 1
  inner=np.min(z[:,:,j]*s,axis=0)*s
  outer=np.max(z[:,:,j]*s,axis=0)*s
  sm=nd.gaussian_filter1d(inner,1.3)
  crest=inner+s*(np.minimum(0,(sm-inner)*s)*.46-.023)
  if s==1:crest-=.63*np.exp(-((x-8436.61)/.36)**2)
  rapids=np.clip((x-8422.85)/.9,0,1)*np.clip((8428.6-x)/1.2,0,1)
  crest+=s*rapids*.004
  toe=crest-s*np.minimum(.47-.32*rapids,abs(crest-mid)*.49)
  back=outer+s*.31
  rim=back+s*.90
  # The crest is concealed by terrain at either seam.
  top=y+.12+.034*np.cos(x*1.52+s)+.012*np.cos(x*.45)
  shoulder=top+.045
  rows=[]
  for a,h in [(toe,np.minimum(y-.47,suelo(g,x,toe)-.022)),(crest,top),(back,shoulder),(rim,np.minimum(shoulder-.06,suelo(g,x,rim)-.09))]:
   f=np.clip((x-8454.36)/1.44,0,1)
   hh=h+f*np.minimum(0,suelo(g,x,a)-.12-h)
   rows.append(np.c_[x,hh,a])
  t=strips(np.stack(rows,1));banks.append(t)
 return np.vstack(banks)
def checkbank(k,g,bank,extra=None):
 from dibujo import show
 new=[]
 for db in dbs:
  nb=add(db,bank,-1,extra)
  print(k,db.visible,gaps(k,g,nb))
  w=river(nb,k,g);a=initial(k,db.visible)
  e=w.symmetric_difference(a)
  print(' wet',e.intersection(blocked(win[k],fixed['humedal'])).area,'island',e.intersection(land).area,'parts',len(components(w)))
  for p in components(e.intersection(blocked(win[k],fixed['humedal'])))[:2]:
   if p.area>.00001:print('diff',p.area,p.bounds)
  if k=='SU':
   print('wet',[(round(p.area,4),np.round(p.bounds,3))for p in components(w)[:4]])
  new.append(w)
 both=new[0].intersection(new[1])
 if k=='SU':print('comun',[(round(p.area,4),np.round(p.bounds,3))for p in components(both)[:4]])
 print('buffer',[(d,wetcheck(k,both,d))for d in (.0,.14,.23,.32,.5,.65)])
 im=show(k,g,8429,7565,27,528,nb) if k=='SU'else show(k,g,1426,1158,16,468,nb)
 im.save(P/(k+'banca.png'))
if __name__=='__main__':
 g,bank,extra=zWest();checkbank('Z1',g,bank,extra)
 g=suGeo();bank=sleeves(g);print('n',len(bank));checkbank('SU',g,bank)
