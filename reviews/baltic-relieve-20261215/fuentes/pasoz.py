from naturales import *
def retoque(m,i):
 p=origen(i);assert not np.any(centro(i))
 counts=[]
 for j,h in enumerate(m.lods):
  if j==2:continue
  t=points(h)+p;x,y,z=t.T
  # Incisión en el lomo de grava y la antigua lengua. Bajan juntos techo y pie
  # de cada prisma. Los puntos en el núcleo de la isla quedan fuera.
  sel=np.unique([q.point_index for f in h.faces if 'gravel'in f.texture or 'stone_tex' in f.texture or j==1 for q in f.vertices])
  u=1428.04+.57*fade((z-1154)/3.45)
  fall=fade((z-1150.7)/2.4)*fade((1162.4-z)/3.98)
  width=1.91+1.23*fade((z-1153)/4)
  alpha=fade((width+1.46-np.abs(x-u))/1.82)*fall
  alpha*=fade((1432.54-x)/1.13)
  # Por el eje, retirar hasta 54 cm del material elevado y suavizar la salida sumergida.
  dy=alpha*(.435+.096*np.sin((z-1154.7)*.71)+.085*np.exp(-((z-1153.24)/.78)**2))
  if j==0:
   dy=dy+.097*alpha
  q=t.copy();q[sel,1]-=dy[sel]
  if i==zt and j in [0,3]:
   ids=set()
   for f in h.faces:
    if ('flowmap'if j==0 else 'water_ext')not in f.texture:continue
    a=[k.point_index for k in f.vertices]
    if min(z[a])<1153.04 or max(y[a])<2.65001:continue
    if j==0:
     f.texture=pooltex;f.material=poolmat
     for k in f.vertices:k.uv=tuple((t[k.point_index,::2]-p[::2])/16.)
    ids.update(a)
   ids=np.array(sorted(ids))
   q[ids,1]=np.minimum(caida(x[ids],z[ids]),y[ids])
  moved=np.flatnonzero(abs(q[:,1]-y)>.000001)
  for a in moved:h.points[a].coords=tuple(q[a]-p)
  counts.append(len(moved))
  # Rehacer las normales conservando el sentido nativo de cada capa y el sombreado de las rocas.
  isedit=np.zeros(len(q),bool);isedit[moved]=True
  norms=defaultdict(list)
  for f in h.faces:
   a=[k.point_index for k in f.vertices]
   if not isedit[a].any():continue
   b=q[a];c=normal(np.cross(b[1]-b[0],b[2]-b[0]));assert np.linalg.norm(c)>.999
   for k in f.vertices:
    n=k.normal_index
    norms[n].append(c if np.dot(c,h.facenormals[n])>=0 else -c)
  for n,a in norms.items():
   v=normal(np.sum(a,axis=0))
   if np.linalg.norm(v)>.99:h.facenormals[n]=tuple(v)
 return counts
def run(root):
 prep();preparo(root);out={}
 for i in [zt,16817686]:
  m=ml(i);counts=retoque(m,i)
  print(i,counts)
  out[i]=save_model(root,i,m,cauce='Zhelcha',rebajados=counts)
 finish(root,out)
def bounds(root):
 prep()
 ws=[terrain(G,1428,1154,12)]
 base0=[];waters=[];bottom=[]
 for i in (zt,16817686,16830688,16817667):
  if i==16830688:b=(D/'curso2/native/output'/Path(nuevo(i)).name).read_bytes();ps=np.vstack((np.eye(3),pose(i)[3]))
  else:b=raw(i) if i==16817667 else (root/'native/output'/Path(model(i)).name).read_bytes();ps=pose(i)
  ob=load(i,b)
  a=materialize(ob,ps,model(i))
  for k,arr in zip(['vista','agua','gravaV','grava'],[base0,waters,ws,bottom]):
   if k in a and len(a[k]):arr.append(a[k])
 xx,zz=np.meshgrid(np.arange(1423,1434,.055),np.arange(1147.63,1162,.055));q=np.c_[xx.ravel(),zz.ravel()]
 centers=(1427.97+.54*fade((zz-1152)/5.7))
 pass0=abs(xx-centers)<.62
 hit=pass0&(zz<=1159.5)
 rec={}
 for label,up,down in [('visible',base0,ws),('contacto',waters,bottom)]:
  w=lamina(np.vstack(up),q);g=np.maximum(suelo1(q),lamina(np.vstack(down),q))
  depth=(w-g).reshape(xx.shape)
  under=hit&(depth<.01);print(label,np.sum(under),depth[hit].min(),q[under.ravel()][::100][:8].round(2))
  rec[label]=dict(ancho=1.24,muestras=int(hit.sum()),seco=int((hit&(depth<=.0)).sum()),minimo_m=depth[hit].min())
  for r in range(0,len(xx),22):
   print(round(float(zz[r,0]),2),''.join('~'if a>.14 else ':'if a>.0 else ' ' for a in depth[r,::4]))
 save(root/'estado.json',rec)
if __name__=='__main__':
 w=D/sys.argv[1]
 if not (w/'resultado.json').exists():run(w)
 bounds(w)
