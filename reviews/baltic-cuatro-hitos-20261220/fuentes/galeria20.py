"""Galería portátil de todos los fotogramas verificados, con versión y coordenadas."""
from pathlib import Path
import hashlib,sys,zipfile,json,io
from html import escape as esc
from PIL import Image
from campo20 import F,EV,PLAN,read,sha,code,outdata,DAT
OUT=PLAN.parent.parent/'Baltic-Cuatro-Hitos'
sectores=[
 ('W','Narva','La aduana de la orilla alta','El portón cierra el ramal de inspección. La carretera y la acera pasan por el lado del río. El mostrador de rodillos queda frente a la garita.'),
 ('E','Ivangórod','La oficina de pasaportes','La torre mira al puente. Dos escaleras independientes dan acceso a la oficina. En el patio queda un carro de equipajes a medio descargar.'),
 ('K','Koporye','El camino al recinto','Desde el control se cruza la vaguada por el puente de piedra y se llega al patio. La vía del tren, el apeadero, la isba y la casa de baños quedan fuera del recinto.'),
 ('M','Mgá','El puesto de señales','El lado de acceso se abre hacia el pueblo y la escalera exterior da a los carriles. La salida posterior tiene un enlace corto entre el umbral y la tierra.'),
 ('G','Gdov','El ahumadero del lago','La puerta lateral conecta la sala de hornos con el patio de tendido. Una franja de suelo pisado acompaña el paso de cajas.'),
 ('S','Shlisselburg','El varadero del Ládoga','Los carriles bajan de la nave al agua. En el interior, la barca se apoya en caballetes entre el cabrestante, el equipo de vapor y los útiles de calafateo.')]
sectores.extend([
 ('J','Oficios 01 a 06','Paradas, plazas y patios','El pez de vidrio marca la parada. En Moskovski abre el quiosco de prensa. Las piezas de los oficios continúan junto al ahumadero, la capitanía, el puesto de señales y la casa de cultura.'),
 ('T','Oficios 07 a 16','Del golfo al taller','Los buzones de las dachas, el semáforo de temporal y el vestidor del paseo dan paso a los oficios del interior. La última imagen muestra la piedra a medio tallar junto a la plantilla del restaurador.')])
pins=[('F','Narva · Ivangórod',2417.1,6889.9,False),('K','Koporye',4908.,8850.,True),('M','Mgá',10548.5,9060.3,True),('S','Shlisselburg',10834.5,10361.,True),('G','Gdov',1281.74,3194.8,False)]
def fotos(visitas):
 docs={};pics=[];keys={};apuntes=read(F/'notas-vistas.json')
 for i in visitas:
  p=EV/('visita'+i)
  v=read(p/'prueba.json');o=read(p/'orientacion.json')
  assert v['liberado']and not v['propio_activo'] and v['estado']=='none'
  docs[i]=v
  for k,q in sorted(v['imagenes'].items()):
   foto=p/'fotos'/(k+'.jpg');b=foto.read_bytes()
   assert code(b)==q['sha256']
   with Image.open(io.BytesIO(b))as im:
    assert tuple(q['resolucion'])==im.size
    im.verify()
   num=int(k[1:]);s=next(m for t,m in [(9,'K'),(13,'M'),(16,'G'),(19,'S'),(22,'W'),(25,'E'),(26,'W'),(27,'E'),(33,'J'),(43,'T')] if num<=t)
   nombre=o['names'][k]
   ruta='Capturas/'+i+'-'+k+'-'+s+'.jpg'
   outdata(OUT/ruta,b)
   registro=dict(toma=k,zona=s,titulo=nombre,mapa=v['mapa'],mundo=v['mundo'],posicion=q['pies'],objetivo=q['foco'],tamano=q['resolucion'],sha256=q['sha256'],archivo=ruta,visita=i)
   registro['lectura']=apuntes[i][k]
   pics.append(registro)
   # La toma frontal permite ver los dos accesos. La trasera documenta la distancia al agua.
   if not (k=='V36'and i=='35'and k in keys and keys[k]['mapa']==v['mapa']):keys[k]=registro
 assert len(pics)==len(set(r['sha256']for r in pics))
 assert set(keys)=={'V%02d'%j for j in range(1,44)}
 final=docs[visitas[-1]]['mapa']
 for r in pics:
  r['estado']='anterior'if r['mapa']!=final else 'actual'
  r['esta_version']=r['mapa']==final
  if r!=keys[r['toma']]:r['estado']='comparación'
 return pics,keys,final
def figura(o,triple):
 img=o['archivo'];k=o['toma'];t=esc(o['titulo'])
 x,y,z=o['posicion'];m=o['mapa'][:8]
 estado={'actual':'Entrega','anterior':'Visita anterior','comparación':'Encuadre anterior'}[o['estado']]
 if o['visita']=='31'and k in ('V03','V10'):estado='Ramas en primer plano'
 if o['estado']=='comparación'and k=='V12':estado='Antes de retirar las ramas del paso'
 if o['visita']=='32'and k=='V10':estado='Antes de corregir el rótulo'
 if o['estado']=='comparación'and k=='V13':estado='Panel previo'
 if o['estado']=='comparación' and o['esta_version']:estado='Otro ángulo · Entrega'
 info=f'{estado} · {m} · X {x:.0f} / Z {z:.0f}'
 a=t
 return f"""<figure class="{'t'if triple else 'par'}"><a data-foto href="{img}" data-v="{o['estado']}" data-entrega="{int(o['esta_version'])}" aria-label="Ampliar {a}"><img width="1600" height="900" loading="lazy" decoding="async" alt="{a}" src="{img}"></a><figcaption><div class="num">{k}</div><div><h3>{t}</h3><p class="nota">{esc(o['lectura'])}</p><div class="meta">{info}</div></div></figcaption></figure>"""
def serie(k,nom,h,t,imgs):
 n=len(imgs)
 if not n:return ''
 tri=n%2
 a=''.join(figura(o,i<3 and tri and n>2)for i,o in enumerate(imgs))
 return f"""<section data-zona="{k}"><hgroup><div><div class="num">{nom} / {n:02d} fotos</div><h2>{h}</h2></div><p>{t}</p></hgroup><div class="serie">{a}</div></section>"""
def pagina(visitas):
 lista,keys,fin=fotos(visitas)
 firma=fin[:8]
 reciente=sum(o['mapa']==fin for o in lista)
 carta=''
 for s,t,x,z,inv in pins:
  carta+=f'<button data-grupo="{s}" class="pin{" rev"if inv else ""}" type="button" style="left:{100*x/12288:.4f}%;top:{50+116*(.5-z/12288):.4f}%"><span>{t}</span></button>'
 carta+='<div id="red" hidden>'
 for q in read(OUT/'Baltic-Hitos.json')['oficios']:
  k=q['numero'];x,y,z=q['centro']
  leyenda=esc(q['localidad']+' · '+q['nombre'])
  carta+=f'<button type="button" class="punto" title="{leyenda}" aria-label="{leyenda}" style="left:{100*x/12288:.4f}%;top:{50+116*(.5-z/12288):.4f}%" data-id="V{27+k}">{k:02d}</button>'
 carta+='</div>'
 grupos=[('*','Todo'),('ultima','Solo '+firma),('J','01–06'),('T','07–16'),('F','Frontera'),('K','Koporye'),('M','Mgá'),('G','Gdov'),('S','Shlisselburg'),('A','Comparar')]
 nav=''.join(f'<button data-grupo="{k}" aria-pressed="{str(k=="*").lower()}">{n}</button>'for k,n in grupos)
 sec=''
 for k,nom,h,t in sectores:
  sec+=serie(k,nom,h,t,[r for j,r in sorted(keys.items())if r['zona']==k])
 sec+=serie('A','Archivo','Vistas anteriores','Aquí están las tomas alternativas de esta entrega y las versiones previas, incluidos los encuadres tapados por hojas. Cada foto identifica la versión del mapa.',[r for r in lista if r['estado']=='comparación'])
 css=(F/'cuatro.css').read_text('utf8')
 js=(F/'cuatro.js').read_text('utf8')
 pagina=f"""<!doctype html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Baltic · La frontera y los oficios</title>
<style>{css}
[hidden]{{display:none!important}}.carta{{aspect-ratio:1.16}}.num{{white-space:nowrap}}.tools .txt{{min-width:0}}#cambiar{{font-size:.87rem;border:1px solid #89a79e;padding:.15rem .55rem}}dialog img{{width:100%;height:auto}}.actual figure:last-child:nth-child(odd){{grid-column:span 6}}@media(max-width:620px){{.tools{{gap:1px}}.tools button,.tools a{{min-width:2.1rem}}#cambiar{{padding:.1rem .24rem}}}}.actual .serie figure:only-child{{grid-column:span 6}}@media(max-width:450px){{.pin span{{font-size:10px}}}}
</style>
<body id="inicio"><header><div class="wrap"><div class="brand"><span>Baltic / 12 km</span><span>20.12.2026 · DayZ</span></div>
<div class="entrada"><div class="intro"><span class="caps">Recorrido visual · {firma}</span><h1>La frontera y<br>los oficios</h1>
<p>Seis lugares y dieciséis oficios vistos desde el juego. Hay {reciente} fotos de esta entrega y {len(lista)-reciente} de revisiones anteriores. Cada imagen conserva la versión y la posición desde la que se tomó.</p>
<dl><div><dt>Oficios</dt><dd>16</dd></div><div><dt>Encuadres</dt><dd>{len(keys)}</dd></div><div><dt>Originales</dt><dd>{len(lista)}</dd></div></dl></div>
<div class="mapa"><div class="carta"><img src="Carta.webp" alt="Mapa de Baltic, con el norte arriba">{carta}</div><div class="mapnote"><button id="modomapa" type="button" aria-pressed="false">Mostrar los 16 oficios</button><span>Selecciona un punto · N ↑</span></div></div></div></div></header>
<nav aria-label="Filtrar galerías"><div class="wrap">{nav}<a href="Oficios.html">Modelos 3D</a><a href="Fotografias.json">Índice</a></div></nav>
<main class="wrap">{sec}</main>
<footer class="wrap"><p>Las fotos se guardan en la resolución original, sin recortes ni retoques. Al abrir una foto puedes cambiar de vista con las flechas y cerrar con Escape. Si un punto se ha fotografiado varias veces, el botón de comparación recorre todas sus versiones. El índice documenta la huella SHA-256 de cada archivo.</p>
<p>La comprobación de paso pertenece al mapa compilado. La navegación de IA se actualizará al cerrar la geometría.</p><a class="top" href="#inicio">Volver a la carta ↑</a></footer>
<dialog aria-label="Fotografía ampliada"><img alt=""><div class="tools"><div class="txt" aria-live="polite"></div><button id="cambiar" hidden>Cambiar</button><button id="anterior" aria-label="Anterior">←</button><button id="siguiente" aria-label="Siguiente">→</button><a id="original" title="Archivo original" target="_blank" rel="noopener" aria-label="Archivo original">↗</a><button id="cierre" aria-label="Cerrar">×</button></div></dialog>
<script>{js}</script></body></html>"""
 return pagina,lista,fin

def entrega(visitas):
 page,lista,version=pagina(visitas)
 nombres=['Galeria.html','Fotografias.json','Carta.webp','Oficios.html']+[r['archivo']for r in lista]
 assert len(nombres)==len(set(nombres)) and page.count('data-foto href=')==len(lista)
 for r in lista:assert page.count('href="'+r['archivo']+'"')==page.count('src="'+r['archivo']+'"')==1
 carta=DAT/'carta.webp'
 if carta.exists():b=carta.read_bytes()
 else:
  with zipfile.ZipFile(PLAN)as z:b=z.read('10-Carta.webp')
 assert code(b)=='9195833b55629b14b28a26fdd8526a06b2b7e9ed2f341542bd1e563afeed8608'
 with Image.open(io.BytesIO(b))as im:assert im.size==(3072,3072)
 outdata(OUT/nombres[2],b)
 outdata(OUT/nombres[0],page.encode())
 outdata(OUT/nombres[1],(json.dumps(dict(mapa=version,fotografias=lista),ensure_ascii=False,indent=2)+'\n').encode())
 arch=OUT/'Baltic-Fotos.zip'
 if not arch.exists():
  with zipfile.ZipFile(arch,'x')as z:
   for n in nombres:z.write(OUT/n,n)
 with zipfile.ZipFile(arch)as z:
  assert z.namelist()==nombres and z.testzip()is None
  for n in nombres:assert z.read(n)==(OUT/n).read_bytes()
 print(len(lista),'tomas',version,sha(arch),arch.stat().st_size)
if __name__=='__main__':entrega(sys.argv[1:]or ['31','32','33','35'])
