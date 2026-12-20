from placas_z import *
from relectura_z import *
from territorio import *
import base64
def b64(a):return base64.b64encode(a.tobytes()).decode('ascii')
def block(tris,tag,base,uv=None):
 a=np.asarray(tris).reshape(-1,3,3)-base
 if len(a)==0:return np.empty((0,6),'<f4')
 b=np.empty((len(a)*3,6),'<f4')
 b[:,:3]=a.reshape(-1,3);b[:,3]=tag
 b[:,4:]=0 if uv is None else np.asarray(uv).reshape(-1,2)
 keep=(np.min(a[:,:,::2],axis=1)<85).all(1)&(np.max(a[:,:,::2],axis=1)>-85).all(1)
 return b[np.repeat(keep,3)]
def tierra(T,x,z):
 a,b=np.meshgrid(np.arange(-15,16)*6+round(x/6)*6,round(z/6)*6-np.arange(-15,16)*6)
 v=np.stack([a,suelo(T,a,b),b],axis=-1)
 m=v[:-1,:-1];n=v[:-1,1:];p=v[1:,1:];q=v[1:,:-1]
 arr=np.stack([m,n,p,m,p,q],axis=2).reshape(-1,3,3)
 c=arr.mean(1)
 assert np.max(abs(suelo(T,c[:,0],c[:,2])-c[:,1]))<1e-5
 return arr
def puente(t,filas,base):
 out=[]
 for i in tramos:
  f=arch(filas[str(i)],True)
  assert sha(f)==filas[str(i)]['sha']
  m=py.P3D(io.BytesIO(f.read_bytes()))if t else rio_rail(i)
  l=m.lods[0];q=points(l)@pose(i)[:3]+pose(i)[3]
  faces=defaultdict(list)
  for face in l.faces:
   tag=6 if face.texture.lower()==name else 4 if 'wood'in face.texture else 3 if 'gravel'in face.texture else 5
   vr=face.vertices
   for j in range(1,len(vr)-1):
    for el in [vr[0],vr[j],vr[j+1]]:faces[tag].append((q[el.point_index],el.uv))
  for tag,group in faces.items():
   points3,uv=zip(*group)
   out.append(block(points3,tag,base,uv if tag==6 else None))
 return out
def render():
 fin=D/'acabado';plan=read(fin/'Baltic-Recorrido.json')
 filas=read(fin/'grupo.json')
 t=np.load(D/'relieveY.npy')
 assert plan['mapa'].startswith('5f11ff40')and sha(fin/'edicion.npz')==plan['terreno']['edicion']
 diff=np.load(fin/'edicion.npz');c=G0.copy()
 c[diff['row'],diff['col']]=diff['ahora'];assert np.array_equal(c,t)
 image=np.asarray(textura((p/name).read_bytes()))[:,:,:3].mean(2)
 # Máscara binaria agregada de los huecos oscuros del atlas. No incorporar la textura.
 mask=(image<12).reshape(512,4,512,4).mean(axis=(1,3))>.65
 assert mask.any()
 route=read(D/'rutaF.json')
 output=dict(mask=b64(mask.astype('u1')*255),items=[])
 for shot,ids,n in zip(route,[[16821309,ORE],sets[0][-1],[LAG]],['Orédezh · bajo la vía','Vruda · confluencia','Laguna del bosque']):
  base=np.array(shot['target']);x,y,z=base
  a=sector(x,z,87)
  affected=set(map(int,filas))-{19400221,19400222}
  affect=[i for i in affected if i in ids or max(abs(pose(i)[3,::2]-base[::2]))<170]
  aux={i:objnew(i,filas[str(i)])for i in affect}
  b=sumar(a,aux,affect)
  item=dict(title=n,id=shot['id'],origin=base.tolist(),eye=(np.array(shot['feet'])+[0,1.58,0]-base).tolist(),pairs=[])
  for j,(g,s) in enumerate([(G0,a),(t,b)]):
   arrays=[block(tierra(g,x,z),0,base),block(s['vista'][0],1,base),block(s['gravaV'][0],2,base)]
   if shot['id']=='ORET':arrays.extend(puente(j,filas,base))
   allv=np.vstack(arrays)
   assert np.isfinite(allv).all() and len(allv)%3==0
   print(shot['id'],j,len(allv)//3)
   item['pairs'].append(b64(allv))
  output['items'].append(item)
 save(D/'volumenes.json',output)
def web():
 raw=(D/'volumenes.json').read_text('utf8')
 (O/'Baltic-Recorrido-3D.html').write_text((D/'margen3d.html').read_text('utf8').replace('__JSON__',raw),'utf8')
if __name__=='__main__':
 if 'web' not in sys.argv:render()
 if (D/'margen3d.html').exists():web()
