"""Comprobación de envolventes de los ODOL de vegetación y protección de caminos y de aparatos de vía."""
from barrio20 import *
from scipy.spatial import ConvexHull
from shapely.affinity import translate
@lru_cache(1)
def humedad():
 with np.load(Path("E:/codex-tmp/baltic-poblamiento-1712/taller/datos/protecciones.npz"))as d:
  agua=d['zonasv_agua']|d['litoral_wet']|d['situacion_agua']|d['situacion_navegable']
  prote=d['situacion_apoyos']|d['situacion_reserva']|d['zonasv_orillas']|d['zonasv_respeto']
  return agua.astype('B')+d['hum'].astype('B')*2+prote.astype('B')*4
def terreno(q):
 j,i=np.round(np.array(q).T/6).astype(int);return humedad()[2047-i,j]
@lru_cache(None)
def vert(i):
 s=forma(N[i]);assert s.sha==GR[i]['sha']
 a=[]
 for u in 'VG':
  v=s.v.get(u,[])
  if len(v)>40:v=v[ConvexHull(v,qhull_options='QJ').vertices]
  a.append(v)
 return a
def ocupar(r):
 i=r['model'];m=r['matrix'].astype(float);en=raiz(r);p=en[::2];a,b=vert(i)
 def huella(v):
  if len(v)<3:return sh.Point(p).buffer(max(.15,GR[i]['radio']))
  q=(v@m[:9].reshape(3,3))[:,::2]+p
  return sh.convex_hull(sh.multipoints(q)).simplify(.019)
 return dict(id=int(r['ids']),modelo=i,raiz=en,p=p,antes=m,tipo=GR[i]['tipo'],vista=huella(a),geo=huella(b),copa=float(GR[i]['copa']*np.linalg.norm(m[:3])))
def reservas(k,t):
 ls=[l for l in SIT.values()if l.reg==k]
 ed=[];cerca=[];paso=[]
 for s in ls:
  cerca.append(area_despejada(s))
  for lin,e in senderos(s):paso.append(lin.buffer(max(1.11,e*.816)))
  if s==K:
   ed.extend([s.rect([-16.15,-24.12,2.78,-10.84]),s.rect([-3.44,-9.,3.44,9.]),s.rect([-9.,9.85,9.,17.54])])
   cerca.extend([s.rect([-30.21,-.37,30.21,6.51]),s.rect([-13.,-11.25,12.5,.117])])
  if s==M:ed.extend([s.rect([-18.65,-7.96,18.48,7.53]),s.rect([.35,6.86,18.18,11.31])])
  if s==A:
   ed.append(s.rect([-8.63,-7.4,8.63,3.98]))
   cerca.extend([s.rect([-12.08,.45,-8.56,2.39]),s.rect([-14.82,-7.41,14.93,-3.96])])
  if s==S:ed.append(s.rect([-5.27,-6.27,5.27,7.33]))
  if s==G:ed.append(s.rect([-4.,-5.,4.18,4.92]))
  if s==V:cerca.extend([s.rect([-4.78,-5.64,-1.59,-4.06]),s.rect([-10.19,6.11,-5.68,7.7])])
  if s==K:cerca.append(s.rect([-14.65,17.1,14.61,25.22]))
  if s==M:cerca.append(s.rect([-17.1,13.61,-11.72,15.75]))
  if s==G:cerca.append(s.rect([4.99,1.,9.51,4.24]))
 for q in t:
  s=SIT[q['zona']]
  if s.reg!=k or q['uso']in ('entorno','interior'):continue
  if q['uso']=='ribera':
   cerca.append(sh.Point(np.array(q['origen'])[::2]).buffer(1.32 if q['nombre']in ('KPR_Sauce','KPR_Abedul')else .45))
   continue
  if q['nombre']=='Land_KPRibera_Accesos':continue
  poll=planta(q)
  if q['uso']in ('baño','casa')or q['nombre'].startswith(('Land_Castle_','power_transformer')):ed.append(poll)
  cerca.append(poll.buffer(.32))
  if q['uso']=='ambiente'and ('lamp_'in q['nombre']or 'rail_signals'in q['nombre']):ed.append(poll.buffer(.45))
 # También reservar el enlace al pueblo por el lado de la plaza de secado.
 if k=='G':
  paso.append(G.camino([[-24.32,-8.69],[-32,-5.96],[-47,-1.3],[-59.,1.61],[-73.2,8.3],[-89.,17.45],[-98.,25.34]]).buffer(1.13))
 if k=='K':
  bosque=[A.w([3.72,34.57]),[4689.,8860.7],[4708.29,8856.51],[4723.36,8853.8],[4741.,8861.11],[4754.,8864.8],[4776.,8863.86],[4789.,8861.07],[4807.48,8855.67],[4824.,8853.32],[4835.7,8852.81],[4841.08,8852.23],[4847.7,8851.6],[4859.3,8850.51]]
  paso.append(sh.LineString(bosque).buffer(1.11))
 extras=sh.union_all([g for g in [sh.union_all(ed),sh.union_all(cerca),sh.union_all(paso)]])
 net=[]
 for n,g in trozos(k,397 if k=='K'else 198).items():
  if g.is_empty:continue
  b=dict(tren=3.78,pistas=2.82,caminos=2.77,playa=1.58,senderos=1.25,carreteras=5.28,principales=6.7)[n]
  if g.distance(extras)<73:net.append(g.buffer(b))
 return [sh.union_all(v)for v in [ed,cerca,paso,net]]
def inventario(k,t):
 ed,an,pas,net=reservas(k,t)
 # Intervenir en los senderos o árboles de estos hitos. Usar la red previa como restricción de destino.
 pro=sh.union_all([ed,an,pas])
 filas=vecinos(k,390 if k=='K'else 145)
 um=pro.buffer(82);sh.prepare(um)
 filas=filas[sh.contains_xy(um,filas['matrix'][:,9],filas['matrix'][:,11])]
 rr=[r for r in filas if r['model']in GR]
 dif=alturas()[0]
 if not rr:return {},{},{},[ed,an,pas,net,pro]
 pos=np.array([raiz(r)[::2]for r in rr])
 cerca=sh.contains_xy(pro.buffer(18.),*pos.T)|(abs(cot(pos,dif)-cot(pos))>1.e-6)
 vivos={};mot={};ajustes={}
 for x in [ed,an,pas,net]:sh.prepare(x)
 for r,interno in zip(rr,cerca):
  o=ocupar(r)
  i=o['id'];v=o['vista'];q=o['geo'];p=o['p']
  vivos[i]=o
  if not interno:continue
  arbol=o['tipo']in ('conifera','frondosa')
  causas=[]
  if sh.dwithin(ed,v,.24)or sh.dwithin(ed,q,.38):causas.append('cubierta')
  if sh.dwithin(an,q,.314)or(not arbol and sh.dwithin(an,v,.15)):causas.append('implantación')
  if sh.dwithin(pas,q,.316)or(not arbol and sh.dwithin(pas,v,.14)):causas.append('paso')
  pts=sh.get_coordinates(q)
  d=cot(pts,dif)-cot(pts);h=cot(p,dif)-cot(p)
  if o['tipo']=='tronco'and max(abs(d-h))>.076:causas.append('perfil del tronco')
  if h!=0. and (max(abs(d-h))>.39 or abs(h)>1.77):causas.append('perfil del talud')
  if causas:mot[i]=causas
  elif abs(h)>.0000001:ajustes[i]=h
 return vivos,mot,ajustes,[ed,an,pas,net,pro]
if __name__=='__main__':
 t=read(DAT/'pose1.json')['nuevos']
 for k in CENT:
  v,r,a,g=inventario(k,t)
  print(k,len(v),len(r),len(a),collections.Counter(v[i]['tipo']for i in r),collections.Counter(int(terreno(v[i]['p']))for i in r),flush=True)
