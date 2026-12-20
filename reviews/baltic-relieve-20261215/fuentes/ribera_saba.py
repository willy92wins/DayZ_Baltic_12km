from junta import *
from labios import medir_lados
def arena(root,c,i):
 r=c[i];assert r['world_space'] and r['path']
 m=py.P3D(io.BytesIO(arch(r,True).read_bytes()));p=pose(i)[3]
 a=points(m.lods[0])+p
 ids=np.unique([k.point_index for f in m.lods[0].faces if 'gravel'in f.texture for k in f.vertices])
 qa=a[ids,::2];top=a[ids,1];g=suelo1(qa);x,z=qa.T
 # Rebajar la grava que atraviesa la ladera. Aplicar el mismo descenso a la base de cada prisma.
 dy=fade((x-5958.3)/1.50)*fade((top-height('Saba',qa)+.115)/.12)*np.maximum(0.,top-g+.065)
 arbol=cKDTree(qa);cambios=[]
 for j in (0,1,3):
  h=m.lods[j];u=points(h)+p
  ix={k.point_index for f in h.faces if 'gravel'in f.texture or j==1 for k in f.vertices}
  assert not any(k.point_index in ix for f in h.faces if 'water_ext'in f.texture or 'normalmap'in f.texture for k in f.vertices)
  dist,pt=arbol.query(u[:,::2]);assert max(dist[list(ix)])<.001
  cambios.append(mover(h,p,ix,dy[pt],j==0))
 preparo(root)
 info={k:r[k]for k in ('path','matas','world_space','cauce')if k in r}
 out={i:save_model(root,i,m,remate=cambios,**info)}
 finish(root,out)
def control_saba(root,c,i):
 a=objnew(i,c[i]);c[i]=read(root/'resultado.json')[str(i)]|dict(serie=root.name);b=objnew(i,c[i])
 for k in ('agua','vista'):
  assert sorted(map(tuple,a[k].reshape(-1,9)))==sorted(map(tuple,b[k].reshape(-1,9)))
 x,z=np.meshgrid(np.arange(5960,5979,.04),np.arange(4480,4496,.04))
 q=np.c_[x.ravel(),z.ravel()]
 g=suelo1(q);w=lamina(a['vista'],q)
 stats={}
 for name,v in [('antes',a),('despues',b)]:
  grava=lamina(v['gravaV'],q)
  above=(grava>g+.005)&(grava>np.maximum(w,height('Saba',q)-.035))
  stats[name]=dict(m2=float(above.sum()*.0016),maximo=float((grava-g)[above].max(initial=0)))
 print(stats)
 for k in ('gravaV','grava'):
  assert (np.maximum(g,lamina(b[k],q))-np.maximum(g,lamina(a[k],q))).max()<.001
 assert stats['despues']['m2']<stats['antes']['m2']*.14
 save(root/'estado.json',stats);save(root/'grupo.json',c)
 medir_lados(c,root)
 assert not any(read(root/'bordes.json').values())
if __name__=='__main__':
 root=D/sys.argv[1];i=16827273;pasoT()
 c={int(k):r for k,r in read(D/'borde2/grupo.json').items()}
 if not (root/'resultado.json').exists():arena(root,c,i)
 control_saba(root,c,i)
