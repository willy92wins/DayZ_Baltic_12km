"""Ahorro en la primera distancia sin recortar siluetas ni la colisión del edificio."""
from fabrica import *
def lunas(m):
 # Dos vidrios de un mismo vano comparten posición, normal y proyección UV.
 # La carpintería y cada hueco roto permanecen independientes del dibujo opaco.
 vidrios=collections.defaultdict(list);resto=[]
 for gr,k,p,u in m.faces:
  if k!='vidrio' or len(p)!=4:
   resto.append((gr,k,p,u));continue
  t=normal(p);i=np.argmax(abs(t));j=1-i
  if i not in (0,1)or abs(t[i])<.99999 or len(set(p[:,2].round(6)))!=2 or len(set(p[:,j].round(6)))!=2:
   resto.append((gr,k,p,u));continue
  assert abs(u-uvlocal(k,p,t)).max()<1e-6
  vidrios[gr,i,round(p[0,i],7),round(t[i])].append((p[:,j].min(),p[:,j].max(),p[:,2].min(),p[:,2].max()))
 m.faces=resto
 for (gr,i,c,s),rects in vidrios.items():
  m.group=gr
  ar=sum((b-a)*(d-h)for a,b,h,d in rects)
  for _ in range(2):
   for largo in [True,False]:
    out=[]
    for a,b,h,d in sorted(rects,key=(lambda r:(r[2],r[3],r[0])) if largo else (lambda r:(r[0],r[1],r[2]))):
     if out:
      x,X,z,H=out[-1]
      if largo and h==z and H==d and abs(a-X)<1.e-7:
       out[-1]=(x,b,z,H);continue
      if not largo and x==a and b==X and abs(h-H)<1.e-7:
       out[-1]=(a,b,z,d);continue
     out.append((a,b,h,d))
    rects=out
  assert abs(sum((b-a)*(d-h)for a,b,h,d in out)-ar)<1.e-6
  for a,b,h,d in out:
   q=coords([[a,c,h],[b,c,h],[b,c,d],[a,c,d]])
   m.face(q if i else q[:,[1,0,2]],'vidrio',(V if i else U)*s)
 return m
def sin_traseras(m,nota=False):
 # Todas las ventanas de la crujía cerrada están macizadas a 220 mm.
 # Tras las contraventanas no hay ni aberturas ni suelo jugable.
 caras=[];retiros=collections.Counter()
 for g,k,p,u in m.faces:
  a,b,h=p.mean(0)
  if g.startswith('Equipajes ·')and 'tejado'not in g:
   if k=='vestibulo' or (k=='marfil' and h<4.2 and p[:,0].max()<18.275 and p[:,1].min()>-5.643 and p[:,1].max()<6.276):
    retiros['cámara cerrada']+=1;continue
  if k=='boveda' or (k=='vestibulo' and p[:,2].min()>8.85):
   retiros['forjado']+=1;continue
  # Cierres empotrados en el mismo plano de la solera. Se conserva la cara de paso.
  if g in ('Nave · cornisas e impostas','Taquillas · reja y mostrador') and p[:,2].max()<=.075001 and normal(p)[2]<-.99999:
   retiros['tapas bajo el terrazo']+=1;continue
  if h<.072 and p[:,2].max()<.0721 and a>-18 and b>-5.51 and b<6.14:
   retiros['bajo pavimento']+=1;continue
  if g in ('Nave · andén','Nave · norte') and k=='pino' and p[:,2].min()>5.247 and len(p)==4:
   delta=np.ptp(p,axis=0);n=normal(p)
   # Testas alojadas en el cabio inferior y la luneta. El arco conserva sus dos
   # frentes y el canto interior contra el vidrio. No se toca el cristal roto.
   centro=round(a/3.88)*3.88
   if delta[1]>.10 and abs(n[1])<.001 and 6.28<abs(b)<6.402:
    radio=np.hypot(p[:,0]-centro,p[:,2]-5.248)
    if np.max(abs(radio-1.427))<.0002:
     retiros['luneta dentro de muro']+=1;continue
   if delta[0]<=.05 and delta[2]<.00001 and delta[1]>.055 and delta[1]<.088 and 6.26<abs(b)<6.39:
    retiros['testa luneta']+=1;continue
  caras.append((g,k,p,u))
 m.faces=caras
 if nota:print('cerrado',retiros)
 return m
def interiores_ocultos(m,nota=False):
 # El filtro de juntas de fábrica resuelve rectángulos coplanares. Aquí se retiran
 # también tapas oblicuas envueltas por completo en otro prisma convexo opaco.
 v=collections.defaultdict(list);caras=[]
 for p,fs in m.macizos:
  n=coords([normal(p[ids])for ids in fs])
  h=np.sum(n*coords([p[ids[0]]for ids in fs]),axis=1)
  if np.max(p@n.T-h)>1e-6:continue
  v[len(fs)].append((p.min(0),p.max(0),n,h))
 cajas=[]
 for lst in v.values():
  a,b,n,h=map(coords,zip(*lst))
  cajas.append((a,b,n,h))
 retiros=collections.Counter()
 for g,k,p,u in m.faces:
  if k in ('vidrio','calado') or g.startswith(('Torre ·','Minutero sur ·')):
   caras.append((g,k,p,u));continue
  q=p+normal(p)*.000016
  mn=q.min(0);mx=q.max(0)
  descartar=False
  for a,b,n,h in cajas:
   ids=np.flatnonzero((a[:,0]<=mn[0]+1e-6)&(b[:,0]>=mx[0]-1e-6)&(a[:,1]<=mn[1]+1e-6)&(b[:,1]>=mx[1]-1e-6)&(a[:,2]<=mn[2]+1e-6)&(b[:,2]>=mx[2]-1e-6))
   if len(ids)and np.min(np.max(n[ids]@q.T-h[ids,:,None],axis=(1,2)))<.000001:
    descartar=True;break
  if descartar:retiros[g]+=1
  else:caras.append((g,k,p,u))
 if nota:print('prismas',sum(retiros.values()),retiros.most_common(9))
 m.faces=caras
 return m
