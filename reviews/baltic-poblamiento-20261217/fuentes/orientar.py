from copas import *
def limites(loc,li):
 carriles=[l.buffer(r+.10) for n,l,r in bandas(loc)]
 for v in li:
  if v.loc!=loc:continue
  if v.permanente:carriles.extend(v.pasillos);carriles.extend(bancos(v))
 return sh.STRtree(carriles),sh.STRtree([q.huella for q in li if q.loc==loc and q.permanente])
@lru_cache(None)
def crudo(k):
 return vertices(geometria(k).lods[0],cat()[k]['centro'])
def cabe(v,h,proteger):
 # Proyectar solo hasta las alturas de paso para las ramas y hasta los aleros para los edificios.
 p=crudo(v.k)*v.escala
 uv=xz(p)@v.es+v.p
 y=p[:,1]+coords(h,v.p)-.034-coords(h,uv)
 if len(proteger[0].query(cortar(uv,y,triangulos(v.k),3.48),predicate='intersects')):return False
 if len(proteger[1].query(cortar(uv,y,triangulos(v.k),6.2),predicate='intersects')):return False
 return True
def ajustar(o,m,h,proteger):
 # Barrido del giro antes de mudar un pie. Al cambiar de sitio se penaliza cruzar la linde.
 def girar(p,a,esc):
  return replace(o,x=float(p[0]),z=float(p[1]),a=float((o.a+a)%360),escala=esc)
 centro=sh.Point(o.p)
 if cabe(o,h,proteger):return o
 for a in range(15,181,15):
  for t in (a,-a):
   q=girar(o.p,t,o.escala)
   if cabe(q,h,proteger):return q
 # Probar desplazamientos de medio metro y dos escalas sin cambiar de especie.
 rng=np.random.default_rng(133+sum((ord(c)+ij)**2 for ij,c in enumerate(o.ref)))
 ang=np.pi*2*rng.random()
 acera=sh.STRtree([q.huella for q in m.vecinos(o,11)if q.uso=='cerca'])
 for d0,d,n in [(0.,1.4,88),(1.,2.8,154),(2.,4.7,196),(4.,8.,264),(7.,13.,432),(11.,19.,608)]:
  t=np.arange(n)*2.39996323+ang
  p=o.p+np.stack([np.cos(t),np.sin(t)],1)*np.sqrt(np.linspace(d0*d0+.08,d*d,n))[:,None]
  scale=np.array([1.,.945,max(.81,.784/o.escala)]).clip(0,1.0)*o.escala
  r=scale[rng.choice([0,1,2],n,p=[.56,.26,.18])]
  coste=norm(p-o.p)+1.55*(1.-r/o.escala)
  if len(acera):
   i=acera.query(sh.linestrings(np.stack([np.broadcast_to(o.p,(n,2)),p],1)),predicate='intersects')[0]
   coste[np.unique(i)]+=2.3
  # Cada giro se evalúa sobre las alturas definitivas del tramo.
  for i in np.argsort(coste):
   if coste[i]>d+.65 and d<4.:continue
   v=girar(p[i],0.,r[i])
   if m.rechazo(v,mar=.65):continue
   for a in (0.,127.,-105.,67.,-50.,181.,-152.,99.):
    q=girar(p[i],a,r[i])
    if cabe(q,h,proteger):return q
 return None
def corregir_plantas(nueva):
 h,g=firme()
 m=ordenar([q for q in nueva if q.uso!='verde'])
 zona={loc:limites(loc,nueva)for loc in 'MBUP'}
 segunda=[]
 for q in nueva:
  if q.uso!='verde':continue
  if cabe(q,h,zona[q.loc]):m.insertar(q)
  else:segunda.append(q)
 print('ajustar',len(segunda),flush=True)
 sin=[]
 for o in sorted(segunda,key=lambda o:-o.radio):
  q=ajustar(o,m,h,zona[o.loc])
  if q is None:
   sin.append(o.ref);m.insertar(o);print('incidencia',o.ref,flush=True)
   continue
  m.insertar(q);print(q.ref,'despl.',round(norm(o.p-q.p),1),q.p.round(2),'giro',round(q.a-o.a,1),'esc',round(q.escala/o.escala,2),flush=True)
 assert not sin,sin
 return [m[o.ref]for o in nueva]
if __name__=='__main__':
 lista=corregir_plantas(cambios())
 (D0/'cdos.json').write_bytes(enc([asdict(q) for q in lista]))
