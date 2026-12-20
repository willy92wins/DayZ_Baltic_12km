from nucleos import *
from emplazar import rotulo,campo
V={'M':(8620,9900,8834,10186),'B':(5540,8010,5850,8160),'U':(2890,8500,3172,8718),'P':(3120,8715,3228,8854)}
C={'reserva':'#9f4890','vivienda':'#913e2d','anexo':'#be7a4e','servicio':'#116568','negocio':'#2e3385','taller':'#625457','cerca':'#6e7469','verde':'#215b3b','calle':'#f1efdf','detalle':'#4c3730','carga':'#817c84','barca':'#2c78ab'}
R0={'pistas':1.68,'caminos':1.15,'tren':3.7,'carreteras':4.8,'llegadas':1.32,'orilla':1.5}
@lru_cache(4)
def red(loc):
 p,n,l=plano()
 box=sh.box(*STUDY[loc.replace('P','U')])
 def filtrado(ks):
  for j,i in ks:
   ll=sh.LineString(i)
   if not ll.intersects(box):continue
   yield j,ll.intersection(box)
 r={t:list(filtrado(enumerate(n[t])))for t in ('pistas','caminos','tren','carreteras')}
 r['llegadas']=list(filtrado((j,v['p'])for j,v in p['llegadas'].items()))
 r['orilla']=list(filtrado((j,[*v['plano'],v['agua'],v['fin']])for j,v in l['puntos'].items()))
 return r
@lru_cache(4)
def pasos(loc):
 # Los extremos de las pistas de Moskovski pasan ahora por el borde de la futura explanada.
 r=red(loc);out=defaultdict(list)
 zona=reservas()[0].huella.buffer(5)
 for t,ll in r.items():
  for j,line in ll:
   if loc=='M'and (t=='pistas'and j in (99,101,103)or t=='caminos'and j==87):
    line=line.difference(zona)
   if not line.is_empty:out[t].append((j,line))
 if loc=='M':out['caminos'].append(('estación',sh.LineString([[8749.6,10086.9],[8764.8,10102.4],[8770.7,10108.1]])))
 return out
@lru_cache(1)
def masks():
 return dict(np.load(D0/'protecciones.npz'))
def nodes(bounds,g=0):
 x,z,X,Z=bounds
 xx,zz=np.meshgrid(np.arange(int(np.floor((x-g)/6)),int(np.ceil((X+g)/6))+1),np.arange(int(np.floor((z-g)/6)),int(np.ceil((Z+g)/6))+1))
 return (2047-zz.ravel(),xx.ravel()),np.stack([xx.ravel(),zz.ravel()],-1)*6.
def toca(q,mask,extra=.0):
 ix,v=nodes(q.bounds,extra+4.3)
 if not np.any(mask[ix]):return False
 x,z=v[mask[ix]].T
 return bool(sh.intersects(q.buffer(extra)if extra else q,sh.box(x-3,z-3,x+3,z+3)).any())
def dibujo(j,pzs,esc=4.,v=None,pl=False,ref='plano',ejes=True):
 v=v or V[j]
 im,d,xy=campo(j,v,esc,pl)
 ix,vv=nodes(v)
 for x,z in vv[masks()['hum'][ix]]:
  d.rectangle(xy([[x-3,z+3],[x+3,z-3]]),outline='#847bb4',width=2)
 for t,ll in pasos(j).items():
  if t=='caminos':
   for _,line in ll:
    d.line(xy(sh.get_coordinates(line)),fill='#c06900',width=1)
 for o in pzs:
  if o.loc!=j:continue
  r=sh.get_coordinates(o.huella);k=o.uso
  if len(r)>2:d.polygon(xy(r),fill=C[k],outline='#2b2826',width=1)
  if ejes:
   for p,n in o.puertas:
    d.line(xy([p-n*1.6,p+n*.6]),width=max(2,int(esc*.55)),fill='#11bfb6')
   if k=='verde':d.ellipse(xy([[o.x-o.radio,o.z+o.radio],[o.x+o.radio,o.z-o.radio]]),outline='#478c57')
   if o.permanente and sum([o.w,o.l])>7.:rotulo(d,xy(o.p),ref_publica(o),11 if esc<5 else 13)
 im.save(TMP/(ref+j+'.png'))
def analisis(pzs,full=False,refs=None):
 mm=masks()
 for i,q in enumerate(pzs):
  if refs and q.ref not in refs:continue
  r=q.huella
  if q.uso=='calle':continue
  h=suelo(sh.get_coordinates(r))
  warn=[]
  if toca(r,mm['hum']):warn.append('humedal')
  if h.min()<1.45:warn.append('bajo')
  for t,ll in pasos(q.loc).items():
   ds=[(r.distance(g),j)for j,g in ll if not g.is_empty]
   if ds:
    v,j=min(ds,key=lambda r:r[0])
    if v<R0[t]+(.85 if q.permanente else .0):warn.append('%s%s %.1f'%(t,j,v))
  for j,b in enumerate(pzs):
   if b.loc!=q.loc or b==q or b.uso=='calle' or norm(q.p-b.p)>50:continue
   if i<j and r.distance(b.huella)<(.08 if q.serie==b.serie and q.serie else .68):
    warn.append('choque '+b.ref+' %.1f'%r.intersection(b.huella).area)
   if any(sh.intersects(r,x)for x in b.pasillos):warn.append('puerta '+b.ref)
  if warn or full:print(q.ref,q.k,round(float(h.min()),2),round(float(h.max()),2),', '.join(warn))
if __name__=='__main__':
 p=edificios();analisis(p)
 for j,esc in zip('MBUP',[4,3.8,4,5]):dibujo(j,p,esc)
