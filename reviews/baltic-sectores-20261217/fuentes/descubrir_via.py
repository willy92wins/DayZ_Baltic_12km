from revisar_remates import *
reg=obras_viales();antes=read(D/'extremos_viales.json')
@lru_cache(140)
def actuante(n):
 p=antes['modelos'][n];ruta=world+'/via/'+n
 if n not in antes['no_original']:
  a=Path(p['mlod']).read_bytes()
  assert code(a)==p['base']==reg[n]['sha']
 else:
  with zipfile.ZipFile(M/'edicion'/A['archivo_edicion'])as f:
   a=f.read('mlod/'+ruta)
   assert code(f.read('odol/'+ruta))==p['actual']
 assert p['actual']==code(recurso(ruta))
 return a
def dobles(l,n):
 # En las travesías ferroviarias la pendiente de grava se compone de dos tramos. Buscar bordes externos sin asumir que tienen una sola cara.
 grp={};allseg=Counter();viejo=r'dz\structures_bliss\data\concrete\concrete_old_co.paa'
 for face in l.faces:
  if len(face.vertices)!=3 or face.texture not in (ff.GRAVEL,viejo):continue
  t=vertex(l,face)
  for a,b in pairwise([*t,t[0]]):
   key=tuple(sorted([tuple(a),tuple(b)]))
   allseg[key]+=1;grp[key]=face.texture,a,b
 exterior=[v for k,v in grp.items()if allseg[k]==1]
 out=[]
 for tex,a,b in exterior:
  if tex!=viejo or abs(a[1]-b[1])<.038 or leng((a-b)[::2])<.79:continue
  upper,bot=(a,b)if a[1]>b[1]else (b,a)
  def buscar(q):
   return [(c,d,1)if np.array_equal(q,d)else (d,c,-1)for s,c,d in exterior if s==ff.GRAVEL and (np.array_equal(q,c)and d[1]>c[1]+.05 or np.array_equal(q,d)and c[1]>d[1]+.05)]
  z=buscar(upper)
  if not z:continue
  (m,_,sig),=z
  (u,_,s),=buscar(m)
  assert s==sig and np.max(np.abs((u-bot)[::2]))<.001
  out.append([u,upper,bot,s])
 return out
def actual():
 # Comprobar el contorno efectivo de las cincuenta piezas que ya se retocaron en las entregas previas.
 out=[]
 for n,p in antes['modelos'].items():
  origin=np.array(reg[n]['origin'])
  if n in antes['no_original']:
   a=actuante(n);f=ff.py.P3D(io.BytesIO(a));edges=dobles(f.lods[0],n)
   assert len(edges)==p['num'],(n,len(edges),p['num'])
   table=[dict(p=np.array([hi,lo,bt])+origin,orientacion=s)for hi,lo,bt,s in edges]
  else:table=p['bordes']
  for i,q in enumerate(table):out.append(dict(nombre=n,indice=i,p=np.asarray(q['p']),orientacion=q['orientacion']))
 a,b,t=np.array([q['p']for q in out]).transpose(1,0,2)
 deg=[];arb=cKDTree(a)
 for i,ls0 in enumerate(arb.query_ball_point(a,.002)):
  sides=[j for j in ls0 if out[j]['orientacion']!=out[i]['orientacion']]
  if any(leng(b[i]-b[j])<.002 for j in sides):continue
  deg.append(out[i])
 print('perfiles',len(deg),'en piezas revisadas',set(q['nombre']for q in deg)&set(antes['no_original']),flush=True)
 return deg
def resumen():
 arr=actual()
 a,b,t=np.array([q['p']for q in arr]).transpose(1,0,2)
 sg=np.array([q['orientacion']for q in arr])
 ax=unit((b-a)[:,::2]);outside=np.stack([ax[:,1],-ax[:,0]],1)*sg[:,None]
 pk=cKDTree(a);dt,nb=pk.query(a,k=2)
 hi=np.load(C/'hv.npy')
 web=Plano(fisico())
 r=[];cats=defaultdict(list);m=[]
 for i,row in enumerate(arr):
  n=row['nombre'];p=reg[n]
  x=a[i,::2];d=outside[i];w=ax[i];cota=a[i,1]
  pos=np.vstack([x+w[None]*np.linspace(-2.,.84,72)[:,None]+d[None]*delta for delta in [.03,.14,.58]])
  suelo0=suelo(pos,hi).reshape(3,-1)
  pav=web.top(pos).reshape(3,-1)
  j=nb[i,1];sig=nb[i,0]
  assert sig==i
  # Dentro de la continuidad del carril sí se puede mirar lateralmente bajo su cara visible, pero se comprueba por separado.
  offset=0
  if dt[i,1]<1.5:
   other=arr[j]['nombre'];assert (other[:3],n[:3])in [('jct','cal'),('cal','jct')]
   ty='boca-'+n[:3]
   if n.startswith('cal'):
    offset=(a[i,::2]-a[j,::2])@w
    assert abs(offset-dt[i,1])<.0001 and abs(a[i,1]-a[j,1])<.0001 and sg[i]!=sg[j]
    m.append([offset,cruza(ax[i],ax[j])*sg[i],ax[i]@ax[j],abs(d@(a[i,::2]-a[j,::2]))])
  else:
   # Dos labios enfrentados de cada punta. Si son internos a la pieza, el material cambia de terraplén a acero.
   assert n.startswith('cal')
   e=next((k for k in range(len(arr))if k!=i and arr[k]['nombre']==n and abs((a[k,::2]-x)@d)<.03 and sg[i]!=sg[k]and np.linalg.norm(a[k,::2]-x)<16),None)
   assert e is not None,(n,i,j)
   offset=np.linalg.norm(a[e,::2]-x)*.5
   ty='borde'
   if e is not None and not np.all(abs(pav[0,:20]-cota)<.12):ty='abierto'
  cmp=cota-suelo0
  ag=.88 if n.startswith('cal')else .85
  w1=np.linspace(-2.,.84,72)
  dif=cmp[0]-(np.maximum(w1,0)/ag*(.44 if ag==.88 else .4))
  ind=(w1>=0)&(dif>.02)
  free=float(dif[ind].max(initial=0))
  bo=np.min((pav[0]-cota)[:20]);eco=np.mean(np.abs(pav[0,:20]-cota)<.12)
  row.update(otros=int(j),tipo=ty,ancho=offset,libre=free,altura=max(0.,float(cmp[0,50])),pisable=eco,ala=(np.sum(ind)*.04),fuera=d)
  cats[ty].append(row)
 for k,q in sorted(cats.items()):
  print(k,len(q),np.round(np.percentile([[u['libre'],u['altura'],u['ala'],u['pisable']]for u in q],[0,50,95,100],axis=0),3))
 print(np.round(np.percentile(m,[0,50,95,100],axis=0),5))
 print('abiertos',[(q['nombre'],q['pisable'],round(q['altura'],3))for q in cats['abierto'][:12]],flush=True)
 save(D/'extremos_actuales.json',arr)
if __name__=='__main__':resumen()
