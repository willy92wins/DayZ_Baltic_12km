from contacto import *
from ajuste import resolver
def talweg():
 L=np.load('restricciones.npz')
 current=np.load('primario.npy')
 wet=np.load('lamina15.npy',mmap_mode='r')
 wc=wet[::4,::4]
 q=np.load('influencia.npz')
 dist=q['dist']
 # Wet samples of the real mesh, including sub-vertex oblique channels.
 i,j=np.nonzero(wet>0)
 ok=dist[i//4,j//4]<52
 i,j=i[ok],j[ok]
 val=suelo(h,j*1.5,12282.-1.5*i)
 dep=wet[i,j]-val
 ok=dep>.007
 idx=np.column_stack([i[ok],j[ok]])*1.5
 surf=wet[i[ok],j[ok]]
 tree=cKDTree(idx)
 r,c=np.nonzero((dist<25)&(nd.maximum_filter((wc>=h-.04).astype('u1'),9)>0)&(~L['intacto']))
 xy=np.column_stack([r,c])*6.
 r0=np.load('ejes.npy')[q['ix'][r,c]]
 width=r0[:,2]-r0[:,3]
 hold=nd.distance_transform_edt(~(L['grava']|L['apoyos']))
 ramp=mezcl((hold[r,c]-.2)/1.85)
 def moment():
  geo=np.zeros((len(xy),10))
  for first in range(0,len(xy),2600):
   sl=slice(first,first+2600);p=xy[sl]
   ids=tree.query_ball_point(p,20.,workers=3)
   k=np.repeat(np.arange(len(p)),[len(t) for t in ids]);ix=np.concatenate(ids).astype(int)
   u,v=(idx[ix]-p[k]).T
   s=7.6
   lam=np.exp(-(u*u+v*v)/(2*s*s))
   total=lambda a:np.bincount(k,weights=lam*a,minlength=len(p))
   area=total(1.)
   mean=lambda a:total(a)/np.maximum(area,1e-8)
   a,b=mean(u),mean(v)
   xx=mean(u*u)-a*a;xy0=mean(u*v)-a*b;yy=mean(v*v)-b*b
   # Robust line of the local bed. A large transverse second moment denotes a lake.
   theta=.5*np.arctan2(2*xy0,xx-yy)
   si=np.sin(theta);co=np.cos(theta)
   lon=np.maximum(0,(xx+yy+np.hypot(xx-yy,2*xy0))*.5)
   lat=np.maximum(0,xx+yy-lon)
   across=-a*si+b*co;along=a*co+b*si
   axis_y=mean(surf[ix])
   sd=np.sqrt(np.maximum(0,mean(surf[ix]**2)-axis_y**2))
   geo[sl]=np.column_stack([across,along,lon,lat,area,axis_y,sd,si,co,mean(dep[ok][ix])])
  return geo
 across,along,lon,lat,area,level,sd,si,co,depth=moment().T
 # Weighted centroid is biased slightly towards a point off the centreline.
 d=np.abs(across)*(1+np.minimum(lat/55,.22))
 effective=area*2.25/(7.6*np.sqrt(2*np.pi))*np.exp(np.clip(d**2/(2*7.6**2),0,1.3))
 quality=mezcl((lon-8)/19)*mezcl((10.-np.abs(along))/6.)*mezcl((14-lat)/9)*mezcl((area-.6)/3)
 quality*=mezcl((15.-effective)/5.)*ramp*mezcl((.40-sd)/.23)*mezcl((23-dist[r,c])/8.)
 meander=np.sin(r0[:,6]/32.+r0[:,7]*2.63)*.48+.38*np.cos(r0[:,6]/17.8-r0[:,7]*.625)+.14*np.sin(r0[:,6]/8.2)
 lateral=(xy[:,1]-r0[:,0])*r0[:,4]+(12282.-xy[:,0]-r0[:,1])*r0[:,5]
 # The bend is limited to the supported side. A soft medial bench removes the V.
 d=np.maximum(.0,d-1.02*meander*np.tanh(lateral/4))
 head=np.clip(.76*width+.12+.11*np.sin(r0[:,6]/22.2+r0[:,7]),.39,1.13)
 bank=np.clip(4.44+1.55*(width-.5)+.52*np.sin(r0[:,6]/37.+r0[:,7]),3.55,6.1)
 d0=np.maximum(0.,d-1.5)
 radius=bank-1.5
 below=head*(np.minimum(1.,d0/radius)**1.68-1.)
 above=np.maximum(0,d-bank)
 target=level+below+(.20+.104*width)*above+.0078*above**2
 # Drier shoulders turn progressively into the unmodified high ground.
 quality*=mezcl((19.-d)/8.)
 # Leave wide, shallow reaches shallow. Narrow V sections retain the full transition.
 quality*=1.-.52*mezcl((effective-4.)/4.5)*(1.-mezcl((depth-.30)/.45))
 # Additional excavation is exclusive to a thin coherent cut in the original sample.
 wc0=wc[r,c]
 target=np.maximum(target,np.where(wc0>1.3,1.035,1.24))
 target=np.maximum(target,np.where(wc0>0,wc0-1.18,level+.20))
 target=np.maximum(target,h[r,c]-3.88)
 want=np.minimum(0.,target-current[r,c])
 weights=np.zeros_like(h);weights[r,c]=quality
 additional=np.zeros_like(h)
 additional[r,c]=np.minimum(0,want)*quality
 additional[additional>-.025]=0.
 edge=mezcl(nd.gaussian_filter(weights,.88)*1.95)
 additional*=edge
 print('targets',int(np.count_nonzero(additional)),np.percentile(additional[additional<0],[0,20,50,80]))
 np.save('garganta.npy',additional)
def remate():
 current=np.load('primario.npy');more=np.load('garganta.npy')
 base_change=current-h
 # Carry a fraction of the cut into the dry shoulder. Keeps a high bank from acquiring a second lip.
 fix=np.load('restricciones.npz')['intacto']
 wet=np.load('lamina15.npy',mmap_mode='r')[::4,::4]
 support=nd.maximum_filter(-more,5)
 for sig,weight in [(1.07,.80),(1.60,.55)]:
  inc=-nd.gaussian_filter(more,sig)*weight
  more=np.minimum(more,-inc*mezcl(support/.8))
 more=np.maximum(more,np.minimum(0.,np.maximum(h-3.88,np.where(wet>1.3,1.035,1.24))-current))
 more=np.maximum(more,np.minimum(0.,np.where(wet>0,wet-1.18,-80.)-current))
 more[fix|(current<wet-.97)]=0
 down=np.maximum(-more,0.)
 mask=cerca2(current,np.load('extremos.npy'),down,.095)
 mask=np.minimum(mask,cerca2(current,np.load('raices.npy'),down,.07))
 change=more*np.minimum(mask,nd.gaussian_filter(mask,.53)*1.13)
 need=np.minimum(1.,np.maximum(-more,0.)*4.)
 amount=nd.gaussian_filter(need*mask,2.25)
 room=amount/np.maximum(.05,nd.gaussian_filter(need,2.25))
 # Ease in and out longitudinally beside an immovable tree or support.
 change*=.53+.47*mezcl((room-.14)/.60)
 change[abs(change)<.012]=0.
 work=base_change+change
 # A solitary hollow between the Oredezh arms cannot be allowed to pierce the sheet.
 for x,z in [(7818,6684)]:
  work[2047-z//6,x//6]=0.
 # Coast, tidal channels and basins without an inland sheet remain fixed, including both faces.
 coast=cellnodes(mincell(h)<=1.025)
 work[coast]=0.
 work=resolver(work)
 assert (work[coast]==0).all()
 out=(h+work).astype('f4')
 assert (h-out).max()<3.881 and (out-h).max()<1.49
 assert (h-out)[np.load('restricciones.npz')['intacto']].max()==0.
 np.save('nuevo.npy',out)
 print('additional',int((out!=current).sum()),'special',int((h-out>1.5).sum()),'max',float((h-out).max()))
 print('35,45,55',[(k,int((pisos(out)>6*np.tan(np.deg2rad(k))).sum()))for k in (35,45,55)])
def cerca2(initial,pts,down,clear):
 x,y,z=pts.T
 base=suelo(initial,x,z)-y;amount=suelo(down,x,z)
 idx=np.flatnonzero((amount>1.e-9)&(base-amount<clear))
 ratio=np.clip((base[idx]-clear)/amount[idx],0,1)
 i=np.clip(np.floor(2047-z[idx]/6).astype(int),0,2046);j=np.clip(np.floor(x[idx]/6).astype(int),0,2046)
 out=np.ones_like(h)
 u=x[idx]/6-j;v=2047-z[idx]/6-i
 for dy,dx,wgt in [(0,0,1-np.maximum(u,v)),(1,0,v-u),(0,1,u-v),(1,1,np.minimum(u,v))]:
  use=wgt>1.e-10
  np.minimum.at(out,(i[use]+dy,j[use]+dx),ratio[use])
 return out
if __name__=='__main__':talweg();remate()
