"""Planta de campo por ámbito. La cámara y el dibujo usan las mismas coordenadas del acta de terreno."""
from control_n import *
from laminas_n import cartas
from html import escape
import json
COL={'casa':'#458667','bloque':'#164b42','tienda':'#af522a','servicio':'#6d5f98','taller':'#336681'}
ORDEN=[('casa','Casa'),('bloque','Bloque'),('tienda','Comercio'),('servicio','Servicio'),('taller','Taller'),('previa','Previo'),('reserva','Reserva'),('complemento','Patio')]
COL.update(previa='#565e59',reserva='#edb541',complemento='#708680')
ETQ={'casa':'Vivienda','bloque':'Bloque','tienda':'Comercio','servicio':'Servicio','taller':'Taller'}
def dibujar(k,a,cambios,datos,ug,marcas,caja,carpeta,nativo):
 s=Solar(k);es=encargo(k).ficha()if k in SOL else equipo(k)if k in EQUIPOS else None
 todo=[d for d in a if d['k']==k]
 prim=[d for d in todo if 'raiz'not in d]
 vest=[d for d in todo if 'raiz'in d]
 grupos=[(v,exterior(v))for v in prim]
 fotos=[(j[0],np.array(j[2])[::2],np.array(j[3])[::2])for j,inf in zip(marcas['filas'],marcas['datos'],strict=True)if inf['k']==k]
 assert fotos and grupos
 enc=[sh.get_coordinates(g)for d,g in grupos]+[np.array(t['p'])for t in ug['calles']+ug['pasos']]+[np.array(u)for u in ug['plazas']]+[np.array([j['matrix'][9::2]])for j in previas(k)]+[np.array([x])for i,x,b in fotos]
 if es:enc.append(np.array(es['solar']))
 tomas=eje_agua(k)
 if tomas:enc.extend(sh.get_coordinates(g)for g in tomas)
 pts=np.vstack(enc)
 centro=(pts.min(0)+pts.max(0))/2;esc=min(1120/(np.ptp(pts[:,0])+36),535/(np.ptp(pts[:,1])+34),9.2)
 amax=np.array([591,281])/esc
 box=sh.box(*(centro-amax),*(centro+amax))
 def xy(x):return np.array([600,370])+(np.asarray(x)-centro)*[esc,-esc]
 def puntos(p):return ' '.join(f'{x:.1f},{y:.1f}'for x,y in xy(p))
 out=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1200" height="780" viewBox="0 0 1200 780" font-family="Segoe UI,Arial,sans-serif" fill="#192f30">',
     '<rect width="1200" height="780" fill="#faf8f1"/><rect width="1200" height="82" fill="#192f30"/>',
     '<defs><clipPath id="crop"><rect x="10" y="90" width="1180" height="560"/></clipPath></defs>']
 def txt(x,y,text,sz=15,color='#192f30',bold=500,anchor='start'):
  out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{sz}" fill="{color}" font-weight="{bold}" text-anchor="{anchor}">{escape(text)}</text>')
 txt(25,27,'BALTIC   /   '+K.get(k,k)+'   ·   PLANTA SOBRE EL TERRENO',14,'#bbd5c6',650)
 txt(24,62,NOMBRES[k],28,'#fffcef',700)
 def medida(n,s,p):return str(n)+' '+(s if n==1 else p)
 txt(1172,31,'   /   '.join([medida(datos['edificios'],'construcción','construcciones'),medida(datos['portales'],'salida','salidas'),medida(datos['complementos'],'detalle','detalles')])+'   ·   En esta fase',17,'#fffcef',600,'end')
 txt(1172,58,('SOLO EN LANCHA'if k=='P01'else 'EN TIERRA')+'     •     '+str(round(O[k][0]))+' E    '+str(round(O[k][1]))+' N    /    m',14,'#c6dbc7',500,'end')
 out.append('<g id="planta" clip-path="url(#crop)" stroke-linejoin="round" stroke-linecap="round"><rect x="10" y="90" width="1180" height="560" fill="#e9ebdb"/>')
 def line(p,c,w,dash=''):
  ax=f' stroke-dasharray="{dash}"'if dash else ''
  out.append(f'<polyline points="{puntos(p)}" fill="none" stroke="{c}" stroke-width="{w:.2f}"{ax}/>')
 def geom(g,col,c='none',w=1,desc=''):
  if g.is_empty or not g.intersects(box):return
  g=g.intersection(box).simplify(.098)
  if g.is_empty:return
  for sub in sh.get_parts(g):
   if sub.geom_type=='Polygon':
    p='M'+puntos(sub.exterior.coords)+'Z'+''.join('M'+puntos(r.coords)+'Z'for r in sub.interiors)
    out.append(f'<path d="{p}" fill-rule="evenodd" fill="{col}" stroke="{c}" stroke-width="{w:.2f}">'+('<title>'+escape(desc)+'</title>'if desc else '')+'</path>')
   elif sub.geom_type=='LineString':line(sub.coords,col,w)
   elif sub.geom_type in ('MultiPolygon','MultiLineString'):geom(sub,col,c,w,desc)
 z0=np.floor((centro-amax)/20).astype(int);z1=np.ceil((centro+amax)/20).astype(int)
 for j in range(2):
  for i in range(z0[j],z1[j]+1):
   st=np.array([centro-amax,centro+amax]);st[:,j]=20*i;line(st,'#d7e0cd',.7)
 agua=cartas(nativo,box,k)
 geom(agua,'#8dbdc7','#629ca9',.85)
 for t,g in s.fijos.values():
  if t in ('calzada','ferro'):geom(g,{'calzada':'#aaa18f','ferro':'#655a67'}[t])
 # Ejes viales heredados. La trama de las calles nuevas sí refleja la anchura de la intervención.
 def tramos():
  for t,r in lineas().items():
   for ix in sorted(r.query(box.buffer(5.))):yield t,r.geometries[ix]
 for t,g in tramos():
  if t in ('llegadas','playa'):continue
  if t not in ('tren','pistas','caminos','carreteras','principales'):continue
  ax={'tren':2.1,'pistas':1.68,'caminos':1.5,'carreteras':2.89,'principales':3.7}[t]
  geom(g.buffer(ax),'#d0c4aa'if t!='tren'else'#b6acaf')
  if t=='tren':
   line(g.coords,'#554854',3.3);line(g.coords,'#eee8df',1.8,'8 5')
  else:line(g.coords,'#a8987b',1.2)
 for pl in ug['plazas']:geom(sh.Polygon(pl),'#e3cda7')
 for v in ug['calles']:
  g=sh.LineString(v['p']);geom(g.buffer(v['semiancho']),'#d8b381')
  line(g.simplify(.05).coords,'#bb9462',1.3)
 for v in ug['pasos']:
  g=sh.LineString(v['p']);geom(g.buffer(v['semiancho']),'#a2c6af')
  line(g.simplify(.05).coords,'#066a62',2,'6 4')
 def bosque(arboles,col):
  pl=[]
  for p,r in arboles:
   x,y=xy(p)
   if not(-35<x<1235 and 40<y<700):continue
   r=esc*min(2.6,max(.3,.60*r))
   pl.append(f'M{x-r:.1f},{y:.1f}a{r:.1f},{r:.1f} 0 1,0 {2*r:.1f},0a{r:.1f},{r:.1f} 0 1,0 {-2*r:.1f},0z')
  if pl:out.append('<path fill="'+col+'" d="'+''.join(pl)+'"/>')
 dispuestos={e['id']:e['raiz'][::2]for e in cambios}
 for tip,col in [(True,'#abc19f'),(False,'#c4d3ad')]:
  bosque([(dispuestos.get(int(v['ids']),z),r[2])for z,r,v,t in zip(s.xz,s.rad,s.verde,s.tip)if(t in ('conifera','frondosa'))==tip],col)
 bosque([(v['raiz'][::2],1.2)for v in vest],'#99b691')
 for t,g in s.fijos.values():
  if t in ('fijo','verde'):geom(g,COL['previa']if t=='fijo'else'#74966d')
 for g in tomas:
  line(g.coords,'#fffae7',4)
  line(g.coords,'#135975',2.2,'6 4')
 if tomas:
  sitio=ca.RIB['puntos'][k]
  line([sitio['agua'],sitio['fin']],'#174d76',2.5,'3 6')
 for o in previas(k):
  line(o['acceso'],'#477262',1.5,'2 2')
 for v,g in grupos:
  t=v['uso']if 'salidas'in v else'complemento'
  geom(g,COL[t],'#f6f7ee'if 'salidas'in v else 'none',.9,v['ref']+' · '+ETQ.get(t,v['uso']))
 if es:
  geom(sh.Polygon(es['solar']),'none','#9e5d29',1.2)
  geom(sh.Polygon(es['huella']),COL['reserva'],'#945221',1.25,es['nombre'])
  x,y=xy(es['p'])
  if k in EQUIPOS:
   p=[t for t in caja if t['ref']==es['ref']][0]
   line(p['recorrido'],'#355c54',1.6,'6 4')
  out.append(f'<rect x="{x-26:.1f}" y="{y-11:.1f}" rx="3" width="52" height="22" fill="#ffefbe"/>')
  txt(x,y+5,es['ref'],15,'#703815',700,'middle')
 for v,g in grupos:
  for a in v.get('accesos',[]):
   line(a['p'],'#fdfbf1',3.3)
   line(a['p'],'#1c5d54',1.5,'4 3')
   x,y=xy(a['p'][0]);out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" stroke="#24433a" stroke-width="1" r="3" fill="#fffdf3"/>')
 for i,p,t in fotos:
  h=xy(p);m=xy(t)-h;arrow=m/np.linalg.norm(m);v=arrow[::-1]*[1,-1]
  factor=.56 if k=='P14'else 1.
  path=' '.join(f'{x:.2f},{y:.2f}'for x,y in (h,h+(35*arrow+9*v)*factor,h+39*arrow*factor,h+(35*arrow-9*v)*factor))
  out.append('<polygon points="'+path+'" stroke="#fff9ee" stroke-width="1" fill="#d35329"/>')
  x,y=h
  if k=='P14' or es and norm(h-xy(es['p']))<44:
   # Conservar la cola de la flecha en la coordenada exacta de la toma.
   x,y=h+([-20,17]if i=='V58'else[27,8]) if k=='P14'else xy(es['p'])+[12,-45]
   out.append(f'<path d="M{h[0]:.1f} {h[1]:.1f}L{x:.1f} {y:.1f}" stroke="#192f30" stroke-width="1.8"/><circle cx="{h[0]:.1f}" cy="{h[1]:.1f}" r="3" fill="#192f30"/>')
  out.append(f'<rect x="{x-18:.2f}" y="{y-10:.2f}" width="36" height="20" rx="4" fill="#192f30"/>')
  txt(x,y+4,i,12,'white',700,'middle')
 out.append('</g>')
 if k=='P14':
  # Esta pista termina a casi doscientos metros de la boca. Incluir la llegada y una ampliación de la cantera.
  a,b=xy([2550,4773]);x=a-76;y=b-69
  assert y>90 and x>12
  out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="152" height="138" fill="none" stroke="#1b433e" stroke-width="2.3"/><path d="M{x+152:.2f} {y+138:.2f}L753 201" fill="none" stroke="#1b433e" stroke-width="2"/>')
  out.append(f'<rect x="753" y="159" width="424" height="422" fill="#1b433e"/>')
  txt(766,185,'Patio y tolva   /   ampliación ×2,75',17,'#fff6dc',650)
  out.append(f'<svg x="756" y="198" width="418" height="379.5" viewBox="{x:.2f} {y:.2f} 152 138"><use xlink:href="#planta"/></svg>')
 out.append('<rect x="22" y="100" width="45" height="66" fill="#fffdf4"/><path d="M44 125L34 156L44 149L54 156Z" fill="#192f30"/>')
 txt(44,119,'N',15,'#192f30',700,'middle')
 ar=next((v for v in [10,20,50,100,200]if v*esc>73),200)
 b=ar*esc
 out.append(f'<rect x="21" y="606" width="{23+b:.1f}" height="35" rx="2" fill="#faf8f1"/><path d="M32 634h{b:.1f}" stroke-width="4" stroke="#1b312f"/>')
 txt(32,626,'0',12);txt(32+b,626,str(ar)+' m',12,'#192f30',650,'end')
 for j,(n,t)in enumerate(ORDEN):
  x=27+j*145;out.append(f'<rect x="{x}" y="675" width="17" height="14" rx="2" fill="{COL[n]}"/>')
  txt(x+23,688,t,16)
 out.append('<path d="M28 722h40" stroke="#15584d" stroke-width="2.4" stroke-dasharray="4 3"/><circle cx="27" cy="722" stroke="#24433a" stroke-width="2" r="4" fill="white"/>')
 txt(80,727,'Salida a la calle',15);out.append('<path d="M239 722L264 715L264 729Z" fill="#d35329"/>')
 txt(277,727,'Posición y dirección de cámara',15)
 txt(587,727,'Retícula de 20 m   /   El trazo azul indica el acceso al agua.'if tomas else 'Retícula de 20 m   /   Las vías preexistentes se indican por su eje.',15,'#4e625c')
 txt(27,763,'Implantación medida en el mundo compilado. Agua recortada con el relieve. Copas y vías anteriores orientativas.',14,'#496155')
 txt(1170,763,'© OpenStreetMap',14,'#496155',500,'end')
 out.append('</svg>')
 target=carpeta/(K.get(k,k)+'.svg')
 outdata(target,(''.join(out)+'\n').encode())
 return sha(target)
def atlas(caja,planos,lista):
 f=T/caja;out=T/planos/'Planos'
 g=read(f/'accesos.json');u=read(f/'urbanizacion.json');h=read(f/'camaras.json');w=read(f/'wrp.json')
 a=read(f/'registro.json');b=read(f/'ajustes.json');p=read(f/'pasos-exteriores.json')
 assert p['mundo']==g['mundo']==w['wrp']==h['mundo']
 import xml.etree.ElementTree as ET
 sellos={}
 for k in (lista or BLOQUE):
  h0=dibujar(k,a,b,g['resultado'][k],u[k],h,p['pasos'],out,caja)
  id0=K.get(k,k);target=out/(id0+'.svg');data=ET.fromstring(target.read_bytes())
  assert data.attrib['viewBox']=='0 0 1200 780'
  assert sum(1 for v in data.findall('.//{*}text')if v.text and re.fullmatch('V[0-9]{2}',v.text))==sum(v['k']==k for v in h['datos'])
  sellos[id0]=h0
  print(k,id0,target.stat().st_size,flush=True)
 if not lista:save(out.parent/'plantas.json',dict(mundo=h['mundo'],sellos=sellos))
if __name__=='__main__':atlas(sys.argv[1],sys.argv[2],sys.argv[3:])
