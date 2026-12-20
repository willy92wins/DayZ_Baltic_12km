"""Referencia para modelar. Posiciones en metros y alturas de los triángulos del WRP."""
from lectura import *
import csv
LUGAR=dict(M='Moskovski',B='Begunitsy',U='Ust-Luga · orilla',P='Ust-Luga · alto')
def tabla(salida,n,cols,filas):
 f=io.StringIO(newline='')
 w=csv.writer(f,delimiter=';')
 w.writerow(cols)
 for l in filas:
  assert len(l)==len(cols)
  w.writerow([str(v).replace('.',',')if isinstance(v,float)else v for v in l])
 p=put(salida/n, f.getvalue().encode('utf-8-sig'))
 with p.open('r',encoding='utf-8-sig',newline='')as f:
  rows=list(csv.DictReader(f,delimiter=';'))
  assert len(rows)==len(filas)
  return rows
def tablas(salida,hitos,reg):
 rows=[]
 for q in hitos:
  a=q['propuesta']['cuerpo'];b=q['propuesta']['accesorio']
  rows.append([q['id'],LUGAR[q['sector']],q['nombre'],q['rotulo'],*q['centro'],q['y'],q['ancho'],q['fondo'],q['frente_desde_norte'],q['giro_x_hacia_z'],*a['centro'],a['ancho'],a['fondo'],*b['centro'],b['ancho'],b['fondo'],q['altura'],' / '.join(q['fotos'])])
 t=tabla(salida,'Baltic-Hitos.csv',['Reserva','Zona','Propuesta','Rótulo sugerido','X','Z','Y','Ancho','Fondo','Azimut de fachada','Giro de X a Z','Principal X','Principal Z','Principal ancho','Principal fondo','Auxiliar X','Auxiliar Z','Auxiliar ancho','Auxiliar fondo','Altura orientativa','Fotos'],rows)
 assert [q['Reserva']for q in t]==['M01','B01','U01','U02']
 filas=[]
 for k,r in sorted(reg.items(),key=lambda z:z[1]['id']):
  assert k==r['ref'] and len(r['matrix'])==12
  filas.append([r['id'],k,LUGAR[r['loc']],r['uso'],r['path'],r['modelo'],*r['matrix'][9:],*r['matrix'][:9],r['sha']])
 cols=['ID','Referencia','Zona','Uso','Modelo','Índice','Pivote X','Pivote Y','Pivote Z']+['M'+str(j)+str(i)for j in range(3)for i in range(3)]+['SHA256 del modelo']
 t=tabla(salida,'Baltic-Objetos.csv',cols,filas)
 assert len(t)==len(set(z['ID']for z in t))==1002
 for z in t:
  r=reg[z['Referencia']]
  mat=[float(z[k].replace(',','.'))for k in cols[9:18]+cols[6:9]]
  assert r['matrix']==mat and r['id']==int(z['ID'])
def marco(h,lot,sec):
 c=matriz(lot['centro']);y=lot['y'];a=math.radians(lot['giro_x_hacia_z'])
 s=math.sin(a);t=math.cos(a)
 base=matriz([[t,s],[-s,t]])
 esq=matriz(lot['esquinas'])
 def local(p):
  return (matriz(p)-c)@base.T
 assert norm(matriz(lot['frente_vector'])+base[1])<.00001
 assert np.max(abs(abs(local(esq))-[lot['ancho']/2,lot['fondo']/2]))<.00002
 trazos=[]
 def puntos(nombre,tipo,p,loop=False):
  p=matriz(p)
  if norm(p[-1]-p[0])<.00001:p=p[:-1]
  assert len(p)>=2
  # Proyección de los contornos en planta. Las marcas siguen el propio TIN del suelo.
  ruta=np.vstack((p,p[0]))if loop else p
  fin=[]
  for u,v in pairwise(ruta):
   if norm(v-u)<.00001:continue
   # Cortes con los tres juegos de aristas de la retícula norte arriba.
   fr={0.,1.}
   for fn in ((1,0),(0,1),(1,1)):
    x,z=round(float(u@fn/6.),10),round(float(v@fn/6.),10)
    if abs(z-x)<1e-10:continue
    for j in range(math.floor(min(x,z))+1,math.ceil(max(x,z))):
     d=(j-x)/(z-x)
     if .000001<d<.999999:fr.add(round(d,8))
   fin.extend(u+i*(v-u) for i in sorted(fr)[:-1])
  if not loop:fin.append(p[-1])
  pp=matriz(fin);pp=pp[np.r_[True,norm(np.diff(pp,axis=0))>.00001]]
  assert len(pp)>=2,(nombre,len(pp))
  prod=np.c_[local(pp),coords(h,pp)-y]
  trazos.append(dict(nombre=nombre,tipo=tipo,cerrado=loop,xyz=prod))
 puntos('Límite libre','limite',esq,True)
 for k,pl in lot['propuesta'].items():puntos(('Cuerpo'if k=='cuerpo'else 'Pieza auxiliar'),k,pl['esquinas'],True)
 for n,g in enumerate(lot['accesos'],1):
  linea=[g['umbral'],g['borde']]
  cam=g.get('itinerario_pie')
  if cam:linea+=cam['desde_borde'][1:]
  if cam:puntos(g['nombre'],'pie',linea)
  # La entrada del camión está ya trazada por su eje curvo.
  assert abs(float(coords(h,matriz(g['umbral'])))-g['cota'])<.04
 if 'giro_camion'in lot:
  g=lot['giro_camion'];puntos('Eje del camión','eje',g['linea']);puntos('Barrido en planta','vehiculo',g['contorno'],True)
  for n,b in enumerate(g['soportes_propuestos'],1):
   p=b['centro']+matriz([[-1,-1],[1,-1],[1,1],[-1,1]])*(b['lado']/2)
   puntos('Base %02d'%n,'soporte',p,True)
 # Añadir huellas de implantación inmediatas como referencia apagable, sin importar modelos de juego.
 pad=11 if lot['id']!='U02'else 18
 zona=sh.Polygon(esq)
 for o in sec['objetos']:
  if not o['pl']or o['tipo']in ('reserva','verde','calle')or len(o['pl'])<3:continue
  sitio=sh.Polygon(o['pl'])
  if zona.distance(sitio)<pad:puntos(o['id']+' · '+o['tipo'],'entorno',o['pl'],True)
 for clase,l in sec['vias']:
  if clase=='tren':
   j=sh.LineString(l).intersection(zona.buffer(23))
   for n,m in enumerate(sh.get_parts(j),1):
    if m.length>1:puntos('Eje ferroviario %d'%n,'ferrocarril',sh.get_coordinates(m))
 if lot['id']=='U01':
  for n,mar in enumerate(sec['agua']):
   q=sh.LineString(mar).intersection(zona.buffer(22))
   for m in sh.get_parts(q):
    if m.length>.25:puntos('Orilla %d'%n,'orilla',sh.get_coordinates(m))
 ext=np.vstack((esq+20,esq-20,*[q['xyz'][:,:2]@base+c for q in trazos]))
 x0,z0=np.floor((ext.min(0)-7)/6).astype(int);x1,z1=np.ceil((ext.max(0)+7)/6).astype(int)
 x,z=np.meshgrid(np.arange(x0,x1+1),np.arange(z1,z0-1,-1))
 xs=x.ravel();zs=z.ravel();wxz=np.c_[xs,zs]*6
 y0=h[2047-zs,xs].astype(float)
 vv=np.c_[local(wxz),y0-y];caras=[]
 for j in range(len(x)-1):
  stride=x.shape[1]
  for i in range(stride-1):
   k=j*stride+i
   caras.extend([(k,k+stride,k+stride+1),(k,k+stride+1,k+1)])
 centroides=vv[caras,:].mean(1)
 assert np.max(abs(coords(h,centroides[:,:2]@base+c)-centroides[:,2]-y))<.000002
 return dict(hito=lot,norte=base[:,1],trazos=trazos,suelo=dict(vertices=vv,caras=caras,indices=np.c_[2047-zs,xs]))
def preparar(root,salida):
 h,g=firme()
 m=read(root/'Baltic-Poblacion.json')
 assert code(h.tobytes())==m['terreno']['alturas']
 plano=read(root/'plano.json');fichas=read(root/'hitos.json')
 assert plano['mapa']==fichas['mapa']==m['mapa'] and plano['mundo']==fichas['mundo']==m['mundo']
 assert plano['fichas']==fichas['lotes']
 datos=[marco(h,q,plano['sectores'][q['sector']])for q in plano['fichas']]
 plantillas=dict(mapa=m['mapa'],mundo=m['mundo'],terreno=m['terreno']['alturas'],credito=plano['credito'],escenas=datos)
 save(salida/'solares.json',plantillas)
 tablas(salida,plano['fichas'],read(root/'registro.json'))
 for e in datos:print(e['hito']['id'],len(e['trazos']),len(e['suelo']['caras']),Counter(x['tipo']for x in e['trazos']))
if __name__=='__main__':preparar(Path(sys.argv[1]),Path(sys.argv[2]))
