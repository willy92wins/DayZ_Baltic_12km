from lucesC import *
from muestras import scene,compiled,extra,medio,edt,belts,frag
from todoN import escena as scene
NATURAL={'COMUNA':[17010303,17009332,17008414,17010119,17009424,17011124,17013074,17012263,17012076],
         'A120':[17357540,17357582,17361086,17362025]}
def info(n):
 raw=od.ODOL.from_bytes(data(n),strict=True)
 assert not raw.lod_errors
 return xyz(raw.model_info.bounding_center)
@lru_cache(172)
def bc(j):
 return info(names[j])
def fieldR(k):
 m=next(z for z in read(D/'rutaM.json')if z['id']==k)
 p,q=np.asarray(m['feet']),np.asarray(m['target']);xy=q[::2]
 R=tab[lens(tab['matrix'][:,9::2]-xy)<126]
 ids=[int(t['ids'])for t in R if names[t['model']].startswith(world+'/')and not '/streams/' in names[t['model']]]
 decks=[];fill=[]
 for i in ids:
  o=odol(i)
  if not len(o.lods[0].faces):continue
  if len(o.lods)>2 and o.lods[-1].resolution>2e15:decks.append(triangles(i,o.lods[-1],lambda t:True))
  fill.append(triangles(i,o.lods[0],lambda t:True))
 rd=np.vstack(decks)
 tops=np.vstack(fill)
 def plan(tri):
  pol=sh.polygons(tri[:,:,::2]);return sh.union_all(pol[sh.area(pol)>1.e-7]).buffer(.008)
 street=plan(rd);built=plan(tops)
 x,z=xy;d=scene(x,z,176.,1031,compiled,list(extra(x,z,176.)))
 wet=((d['w']>d['h']+.008)|(d['u']>d['j']+.008))
 solid=(d['g']>d['t']+.02)|(d['r']>d['t']+.02)
 st=d['step'];dwet=edt(~wet)*st;dfree=edt(~(wet|solid))*st
 lim=belts(d);blocked=lim['humedal']|lim['tren']
 plants=[];fixed=[];other=[]
 for v in R:
  n=names[v['model']]
  if int(v['ids'])in NATURAL[k]or '/pavement/'in n or '/streams/' in n or 'baltic_water' in n:continue
  r=v['matrix'].reshape(4,3).astype(float)
  if plant(n):
   center=r[3]-bc(int(v['model']))@r[:3]
   plants.append(center[::2])
  else:other.append(r[3,::2])
 pts=cKDTree(plants);tree=cKDTree(other)if len(other)else None
 sh.prepare(street);sh.prepare(built)
 print('sector',k,'plantas',len(plants),'límites',len(other),'vías',len(rd),flush=True)
 return (street,built,d,dwet,dfree,blocked,pts,tree,rd,tops)
def locations(k,site,deployed,ident):
 street,built,d,dwet,dfree,blocked,pts,tree,rd,tops=site
 v0=pose(ident);base=root(ident);xz=base[::2];height=alturas(*xz)
 o=odol(ident)
 b=name=model(ident)
 assert plant(b)
 here=v0[-1,::2];tile=np.floor(here/48.)
 t=o.lods[0]
 local=np.asarray([xyz(q)for q in t.vertices])@v0[:3]+v0[3]-base
 crown=lens(local[:,::2]).max()
 broad=max(local[:,1])>5.
 near0=pts.query(xz)[0];sep=min(max(near0,1.58 if broad else 1.10),3.7 if broad else 2.15)
 clearance=.96 if broad else .68
 r=np.arange(1.35,22.4,.51)
 t=np.arange(112)*(2.*np.pi/112.)+(ident%113)*.053
 offset=(t[None,:]+.331*r[:,None])
 radial=r[:,None,None]*np.stack((np.sin(offset),np.cos(offset)),axis=-1)
 P=xz+radial.reshape(-1,2)
 keep=(np.floor((P-xz+here)/48.)==tile).all(1)&(np.floor(P/48.)==tile).all(1)
 P=P[keep]
 def loc(d0,p):return medio.eval2(d,d0,p[...,0],p[...,1])
 def z0(p):return alturas(p[...,0],p[...,1])
 road=sh.distance(street,sh.points(P));out=sh.distance(built,sh.points(P))
 clearance0=max(1.78,1.18+.36*crown)
 pad=1.47 if broad else .81
 dist=pts.query(P)[0];limit=lens(P-xz)
 if deployed:dist=np.minimum(dist,cKDTree(deployed).query(P)[0])
 test=(z0(P)>.81)&(road>clearance0)&(out>clearance)&(dist>sep)&(loc(dfree,P)>pad)&(np.abs(z0(P)-height)<1.9)&(loc(blocked.astype(float),P)<.2)
 if tree is not None:test&=tree.query(P)[0]>max(3.2,crown*.68)
 # Evitar trasplantes en otra orilla, en islas o a través del agua incluso al borde de la ribera.
 line=xz+(P[:,None,:]-xz)*np.linspace(0,1,140)[None,:,None]
 test&=(loc(dwet,line)>.09).all(1)
 for g in frag(*dcenter(d),170.):
  if not g.is_empty:test&=~sh.intersects_xy(g.buffer(1.),*P.T)
 ang=np.arange(12)*np.pi/6.
 a=P[:,None,:]+np.stack([np.cos(ang),np.sin(ang)],axis=-1)*pad
 slope=np.abs(z0(a)-z0(P)[:,None]).max(1)/pad
 test&=slope<.27
 # Suavizar el gradiente de las raíces y evitar invadir los carriles con las ramas inferiores.
 base_lift=base[1]-height
 objective=limit+2.76*np.abs(z0(P)-height)+6.71*slope+.83*np.maximum(0,crown+1.5-road)-.23*np.minimum(5.,dist)
 sample=np.flatnonzero(test)
 nodes=local[local[:,1]<5.1]
 for cand in sample[np.argsort(objective[sample])]:
  x,z=P[cand];ref=base+[x-xz[0],float(z0(P[cand])-height),z-xz[1]]
  v=v0.copy();v[3]+=ref-base;v=v.astype('<f4')
  root2=v[3].astype(float)-xyz(o.model_info.bounding_center)@v[:3]
  low=nodes+root2
  if len(low)and sh.intersects_xy(street.buffer(.32),*low[:,::2].T).any():continue
  assert abs(float(root2[1]-z0(root2[::2])-base_lift))<.001
  return dict(id=ident,sector=k,modelo=b,original=v0.ravel().tolist(),actual=v.ravel().tolist(),raiz0=base.tolist(),raiz=root2.tolist(),celda=tile.astype(int).tolist(),
              cambio=float(limit[cand]),cota_relativa_m=base_lift,radio_copa=float(crown),vecino_m=float(dist[cand]),despeje_calzada_m=float(road[cand]),reserva_sin_obra_m=float(out[cand]),pendiente=float(slope[cand]),misma_orilla_m=float(loc(dwet,line[cand]).min()),firme_libre_m=float(loc(dfree,P)[cand]),candidatos=len(sample))
 print('sin ubicar',ident,'copa',round(crown,1),'puntos',len(sample),'paso',np.round([loc(dwet,xz[None,:])[0],sep],2),'raíz',np.round(base,2),flush=True)
def dcenter(d):return d['x'].mean(),d['z'].mean()
def run(dest):
 aplicar();proposed=[]
 for k,ls in NATURAL.items():
  site=fieldR(k);placed=[]
  for i in ls:
   u=locations(k,site,placed,i)
   if u:
    print(i,np.round([u['cambio'],u['despeje_calzada_m'],u['reserva_sin_obra_m'],u['vecino_m'],u['pendiente']],2),u['candidatos'],flush=True)
    proposed.append(u);placed.append(u['raiz'][::2])
 if len(proposed)==sum(map(len,NATURAL.values())):save(D/dest,proposed)
if __name__=='__main__':run(sys.argv[1])
