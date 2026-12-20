from detalleR import *
from curso25 import gridfaces,fade
from arco_firme import eval2
from editaN import terrenoN,marcoN
from scipy.ndimage import maximum_filter
import functools
from via import sales
F=D/'focosR'
puntos=read(fold/'sitios.json')
choice={'ZEST':[0],'ZHEL':[1],'T102':[0,1,2],'T101':[0,1,2],'SABA':[0],'KUREYA':[0],'TOS1':[0,1,2,3],'ORER':[0,1,2],'ORE2':[0],'ORE3':[0,1],'ORE4':[0,1,2,3],'LY1':[0,1],'LY3':[0,1],'MGAS':[0],'VRUDA':[0],'CHIOR':[0]}
ids0={k+'-'+str(i):(k,i)for k,vs in choice.items()for i in vs}
@lru_cache(None)
def activos():
 mask=np.array([v.startswith(('dz/structures/','dz/rocks/','dz/structures_bliss/','dz/plants/','dz/plants_bliss/','dz/misc/','dz/gear/'))for v in names])[tab['model']]
 soil=tab[mask]
 return soil,cKDTree(soil['matrix'][:,9::2])
@lru_cache(None)
def hum():
 m,_,_=wet0()
 i,j=np.where(m)
 return np.c_[j*6.,12282.-i*6.]
def defend(x,z,r):
 p0=sh.Point(x,z);isla=frag(x,z,2*r)
 pix=hum();wp=pix[np.max(abs(pix-[x,z]),axis=1)<r+3.1]
 plants=[]
 sub,tree=activos()
 for row in sub[tree.query_ball_point([x,z],r+4.)]:
  n=names[row['model']]
  if n.startswith(('dz/plants','dz/gear/')):size=.54 if '/t_' in n else .25
  elif 'stones' in n:size=.38
  elif n.startswith(('dz/structures','dz/rocks')):size=4.5
  else:size=.68
  p=sh.Point(*row['matrix'][9::2]);plants.append(p.buffer(size,quad_segs=8))
 return sh.union_all([*isla,*[sh.box(a-3.,b-3.,a+3.,b+3.)for a,b in wp],*plants])
def info(k,i,st=.053,half=6.9):
 v=puntos[k][i];x,z=v['x'],v['z']
 n=int(half/st)*2+1
 d=scene(x,z,n*st,n,complemento,vecinosR(k))
 X,Z,G,J,W,U=[d[q]for q in ('x','z','h','j','w','u')]
 wet=W>G+.008;real=U>J+.008
 near=edt(~wet,return_distances=False,return_indices=True)
 n2=edt(~real,return_distances=False,return_indices=True)
 lv=ga(W[tuple(near)],.081/st)
 lf=ga(U[tuple(n2)],.081/st)
 inn=edt(wet)*st;out=edt(~wet)*st
 true=edt(real)*st
 sd=inn-out-np.where(wet,1,-1)*st*.5
 h=ga(sd,.141/st)
 rm=np.hypot(X-x,Z-z)
 guard=defend(x,z,half)
 protect=np.full_like(X,12.)
 if not guard.is_empty:
  sh.prepare(guard)
  m0=sh.intersects_xy(guard.buffer(.035),X,Z)
  if m0.any():protect=edt(~m0)*st
 d.update(centro=[x,z],wet=wet,real=real,lv=lv,lf=lf,inw=inn,out=out,phys=true,sd=h,dist=rm,protected=protect,guard=guard)
 return d
def ang(d,w,r=3.15):
 v=contours(d,w,1.08);p=v[lens(v[:,:2]-d['centro'])<r]
 return np.round([np.max(p[:,2],initial=0.),np.sum(np.maximum(0.,p[:,2]-29.))],2).tolist()
def puesto(d):
 s=d['step'];r=d['dist'];X,Z=d['x'],d['z'];mid=len(X)//2
 f=ga(d['sd'],.85/s)
 return dict(angulo=ang(d,d['wet']),fisica=ang(d,d['real']),tipo=round(float(f[mid,mid]),3),libre=round(float(d['protected'][mid,mid]),3),altura=np.round([d[k][mid,mid]for k in ('t','g','lv','lf','phys')],2).tolist())
def vista():
 cambiar(bajo)
 F.mkdir(exist_ok=True)
 report={}
 for name,(k,i) in ids0.items():
  d=info(k,i)
  a=puesto(d)
  report[name]=a
  print(name,round(a['angulo'][0]),round(a['fisica'][0]),a['tipo'],a['libre'],flush=True)
 save(F/'zona.json',report)
if __name__=='__main__':vista()
