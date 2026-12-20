from bahias import *
from scipy.ndimage import gaussian_filter as blur,distance_transform_edt as edt
lim=dict(np.load(P/'limites.npz'))
def bancal(i,tag):
 x,z=focus[tag];x,z=np.rint(np.array([x,z])).astype(int)
 # Corregir sólo la piel de la orilla. Trazado subcelular con la misma diagonal que la cota WRP.
 res=5;step=1/res;r=25;n=2*res*r+1
 xx,zz=np.meshgrid(x+np.linspace(-r,r,n),z+np.linspace(-r,r,n))
 base=suelo(grid,xx,zz)
 get=lambda key:raster(localT(key,x,z,r),x,z,step,n)[::-1]
 current=get('vista');old=get('gravaV')
 # Proteger humedal cartografiado, plataformas, islas y cauce con profundidad útil.
 locks=lim['humedal']|lim['apoyos']|lim['tren']|lim['firme']|lim['nucleo']
 blocked=locks[where(xx,zz)]|(old>base-.035)
 protect=fade((edt(~blocked)*step-.54)/.84)
 land=base>=current
 water=np.maximum(base,old)
 d=current-water;wet=d>.001
 dist=(edt(wet)-edt(~wet))*step
 edge=blur(dist,1.36/step)
 # Doblar la grava siguiendo el contorno suavizado, con radios más cortos en el interior del giro.
 ang=blur(dist,.57/step)-edge
 inside=fade((2.3-np.abs(dist))/.97)
 breadth=blur(dist,3.8/step)
 # Proteger también centros estrechos y excluir piezas con agua solapada a otra cota.
 inner=fade((.92-dist)/.52)*fade((.70+dist)/.5)
 flow=fade((blur(wet.astype(float),1.2/step)-.31)/.36)
 k=xx*.74-.52*zz
 wave=np.sin(.42*xx+.32*zz)+.68*np.sin(.89*zz-.27*xx)+.54*np.cos(.66*xx-1.11*zz)
 push=np.clip(.156+.081*wave+.062*np.sin(k*2.7)+.15*ang,.035,.43)
 # Sólo se puede añadir material. Los entrantes pequeños se conforman con una primera subida
 # suave, cimas aireadas y falda enterrada. El resto de la orilla conserva la textura del terreno.
 slope=np.hypot(*np.gradient(blur(base,.6/step),step))
 a=.032+.022*wave+.011*np.sin(2.94*k+zz)+.006*np.cos(4.14*xx-2.37*zz)
 height=np.minimum(.091,np.maximum(.0,(current-base)-(edge-push)*np.clip(slope,.085,.29)))
 height=np.minimum(.091,height*(.64+.36*flow))
 rising=np.maximum(height, np.maximum(0,a)*fade((.27-d)/.22))
 modulation=fade((.54+.26*wave+1.55*np.maximum(ang,0))/.92)
 outward=fade((.28+np.minimum(d,.1))/.21)
 band=fade((1.68+dist)/.97)*fade((1.14-dist)/.79)*fade((.226-d)/.19)
 taper=fade((r-np.hypot(xx-x,zz-z)-.74)/3.35)
 amt=band*taper*protect*inside*np.maximum(modulation,.12)*outward
 delta=-.038+(rising+.038)*amt
 delta=blur(delta,.66)
 # No crear nuevas islas ni cortar una angostura: conservar continuidad sobre la sección erosionada.
 for it in range(8):
  proposed=(d>np.maximum(delta,0)+.001)
  loss=wet&~proposed
  reachable=ndi.binary_propagation(~wet,mask=~proposed)
  islands=loss&~reachable
  before,n0=ndi.label(wet);after,n1=ndi.label(proposed)
  bad=islands.copy()
  for j in range(1,n0+1):
   sub=(before==j)&proposed;v,c=np.unique(after[sub],return_counts=True)
   if len(v)>1 or (not len(v)and np.any(before==j)):
    bad|=loss&(before==j)
  if not bad.any():break
  delta=np.where(bad,-.011,delta)
  delta=np.minimum(delta,blur(delta,.67))
 # Agua de mínimo calado en el eje. Evitar orillas continuas artificiales; afinar el borde visible.
 delta=np.minimum(delta,.08-.085*fade((dist-.57)/.44))
 delta=np.maximum(delta,-.038)
 y=base+delta
 y=np.where(blocked,np.minimum(y,base-.024),y)
 drop=(y<=base-.021)
 # La celda está dividida por X+Z constante, igual que el terreno que sostiene esta piel.
 v=gridtri(xx,zz,y)
 q=v.reshape(-1,3)
 dv=(q[:,1]-floor(q[:,::2])).reshape(-1,3)
 t=v[dv.max(1)>-.017]
 signed=delta>0
 if len(t)==0:return t,{}
 assert not np.any(signed&blocked)
 edges=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 assert np.min(np.abs(edges[:,1]))>.038
 count0=ndi.label(wet)[1];count1=ndi.label(d>np.maximum(delta,0)+.001)[1]
 if count0!=count1:print('atencion',i,tag,count0,count1)
 detail=dict(tri=len(t),alza=float(delta.max()),perdida_m2=float((wet&(d<=np.maximum(delta,0)+.001)).sum()*step*step),componentes=[count0,count1])
 return t,detail
def nuevo(root,ids):
 root.mkdir(exist_ok=False)
 # Conservar sin modificación los ODOL de la primera pasada salvo los elegidos explícitamente.
 first=P/'caja01';lista=read(first/'datos.json')
 project=root/'project';types=project/'tramos';types.mkdir(parents=True)
 for i in ids:
  f=MLODS[i];m=py.P3D(io.BytesIO(f.read_bytes()));h=m.lods[0]
  assert not len(h.selections)
  p=pose(i)[3]
  old=points(h)
  todo=[];det={}
  for tag in target[i]:
   t,metrics=bancal(i,tag)
   if len(t):
    if todo:
     previous=focus[next(iter(det))]
     here=focus[tag]
     other=np.vstack(todo)
     cell=np.floor(other[:,:,::2].mean(1)*5+.0001).astype(int)
     oldkeys=set(map(tuple,cell));cell2=np.floor(t[:,:,::2].mean(1)*5+.0001).astype(int)
     t=t[[tuple(c)not in oldkeys for c in cell2]]
    todo.append(t);det[tag]=metrics
  if not todo:continue
  t=np.vstack(todo);agregar(h,p,t)
  extent=np.maximum(abs(t-p).max((0,1)),abs(old).max(0))+.18
  stones=riverstones(h,i,p,extent,t)
  # Los puntos simétricos conservan el origen del modelo incluso si los bordes no son simétricos.
  extent=abs(points(h)).max(0)+.006
  ctr=xyz(obj(i).model_info.bounding_center)
  lower=-extent.astype('f4').astype(float);upper=2*ctr-lower
  for s in [(-1,-1,-1),(-1,1,1),(1,1,-1),(1,-1,1)]:
   pt=py.Point();pt.coords=tuple(np.where(np.array(s)>0,upper,lower));h.points.append(pt)
  assert len(h.points)<31500,(i,len(h.points))
  with (types/f.name).open('xb')as fp:m.write(fp)
  lista[str(i)]=dict(original=sha(f),modelo=f.name,vertices=len(h.points),caras=len(h.faces),cantos=stones,sectores=det,cota_agua=0,mlod=sha(types/f.name))
  print(i,len(h.faces),stones,[round(r['perdida_m2'],2)for r in det.values()])
 save(root/'datos.json',lista)
 compile_models(root)
 for src0 in ['project/tramos','native/output']:
  for f in (first/src0).glob('*.p3d'):
   dst=root/src0/f.name
   if not dst.exists():shutil.copyfile(f,dst);assert sha(dst)==sha(f)
if __name__=='__main__':
 sources()
 if len(sys.argv)>1:nuevo(P/sys.argv[1],list(target))
 else:
  for i,tags in target.items():
   for tag in tags:print(tag,bancal(i,tag)[1])

