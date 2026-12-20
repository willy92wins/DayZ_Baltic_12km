"""Galería portátil de Kingisepp. Fotos estables en primera persona y renders de taller por separado."""
import plaza as pk
from kingisepp import *
from html import escape as h
import re
from PIL import Image
from lxml import html
F=pk.F0
OUT=pk.VISO
E=pk.EV
def cambio(pares):
 if not pares:return ''
 def grupo(cab,l):
  return f'<optgroup label="{cab}">'+''.join(f'<option value="{i}">{h(pares[i]["etiqueta"])}</option>'for i in l)+'</optgroup>'
 sels=grupo('Desde el mapa anterior',range(8))+grupo('Últimos retoques',range(8,12))
 return f"""<div class="comp" id="cambios">
  <div><span class="micro amber">DayZ &nbsp; / &nbsp; Los mismos puntos</span><h2>Antes y ahora</h2>
  <p>Arrastra la línea para ver qué cambió en cada sitio. Los ocho primeros pares parten del mapa anterior. Los cuatro últimos muestran cómo se corrigieron el borde del patio y las hierbas. La postura y la luz pueden variar.</p>
  <label for="par" class="micro">Punto de vista</label><select id="par">{sels}</select>
  <div><a id="ir-antes" href="{pares[0]['antes']}" target="_blank" rel="noopener">Foto anterior ↗</a><a id="ir-ahora" href="{pares[0]['ahora']}" target="_blank" rel="noopener">Foto actual ↗</a></div></div>
  <div><div class="contraste"><img id="ahora" src="{pares[0]['ahora']}" alt="Versión actual"><img class="pre" id="antes" src="{pares[0]['antes']}" alt="Versión anterior"><i aria-hidden="true" class="linea"></i>
  <small class="pretag">Antes</small><small class="posttag">Ahora</small><input type="range" min="0" max="100" step="1" value="47" id="nivel" aria-label="Proporción de la foto anterior"></div>
  <div class="showmore"><button data-delta="100">Antes</button><button data-delta="50">Mitad</button><button data-delta="0">Ahora</button><span id="lugar"></span></div></div></div>"""
def foto(q,hero=False):
 k=q['id'];p=q['archivo'];t=h(q['titulo']);src=q['origen'];zona=q['sector']
 mat='Mercado' if zona=='K01' else 'Almacén'
 titulo=src+' · '+mat
 if src=='DayZ':titulo+=' · '+q['etapa']+' · '+q['mapa'][:8]
 crea=f'<a data-clave="{k}" href="{h(p)}" data-nota="{h(titulo)}" '
 if hero:return crea+f'class="hero"><img src="{h(p)}" alt="{t}"><div class="over"><h3>{mat} · {t}</h3><span>{h(titulo)} ↗</span></div></a>'
 w,y=q['resolucion']
 fase=q.get('etapa','')
 et=h(k+(' · '+('Entrega'if fase=='Final'else fase)if fase else ''))
 return crea+f'class="card" data-visita="{h(fase)}"><div class="frame"><img style="--ratio:{w}/{y}" width="{w}" height="{y}" src="{h(p)}" loading="lazy" decoding="async" alt="{t}"><span class="tag">{et}</span></div><div class="caption"><b>{t}</b><span>{w} × {y} ↗</span></div></a>'
def paquete(nombre,filas,pagina,manifest,otro=()):
 ruta=OUT/nombre
 lista=[pagina,manifest,*otro]+[a['archivo']for a in filas]
 firmas={x:sha(OUT/x)for x in lista}
 assert len(firmas)==len(lista)
 if not ruta.exists():
  with zipfile.ZipFile(ruta,'x')as z:
   for n in lista:
    entry=zipfile.ZipInfo(n,(2026,12,19,0,0,0));z.writestr(entry,(OUT/n).read_bytes())
 with zipfile.ZipFile(ruta)as z:
  assert z.namelist()==lista
  for x,pin in firmas.items():assert code(z.read(x))==pin
 return dict(nombre=nombre,sha256=firma(ruta),bytes=ruta.stat().st_size)
def pagina(filas,entrada,cabecera,tag,archivo,zipname,nota,otros=(),pares=(),revision=()):
 portada,=[q for q in filas if q['id']==entrada]
 secciones=[];sel=[('K01','Mercado'),('K02','Almacén')]
 juego=any(x['origen']=='DayZ' for x in filas)
 if juego and any(x['origen']=='Blender'for x in filas):sel=[('Final','Última visita'),('DayZ','DayZ'),('Blender','Blender')]+sel
 toggles=''.join(f'<button data-sel="{k}" aria-pressed="false">{h(n)}</button>'for k,n in sel)
 for q in filas:
  p=OUT/q['archivo'];assert sha(p)==q['sha256'] and p.resolve().is_relative_to(OUT.resolve())
  with Image.open(p)as im:q['resolucion']=list(im.size)
 for src in ['DayZ','Blender']:
  for k in KM:
   cards=[u for u in filas if u['origen']==src and u['sector']==k]
   if not cards:continue
   mercado=k=='K01'
   tit=('La plaza y el mercado' if mercado else 'El almacén y la vía') if src=='DayZ'else('Oficios de la plaza' if mercado else 'La playa de carga')
   descr={('DayZ','K01'):'Frente al toldo se ven los precios del día. Al otro lado de la calle, la acera une la tienda, el quiosco y la parada. Tras el mercado, el banco mira al río.',('DayZ','K02'):'Dos puertas dan al andén. Las rampas conducen al patio de reparto, con el cobertizo a un lado de la escalera y la oficina al otro.',('Blender','K01'):'El carro, la pizarra y la bicicleta se ven de cerca en la escena del mercado. Los planos grises representan el terreno y la calle.',('Blender','K02'):'La cubierta de chapa protege los bultos del patio. Las traviesas quedan entre la barandilla de la rampa y el andén, que aquí aparece en gris.'}[src,k]
   marca=('Primera persona' if src=='DayZ'else 'Materiales locales'if juego else 'Estudio con materiales locales')
   bloque=''.join(foto(q)for q in cards)
   secciones.append(f'<section data-zona="{k}" data-fuente="{src}"><div class="row"><div><span class="micro amber">{src} · {marca} · {len(cards):02d}</span><h2>{tit}</h2></div><p>{descr}</p></div><div class="grid">{bloque}</div></section>')
 tmp=(F/'cuaderno_r.html').read_text('utf8')
 if pares:
  from orientar_r import incluir
  tmp=tmp.replace('>Ver fotografías ↓</a>', '>Ver fotografías ↓</a><a href="#cambios" class="call">Antes y ahora ↗</a>')
 tmp=tmp.replace('@@CAMBIO@@',cambio(pares)).replace('@@PARES@@',json.dumps(pares,ensure_ascii=False)).replace('@@SUBIR@@','#top')
 if pares:
  from testigos_r import desplegar
  tmp=desplegar(incluir(tmp,filas),revision,filas)
 indice=Path(archivo).stem+'-fotos.json'
 for v,t in [('VERSION',h(cabecera)),('CUBIERTA',foto(portada,True)),('FILTROS',toggles),('SECCIONES',''.join(secciones)),('NOTA',h(nota)),('INDICE',indice)]:
  assert tmp.count('@@'+v+'@@')==1
  tmp=tmp.replace('@@'+v+'@@',t)
 assert '@@'not in tmp
 doc=html.fromstring(tmp)
 assert len(doc.xpath('//a[@class="card"]'))==len(filas)==len(set(f['id']for f in filas))==len(set(f['sha256'] for f in filas))
 assert len(set(doc.xpath('//*[@id]/@id')))==len(doc.xpath('//*[@id]'))
 assert {v['archivo']for v in filas}<=set(doc.xpath('//img/@src'))
 for orig in doc.xpath('//img/@src'):assert (OUT/orig).is_file()
 save(OUT/indice,dict(identidad=tag,nota=nota,vistas=filas,comparaciones=pares,primera=revision))
 p=put(OUT/archivo,tmp.encode())
 for u in doc.xpath('//a/@href'):
  if not u.startswith('#'):assert (OUT/u).is_file()
 q=paquete(zipname,filas,archivo,indice,otros)if zipname else None
 print(p,len(filas),q,flush=True)
 save(E/('galeria-'+Path(archivo).stem+'.json'),dict(pagina=p.name,sha=sha(p),registro=indice,huella=sha(OUT/indice),fotos=len(filas),comparaciones=len(pares),zip=q))
