"""Censo de localidades y destinos ligado a la versión instalada, las reservas y las referencias de cada fotografía."""
from fichas_n import *
import base64
HMAP='6fcfef8c5b38f2bcf60e1fad52cce631889c00441b9c4012cde26a3b1ede33d6'
CENSO=OUT.parent/'Baltic-Localidades'/'Mapa.html'
OTROS={'L0089':'GA01','L0086':'LU01','L0085':'NO01'}
POIS_ANT={
 'P05':'La estación de Moskovski ya está colocada. Conservar la plaza y el acceso al andén cuando se diseñe el metro.',
 'P06':'El varadero de Ládoga ya tiene acceso al lago y elementos de reparación de barcas.',
 'P09':'Se conserva el conjunto maderero del puerto de Ust-Luga con la zona de carga libre.',
 'P10':'Se mantienen las ruinas de Koporie, la entrada y el patio abierto al bosque.',
 'P11':'El área de transbordo de Kingisepp ya cuenta con sus instalaciones junto a las vías.',
 'P17':'Se conserva la señal de acceso norte. El interior de Mshinskoye queda libre de edificios.'}
TEMA={'TO':'La plaza del ferrocarril y la calle de Postas','MG':'El apeadero y los patios de las cocheras','LB':'El aserradero y las huertas del colmado','NA':'Dos calles entre la aduana y la plaza del comercio','IV':'La subida de la barrera a las casas altas','NJ':'La tienda y el pinar junto a la desembocadura','SI':'El paseo y la terraza del café','SL':'Las casas de los aprendices y la plaza minera','GD':'El ahumadero y los patios de pescadores','SO':'El pinar y las casas hacia la playa','PE':'Jardineros y el paseo de los naranjos','KR':'Las casas del dique y el patio de redes','SE':'Las casas de temporada junto al remanso','SH':'La calle de los talleres del varadero','KI':'El acceso al barrio por los garajes','VS':'Semilleros y huertas al pie del bosque','NI':'El apartadero de la fábrica de ladrillo','VO':'Los puestos de mercado junto a la lechería','BV':'El camino de la tienda al embarcadero','VY':'Las dachas en la curva de la ladera','SV':'El camino alto y las huertas del río','PL':'El patio del colmado y las cestas del mercado','SK':'El callejón de la madera','BA':'El paso al patio de maquinaria','KS':'El mirador de las últimas casas','PU':'El jardín público y la calle de la biblioteca'}
def plantilla():
 assert sha(CENSO)==HMAP
 t=CENSO.read_text('utf-8-sig')
 def dec(n):return json.JSONDecoder().raw_decode(t.split(n+'=',1)[1])[0]
 assert 'world=12288'in t
 fondo=t.split("bg.src='data:image/webp;base64,",1)[1].split("'",1)[0]
 assert code(base64.b64decode(fondo))=='9195833b55629b14b28a26fdd8526a06b2b7e9ed2f341542bd1e563afeed8608'
 return t,dec('const loc'),dec('stages'),dec('net')
def declina(n,s,pl):return str(n)+' '+(s if n==1 else pl)
def csv_vivos(loc):
 filas=[['Referencia','Nombre','Categoría','Sector','Grupo','X centro','Z centro','Intervención','Nuevas construcciones','Salidas medidas','Detalles','Nueva vegetación','Trasplantes','Trazados locales','Calles y sendas','Solar','Modelo pendiente','Plano','Fotos de la intervención','Resumen']]
 for x in loc:
  d=x.get('obra',{})
  filas.append([x['id'],x['n'],x['tipo'],x['sector'],x['grupo'],*x['xy'],x['estado'],*[d.get(n,'') for n in ('edificios','portales','complementos','vegetacion','traslados','tramos')],x.get('calles',''),x['enc'],x.get('pieza',''),x.get('plano',''),', '.join(a['id']for a in x.get('vistas',[])),x['what']])
 return hoja(filas)
def censo(nativo,atlas,carpeta,fo=None):
 t,antes,stages,net=plantilla();c=T/nativo;z=T/atlas
 carpeta.mkdir(parents=True,exist_ok=True)
 pl=read(z/'plantas.json');d=read(c/'accesos.json');u=read(c/'urbanizacion.json');h=read(c/'camaras.json')
 assert pl['mundo']==h['mundo']==d['mundo']and len(pl['sellos'])==61
 assert len(antes)==47 and len(stages)==12
 id0={v:k for k,v in K.items()}
 ant={v['id']:v for v in antes}
 nuevos={k:d['resultado'][k] for k in BLOQUE}
 assert set(POIS_ANT)==set(PUNTOS)-set(PIEZAS)
 fs=leer_fichas()
 fotos=fo['fotos']if fo else {}
 if fo:assert fo['mundo']==pl['mundo']
 loc=[]
 for i in list(ant)+sorted(PUNTOS):
  pre=ant.get(i);k=id0.get(i,i);po=i in PUNTOS
  if pre:
   x={n:pre[n]for n in ('n','xy','ord','tipo','sector','id')}
   assert pre['sector']and pre['ord']
  else:
   v=PUNTOS[i];x=dict(id=i,n=v['nombre'],tipo=v['tipo'],xy=list(map(round,v['p'])),ord=13,sector=v['sector'])
  x['local']=k
  x['enc']=OTROS.get(i,'');x['what']='';x['next']='';x['cls']=6 if po else pre['cls'];x['foto']='';x['marca']=''
  x['vistas']=[]
  if k in nuevos:
   assert np.allclose(x['xy'],O[k],atol=.51),(k,x['xy'],O[k])
   y=nuevos[k]
   x['estado']='Destino acondicionado' if po else 'Aldea revisada' if k in ALDEAS else 'Barrio trazado'
   x['obra']={n:y[n] for n in ('edificios','previas','portales','complementos','traslados')}
   x['obra'].update(vegetacion=y['altas']-y['edificios']-y['complementos'],tramos=len(u[k]['calles']))
   assert x['obra']['vegetacion']>=0
   x['calles']=' · '.join(v['nombre']for v in u[k]['calles'])
   x['plano']='Planos/'+i+'.svg'
   plan=z/x['plano']
   assert sha(plan)==pl['sellos'][i];outdata(carpeta/x['plano'],plan.read_bytes())
   for p in h['datos']:
    if p['k']!=k:continue
    vi=p['id']
    if vi in fotos:
     o=fotos[vi];x['vistas'].append(dict(id=vi,ruta=o['ruta'],version=o['mapa'][:8],titulo=o['texto']))
   if x['vistas']:
    a=x['vistas'][0];x.update(foto=a['ruta'],pie=a['titulo'],marca='DayZ · '+a['version'])
   else:x.update(foto=x['plano'],pie='Puertas, vías, orientación de la cámara y huellas medidas.',marca='Planta del sector')
   img=[v for v in h['datos']if v['k']==k][0]
   ref=(y['solares'] or y['equipo']or{}).get('ref','')
   x['enc']=ref
   caption=TEMA.get(k,img['nombre'])
   x['what']=caption+'. '
   if y['edificios']:x['what']+=declina(y['edificios'],'construcción','construcciones')+' y '+declina(y['portales'],'salida medida','salidas medidas')+'. '
   elif k in ALDEAS:x['what']+='Se conservan las '+str(y['previas'])+' casas. '
   else:x['what']+='El lugar se ha resuelto con elementos de exterior. '
   x['what']+=declina(y['complementos'],'detalle de entorno','detalles de entorno')+'.'
   if pre and pre.get('of'):x['what']+=' Hito local · '+pre['of']+'.'
   if i=='P08':x['next']='Abrigo en superficie. La decisión sobre el posible búnker queda abierta.'
   elif i=='P01':x['next']='Llegada en lancha. El islote conserva su contorno libre.'
   elif i=='P26':x['next']='Embarcadero de 16 m sobre la lámina del Ilmen. La llegada se ha medido en el terreno.'
   elif i=='P23':x['next']='Se mantienen los estribos de la pasarela y el cauce.'
   elif k=='SV':x['next']='Se unen las seis interrupciones del Orédezh desde el camino hasta la huerta.'
   elif k in ('NA','IV'):x['next']='Frutales, setos y arboledas en las lindes. Se conserva la vista del control fronterizo.'
   elif k in ALDEAS:x['next']='Se ha mantenido la escala de dos patios, sin abrir otra calle.'
   elif not ref:x['next']='No se ha reservado ningún edificio singular adicional.'
  elif po:
   x.update(estado='Acceso protegido' if i=='P17'else 'Destino previo',what=POIS_ANT[i],next='Sin obra en esta fase.')
  else:
   x['what']=pre['what'].replace('edificios nuevos','edificios')
   x['estado']='Pendiente de diseño'if i=='L0090'else 'Centro anterior'
   a=(CENSO.parent/pre['foto']).resolve()
   assert a.is_relative_to(OUT.parent.resolve())and a.suffix=='.jpg'
   x.update(foto='Archivo/'+i+'.jpg',pie=pre['pie'],marca='Archivo · '+pre['version'])
   outdata(carpeta/x['foto'],a.read_bytes())
   x['next']='El trazado de San Petersburgo se decidirá con el metro. Moskovski ya está implantada.'if i=='L0090'else 'El centro existente se ha conservado.'
  if x['enc']:
   j=x['enc'];b=fs[j]
   x['pieza']=b['nombre']
   x['solar']=[round(a,2)for a in b['p']]
   x['next']=b['nombre']+' · '+medida(b)+'. '+('Modelo en curso.'if j in VIEJOS else NUEVOS[j][1])
  loc.append(x)
 stages.append(['Destinos y puntos de interés','',''])
 for x in loc:x['grupo']=stages[x['ord']-1][0]
 assert len(loc)==len({d['id']for d in loc})==74
 assert set(v['enc']for v in loc if v['enc'])==set(fs) and sum(bool(v['enc'])for v in loc)==14
 assert sum(v['obra']['edificios']for v in loc if 'obra'in v)==271
 assert sum(v['obra']['portales']for v in loc if 'obra'in v)==535
 assert sum(len(v['vistas']) for v in loc)==len(fotos)
 net['barrios']=[np.round(np.asarray(g['p']),1).tolist()for r in u.values()for g in r['calles']]
 return t,loc,stages,net
def hacer(t,loc,stages,net,version,con_foto):
 def rec(a,b,s):
  nonlocal t
  i=t.index(a);j=t.index(b,i)
  t=t[:i]+s+t[j:]
 def cambio(x,y):
  nonlocal t
  assert t.count(x)==1,(x,t.count(x))
  t=t.replace(x,y)
 def js(z):return json.dumps(z,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('</','<\\/')
 t=t.replace('Localidades antes del metro','Mapa de localidades y destinos')
 cambio('Mapa 8ff690ee','Mapa '+version)
 rec('<div class="context">','<nav id="groups"',"""<div class="context"><p><strong>47 localidades y 27 destinos.</strong> Se han trazado 26 barrios, revisado 14 aldeas y acondicionado 21 destinos. San Petersburgo queda para el final.</p><div class="links"><a href="Taller.html">Taller 3D ↗</a><a href="Plantillas.html">Blender ↗</a><a href="Pendientes.html">Encargos ↗</a><a href="Encaje.html">Solares ↗</a><a href="Censo.csv" download>Tabla ↓</a>"""+('<a href="Galeria.html">Fotos ↗</a>'if con_foto else '')+'</div></div>')
 cambio('Orden propuesto','Índice');cambio('Buscar localidad o sector','Lugar, código o sector');cambio('Mapa de poblaciones','Mapa de Baltic')
 cambio('Filtrar por trabajo','Filtrar el mapa');cambio('Elegir localidad','Elegir localidad o destino')
 rec('<details><summary>','<script>',"""<details><summary>Cómo leer el mapa</summary><p>El índice incluye 47 localidades y 27 destinos. El centro de una localidad se marca sobre sus casas o su hito existente. La estrella señala el centro del solar seleccionado. El filtro de encargos destaca las once reservas nuevas. Las cotas del encargo están en su ficha. X crece hacia el este y Z hacia el norte a partir de la esquina suroeste. Las coordenadas se expresan en metros.</p><p>Los planos de las 61 zonas modificadas se han trazado con las posiciones del terreno compilado. Las líneas punteadas indican salidas a la calle, los rectángulos amarillos muestran solares reservados y cada flecha V señala un encuadre. El contorno de agua se obtiene del relieve, la grava y las láminas de la edición. Las anchuras de las vías anteriores y el diámetro de las copas son orientativos. Los caminos locales se señalan en beige. Estos trazados comprueban la conexión geométrica. No prueban el comportamiento del motor de navegación.</p><p>Las imágenes con el rótulo Archivo pertenecen a visitas anteriores. Se conserva el identificador de cada revisión. El fondo de mapa y los ejes proceden del visor de localidades de la revisión 8ff690ee. Datos cartográficos © colaboradores de OpenStreetMap.</p></details></main>
""")
 rec('const loc=',"const $=s=>",f'const loc={js(loc)}, stages={js(stages)}, net={js(net)};\n')
 rec("const LABELS=","const clean=",r"""const LABELS=['Cabeceras','Pueblos','Aldeas','Centros previos','En curso','Capital','Destinos','Nuevos encargos'],color=['#e78a3b','#62cacc','#f4e3a9','#b0d675','#e9a1ca','#cbb9ff','#dae9ff','#ffd267']
const $names=['Cabecera trazada','Pueblo trazado','Aldea revisada','Centro previo','Modelo en curso','Última ciudad','Destino']
const short=['Cabecera','Pueblo','Aldea','Centro','En curso','Capital','Destino']
const nuevo=d=>d.enc&&!['GA01','LU01','NO01'].includes(d.enc)
""")
 cambio("['caminos','#f4ffce'","['barrios','#ffe2ab',1.45,[],.97],['caminos','#f4ffce'")
 cambio("circ(x,y,r,color[d.cls],",'circ(x,y,r,filter===7?color[7]:color[d.cls],')
 cambio(" hit.disks=disks",r""" for(let {d} of ordered)if(d.solar&&(marked(d)||filter===7||zoom>3)){
  let [x,y]=fromXY(...d.solar);let rad=marked(d)?11:8
  c.save();c.beginPath()
  for(let i=0;i<10;i++){let a=Math.PI*i/5-Math.PI/2,rr=i%2?rad*.48:rad
    c.lineTo(x+Math.cos(a)*rr,y+Math.sin(a)*rr)}
  c.closePath();c.strokeStyle='#4b341f';c.lineWidth=2.5;c.stroke();c.fillStyle='#ffcb59';c.fill();c.restore()
  disks.unshift({x,y,id:d.id})
 }
 hit.disks=disks""")
 rec('function renderCard(){','function update(){',r"""function renderCard(){
 let parent=$('card'),d=selected
 if(!d){parent.innerHTML='<div class="empty">Ninguna coincidencia. <button id="clear" style="text-decoration:underline">Mostrar todo</button></div>';$('clear').onclick=()=>chooseFilter(-1);return}
 let t=stages[d.ord-1],prev=D.indexOf(d)
 let img=d.foto?'<div><a class="photo '+(d.foto.endsWith('.svg')?'plant':'')+'" href="'+d.foto+'" target="_blank" rel="noopener"><img alt="'+d.n+'. '+d.pie+'" src="'+d.foto+'"><span>'+d.marca+' &nbsp; ↗</span></a><p class="fig">'+d.pie+'</p></div>':''
 let plano=d.plano?'<a href="'+d.plano+'" target="_blank" rel="noopener">Plano local ↗</a>':''
 let fotos=d.vistas.length?'<a href="Galeria.html#'+(d.vistas.length>1?d.id+'-':'')+d.vistas[0].id+'">'+(d.vistas.length===1?'Ver la foto':'Ver las '+d.vistas.length+' fotos')+' ↗</a>':''
 let rio=d.id==='L2648'?'<a href="Orilla.html">Comparar el río ↗</a><a href="Orilla3D.html">Relieve en 3D ↗</a>':''
 let obra=d.enc?'<a href="Pendientes.html#'+(nuevo(d)?d.enc:'lista')+'">'+d.enc+' · Encargo ↗</a><a href="Taller.html#'+d.enc+'">Solar 3D y ZIP ↗</a><a href="Plantillas.html#'+d.enc+'">Plantilla de Blender ↗</a><a href="Entornos.html#'+d.enc+'">Ver el barrio en 3D ↗</a><a href="Encaje.html#'+d.enc+'">Perfiles de terreno ↗</a>':''
 let xz=d.solar?'<div class="solar">★ '+d.enc+' &nbsp; X '+d.solar[0]+' &nbsp; Z '+d.solar[1]+' m</div>':''
 let l=d.calles?'<div class="vial">'+d.calles+'</div>':''
 parent.innerHTML='<div><div class="over badges">'+dot(d.cls)+d.estado+' · Sector '+fmt(d.sector)+'</div><h2>'+d.n+'</h2><div class="coor">'+d.id+' &nbsp; / &nbsp; X '+d.xy[0]+' &nbsp; Z '+d.xy[1]+' m</div></div>'+img+
 '<div class="info"><h3>Sobre el terreno</h3>'+d.what+l+'</div><div class="info idea"><h3>'+(d.enc?'Solar reservado':'Decisión')+'</h3>'+d.next+xz+'</div>'+
 ((plano||fotos||obra)?'<div class="enlaces">'+plano+fotos+obra+rio+'</div>':'')+
 '<div id="stage"><strong class="stageTitle">'+(d.ord<9?fmt(d.ord)+' &nbsp; ':'')+t[0]+'</strong>'+(d.ord<9?loc.filter(a=>a.ord===d.ord).map(a=>a.n).join(' · '):'')+'</div>'+
 '<div class="jump"><button id="prev" '+(prev===0?'disabled':'')+'>← Anterior</button><span id="step">'+(prev+1)+' / '+D.length+'</span><button id="next" '+(prev===D.length-1?'disabled':'')+'>Siguiente →</button></div>'
 $('prev').onclick=()=>select(D[prev-1].id)
 $('next').onclick=()=>select(D[prev+1].id)
}
""")
 cambio('filter<0||x.cls===filter','filter<0||x.cls===filter||(filter===7&&nuevo(x))')
 cambio('x.n,x.id,','x.n,x.id,x.enc,x.pieza||"",x.calles||"",')
 cambio("['Todas',...LABELS]","['Todo',...LABELS]")
 cambio('loc.filter(d=>d.cls===i-1).length','loc.filter(d=>i===8?nuevo(d):d.cls===i-1).length')
 cambio("short[d.cls]","(d.enc||short[d.cls])")
 cambio("Ninguna localidad coincide","Ningún lugar coincide")
 cambio('new ResizeObserver(draw).observe(CAN)',"""new ResizeObserver(draw).observe(CAN)
function directo(){let h=location.hash.slice(1);if(h){let d=loc.find(x=>x.id===h||x.enc===h);if(d){chooseFilter(-1);select(d.id);focus(2.85)}}}
addEventListener('hashchange',directo);directo()""")
 cambio('</style>',""" .links,.enlaces{display:flex;gap:14px;flex-wrap:wrap}.enlaces{font-weight:600;gap:6px 15px}.enlaces a{color:#18554d;white-space:nowrap}.solar{font-weight:600;font-size:13px;margin-top:8px}.vial{font-weight:500;font-size:13px;margin-top:7px;line-height:1.35;color:#495f55}.plant{aspect-ratio:1200/780}.plant img{object-fit:contain}.plant span{display:none}.groups{row-gap:6px}.groups button{padding:7px 10px}.over{letter-spacing:.065em} .row span:nth-child(2){text-align:left} @media(max-width:540px){.maphead .over{display:none}.maphead{justify-content:space-between}.links{padding-top:6px}.groups button{padding:4px 8px} .context a{padding:0}}
</style>""")
 return t.encode()
def crear(nativo,atlas,dest,caja,con_foto=False):
 r=T/caja;m=read(r/MAN);carpeta=OUT if dest=='publico'else T/dest
 fo=read(OUT/'Fotografias.json')if con_foto else None
 t,loc,stages,net=censo(nativo,atlas,carpeta,fo)
 from orilla_n import dibujar
 dibujar(nativo,dest)
 from relieve_n import exportar
 exportar(nativo,dest)
 from perfiles_n import publicar
 publicar(nativo,dest)
 from contactos_n import emitir
 umbrales=emitir(nativo,dest)
 from entornos_n import publicar as mostrar
 entornos=mostrar(nativo,dest,[])
 if carpeta!=OUT:
  for n in ('Taller.html','Plantillas.html'):outdata(carpeta/n,(OUT/n).read_bytes())
 tag=m['mapa'][:8]
 assert m['mundo']==read(T/atlas/'plantas.json')['mundo']
 for n,b in [('Censo.csv',csv_vivos(loc)),('Mapa.html',hacer(t,loc,stages,net,tag,con_foto))]:outdata(carpeta/n,b)
 save(carpeta/'Censo.json',dict(mundo=m['mundo'],mapa=m['mapa'],lugares=loc,plano=sha(carpeta/'Mapa.html'),tabla=sha(carpeta/'Censo.csv'),orilla=sha(carpeta/'Orilla.html'),relieve=sha(carpeta/'Orilla3D.html'),encaje=sha(carpeta/'Encaje.html'),perfiles=sha(carpeta/'Perfiles.json'),umbrales=umbrales,entornos=entornos,taller=sha(carpeta/'Taller.html'),plantillas=sha(carpeta/'Plantillas.html')))
 print(len(loc),'destinos',len([x for x in loc if x.get('obra')]),'actuaciones',sum(len(x['vistas'])for x in loc),'fotos',sha(carpeta/'Mapa.html'))
if __name__=='__main__':crear(*sys.argv[1:5],len(sys.argv)>5)
