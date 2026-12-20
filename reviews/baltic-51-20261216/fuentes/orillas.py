from sitios import *
from scipy.spatial import cKDTree
import struct
idx51=read(D/'camaras51.json')
river=[k for k in pending if k not in ('TREN','KING','MG31','O33','COMUNA','MGA','A120')]
namespaces=('baltic_water_v30/','baltic_stream_pilot/',world+'/streams/')
@lru_cache(None)
def locs():
 v=tab[np.array([n.startswith(namespaces)for n in names])[tab['model']]]
 return np.concatenate([v,tab[np.isin(tab['ids'],[i for i in hcat if not model(i).startswith(namespaces)])]])
def zones(x,z,half):
 v=locs()
 return sorted(map(int,v[np.max(abs(v['matrix'][:,9::2]-[x,z]),axis=1)<half+78.]['ids']))
@lru_cache(120)
def seo(i):
 a,b=getgeo(i);return a,b
def clipped(t,x,z,half):
 a=t[:,:,::2]-[x,z]
 mask=(a.min(1)<=half+.04).all(1)&(a.max(1)>=-half-.04).all(1)
 return t[mask]
def pieces(x,z,half,geom=seo):
 for i in zones(x,z,half):
  g,w=geom(i)
  a=clipped(g,x,z,half);b=clipped(w,x,z,half)
  if len(a)+len(b)>0:yield i,a,b
def grid0(x,z,width,n):
 step=width/n;u=np.arange(n)*step-step*(n-1)*.5
 return (*np.meshgrid(x+u,z-u),step)
def surface51(x,z,width=50,n=500,geom=seo):
 xx,zz,step=grid0(x,z,width,n);gr=alturas(xx,zz)
 g=np.full_like(gr,-400.);w=g.copy()
 be,wa=np.zeros(gr.shape,'i4'),np.zeros(gr.shape,'i4')
 cnt={}
 for i,a,b in pieces(x,z,width/2,geom):
  cnt[i]=[len(a),len(b)]
  for t,out,own in [(a,g,be),(b,w,wa)]:
   if not len(t):continue
   yy=raster(t,x,z,step,n);change=(yy>out)&(yy>-50)
   out[change]=yy[change];own[change]=i
 top=np.maximum(gr,g);bed=be.copy();bed[g<=gr]=0
 return dict(x=xx,z=zz,floor=gr,g=g,h=top,w=w,bed=bed,water=wa,wet=w>top+.008,step=step,counts=cnt)
def windows():
 for k in river:
  p,q=coordenadas(pending[k]);t=q[::2]+np.clip((q-p)[::2]*.23,-4,4)
  yield k,t[0],t[1],52 if k not in ('GIRO25','ZLAGO','LAGOSE') else 68
def renderdata(tag,k,d,p,q):
 h=d['h'];w=d['w'];top=d['bed'];wet=d['wet'];step=d['step']
 fig=D/'planos'/tag;fig.mkdir(exist_ok=True,parents=True)
 y,x=np.gradient(h,step)
 a=np.zeros((*h.shape,8),'u1')
 a[:,:,0]=np.clip(np.sqrt(1./(1+x*x+y*y))*(.84-.43*x-.71*y)*170+60,0,255)
 a[:,:,1]=np.clip((w-h)*340,0,255)
 a[:,:,2]=np.clip(np.hypot(x,y)*255,0,255)
 a[:,:,3]=np.clip((d['g']-d['floor'])*260,0,255)
 a[:,:,4]=(0xffffff&top)%251
 a[:,:,5]=np.clip(((w-h)+.06)*1300,0,255)
 a[:,:,6]=np.clip(25*h,0,255)
 a[:,:,7]=np.where((d['water']>0)&(np.abs(w-h)<.05),255,0)
 (fig/(k+'.raw')).write_bytes(a.tobytes())
 n=len(h);x0=float(d['x'][0,0]);z0=float(d['z'][0,0])
 meta=dict(n=n,x=x0,z=z0,step=step,cam=[(p[0]-x0)/step,(z0-p[2])/step],target=[(q[0]-x0)/step,(z0-q[2])/step])
 shore=ndi.binary_dilation(wet)^wet
 dry=(top>0)&~wet
 pixel=step**2
 cat=[]
 for i in np.unique(top[dry]):
  present=(top==i)&dry;ii=int(i)
  cat.append(dict(id=ii,name=model(ii).split('/')[-1],edit=ii in hcat,area=round(float(present.sum()*pixel),2),borde=round(float((shore&present).sum()*step),2),alto=round(float((h-d['floor'])[present].max()),2)))
 cat.sort(key=lambda t:-t['area'])
 wetlabels,nwet=ndi.label(wet)
 est=[round(float(t*pixel),1)for t in np.bincount(wetlabels.ravel())[1:] if t*pixel>1]
 dryIDs={str(r):str(int(r)%251)for r in np.unique(top)if r>0}
 out=dict(k=k,**meta,grava=cat,counts={str(i):q for i,q in d['counts'].items()},humedas=est,dry=dryIDs)
 save(fig/(k+'.json'),out)
 return out
def picture(tag='J',order=river,geom=seo,n=480):
 items=[]
 for k,x,z,width in windows():
  if k not in order:continue
  p,q=coordenadas(pending[k]);d=surface51(x,z,width,n,geom=geom)
  out=renderdata(tag,k,d,p,q);items.append(out)
  print(k,out['humedas'][:6],','.join(str(r['id'])+':'+str(int(r['area'])) for r in out['grava'][:4]),flush=True)
 save(D/'planos'/tag/'indice.json',items)
if __name__=='__main__':picture()
