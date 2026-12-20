"""Galería portátil de Kingisepp. Renders y capturas conservados byte por byte."""
from kingisepp import *
from html import escape as h
import re
from PIL import Image
from lxml import html
def foto(q,hero=False):
 k=q['id'];p=q['archivo'];t=h(q['titulo']);src=q['origen'];zona=q['sector']
 mat='Mercado' if zona=='K01' else 'Almacén'
 titulo=src+' · '+mat
 resp='Vistas de taller'if src=='Blender'else 'Primera persona'
 if src=='DayZ':titulo+=' · '+q['mapa'][:8]
 crea=f'<a data-clave="{k}" href="{h(p)}" data-nota="{h(titulo)}" '
 if hero:return crea+f'class="hero"><img src="{h(p)}" alt="{t}"><div class="over"><h3>{mat} · {t}</h3><span>{h(src)} ↗</span></div></a>'
 w,y=q['resolucion']
 return crea+f'class="card"><div class="frame"><img style="--ratio:{w}/{y}" width="{w}" height="{y}" src="{h(p)}" loading="lazy" decoding="async" alt="{t}"><span class="tag">{k}</span></div><div class="caption"><b>{t}</b><span>{w} × {y} ↗</span></div></a>'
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
def pagina(filas,entrada,cabecera,tag,archivo,zipname,nota,otros=()):
 portada,=[q for q in filas if q['id']==entrada]
 secciones=[];sel=[('K01','Mercado'),('K02','Almacén')]
 juego=any(x['origen']=='DayZ' for x in filas)
 if juego and any(x['origen']=='Blender'for x in filas):sel=[('DayZ','DayZ'),('Blender','Blender')]+sel
 toggles=''.join(f'<button data-sel="{k}" aria-pressed="false">{h(n)}</button>'for k,n in sel)
 for q in filas:
  p=OUT/q['archivo'];assert sha(p)==q['sha256'] and p.resolve().is_relative_to(OUT.resolve())
  with Image.open(p)as im:q['resolucion']=list(im.size)
 for src in ['DayZ','Blender']:
  for k in KM:
   cards=[u for u in filas if u['origen']==src and u['sector']==k]
   if not cards:continue
   mercado=k=='K01'
   tit=('La plaza y el mercado' if mercado else 'El almacén y la vía') if src=='DayZ'else('Mercado cubierto' if mercado else 'Almacén ferroviario')
   descr={('DayZ','K01'):'Desde la calle, el recorrido pasa entre los puestos y sale por la escalera hacia el río. A un lado del pabellón arranca la rampa de reparto.',('DayZ','K02'):'Dos puertas dan al andén. En los laterales, las rampas comunican los extremos del almacén. La oficina abre al patio de mercancías.',('Blender','K01'):'La bóveda de chapa, la luz cenital y los arcos enmarcan los puestos. La balanza y el toldo vencido se leen de cerca.',('Blender','K02'):'El ladrillo, la madera de las correderas y la cubierta usan materiales de DayZ. El plano gris representa la posición del andén existente.'}[src,k]
   marca=('Primera persona' if src=='DayZ'else 'Materiales locales'if juego else 'Estudio con materiales locales')
   bloque=''.join(foto(q)for q in cards)
   secciones.append(f'<section data-zona="{k}" data-fuente="{src}"><div class="row"><div><span class="micro amber">{src} · {marca} · {len(cards):02d}</span><h2>{tit}</h2></div><p>{descr}</p></div><div class="grid">{bloque}</div></section>')
 tmp=(F/'galeria_k.html').read_text('utf8')
 if juego:
  tmp=tmp.replace('>Índice de imágenes</a>', '>Índice de imágenes</a><a href="Evolucion.html">Comparar acabados ↗</a>').replace('>Ver fotografías ↓</a>', '>Ver fotografías ↓</a><a href="Evolucion.html">Antes y después ↗</a>').replace('Estudio con materiales locales','Materiales locales')
 if juego and archivo=='index.html':tmp=tmp.replace('Evolucion.html','Comparar.html')
 indice=Path(archivo).stem+'-fotos.json'
 for v,t in [('VERSION',h(cabecera)),('CUBIERTA',foto(portada,True)),('FILTROS',toggles),('SECCIONES',''.join(secciones)),('NOTA',h(nota)),('INDICE',indice)]:
  assert tmp.count('@@'+v+'@@')==1
  tmp=tmp.replace('@@'+v+'@@',t)
 assert '@@'not in tmp
 doc=html.fromstring(tmp)
 assert len(doc.xpath('//a[@class="card"]'))==len(filas)==len(set(f['id']for f in filas))==len(set(f['sha256'] for f in filas))
 assert len(set(doc.xpath('//*[@id]/@id')))==len(doc.xpath('//*[@id]'))
 assert set(doc.xpath('//img/@src'))=={v['archivo']for v in filas}
 save(OUT/indice,dict(identidad=tag,nota=nota,vistas=filas))
 p=put(OUT/archivo,tmp.encode())
 for u in doc.xpath('//a/@href'):
  if not u.startswith('#'):assert (OUT/u).is_file()
 q=paquete(zipname,filas,archivo,indice,otros)if zipname else None
 print(p,len(filas),q,flush=True)
 save(E/('galeria-'+Path(archivo).stem+'.json'),dict(pagina=p.name,sha=sha(p),registro=indice,huella=sha(OUT/indice),fotos=len(filas),zip=q))
def estudio():
 data=read(E/'estudio.json')
 pagina(data,'K01-puerta','Blender 5.1 · Taller de materiales','K01 K02','Estudio.html','Kingisepp-Estudio.zip','Las escenas se han vuelto a abrir en Blender para renderizar los dos modelos. Usan los materiales de la instalación local. El terreno y la sección de andén en gris son guías de escala. En el mapa los sustituye el entorno real de Baltic.')
def taller():
 data=read(E/'estudio-final.json')
 pagina(data,'K01-puerta','Blender 5.1 · Escenas finales de Kingisepp','K01 K02','Taller.html',None,'Vista de las dos escenas editables con las texturas de la instalación de DayZ. El terreno, la calle, el frente de la tienda y el andén grises son referencias de altura. Las fotografías del juego se presentan por separado.')
def comparar():
 texto=(F/'galeria_k.html').read_text('utf8')
 css=texto.partition('<style>')[2].partition('</style>')[0]
 css+=' .pareja{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.pareja a{color:inherit;text-decoration:none}.pareja img{aspect-ratio:1.62;object-fit:contain;background:#0e1516}.pareja span{display:block;color:var(--gold);margin-bottom:10px}@media (max-width:680px){.pareja{grid-template-columns:1fr}}'
 tit='Kingisepp · Evolución de los modelos'
 bloques=[]
 for edificio,a,b,descripcion in [('Mercado','Portada','K01-frente','Los arcos tienen un borde más fino. El cinc y el ladrillo usan los acabados del juego. En la acera hay un puesto, bancos y dos farolas.'),('Almacén','Muelle','K02-via','El portón cambia a tablas azules con pintura gastada. La cubierta de fibrocemento, el ladrillo y el hormigón de carga comparten la escala del barrio.')]:
  pareja=''
  for f,t in [(a,'Versión inicial'),(b,'Acabado actual')]:
   src='Estudio/'+f+'.png'
   assert (OUT/src).is_file()
   pareja+=f'<a href="{src}" target="_blank" rel="noopener"><span class="micro">{t} ↗</span><img src="{src}" alt="{edificio} · {t}"></a>'
  bloques.append(f'<div class="row"><h2>{edificio}</h2><p>{descripcion}</p></div><div class="pareja">{pareja}</div>')
 pagina='<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+tit+'</title><style>'+css+'</style><body><main class="wrap"><header class="top"><div class="word">BALTIC</div><span class="micro">Estudio de materiales</span></header><div class="intro"><h1>Kingisepp</h1><p>Dos etapas en Blender. Los encuadres son próximos y pueden variar ligeramente. El fondo gris sirve para comprobar apoyos y alturas. Abre cada imagen para verla a tamaño completo.</p></div>'+''.join(bloques)+'<footer class="bottom">Mercado cubierto y almacén ferroviario · Sector 06</footer></main></body></html>'
 put(OUT/'Evolucion.html',pagina.encode())
 return ['Evolucion.html','Estudio/Portada.png','Estudio/Muelle.png']
def mundo(caja,hito='V02'):
 m=read(Z/caja/ALB);data=read(E/('tomas-'+m['mapa'][:8]+'.json'))
 rows=[]
 for k,u in sorted(data['fotos'].items()):
  b=data['etiquetas'][k];n=data['fuentes'][k]
  assert read(E/n/'prueba.json')['mapa']==m['mapa']
  rows.append(dict(id=k,titulo=b['titulo'],sector=b['zona'],origen='DayZ',archivo='DayZ/'+m['mapa'][:8]+'/'+k+'.jpg',mapa=m['mapa'],sesion=n,sha256=u['sha256'],pies=u['pies'],foco=u['foco'],real=u['leidos'][0][:3]))
 assert len(rows)==19
 from cambios_k import comparar_final
 info=read(E/'estudio-final.json')
 pagina(rows+info,hito,'DayZ · '+m['mapa'][:8]+' · 19 fotografías y 16 renders',m['mapa'],'index.html','Kingisepp-Fotos.zip','Las fotografías de DayZ se tomaron en los puntos indicados de Baltic. La misión coloca al jugador en cada punto. Las escenas de Blender usan texturas locales del juego y referencias grises de suelo y andén. Los originales se pueden abrir a tamaño completo.',comparar_final(rows+info))
if __name__=='__main__':{'taller':taller,'estudio':estudio,'mundo':mundo,'comparar':comparar}[sys.argv[1]](*sys.argv[2:])
