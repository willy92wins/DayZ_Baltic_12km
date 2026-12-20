"""Plano de situación M01. La geometría está en metros. Líneas de ida y vuelta sin suavizar del servidor."""
from parque import *
from html import escape
def trazado(g):
 def linea(r):
  return 'M'+' '.join(f'{x:.2f},{-y:.2f}' for x,y in np.asarray(r.coords)[:-1])+'Z'
 return ''.join(linea(p.exterior)+''.join(linea(r)for r in p.interiors)for p in sh.get_parts(g) if p.geom_type=='Polygon')
def dibujar(tr,fotos):
 a=np.asarray(tr['local']);rot=tr['giro']
 def traza(q):return ' '.join(f'{x:.2f},{-y:.2f}' for x,y,z in q)
 svg=['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-41 -15 66 62" role="group" aria-labelledby="plan">
<title id="plan">Estación de Moskovski y recorrido del jugador. Pulsa los números para abrir cada foto de DayZ.</title>
<defs><pattern id="grid" width="5" height="5" patternUnits="userSpaceOnUse"><path d="M5 0H0V5" fill="none" stroke="#90a79d" opacity=".12" stroke-width=".08"/></pattern>
<pattern id="roof" width=".75" height="1" patternUnits="userSpaceOnUse"><path d="M0 0L.75 1" stroke="#acbfb3" stroke-width=".1"/></pattern>
<pattern id="ties" width="6" height=".64" patternUnits="userSpaceOnUse"><path d="M1.1 .2H3.9" stroke="#75847a" stroke-width=".2"/></pattern></defs>
<rect x="-41" y="-15" width="66" height="62" fill="#192926"/><rect x="-41" y="-15" width="66" height="62" fill="url(#grid)"/>''']
 marco=sh.box(-41,-47,25,15)
 def pol(g,color,borde='none',ancho=.074):
  if g.is_empty or not marco.intersects(g):return
  t=trazado(g.intersection(marco).simplify(.045))
  if t:svg.append(f'<path fill-rule="evenodd" d="{t}" fill="{color}" stroke="{borde}" stroke-width="{ancho}"/>')
 arboles=[];movil=[]
 for i,p in inventario().items():
  k=p['tipo']
  if k in ['calle','acera']:pol(p['vis'],'#334542'if k=='calle'else'#74847c')
  if k in ['casa','tapia','mueble']:pol(p['geo'],'#544a39' if i==19401527 else '#334541','#877e5f')
  if k in ['arbol','mata']:arboles.append((p['vis'].centroid,1.30 if k=='arbol'else .72))
  if k=='mueble':movil.append(p['geo'])
 pa=planta()
 pol(pa['losa'],'#707c71','#9ea596')
 pol(pa['rodada'],'#435350')
 pol(pa['tierras'],'#496443','#c7b686',.125)
 for p,r in arboles:pol(p.buffer(r,quad_segs=5),'#35503b','#4a694d')
 for p in plantas():pol(sh.Point(p['x'],p['y']).buffer(1.13 if p['k']in ['planton','abedul']else .54,quad_segs=6),'#55744b','#8ea874',.095)
 for g in movil:pol(g,'#937855','#cbb291')
 for pt in ESPERA:pol(banco_geom(pt,.98,.30),'#e1ba7d','#332e1b')
 for pt in LUZ:pol(sh.Point(*pt[:2]).buffer(.20),'#eed593','#39332a')
 pol(banco_geom(CARRO,1.33,.435),'#9d704c','#d5ba95')
 pol(banco_geom(BUZON,.32,.23),'#315079','#e2c697')
 pol(banco_geom(TABLA,.77,.1),'#405779','#dbc78c')
 svg.append(f'''<g fill="#35504a">
 <rect x="-18.5" y="-6.5" width="37" height="13"/>
 <rect x="6.2" y="-6.5" width="12.3" height="13" fill="#263834"/>
 <rect x="-20.76" y="-6.38" width="2.26" height="3.18"/><rect x="-8.99" y="6.5" width="17.98" height="2.45"/>
 <path d="M-5.417 24.67L-3.237 24.64L-3.137 31.76L-5.317 31.78Z" fill="#967856"/>
 <path d="M-5.386 31.78L-2.207 31.74L-2.26 42.08L-2.40 47.17L-5.58 47.11L-5.44 42.02Z" fill="#78877d"/>
 <path d="M-8.5 6.5H8.5V8.4H-8.5Z" fill="url(#roof)"/>
</g>
<g fill="none" stroke="#c1c7b1" stroke-width=".32"><path d="M-18.5-6V-6.5H18.5V5.87H6.2V6.5H1.39M-1.39 6.5H-6.2V5.87H-18.5V-3.6 M6.2 -6.5V5.87 M-6.2-6.5V-5.226 M-6.2 -2.712V-1.6 M-6.2 4.78V6.5"/>
<path d="M3.2-5.82H5.84V-1.79H4.68L3.2-3.27Z" stroke="#8fa398" stroke-width=".22"/>
<path d="M-13.80 -5.56H-10.78 M5.33 1.21V3.77 M-4.71 -5.64H-2" stroke="#d7a873" stroke-width=".48"/></g>
<g transform="translate(-.437 24.55) rotate(.65)" id="via"><pattern id="tieLeft" href="#ties" x="-2.5"/><rect x="-1.46" y="-1.6" height="24.8" width="2.92" fill="url(#tieLeft)"/><path d="M-.72-1.6V23.2M.72-1.6V23.2" stroke-width=".19" stroke="#b3b6a4"/><path d="M-1.23 0H1.23" stroke="#c99d76" stroke-width=".55"/></g>
<use href="#via" transform="translate(5.278 -.13)"/>
<path d="M-5.05 42.1L-5.09 44.12" stroke="#d7a873" stroke-width=".52"/>
<g class="trayecto"><g stroke-linejoin="round" fill="none"><polyline stroke="#f0c271" stroke-width=".57" points="{traza(a[:rot+1])}"/><polyline stroke="#7ee1cd" stroke-width=".28" stroke-dasharray=".61 .42" points="{traza(a[rot:])}"/></g>
<g stroke="#f1ca7d" stroke-width=".27" fill="#192926"><circle cx="-23.23" cy="-4.80" r=".61"/><circle cx="-3.78" cy="39.11" r=".61"/></g></g>
<g font-family="Segoe UI, sans-serif" font-size="1.60" fill="#f3ecd9" style="paint-order:stroke;stroke:#182421;stroke-width:.35">
<text x="-17.3" y="3.94">Espera</text><text x="-.46" y="1.55">Sala</text><text x="8.24" y=".26">Servicio</text>
<text x="-39.1" y="18.73">Quiosco</text><text x="-39" y="-7.82">Barrio</text>
<text x="8.1" y="24.98">Toperas</text><text x="-16.5" y="32.48">Andén 1</text>
<path d="M-9.49 32H-5.3" stroke="#9bb2a8" stroke-width=".12"/>
<text x="8" y="17.6">Jardín</text><text x="-1.36" y="15.24">Plaza</text>
</g>
<rect x="-39.9" y="36.9" width="13.6" height="7.25" fill="#192926" fill-opacity=".92" stroke="#43594d" stroke-width=".08"/>
<rect x="9.7" y="38.1" width="12.6" height="5.52" fill="#192926" fill-opacity=".92" stroke="#43594d" stroke-width=".08"/>
<g fill="#dfdcc9" font-family="Consolas,monospace" font-size="1.42">
<g transform="translate(22.40 -11.12) rotate(9.67)"><path d="M0 -3 1 1 0 .35 -1 1Z" fill="#edd6a0"/><text x="-.38" y="2.85">N</text></g>
<g class="trayecto"><path d="M-38.2 39h4" stroke="#f0c271" stroke-width=".51"/><text x="-33.3" y="39.48">IDA</text>
<path d="M-38.2 42h4" stroke="#7ee1cd" stroke-width=".35" stroke-dasharray=".6 .4"/><text x="-33.3" y="42.48">VUELTA</text></g>
<path d="M11 41v1h10v-1" fill="none" stroke="#afbbaf" stroke-width=".2"/><text x="14" y="40.3">10 m</text>
</g>''')
 curvas=rod.pasos();sombras=rod.barridos()
 svg.append('<g class="giros" style="display:none" stroke-linejoin="round" pointer-events="none">')
 for nombre,tono,etq,altura in [('paso','#f7c679','Lateral',39),('calle_quiosco','#98ddcd','Quiosco',42)]:
  vi=' '.join(f'{x:.2f},{-y:.2f}' for x,y in curvas[nombre])
  ar=trazado(sombras[nombre])
  svg.append(f'<path fill="{tono}" fill-opacity=".29" stroke="{tono}" stroke-width=".08" d="{ar}"/><polyline fill="none" stroke="{tono}" stroke-width=".26" points="{vi}"/><path d="M-38.2 {altura}h3" stroke="{tono}" stroke-width=".52"/><text x="-34.3" y="{altura+.48}" fill="#f3ecd9" font-family="Segoe UI,sans-serif" font-size="1.47">{etq}</text>')
 svg.append('</g>')
 # Los números se ocultan al consultar el barrido de los coches.
 svg.append('<g class="localizaciones">')
 for item in fotos:
  p=local(item['feet']);f=local(item['target'])
  ang=math.degrees(math.atan2(f[0]-p[0],f[1]-p[1]))
  n=item['id']
  assert re.fullmatch('V[0-9]{2}',n)
  titulo=escape(item['title'])
  x,y={'V10':(-8.2,-17.16),'V08':(-.83,-20.56),'V06':(-29.68,1.96)}.get(n,p[:2])
  if np.linalg.norm(np.array([x,y])-p[:2])>.01:
   svg.append(f'<path d="M{x:.2f} {-y:.2f}L{p[0]:.2f} {-p[1]:.2f}" stroke="#ffe2a8" stroke-width=".12"/><circle cx="{p[0]:.2f}" cy="{-p[1]:.2f}" r=".31" fill="#ffe2a8" stroke="#1b2c26" stroke-width=".16"/>')
  svg.append(f'''<g class="lugar" data-shot="{n}" role="button" tabindex="0" aria-label="Abrir foto {n}, {titulo}" transform="translate({x:.3f} {-y:.3f})"><title>{n} · {titulo}</title><circle r="1.78" fill="transparent"/><path d="M-.62 -1.02L0 -2.04 .62 -1.02Z" transform="rotate({ang:.1f})" fill="#ffe2a8"/><circle class="pin" r="1.17" stroke="#ffdfa1" stroke-width=".16" fill="#202c27"/><text x="0" y=".43" font-family="Consolas,monospace" font-weight="600" font-size="1.35" text-anchor="middle" fill="#ffe5b1">{n[1:]}</text></g>''')
 return ''.join(svg)+'</g></svg>'
