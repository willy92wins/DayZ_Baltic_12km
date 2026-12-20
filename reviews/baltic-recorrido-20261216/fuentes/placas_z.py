from mapa import *
from estribo_z import *
sys.path.insert(0,str(W/'tools'))
from road_texture_inputs.consume import lzo,dds
def textura(a):
 tag=a.index(b'GGATSFFO');p=int.from_bytes(a[tag+12:tag+16],'little')
 w=int.from_bytes(a[p:p+2],'little');h=int.from_bytes(a[p+2:p+4],'little')
 n=int.from_bytes(a[p+4:p+7],'little');kind=int.from_bytes(a[:2],'little')
 c=bool(w&32768);w&=32767;assert kind in [0xff01,0xff05]
 b=a[p+7:p+7+n]
 if c:b,_=lzo.lzo1x_decompress(b,w*h*(8 if kind==0xff01 else 16)//16)
 return dds(b,w,h,kind)
p=Path(os.environ['BALTIC_V0'])/'proyecto04'

name=r'dz\structures\roads\panels\data\concrete_panel_co.paa'
tramos=[19400221,19400222]
def azulejo(box):
 img=np.asarray(textura((p/name).read_bytes()))[:,:,:3].mean(2)
 assert img.shape==(2048,2048)
 # El interior de la losa izquierda, con holgura incluso para los mapas de menor resolución.
 patch=img[190:1860,164:1000]
 print('luz',patch.min(),np.mean(patch<18),img.min())
 assert patch.min()>0 and np.mean(patch<12)<.0001
 rows={};notes={};preparo(box)
 for i in tramos:
  m=rio_rail(i);counts=[];dark=0
  for lod in m.lods[:3]:
   q=points(lod);n=0
   for f in lod.faces:
    if f.texture.lower()!=name:continue
    ix=[v.point_index for v in f.vertices]
    z=q[ix]
    # Las caras largas originales cruzan separadores del atlas. Utilizar solo el paño interior.
    uv=np.array([v.uv for v in f.vertices],dtype=float)
    a=np.linspace(.01,.99,26)
    for k in range(1,len(uv)-1):
     v0,v1,v2=uv[0],uv[k],uv[k+1]
     vv=(v0+(v1-v0)*a[:,None,None]+(v2-v0)*(1.-a[:,None,None])*a[None,:,None]).reshape(-1,2)
     u,v=((vv%1.)*2048).astype(int).T
     dark+=int((img[v,u]<12).sum())
    # Escala siguiendo el ancho físico de los paños y la altura del estribo en los tres LOD.
    if np.ptp(z[:,1])>.24:
     vectors=z[:,::2]-z[0,::2];a,b=vectors[np.linalg.norm(vectors,axis=1).argmax()]
     axis=normal(np.array([a,b]))
     if axis[abs(axis).argmax()]<0:axis=-axis
     uu=z[:,::2]@axis
     uv[:,0]=.286+(.371/max(3.2,np.ptp(uu)))*(uu-(uu.min()+uu.max())*.5)
     vv=z[:,1]
     uv[:,1]=.498-(.774/max(6.10,np.ptp(vv)))*(vv-(vv.max()+vv.min())*.5)
    else:
     uv=.5*(uv-uv.min(0))/np.maximum(np.ptp(uv,axis=0),.001)+.25
     uv[:,0]=.092+.396*uv[:,0]
    assert uv[:,0].min()>.08 and uv[:,0].max()<.48 and uv[:,1].min()>.096 and uv[:,1].max()<.9
    for v,new in zip(f.vertices,uv):v.uv=tuple(new)
    n+=1
   counts.append(n)
  print(i,counts,dark)
  assert dark and all(counts)
  rows[i]=save_model(box,i,m,cauce='Orédezh, panel de estribo',uv=counts)
  notes[i]=dict(uv=counts,negro_anterior=dark,lum_min=float(patch.min()),textura=name)
 finish(box,rows)
 for i in tramos:
  b=(box/'native/output'/Path(model(i)).name).read_bytes();o=load(i,b);old=odol(i)
  assert o.resolutions==old.resolutions
  for j,l in enumerate(o.lods):
   a=old.lods[j]
   assert a.named_properties==l.named_properties and a.textures==l.textures and len(a.faces)==len(l.faces)
   if len(a.faces):bounds(tri(a,pose(i)),tri(l,pose(i)))
  l=lodblocks(actualW(i),old);n=lodblocks(b,o)
  notes[i]['fisica_literal']=l[3:]==n[3:]
  assert notes[i]['fisica_literal']
 save(box/'fisica.json',notes)
if __name__=='__main__':azulejo(D/sys.argv[1])
