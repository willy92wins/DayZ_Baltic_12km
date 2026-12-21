"""Planos derivados de la selección compilada. Posiciones en XZ, flechas hacia el blanco de cámara."""
from control_z import *
from html import escape
COLORES={'bloque':'#a2503d','casa':'#be6c52','tienda':'#aa7733','taller':'#4a6970','servicio':'#627c8d'}
ALIAS={'G':'Gatchina','L':'Luga','N':'Novgorod'}
def agua_visible(s,centro,lado):
 # Recortar la lámina con la cota del terreno. La envolvente de la pieza incluye talud seco.
 pol=[]
 for j,(tipo,g)in s.fijos.items():
  if tipo!='ribera'or g.distance(sh.Point(centro))>.73*lado:continue
  b=s.row(j);name=N[b['model']]
  if not name.startswith('baltic_water_v30/'):continue
  f=forma(name);v=f.mundo(b['matrix'],'V');tt=v[f.f['V']]
  tt=tt[(np.ptp(tt[:,:,1],axis=1)<.25)&(np.abs(tt[:,:,1].mean(1)-b['matrix'][10])<.17)]
  if not len(tt):continue
  dh=tt[:,:,1]-elev(tt[:,:,::2])
  for tri,h in zip(tt[:,:,::2],dh):
   if h.max()<=0:continue
   ps=[]
   for i in range(3):
    a=tri[i-1];d=tri[i]
    if (h[i-1]>0)!=(h[i]>0):ps.append(a+(d-a)*h[i-1]/(h[i-1]-h[i]))
    if h[i]>0:ps.append(d)
   if len(ps)>=3 and sh.Polygon(ps).area>.002:pol.append(sh.Polygon(ps))
 return sh.union_all(pol,grid_size=.03).buffer(.29).buffer(-.29).simplify(.15)
def render(k,registro,movidos,fotos):
 c=Ciudad(k);s=c.s;o=c.o
 fotos=[a for a in fotos if a[1].startswith(NOMBRES[k]+' ·')]
 assert len(fotos)==7
 ns=[d for d in registro if d['k']==k]
 pr={d['id']:d for d in movidos if d['k']==k}
 h=[d for d in ns if 'salidas'in d];anexos=[d for d in ns if d.get('clase_urbana')=='anexo']
 ext=sh.total_bounds([casco(t) for t in h+anexos]+[g for t,w,g in c.ejes]+[sh.Point(a[2][::2])for a in fotos]+[sh.Point(d['matrix'][9::2])for d in previas(k)])
 centro=(ext[:2]+ext[2:])*.5
 lado=math.ceil((max(ext[2:]-ext[:2])+28)/5)*5
 u=928/lado
 def xy(p):return (np.array(p)-centro)*[u,-u]+[500,540]
 def par(p):return '%.1f,%.1f'%tuple(xy(p))
 def t(v):return escape(str(v),quote=True)
 salida=[];m=salida.append
 m(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1120" role="group" aria-labelledby="{k}head" font-family="Segoe UI,Arial,sans-serif">')
 m(f'<title id="{k}head">Plano de {NOMBRES[k]} con las siete vistas y el solar {c.r.ref}</title>')
 m(f'<defs><clipPath id="crop{k}"><rect x="36" y="76" width="928" height="928" rx="4"/></clipPath><pattern id="res{k}" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(32)"><rect width="9" height="9" fill="#ffdd8a"/><path d="M1 0V9" stroke="#ad7121" stroke-width="1.6"/></pattern></defs>')
 m(f'<rect width="1000" height="1120" fill="#faf6ec"/><text x="36" y="49" font-size="32" fill="#1e3d33" font-family="Georgia,serif">{NOMBRES[k]}</text><text x="964" y="47" font-size="16" fill="#375a50" text-anchor="end" letter-spacing="2.1">BALTIC   /   {K[k]}   •   1 CUADRO = 50 m</text>')
 m(f'<g clip-path="url(#crop{k})"><rect y="76" width="1000" height="928" fill="#e1e4c7"/>')
 def tr(g,color,borde='none',ancho=1,desc='',op=1,extra=''):
  if g.is_empty:return
  for a in sh.get_parts(g):
   if a.geom_type in ('Polygon','LineString'):
    lin=a.geom_type=='LineString'
    ps=a.coords if lin else a.exterior.coords
    x='M'+' '.join(map(par,ps))+(''if lin else 'Z')
    title=f'<title>{t(desc)}</title>'if desc else ''
    m(f'<path d="{x}" fill="{color}" stroke="{borde}" stroke-width="{ancho:.2f}" opacity="{op:.2f}" stroke-linejoin="round" stroke-linecap="round" {extra}>{title}</path>')
 def linea(g,col,w,desc='',*args):tr(g.simplify(.16),'none',col,u*w,desc,*args)
 # Referencia de relieve cada metro, tomada de los triángulos del terreno.
 dd=lado/2+3
 rr=np.arange(-dd,dd+1,2.4)
 grid=centro+np.stack(np.meshgrid(rr,rr),axis=-1);ht=elev(grid)
 for alt in np.arange(np.floor(ht.min())+1,ht.max(),1.):
  a=ht>alt
  ii,jj=np.where((a[:-1,:-1]!=a[1:,:-1])|(a[:-1,:-1]!=a[:-1,1:])|(a[:-1,:-1]!=a[1:,1:]))
  seg=[]
  for i,j in zip(ii,jj):
   v=[(i,j),(i+1,j),(i+1,j+1),(i,j+1),(i,j)];ws=[]
   for b,d in zip(v,v[1:]):
    if a[b]==a[d]:continue
    ws.append(grid[b]+(grid[d]-grid[b])*(alt-ht[b])/(ht[d]-ht[b]))
   if len(ws)==2:seg.append(ws)
  if seg:
   for g in sh.get_parts(sh.line_merge(sh.MultiLineString(seg))):linea(g,'#bdbea0',.18)
 tr(agua_visible(s,centro,lado),'#91bac2','#74a6af',1.3)
 for t0,g in s.vias:
  if t0=='tren':
   linea(g,'#5d655b',2.4);linea(g,'#f8f6e8',1.33,'Vía',1,'stroke-dasharray="7 7"')
  elif t0 in ('principales','carreteras','pistas','caminos','llegadas'):
   w=dict(principales=7.6,carreteras=5.8,pistas=4.2,caminos=1.96,llegadas=1.12)[t0]
   linea(g,'#c7c1aa',w+.42);linea(g,'#fbf8e9',w)
 for j,(tipo,g)in s.fijos.items():
  if tipo in ('calzada','ferro'):tr(g,'#a4a491' if tipo=='calzada' else '#71766c',op=.52)
 for z in [0,1]:
  for n,w,g in c.ejes:linea(g,['#c7ac82','#f4e3bf'][z],w*2+(.53 if not z else 0),n)
 for g in c.plazas:tr(g,'#f6dfb1')
 for l in previos(k):linea(l,'#fffae7',1.14)
 for d in h:
  for a in d['accesos']:linea(sh.LineString(a['p']),'#fff9e4',1.17)
 for w,g in c.bocas:linea(g,'#ca952d',2*w,'Acceso reservado');linea(g,'#fff0c4',2*w-.53)
 # Representación esquemática de las copas reubicadas. La posición es la raíz final.
 plantas=[(pr[int(f['ids'])]['raiz'][::2]if int(f['ids'])in pr else p,r[2],False)for f,p,r in zip(s.verde,s.xz,s.rad)]
 plantas.extend([(d['raiz'][::2],tipo_veg(N.index(d['path']))[2],True) for d in ns if 'raiz'in d])
 for p,r,nueva in plantas:
  x,y=xy(p)
  if not (16<x<984 and 56<y<1024 and r>.82):continue
  color='#477457'if nueva or r>3.5 else '#769362'
  m('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity=".49"/>'%(x,y,min(6.5,r)*u*.83,color))
 for j,(tipo,g)in s.fijos.items():
  if tipo=='fijo':tr(g,'#948b7f','#655f58',.7)
 for d in ns:
  if 'casco'in d and 'salidas'not in d:
   g=casco(d)
   if g.area>.46:tr(g,'#98846b'if d.get('clase_urbana')=='anexo'else '#776850','#6b5b4b',.5)
 for d in h:
  g=casco(d);tr(g,COLORES[d['uso']],'#674438'if d['uso']in ('bloque','casa')else '#394b4a',1.5,d['ref']+' · '+d['uso'])
  for a in d['accesos']:
   x,y=xy(a['p'][0]);m(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.6" fill="#fffdf5" stroke="#57493b" stroke-width=".8"/>')
 tr(c.solar,'#fff5cf','#a66923',1.8,extra='stroke-dasharray="4 3"')
 tr(c.r.g,'url(#res'+k+')','#67441f',2.5,c.r.titulo)
 for a in np.arange(-8,9)*50:
  x,y=xy(centro+[a,a])
  m(f'<path d="M{x:.1f} 76v928M36 {y:.1f}h928" stroke="#35564c" stroke-opacity=".13" stroke-width=".95"/>')
 # Fotografías con rumbo. El identificador coincide con el nombre del archivo original.
 coords=[xy(a[2][::2])for a in fotos]
 for i,(ident,nombre,p,a)in enumerate(fotos):
  x,y=coords[i];dx,dy=un(xy(a[::2])-coords[i]);angulo=np.rad2deg(math.atan2(dy,dx))
  radio=min(17.,.46*min(norm(q-coords[i])for j,q in enumerate(coords)if i!=j))
  assert radio>9
  m(f'<g class="cam" tabindex="0" role="button" aria-label="{ident} · {t(nombre)}" data-v="{ident}" transform="translate({x:.2f} {y:.2f})"><title>{ident} · {t(nombre)}</title>')
  m(f'<path d="M4 -7 L{radio+14:.1f} 0 L4 7Z" transform="rotate({angulo:.2f})" fill="#162f2b" stroke="#fef9eb" stroke-width="2"/><circle class="pin" r="{radio:.1f}" fill="#173c36" stroke="#fff9ee" stroke-width="2.8"/><text y=".35em" text-anchor="middle" fill="#fffdf3" font-size="{radio*.99:.1f}" font-weight="700">{ident[1:]}</text></g>')
 m('</g>')
 m('<g fill="#18382f" stroke="#fcf7e9" stroke-width="5" paint-order="stroke"><path d="M921 121l-12 40 12-9 12 9z"/><text x="921" y="115" font-weight="700" font-size="20" text-anchor="middle">N</text></g>')
 m(f'<g transform="translate(61 970)"><rect x="-9" y="-25" width="{25*u+60:.1f}" height="44" rx="4" fill="#fffaee" opacity=".92"/><path d="M3 -6v12h{25*u:.1f}v-12" fill="none" stroke="#253f36" stroke-width="3"/><text font-size="16" fill="#253f36" x="{25*u+10:.1f}" y="5">25 m</text></g>')
 for j,(color,n)in enumerate([('#b96148','Vivienda'),('#aa7733','Comercio'),('#4a6970','Taller o servicio'),('#948b7f','Preexistente'),('url(#res'+k+')',c.r.ref+' · Solar reservado'),('#173c36','Vista en el juego')]):
  x=[37,320,644][j%3];y=1044+(j//3)*39
  m(f'<rect x="{x}" y="{y-16}" width="22" height="19" rx="2" fill="{color}" stroke="#493b30" stroke-width=".8"/><text x="{x+35}" y="{y}" fill="#263e35" font-size="20">{n}</text>')
 m('</svg>')
 return ''.join(salida)
def planos(zona,doc):
 r=T/zona;ns=read(r/'registro.json');cs=read(r/'ajustes.json');c=read(r/'camaras.json')
 assert c['mundo']==read(r/'wrp.json')['wrp']
 dest=T/doc/'Planos'
 dest.mkdir(exist_ok=True,parents=True)
 for k in K:
  b=render(k,ns,cs,c['filas'])
  import xml.etree.ElementTree as ET
  ET.fromstring(b)
  outdata(dest/(ALIAS[k]+'.svg'),b.encode())
  print(k,len(b),b.count('class="cam"'),flush=True)
if __name__=='__main__':planos(*sys.argv[1:])
