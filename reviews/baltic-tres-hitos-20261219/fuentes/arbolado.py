"""Recolocar, sin eliminar, la vegetación y la madera. El pie del tronco difiere del centro del ODOL."""
from senderos import *
@lru_cache(1)
def humedad():
 with np.load(REG.parents[1]/'datos/protecciones.npz')as d:
  agua=d['zonasv_agua']|d['litoral_wet']|d['situacion_agua']|d['situacion_navegable']
  prote=d['situacion_apoyos']|d['situacion_reserva']|d['zonasv_orillas']|d['zonasv_respeto']
  return agua.astype('B')+d['hum'].astype('B')*2+prote.astype('B')*4
def terreno(q):
 j,i=np.round(np.array(q).T/6).astype(int);return humedad()[2047-i,j]
def trasladar(q,p,ter):
 v=q['m'].copy();u=pie(q)
 v[9::2]+=p-u[:2]
 v[10]+=coords(ter,p)-rasante(u[:2])
 t=origin(q,v)
 assert np.all(t['m'][:9]==q['m'][:9]) and np.linalg.norm(pie(t)[:2]-p)<.0008
 return t
def radio(o):
 p=pie(o)
 return float(np.linalg.norm(sh.get_coordinates(o['vis'])-p[:2],axis=1).max())
def huecos(k,v):
 # Las fachadas y frentes de maniobra conservan su propio espacio de lectura.
 partes=[g.buffer(w+.14)for w,g in rutas(k).values()]
 if k=='B01':
  partes.extend([sh.Polygon([(5709.5,8112),(5727,8113),(5724,8122.5),(5710,8122)]),sh.LineString([(5704.5,8114.85),(5705.,8117.85),(5709.,8117.6)]).buffer(.8)])
 elif k=='U01':
  partes.extend([sh.LineString([(3035,8609.8),(3029,8626.)]).buffer(3.35),sh.LineString([(3019,8602),(3013.8,8610)]).buffer(1.14),
   sh.LineString([(3009.5,8605.9),(3006.,8614.)]).buffer(1.84),sh.LineString([(3002.3,8599.45),(2998.2,8605.2)]).buffer(1.52)])
 else:partes.extend([patio().buffer(.52),sh.box(3146.,8793.,3166.4,8827.)])
 return sh.union_all(partes)
def elige(k,v,ter):
 o=v[k]
 centro0=sh.Point(o['m'][9::2])
 estructuras=[u['vis'] for s,u in v.items()if u['tipo'] not in TIPOS and s!=k]
 est=sh.union_all(estructuras)
 sitios=sh.union_all([v[s]['vis']for s in dest(k)])if dest(k)else sh.Polygon()
 via=sh.union_all([u['vis']for u in v.values()if u['tipo']in ('calle','tren','agua')])
 pievia=huecos(k,v)
 selec={};ant={};taller={}
 for s,u in v.items():
  if u['tipo']not in TIPOS:continue
  p=pie(u)
  ant[s]=p[:2]
  # Mantener tronco y follaje fuera de fachadas, y vegetación baja fuera de los senderos.
  razones=[]
  if u['vis'].distance(o['vis'])<.32 or u['geo'].distance(o['vis'])<.58:razones.append('fachada')
  if u['geo'].distance(pievia)<.16 or (u['tipo']!='arbol' and u['vis'].intersects(pievia)):razones.append('paso')
  if u['geo'].distance(sitios)<.28 or (u['tipo']!='arbol' and u['vis'].distance(sitios)<.1):razones.append('mueble')
  if razones:selec[s]=razones
  elif abs(coords(ter,p[:2])-rasante(p[:2]))>.001:taller[s]=trasladar(u,p[:2],ter)
 cambios={**taller}
 cosas={s:v[s]for s in ant if s not in selec}
 # Filtrar por la clase de suelo. Los ejemplares desplazados no cruzan a otra orilla.
 no=sh.union_all([via.buffer(.72),pievia,est.buffer(.31),o['vis'].buffer(.7)])
 for s in sorted(selec,key=lambda z:(v[z]['tipo']!='arbol',-radio(v[z]),z)):
  u=v[s];ori=ant[s];vis=u['vis'];geo=u['geo']
  altura=terreno(ori);rad=radio(u)
  fuste=u['tipo']=='arbol';madera=u['tipo']=='leña'
  arboles=sh.STRtree([x['geo']for x in cosas.values()])
  centros=np.array([pie(x)[:2]for x in cosas.values()])
  kd=cKDTree(centros)
  nuevo=None
  for mi,ma,n in [(1.4,10.,82),(8.,20.,171),(16.,36.,354),(28.,57.,640),(51.,84.,1120),(78.,111.,1301)]:
   t=np.arange(n)*2.39996323+(u['id']*.65197)%(2*np.pi)
   d=np.sqrt(np.linspace(mi*mi,ma*ma,n))
   pt=ori+np.stack([np.cos(t),np.sin(t)],1)*d[:,None]
   pts=pt[(np.max(abs(pt-centro(k)),axis=1)<103)&(terreno(pt)==altura)&(coords(ter,pt)> (1.72 if altura==0 else .97))]
   if not len(pts):continue
   ne,k0=kd.query(pts)
   pts=pts[(ne> (1.85 if fuste else .98))&(~sh.dwithin(no,sh.points(pts),.38))]
   if not len(pts):continue
   # Un cambio de cota o un terreno quebrado penaliza, con más peso en leña y coníferas caídas.
   ext=sh.get_coordinates(vis)[::2]-ori
   hz=coords(ter,pts[:,None,:]+ext[None,:,:])
   ine=np.ptp(hz,axis=1)
   rango=np.linalg.norm(pts-ori,axis=1)
   ne,_=kd.query(pts)
   puntuacion=rango+np.abs(coords(ter,pts)-rasante(ori))*2.2+ine*(9 if madera else 2.4)-np.minimum(ne,4.)*1.1
   for j in np.argsort(puntuacion):
    p=pts[j]
    if madera and ine[j]>.45:continue
    desp=p-ori;g=translate(geo,*desp);a=translate(vis,*desp)
    if a.distance(o['vis'])<.63 or g.distance(no)<.25:continue
    if a.distance(via)<.50 or a.distance(est)<.27 or a.distance(pievia)<.16:continue
    if arboles.query(g,predicate='dwithin',distance=.48 if fuste else .21).size:continue
    nuevo=trasladar(u,p,ter)
    assert terreno(pie(nuevo)[:2])==altura
    break
   if nuevo is not None:break
  if nuevo is None:raise ValueError((k,s,altura,rad,ori,'sin encaje'))
  cosas[s]=cambios[s]=nuevo
 final={**v,**cambios}
 print(k,len(selec),'traslados',len(taller),'en altura',flush=True)
 return final,selec
def cambios(k,final,razones):
 res=[]
 for s,o in final.items():
  if s==k:continue
  u=calles(k)[s]
  if np.array_equal(u['m'],o['m']):continue
  a,b=pie(u),pie(o)
  assert u['id']==o['id'] and u['path']==o['path']
  res.append(dict(ref=s,id=o['id'],path=o['path'],uso=o['tipo'],antes=u['m'],matrix=o['m'],pie0=a,pie1=b,sector=k,distancia=np.linalg.norm(b[:2]-a[:2]),ajuste=b[2]-a[2],motivo=razones.get(s,['mobiliario'] if s in dest(k)else ['rasante'])))
 return sorted(res,key=lambda r:r['id'])
def preparar(path):
 ter=suelo().copy();all_mov=[];fichas={}
 for k in IDS:
  m=ubicar(k);t,inf,stats=rasar(k,m,True)
  idx=suelo()!=t;assert np.array_equal(ter[idx],suelo()[idx]);ter[idx]=t[idx]
  v=disponer(k,t)
  final,motivos=elige(k,v,t)
  mov=cambios(k,final,motivos);all_mov.extend(mov)
  print('máxima distancia',round(max(q['distancia']for q in mov),2),flush=True)
  fichas[k]=dict(matrix=m,id=NEW[k],modelo=MODELOS[k],clase=CLASE[k],terreno=stats,muebles=sorted(dest(k)),ubicacion=BASES[k],itinerarios={s:dict(xz=sh.get_coordinates(l),radio=w)for s,(w,l)in rutas(k).items()})
  planta(k,path/(k+'.png'),final,t,tam=45,delta=(0,4)if k!='U01'else (0,0))
 assert len({q['id']for q in all_mov})==len(all_mov)
 i,j=np.where(ter!=suelo())
 assert not fijo()[i,j].any() and len(i)==sum(q['terreno']['nodos']for q in fichas.values())
 save(path/'nodos.json',[dict(i=y,j=x,este=x*6,norte=(2047-y)*6,antes=suelo()[y,x],ahora=ter[y,x])for y,x in zip(i,j)])
 save(path/'cambios.json',all_mov);save(path/'lugares.json',fichas)
 with io.BytesIO()as f:np.save(f,ter,allow_pickle=False);put(path/'altura.npy',f.getvalue())
 save(path/'firma.json',dict(entrada=MAP,sha256=code(ter.tobytes()),antes=OLD['terreno']['alturas'],registros=len(all_mov),suelo=sha(path/'nodos.json'),traslados=sha(path/'cambios.json'),altas=sha(path/'lugares.json')))
 print('Final',len(i),'nodos',len(all_mov),'registros')
if __name__=='__main__':preparar(Z/sys.argv[1])
