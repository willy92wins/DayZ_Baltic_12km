from soporte import *
def mezcl(x):
 t=np.clip(x,0.,1.);return t*t*(3-2*t)
def cellnodes(arr):
 return np.maximum.reduce([np.pad(arr,((i,1-i),(j,1-j)),mode='edge')for i in [0,1]for j in [0,1]])
def mincell(t):
 return np.minimum.reduce([t[:-1,:-1],t[1:,1:],t[:-1,1:],t[1:,:-1]])
def aguas():
 w=np.load('lamina15.npy',mmap_mode='r')[::4,::4].copy()
 top=np.load('techo.npy')
 caution=cellnodes(top>mincell(h)-.14)
 return w,w>h,caution
def cerca(pts,down,clear):
 x,y,z=pts.T
 base=suelo(h,x,z)-y;amount=suelo(down,x,z)
 idx=np.flatnonzero((amount>1e-8)&(base-amount<clear))
 ratio=np.clip((base[idx]-clear)/amount[idx],0,1)
 i=np.clip(np.floor(2047-z[idx]/6).astype(int),0,2046);j=np.clip(np.floor(x[idx]/6).astype(int),0,2046)
 out=np.ones_like(h)
 for dy,dx in [(0,0),(1,0),(0,1),(1,1)]:np.minimum.at(out,(i+dy,j+dx),ratio)
 return out
def plano():
 l=np.load('restricciones.npz');fix=l['intacto'];hard=l['firme']|l['tren']
 w,wet,caution=aguas()
 ab=nd.distance_transform_edt(~wet).astype('f4');bc=nd.distance_transform_edt(wet).astype('f4')
 gap=ab-bc
 band=mezcl((6.4-ab)/4.3)*mezcl((4.8-bc)/2.8)
 fromhard=nd.distance_transform_edt(~hard).astype('f4')
 built=np.abs(h-np.load(X/'altura.npy'))>.03
 obras=mezcl((7.7-fromhard)/5.3)*np.maximum(.36,mezcl(nd.gaussian_filter(built.astype('f4'),1.8)*7))
 influence=np.load('influencia.npz');dist=influence['dist'];ix=influence['ix']
 axis=np.load('ejes.npy')
 canal=mezcl((36.-dist)/18.)
 # Native tangents, station and cross-valley distance make opposite banks unequal.
 iz,jx=np.indices(h.shape,dtype='f4')
 s=axis[ix,6].astype('f4');k=axis[ix,7].astype('f4')
 normal=(jx*6-axis[ix,0].astype('f4'))*axis[ix,4].astype('f4')+(12282-iz*6-axis[ix,1].astype('f4'))*axis[ix,5].astype('f4')
 bender=.54*np.sin(s/28.+k*1.142)+.31*np.cos(s/57.+k*2.85)+.15*np.sin(s/10.+k*.74)
 lado=nd.gaussian_filter(canal*np.tanh(normal/5.)*bender,1.3)
 ancho=axis[ix,2].astype('f4')-axis[ix,3].astype('f4')
 curv=h-nd.gaussian_filter(h,1.)
 high=cellnodes(pisos(h))
 grad=mezcl((nd.maximum_filter(high,3)-.9)/2.8)
 sharply=mezcl((nd.maximum_filter(np.abs(curv),3)-.10)/.60)
 # Dry crests and cuttings. The broad term carries back the cut into existing slopes.
 road=obras*(.32+.68*np.maximum(grad,sharply))
 bank=band*np.maximum(.60*canal,np.maximum(.84*grad,.78*sharply))
 artificial=mezcl((nd.maximum_filter(high,3)-3.4)/2.2)*mezcl((nd.maximum_filter(np.abs(curv),3)-.8)/1.2)
 isolated=artificial*mezcl((9.-np.minimum(ab,fromhard))/4.)
 blend=np.maximum.reduce([road,bank,isolated])
 goal=np.zeros_like(h)
 for sigma,weight in [(1.05,.82),(2.,.49),(3.4,.31)]:
  sm=nd.gaussian_filter(h,sigma)-h
  # The wider kernel does not backfill the mouth of a valley.
  goal+=sm*weight
 goal*=blend
 # Fit gently widening cross sections from the existing submerged toe. Deep centre stays fixed.
 # The envelope uses physical distances, including off-axis nodes, not grid-index terraces.
 seeds=wet & (bc<3.6)&(canal>.12)
 base=np.where(seeds,np.maximum(h,w-np.clip(.79*ancho+.08,.45,1.2)),1e3)
 r,c=np.nonzero((band*canal>.01)&(~fix));best=np.full(len(r),1.e3)
 for i in range(-4,5):
  for j in range(-4,5):
   d=np.hypot(i,j)*6.
   if d==0 or d>25:continue
   radius=np.maximum(.0,d-2.0-1.6*lado[r,c])
   rise=.057*radius+.0094*radius**2+.075*np.maximum(radius-10.,0.)
   best=np.minimum(best,base[np.clip(r+i,0,2047),np.clip(c+j,0,2047)]+rise)
 spread=np.zeros_like(h);spread[r,c]=np.minimum(0.,best-h[r,c])
 # Loosen lines and narrow V bottoms, avoiding artificial parallel cuts.
 amt=(.66+.23*lado)*canal*band
 work=np.minimum(goal,spread*amt)
 dry=(~wet)&(w>0)&(w<h)&(ab<2.1)
 close=mezcl((1.85-ab)/.95)
 scour=canal*(.14+.15*lado+.06*np.sin(.018*s+2.3*k)) 
 work-=dry*close*np.maximum(0.,scour)
 # Keep the existing degrees of wetness for shallow streams and the original deep water table.
 level=np.where(w>0,w,0.)
 allowed=np.clip(.53+.33*lado+.68*grad+.32*sharply,.22,1.48)
 valley=mezcl((5.-np.minimum(ab,fromhard))/2.7)
 work=np.clip(work,-allowed,allowed)
 work[wet]=np.maximum(work[wet],np.minimum(0.,(level-np.maximum(.42,ancho*1.03)-h)[wet]))
 work[wet&((canal<.1)|(bc>2.75))]=0
 # Clip the whole neighbourhood of a face potentially intersecting the water, not just its wet vertices.
 work[caution]=np.minimum(0,work[caution])
 # Protect low coastal land. Do not introduce drainage into the sea.
 floor=np.where(w>1.3,1.025,1.24)
 work=np.maximum(work,np.minimum(0,floor-h))
 work[(h<.97)|fix]=0.
 # Take down individual creases and round changes of grade on dry faces.
 for step in range(3):
  target=h+work
  smooth=nd.gaussian_filter(target,.82)-target
  lift=smooth*(.26+.26*grad)*blend
  lift[(ab==0)|(caution&(lift>0))|fix]=0.
  work=np.clip(work+lift,-allowed,allowed)
  work=np.maximum(work,np.minimum(0,floor-h))
 work[fix]=0.;work[caution]=np.minimum(work[caution],0.)
 down=np.maximum(-work,0.)
 limit=cerca(np.load('extremos.npy'),down,.095)
 limit=np.minimum(limit,cerca(np.load('raices.npy'),down,.07))
 # Fade toward binding constraints but never weaken a hard limit.
 soft=np.minimum(limit,nd.gaussian_filter(limit,.72)*1.13)
 work=np.where(work<0,work*soft,work)
 # Bound any new difficult gradients, including NE/SW diagonal sawteeth.
 work=np.clip(work,-1.49,1.49)
 prior=pisos(h)
 from ajuste import resolver
 work[np.abs(work)<.012]=0
 work=resolver(work)
 result=(h+work).astype('f4')
 bad=pisos(result)>np.maximum(prior+.02,4.196)
 for i in range(0):
  work[np.abs(work)<.012]=0
  result=(h+work).astype('f4')
  now=pisos(result)
  bad=(now>np.maximum(prior+.02,4.196))|((now-prior)>.83)
  if not bad.any():break
  if i%5==0:print('restricciones',i,bad.sum())
  work[cellnodes(bad)]*=.34 if i<8 else 0
 assert not bad.any()
 assert np.array_equal(result[fix],h[fix])
 assert not (result[caution]>h[caution]).any()
 np.save('nuevo.npy',result)
 np.savez('campo.npz',rios=canal,ribera=band,talud=obras,lecho=wet)
 print(int((result!=h).sum()),float(work.min()),float(work.max()),int((work<-.8).sum()),'wet',int((result[wet]!=h[wet]).sum()))
 for t in (h,result):
  v=np.degrees(np.arctan(pisos(t)/6.))
  print([(d,int((v>d).sum())) for d in [18,25,30,35,45,55]],v.max())
 for x,z in [(5244,1710),(5202,7116),(10068,8580),(8040,7980),(7416,6792)]:
  r,c=2047-z//6,x//6
  print(x,z,work[r-1:r+2,c-1:c+3].round(2).tolist() if False else np.round(work[r-1:r+2,c-1:c+3]*100).astype(int).tolist())
if __name__=='__main__':plano()
