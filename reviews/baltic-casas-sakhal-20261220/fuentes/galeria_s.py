"""Cuaderno local con originales del cliente, sin reescalar ni recomprimir la evidencia."""
from casas_s import *
from html import escape
from PIL import Image
def numero(q):return ('%.1f'%q).replace('.',',')
def album(caja,*visitas):
 r=T/caja;m=read(r/MAN)
 notas=read(F/'notas_s.json')
 assert notas['mapa']==m['mapa'] and m['malla_sin_regenerar']
 rev={};ejecuciones=[];paso=[]
 for v in visitas:
  p=read(E/v/'prueba.json')
  assert p['mapa']==m['mapa'] and p['liberado']and p['mundo']==m['mundo']
  assert p['estado']=='none'and not p['propio_activo'] and p['cierre']['run_retired']
  assert p['addons']==m['archivos']
  if p['prueba']['estado']=='ACCESOS_Y_FOTOS':
   assert p['prueba']['traza']==sha(E/v/'traza.json')
   paso.append(v)
  ejecuciones.append(dict(visita=v,acta=sha(E/v/'prueba.json'),imagenes={n:o['sha256']for n,o in p['imagenes'].items()},omitidas=p['prueba']['sin_foto'],carga=sha(E/v/'carga.json'),cerrado=True))
  for k,o in p['imagenes'].items():
   assert sha(E/v/'fotos'/(k+'.jpg'))==o['sha256']
   rev[k]=dict(o,visita=v)
 assert paso
 rutas=read(E/paso[-1]/'traza.json')['por_casa']
 fotos=notas['fotos']
 assert sorted(rev)==sorted(fotos)==['V'+str(k)for k in range(53,61)]
 assert len({r['sha256']for r in rev.values()})==8
 partes=[];reg={}
 for j,nombre in enumerate(('Ust-Luga','Begunitsy')):
  zona=notas['zonas'][j];tipo=zona['tipo']
  v=rutas[j];tag='ust'if not j else'beg'
  p=v['servidor'];assert p['localidad']==nombre and p['orden']==v['cliente']['orden']
  metros=p['metros'];n=len(v['puertas']);pasos=len(p['orden'])
  partes.append(f'<section id="{tag}"><div class="zona"><div><div class="mini"><em>0{j+1}</em> {escape(tipo)}</div><h2>{nombre}</h2></div><p>{escape(zona["texto"])}</p></div><div class="fotos">')
  for i in range(4):
   k='V'+str(53+i+j*4);a=rev[k];texto=fotos[k]
   src=E/a['visita']/'fotos'/(k+'.jpg');rel='Fotos/'+k+'.jpg'
   with Image.open(src)as im:assert list(im.size)==a['resolucion'] and im.format=='JPEG';im.verify()
   outdata(OUT/rel,src.read_bytes());assert sha(OUT/rel)==a['sha256']
   reg[k]=dict(ruta=rel,lugar=nombre,sha256=a['sha256'],resolucion=a['resolucion'],pie=texto[0],detalle=texto[1],pies=a['pies'],objetivo=a['foco'],visita=a['visita'])
   alt=escape(nombre+' · '+texto[0])
   partes.append(f'<figure><a href="{rel}" aria-label="Ampliar {alt}"><img width="{a["resolucion"][0]}" height="{a["resolucion"][1]}" src="{rel}" alt="{alt}"></a><figcaption><b>0{1+4*j+i}</b><span><strong>{escape(texto[0])}</strong>{escape(texto[1])}</span></figcaption></figure>')
  partes.append(f"""</div><div class="paso"><div>
<img width="704" height="606" src="{nombre}.svg" alt="Camino medido en {nombre} con el acceso hacia abajo">
<div class="leyenda"><span><i></i>Recorrido a pie</span><span><i></i>Giro de las puertas</span></div></div>
<div><div class="mini">Accesos · {nombre}</div><h3>{escape(zona['paso'])}</h3>
<dl><div><dt>Distancia recorrida</dt><dd>{numero(metros)} m</dd></div>
<div><dt>Puertas de paso</dt><dd>{n}</dd></div>
<div><dt>Cruces de umbral</dt><dd>{pasos}</dd></div></dl><p>{escape(zona["ruta"])}</p></div></div></section>""")
 total=sum(a['servidor']['metros']for a in rutas)
 html=f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Baltic · Dos casas de Sakhal</title><style>{(F/'casas.css').read_text('utf8')}</style></head>
<body><header><div class="barra"><a href="#inicio" class="marca"><svg viewBox="0 0 30 23" aria-hidden="true"><path d="M1 21 H29 M4 17V10L15 2L26 10V17 M13 17 V12 H17V17" fill="none" stroke="#faf7ed" stroke-width="2"/></svg>BALTIC</a><nav aria-label="Localidades"><a href="#ust"><span>01</span>Ust-Luga</a><a href="#beg"><span>02</span>Begunitsy</a></nav></div></header>
<main id="inicio"><div class="intro"><span class="mini">Cuaderno de campo &nbsp; / &nbsp; 20 dic 2026 &nbsp; / &nbsp; {m['mapa'][:8]}</span><h1>Dos casas de Sakhal</h1><p>Ocho capturas de DayZ y dos recorridos a pie. El personaje cruzó seis puertas y caminó {numero(total)} metros en total, sin contar el traslado de uno a otro.</p></div>
{''.join(partes)}</main>
<footer><p>La misión abrió las puertas desde el servidor y el personaje caminó con los controles de movimiento del juego. Las líneas verdes siguen su posición en el servidor. La calle queda abajo en ambos planos. La malla de navegación de la IA queda para el cierre del mapa.</p>
<div class="pie"><small>BALTIC · {m['mapa'][:8]} · {m['terreno']['objetos']:,} objetos</small><a href="#inicio">Volver arriba ↑</a></div></footer>
<dialog aria-label="Fotografía ampliada"><img alt=""><div class="pie"><p aria-live="polite"></p><div class="pistas"><a target="_blank" rel="noopener">Original</a><button type="button" data-prev aria-label="Anterior">←</button><button type="button" data-next aria-label="Siguiente">→</button><button type="button" data-close>Cerrar</button></div></div></dialog><script>{(F/'casas.js').read_text('utf8')}</script></body></html>"""
 outdata(OUT/'Galeria.html',html.replace('2,586,501','2.586.501').encode())
 resumen=dict(mapa=m['mapa'],mundo=m['mundo'],fotos_actuales=len(reg),anterior=0,fotos=reg,pruebas=ejecuciones,recorrido=paso[-1],metros=total,imagenes='DayZ',galeria=sha(OUT/'Galeria.html'))
 save(OUT/'Fotografias.json',resumen)
 paquete=r/'Baltic-Fotos.zip'
 files=['Galeria.html','Fotografias.json','Ust-Luga.svg','Begunitsy.svg']+[o['ruta']for o in reg.values()]
 if not paquete.exists():
  with zipfile.ZipFile(paquete,'x',zipfile.ZIP_DEFLATED)as z:
   for n in files:z.write(OUT/n,n)
 with zipfile.ZipFile(paquete)as z:
  assert z.namelist()==files and all(z.read(n)==(OUT/n).read_bytes()for n in files)
 outdata(OUT/paquete.name,paquete.read_bytes())
 print('Fotos',len(reg),sha(paquete),numero(total),flush=True)
if __name__=='__main__':album(*sys.argv[1:])
