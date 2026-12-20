from labios import *
from junta import mover
def retoque_z(m,p):
 updates=[]
 for j in [0,3]:
  h=m.lods[j];v=points(h)+p;x,y,z=v.T
  # Empalmar en prolongación exacta de la junta transversal con la lámina de la desembocadura.
  f0=[f for f in h.faces if 'normalmap'in f.texture or 'water_ext'in f.texture]
  ix=np.unique([k.point_index for f in f0 for k in f.vertices])
  test=(x-1430.286)+.065445*(z-1153.56323)
  side=ix[(abs(test[ix])<.0005)&(z[ix]>1150.44)]
  assert len(side)==5,len(side)
  shift=1.23*fade((z[side]-1150.02)/1.62)
  x[side]+=shift;z[side]+=.065515*shift
  y[side]=caida(x[side],z[side])
  for k in side:h.points[k].coords=tuple(v[k]-p)
  for f in f0:
   a=[k.point_index for k in f.vertices]
   if not set(a).intersection(side):continue
   b=v[a];n=normal(np.cross(b[1]-b[0],b[2]-b[0]))
   for k in f.vertices:
    n0=h.facenormals[k.normal_index];h.facenormals[k.normal_index]=tuple(n if n@n0>.0 else -n)
    if j==0:k.uv=tuple((v[k.point_index,::2]-origen(zt)[::2])/16.)
  updates.append(len(side))
 return updates
def retoque_ly(m,p):
 counts=[]
 for j in [0,3]:
  h=m.lods[j];v=points(h)+p;x,y,z=v.T
  ix=np.unique([k.point_index for f in h.faces if 'normalmap'in f.texture or 'water_ext'in f.texture for k in f.vertices])
  amt=np.maximum(0,y-6.7935)*fade((4109.6-z)/2.31)
  counts.append(mover(h,p,ix,amt,True))
 return counts
def umbral(m,p):
 h,g,mem,rd=m.lods
 x,z=np.meshgrid(np.linspace(11265.62,11268.42,14),np.linspace(6545.90,6548.38,14))
 q=np.c_[x.ravel(),z.ravel()]
 dx=q[:,0]-11267.04;dz=q[:,1]-6547.112
 y=1.514-.265*((dx*.82)**2+(dz*.94)**2)+.026*np.sin(dx*2.7+dz*1.83)
 t=np.c_[q[:,0],y,q[:,1]][st31.strip_faces(*x.shape)]
 tria(h,t,p,bed,scale=3.97)
 n=len(g.selections)
 for j,b in enumerate(t):st31.add_prism(g,b-p,j+n+1,depth=.31)
 tria(rd,t,p,st31.BED_ROAD)
 return [len(t)]
def montar(root):
 c={int(i):r for i,r in read(D/'cierre/grupo.json').items()};preparo(root);out={}
 for i in [16830688,16831520,16831014,16831013,16831012,16831011]:
  r=c[i];assert r['world_space'] and r['path']
  m=py.P3D(io.BytesIO(arch(r,True).read_bytes()));p=pose(i)[3]
  v= (retoque_z if i==16830688 else umbral if i==16831520 else retoque_ly)(m,p)
  if not any(v):continue
  info={k:r[k]for k in ('path','matas','world_space','cauce')if k in r}
  print(i,v)
  out[i]=save_model(root,i,m,remate=v,**info)
 finish(root,out)
def revisar(root):
 pasoT();c={int(i):r for i,r in read(D/'cierre/grupo.json').items()}
 for i,r in read(root/'resultado.json').items():c[int(i)]=r|dict(serie=root.name)
 save(root/'grupo.json',c)
 medir_lados(c,root)
 control(fields(c),root)
 print({k:s['contacto'] for k,s in read(root/'pases.json').items()if k in ['Lyuta_este','Tigoda','Zhelcha']})
if __name__=='__main__':
 root=D/sys.argv[1]
 if not (root/'resultado.json').exists():montar(root)
 revisar(root)
