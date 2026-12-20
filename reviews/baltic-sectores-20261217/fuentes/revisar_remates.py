from testeros import *
def obras_viales():
 r=read(V/'mundo04/modelos.json')
 assert len(r)==1205
 return {p['name']+'.p3d':p for p in r}
def vial_fuente(n,row):
 ruta0=world+'/via/'+n
 for lot in ['lot03','lot04','lot02']:
  fd=V/lot/'project'/ruta0
  if fd.is_file()and sha(fd)==row['sha']:return fd
 raise LookupError(n)
def lados_via(l,fn):
 # El borde de la plataforma, el pie de la pendiente y el apoyo subterráneo.
 k=defaultdict(list);lower={};tr=[]
 for f in l.faces:
  if len(f.vertices)!=3 or f.texture not in (ff.GRAVEL,ff.CON):continue
  p=vertex(l,f)
  for a,b in pairwise([*p,p[0]]):
   u,d=(a,b)if a[1]>b[1]else(b,a)
   xz=leng((a-b)[::2]);dh=u[1]-d[1]
   if abs(xz-.88)>.001 and abs(xz-.85)>.001:continue
   if f.texture==ff.GRAVEL and (abs(dh-.44)<.001 or abs(dh-.4)<.001):
    k[tuple(u)].append([u,d,1 if a[1]>b[1]else -1])
   if f.texture==ff.CON:
    lower[tuple(u)]=d
 out=[]
 for p,y in k.items():
  if len(y)==2:continue
  assert len(y)==1,(fn,y)
  high,ankle,sign=y[0]
  bot=lower.get(tuple(ankle))
  assert bot is not None and leng((bot-high)[::2])<.001,(fn,high,ankle,bot)
  out.append((high,ankle,bot,sign))
 return out
def encontrar():
 allr=obras_viales();tabla0={}
 falta={};bad={};abierto={}
 for j,(n,p)in enumerate(allr.items()):
  ruta0=world+'/via/'+n
  hx=code(recurso(ruta0))
  if hx!=p['odol']:bad[n]=hx
  try:file=vial_fuente(n,p)
  except LookupError:falta[n]=p['sha'];continue
  model=ff.py.P3D(io.BytesIO(file.read_bytes()))
  assert len(model.lods)==4
  desc=lados_via(model.lods[0],n)
  tabla0[n]=dict(num=len(desc),mlod=file,base=p['sha'],actual=hx,cerrados=[],bordes=[dict(p=np.array([hi,lo,bt])+p['origin'],orientacion=s)for hi,lo,bt,s in desc])
  if j%300==0:print(j,len(desc),flush=True)
 f0=D/'extremos_viales.json'
 print('modelos',len(tabla0),'distintos',len(bad),'sin fuente en lote',len(falta),flush=True)
 save(f0,dict(modelos=tabla0,no_original=bad,sin_original=falta))
def clasificar():
 d=read(D/'extremos_viales.json')
 elems=[dict(nombre=n,indice=i,**q)for n,v in d['modelos'].items()for i,q in enumerate(v['bordes'])]
 print('cambios',list(d['no_original'])[:10],list(d['sin_original'])[:12])
 p=np.array([v['p']for v in elems]);s=np.array([v['orientacion']for v in elems])
 print('perfiles',len(p))
 a,b=p[:,0],p[:,1];tipo=np.array([v['nombre'].split('_')[0]for v in elems])
 arb=cKDTree(a);u=suelo(a[:,::2],np.load(C/'hv.npy'))
 diff=a[:,1]-u
 dist,nb=arb.query(a,k=2)
 out=[];unicos=Counter();anti=Counter()
 for i,ls0 in enumerate(arb.query_ball_point(a,.002)):
  sides=[j for j in ls0 if s[j]!=s[i]]
  if any(leng(b[i]-b[j])<.002 for j in sides):continue
  maxgap=diff[i]
  key=tipo[i]+'-sin'if not sides else tipo[i]+'-junta'
  if sides:
   j=min(sides,key=lambda j:leng(b[i]-b[j]))
   gap=leng(b[i]-b[j]);ang=cruza((b[i]-a[i])[::2],(b[j]-a[j])[::2])*s[i]
  else:j=-1;gap=0;ang=0
  unicos[key]+=1
  if maxgap>.05:anti[key]+=1
  out.append(dict(i=i,j=j,gap_m=gap,area=ang,clave=key,libre=maxgap,nombre=elems[i]['nombre'],borde=elems[i]['indice'],p=a[i]))
 print(unicos,'expuestos',anti,flush=True)
 for k in sorted(unicos):
  v=[t for t in out if t['clave']==k]
  print(k,len(v),'cota',np.round(np.percentile([t['libre']for t in v],[5,50,95]),2),'angulos',np.round(np.percentile([t['area']for t in v],[5,50,95]),2),flush=True)
 print('mayores',[(v['nombre'],v['p'].round(1).tolist(),round(v['libre'],2),v['clave'])for v in sorted(out,key=lambda u:-u['libre'])[:4]])
 save(D/'extremos_pendientes.json',dict(unicos=unicos,expuestos=anti,pendiente=out))
if __name__=='__main__':
 if not(D/'extremos_viales.json').exists():encontrar()
 clasificar()
