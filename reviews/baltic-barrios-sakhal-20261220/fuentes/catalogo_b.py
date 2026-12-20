"""Fichas a partir de las matrices y de las rutas medidas en el WRP de la visita."""
from verificar_b import *
from html import escape
TEMAS={'lago':'Riberas','tren':'Ferrocarril','costa':'Costa','alto':'Laderas','parque':'Parques','bosque':'Bosque','mercado':'Mercado','cruce':'Cruces','huerto':'Huertos'}
def inventario(nativo,notas):
 p=T/nativo;ca=read(p/'camaras.json');ac=read(p/'accesos.json')
 assert ca['mundo']==ac['mundo']
 dic={v['id']:v for v in ac['casas']}
 datos=read(p/'registro.json')+read(p/'ajustes.json')
 vistas=[]
 for (id1,titulo,foco,dest),t in zip(ca['filas'],ca['datos'],strict=True):
  assert t['id']==id1
  k=t['sector'];casas=[]
  for d in datos:
   if d['k']!=k or 'tipo'not in d:continue
   v=dic[d['id']];assert v['ref']==d['ref']
   clase=d['clase'].split('_House_')[-1].split('_')[0]
   casas.append(dict(id=d['id'],letra=d['ref'][-1],ref=d['ref'],tipo=d['tipo'],sigla=clase,origen='Sakhal'if d['tipo'][0]=='s'else'Chernarus',xy=np.round(origen(d),1).tolist(),frente=d['ref']==t['ref'],puertas=len(v['puertas']),distancia=round(v['acceso_m'],1),margen=math.floor(v['margen']*100),peldaño=round(v['peldaño']*100,1),estado='Medido en el mapa',orden=v['orden']))
  assert sum(q['frente']for q in casas)==1
  a=next(q for q in casas if q['frente'])
  vistas.append(dict(id=id1,orden=id1[1:],zona=k,lugar=POB[k]['nombre'],tema=TEMAS[BARRIO[k]['tema']],toma=a['letra'],posicion=a['xy'],texto=notas.get(id1,''),casas=casas,plano='Planos/'+k+'.svg',foto='Fotos/'+id1+'.jpg'))
 assert len({v['zona']for v in vistas})==44 and len({c['ref']for v in vistas for c in v['casas']})==115
 return vistas
def documento(data,fav,metros,idmap):
 def lugar(v):return escape(v['lugar'])
 def tarjeta(v):
  uid=v['id'];t=escape(v['texto'])
  return f"""<figure data-id="{uid}"><a href="{v['foto']}" title="Ampliar {lugar(v)}"><img alt="{lugar(v)}. {t}" width="1600" height="900" loading="lazy" src="{v['foto']}"><span>{uid[1:]}</span></a>
<figcaption><div class="nombre"><h3>{lugar(v)}</h3><span>{escape(v['tema'])}</span></div><p>{t}</p>
<button data-ver="{uid}">Ver accesos <span aria-hidden="true">↗</span></button></figcaption></figure>"""
 cards=''.join(tarjeta(v)for v in data)
 texto=json.dumps(data,ensure_ascii=False,allow_nan=False).replace('</','<\\/')
 temas=''.join(f'<option>{escape(n)}</option>'for n in sorted(set(v['tema']for v in data)))
 lista=''.join(f'<option value="{v["id"]}">{lugar(v)} · Foto {v["orden"]}</option>'for v in sorted(data,key=lambda q:q['lugar'].casefold()))
 style=(F/'barrios.css').read_text('utf8')
 js=(F/'barrios.js').read_text('utf8')
 total=('%.1f'%metros).replace('.',',')
 return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Casas del Báltico · 44 localidades de Baltic</title><style>{style}</style></head>
<body id="inicio">
<header><div class="marca"><span class="sello" aria-hidden="true">◩</span>BALTIC <i></i><span class="sub">Diario de terreno</span></div>
<nav><a href="#fotos">47 fotos</a><a href="#prueba">Recorridos</a><button id="situar">Mapa</button></nav></header>
<main><section id="visita" aria-label="Explorar por ubicación">
<div class="intro"><div><p class="rotulo">DAYZ &nbsp; / &nbsp; SAKHAL Y CHERNARUS</p><h1>Casas del Báltico</h1></div>
<div class="indices"><label for="sitio">Ir a una localidad</label><select id="sitio">{lista}</select></div></div>
<div class="escena">
<div><div class="visor">
<button id="grande" aria-label="Abrir vista a pantalla completa"><img id="imagen" alt=""><span aria-hidden="true">⤢</span></button>
</div>
<div class="control"><div id="modos" role="group" aria-label="Vista y planos"></div><div class="avanza"><button data-paso="-1" aria-label="Foto anterior">←</button><span id="cuenta"></span><button data-paso="1" aria-label="Foto siguiente">→</button></div></div></div>
<aside aria-live="polite"><div class="rotulo" id="tema"></div><h2 id="nombre"></h2>
<p id="pie"></p><div id="ficha"></div>
<div class="mini"><button id="localizar" aria-label="Situar esta casa en el mapa"><img src="Mapa.png" alt=""><span></span></button><div><div class="rotulo">POSICIÓN DE LA CASA</div><b id="coordenadas"></b><br><a id="original" href="" target="_blank" rel="noopener">Abrir original ↗</a></div></div></aside>
</div></section>
<section id="fotos"><div class="grupo"><div><p class="rotulo">44 LOCALIDADES &nbsp; / &nbsp; 115 VIVIENDAS</p><h2>Desde el camino</h2></div>
<div class="filtros"><input type="search" aria-label="Buscar localidad" id="busca" placeholder="Buscar localidad"><select id="filtro" aria-label="Filtrar por entorno"><option value="">Todos los entornos</option>{temas}</select></div></div>
<div class="linea"><span id="resultado" role="status"></span><button id="limpia">Quitar filtros</button></div>
<div class="lista">{cards}</div></section>
<section id="prueba"><div><p class="rotulo">COMPROBACIÓN EN DAYZ</p><h2>Dos recorridos a pie</h2><p>El personaje recorrió {total} m en total por los dos interiores y sus umbrales. El servidor abrió ocho puertas. Las trazas del cliente y del servidor coinciden en el orden de paso. El traslado entre localidades se excluye de la distancia.</p>
<div class="cta"><button data-casa="L0092-B">Tosno · B ↗</button><button data-casa="L2124-A">Mgá · A ↗</button></div></div>
<div><p class="rotulo">CÓMO LEER LOS PLANOS</p><p>La vista de barrio sitúa en ocre las casas de Sakhal y en verde las de Chernarus. Las líneas discontinuas unen cada calle con la entrada y el número señala la cámara.</p><p>En el interior, la línea verde indica el recorrido calculado para cada modelo. Se midieron 351 puertas en las 115 viviendas. Las fotos muestran las 47 casas de Sakhal y parte de las casas vecinas.</p></div></section>
</main><footer><span>BALTIC &nbsp; / &nbsp; {idmap[:8]} · Malla de navegación pendiente</span><a href="#inicio">Volver arriba ↑</a></footer>
<dialog id="amplia" aria-label="Vista ampliada"><div id="amedia"><img alt=""></div><div class="control"><div class="visorpie"><strong></strong><a target="_blank" rel="noopener">Original ↗</a></div><div class="avanza"><button data-flecha="-1" aria-label="Anterior">←</button><button data-flecha="1" aria-label="Siguiente">→</button><button data-cerrar>Cerrar</button></div></div></dialog>
<dialog id="mapa" aria-label="Posiciones de las localidades"><div class="control"><strong>Selecciona una localidad</strong><button data-cerrar>Cerrar</button></div><div id="globo"><img alt="Mapa de Baltic con el norte arriba" src="Mapa.png"></div><div id="ubicacion" aria-live="polite"></div><div id="cercanas" aria-label="Localidades cercanas" role="group" hidden></div></dialog>
<script>const album={texto},favorita={json.dumps(fav)};{js}</script></body></html>""".encode('utf-8')
