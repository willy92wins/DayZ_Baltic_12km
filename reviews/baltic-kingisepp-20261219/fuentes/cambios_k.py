"""Comparar dos ediciones verificadas en la misma ficha, desde el juego y desde Blender."""
from kingisepp import *
from html import escape as h
def comparar_final(filas):
 versiones={q['id']:q for q in filas}
 contrato=read(E/'visita21/prueba.json')
 assert contrato['mapa'].startswith('504f2efb')
 base=(F/'galeria_k.html').read_text('utf8')
 css=base.partition('<style>')[2].partition('</style>')[0]
 css+=""".pareja{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.pareja a{color:inherit;text-decoration:none}.pareja img{background:#0e1516}.pareja span{display:block;color:var(--gold);margin-bottom:10px}.par{border-top:1px solid var(--hair);padding-bottom:30px}.par .row{padding-top:27px}.pie{display:flex;gap:12px;flex-wrap:wrap;padding:16px 0}.pie a{font-size:.92em;color:var(--mute)}@media (max-width:740px){.pareja{grid-template-columns:1fr}}"""
 otros=['Comparar.html']
 bloques=[];links=[]
 def pareja(codigo,tit,nota,antes=None):
  q=versiones[codigo];actual=q['archivo']
  if antes:src='Estudio/'+antes+'.png';label='Estudio inicial';hoy='Estudio final'
  else:
   src='DayZ/504f2efb/'+codigo+'.jpg'
   assert sha(OUT/src)==contrato['imagenes'][codigo]['sha256']
   label='DayZ · 504f2efb';hoy='DayZ · '+q['mapa'][:8]
  assert sha(OUT/actual)==q['sha256'] and sha(OUT/src)!=q['sha256']
  otros.append(src)
  links.append(f'<a href="#{codigo}">{h(tit)}</a>')
  par=''
  for f,t in [(src,label),(actual,hoy)]:
   par+=f'<a href="{f}" target="_blank" rel="noopener"><span class="micro">{t} ↗</span><img src="{f}" alt="{h(tit)} · {t}"></a>'
  bloques.append(f'<div id="{codigo}" class="par"><div class="row"><h2>{h(tit)}</h2><p>{h(nota)}</p></div><div class="pareja">{par}</div></div>')
 pareja('K01-frente','Mercado','La primera propuesta y el edificio final. Fíjate en el borde de los arcos, el ladrillo, la chapa y los perfiles del lucernario. El gris marca el soporte de la calle.','Portada')
 pareja('K02-via','Almacén','Puertas de tablas pintadas, carriles y cubierta ondulada. La plataforma gris representa el andén de Baltic.','Muelle')
 pareja('V17','Despacho','La máquina tiene carro, rodillo, hoja y teclado. El radiador se compone de columnas y la silla se ha separado de la mesa.')
 pareja('V01','Plaza','El acceso central sigue el desnivel de la calle. Un murete con baranda acompaña la subida.')
 pareja('V10','Tienda','El rótulo se apoya en el frente del local y el paso de la acera lleva tierra compactada debajo.')
 pareja('V09','Reparto','La hierba se retira de la rampa y se conserva la vegetación de los bordes.')
 pareja('V16','Bobinas','El extremo del cable descansa junto a la bobina. El relieve de las vueltas está en los materiales.')
 pareja('V18','Portón','El número del almacén se ha separado de la pilastra de ladrillo.')
 pareja('V19','Patio','El encuadre final se acerca al patio para mostrar los accesos que tapaba el abeto. El árbol sigue en el mapa.')
 pagina='<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Kingisepp · Dos versiones</title><style>'+css+'</style><body><main class="wrap"><header class="top"><div class="word">BALTIC</div><span class="micro">Sector 06 · Kingisepp</span><a href="index.html">Ver la galería final ↗</a></header><div class="intro"><h1>Antes y después</h1><p>Dos comparaciones de taller con materiales locales y siete de DayZ. Abre una imagen para ver su tamaño original. La luz y el encuadre pueden variar entre versiones.</p></div><div class="pie">'+''.join(links)+'</div>'+''.join(bloques)+'<footer class="bottom"><span>Baltic · Kingisepp</span><a href="index.html">Volver a la galería</a></footer></main></body></html>'
 put(OUT/otros[0],pagina.encode('utf8'))
 return otros
