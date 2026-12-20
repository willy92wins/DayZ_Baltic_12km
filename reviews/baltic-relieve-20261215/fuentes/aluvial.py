from biomas import *
pradera=r'dz\plants_bliss\clutter\data\c_matdry.rvmat'
carrizo=r'dz\plants_bliss\clutter\data\c_elytrigia_dry.rvmat'
# Las piezas que sólo añadían hierba en el ámbito forestal vuelven al cuerpo original.
conservar_original=[16819810,16832289,16819886,16819887,16819910]
def costa(m):
 p=origen(zt)
 for j,h in enumerate(m.lods):
  if j==2:continue
  t=points(h)+p;x,y,z=t.T
  # El cuenco lateral se apoya en el suelo del mundo. Solo hundir el relleno rojo sobrante.
  dd=(x-1431.66)**2/2.08**2+(z-1153.74)**2/1.94**2
  dy=(.41+.067*np.sin(z*1.14))*np.exp(-dd)
  dy+=.17*np.exp(-((x-1432.48)/1.82)**2-((z-1155.37)/1.47)**2)
  dy*=fade((x-1430.23)/.99)*fade((1434.8-x)/1.26)*fade((z-1151.88)/.85)*fade((1157.19-z)/1.08)
  ind={k.point_index for f in h.faces if 'gravel'in f.texture or 'stone_tex' in f.texture or j==1 for k in f.vertices}
  for k in ind:
   if dy[k]>1e-6:h.points[k].coords=tuple(t[k]-[0,dy[k],0]-p)
  # Unificar el color de la lengua y la grava del arroyo. La lámina y el canal conservan sus vértices.
  if j==0:
   for f in h.faces:
    if 'gravel' not in f.texture or 'streambed' not in f.material:continue
    ix=[v.point_index for v in f.vertices]
    if x[ix].mean()<1429.5 or z[ix].mean()>1156.52:continue
    f.material=''
    for k in f.vertices:
     k.uv=tuple((t[k.point_index,::2]-p[::2])*[.257,-.257])
def ensayar(root):
 preparo(root)
 m=ml(zt);retoque(m,zt);costa(m)
 r=save_model(root,zt,m,cauce='Zhelcha')
 finish(root,{zt:r})
def clumps(i,r,model0,good):
 h=model0.lods[0]
 subs=[f for f in h.faces if f.texture in (rush,meadow)]
 n=len(subs);k=min(v.point_index for f in subs for v in f.vertices)
 assert n%12==0 and set(subs)==set(h.faces[-n:])
 norm=min(v.normal_index for f in subs for v in f.vertices)
 assert norm+n==len(h.facenormals)
 rng=np.random.default_rng(i+110288);valid=set(good)
 p=pose(i)[3] if 'path'in r else origen(i)
 origin=points(h)[k:k+n].reshape(-1,3,4,3)[:,:,:2].mean((1,2))+p
 x,y,z=origin.T
 weights=.34 if i not in tig else .72
 if i==19400239:weights=.51
 if i in (19399095,19399096,19399098):weights=.45
 nearbank=np.sin(x*.88+z*.55)+np.cos(z*1.41-x*.62)+np.sin(z*2.15+x*1.72)
 keep=[ix for ix in range(n//12) if ix in valid and rng.random()<weights*(.85+.28*nearbank[ix])]
 # Alfas recortadas con el material propio del herbazal, sin paneles semitransparentes en el río.
 newpts=[];newnorm=[];newfaces=[]
 for ix in keep:
  start=len(newpts);a=ix*12
  for v in h.points[k+a:k+a+12]:newpts.append(v)
  newnorm+=h.facenormals[norm+a:norm+a+12]
  mat=carrizo if rng.random()<.78 else pradera
  for f in subs[a:a+12]:
   f.texture=rush;f.material=mat
   for v in f.vertices:
    v.point_index+=start-a;v.normal_index+=start-a
    v.uv_sets[1]=v.uv
   newfaces.append(f)
 props=list(h.points[k+n:])
 h.faces[-n:]=newfaces;h.points[k:]=newpts+props;h.facenormals[norm:]=newnorm
 assert not h.selections and max(v.point_index for f in h.faces for v in f.vertices)<len(h.points)
 if np.any(centro(i)):setbounds(h,centro(i))
 return len(keep)
def rehacer(root,ids):
 prev=grupo();good=read(D/'roll1/plantas.json')
 preparo(root);out={}
 for i in ids:
  s=prev[i];m=py.P3D(io.BytesIO(arch(s,True).read_bytes()))
  cnt=clumps(i,s,m,good[str(i)])
  if not cnt and not s.get('cauce'):continue
  info={k:v for k,v in s.items() if k in ('path','world_space','cauce','rebaja_max')}
  out[i]=save_model(root,i,m,matas=cnt,**info)
 print('Cambios',len(out),sum(r['matas']for r in out.values()))
 finish(root,out)
def ids():
 a=grupo()
 return [int(i)for i in read(D/'roll1/plantas.json')if int(i)not in conservar_original+[zt]]
if __name__=='__main__':
 root=D/sys.argv[1]
 if sys.argv[2]=='z':ensayar(root)
 elif sys.argv[2]=='sur':rehacer(root,[i for i in ids()if i not in tig])
 elif sys.argv[2]=='este':rehacer(root,[i for i in ids()if i in tig])
 else:rehacer(root,[int(i)for i in sys.argv[2:]])
