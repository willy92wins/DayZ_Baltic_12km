"""Índice portátil de encargos. Contrasta cada kit con el suelo medido y las reservas de la revisión."""
from planos_n import *
import zipfile,csv,hashlib
from html import escape as esc
SOLARES=OUT/'Solares'
VIEJOS=['GA01','LU01','NO01']
NUEVOS={
 'TO01':('Pavés sobre la sala de curas, porche de hormigón y vestíbulo pasante. Dejar las camillas al lado del recorrido.','Unir la plaza con el patio ferroviario.'),
 'KR01':('Cabina elevada, garaje de redes y peldaños recogidos. La puerta principal salva 42,5 cm con una rampa interior.','Resolver primero la entrada más exigente.'),
 'PE01':('Tres crujías de vidrio y una cabecera de ladrillo. Reservar un giro junto a la estufa y distinguir los paneles reparados.','Crear una silueta clara desde el jardín.'),
 'SL01':('Taquillas de chapa, azulejos y polvo de carbón junto a los desagües. Retraer los dos umbrales.','Conectar el cambio de turno con el barrio minero.'),
 'SI01':('Cristaleras de esquina, terrazo y marquesina baja. Dejar una salida por la cocina sin saltar la barra.','Abrir el paseo al interior y al reparto.'),
 'PU01':('Aula, biblioteca y escalera lateral. El vestíbulo conecta el jardín y el patio.','Dar forma al límite de la capital sin ocuparlo.'),
 'NI01':('Horno de tiro vertical, chimenea troncocónica y secadero de madera. Un pasillo separa el fuego de la zona de carga.','Identificar la fábrica desde el cruce.'),
 'VO01':('Recepción con enfoscado blanco y una franja azul gastada. Mantener el paso entre el mostrador y la descarga de cántaras.','Distinguir la cooperativa del mercado.'),
 'SO01':('Hastial bajo, porche, estufa y galería de secado. Dejar libre la conexión de vestidor a tendedero.','Dar al pinar su punto de reunión.'),
 'GR01':('Chapa gastada, cuñas a ras del terreno e indicador en un borde. El carril de 3,20 m queda libre de arriba abajo.','Es la báscula de grano de P13. La del lago ya está colocada.'),
 'AL01':('Dos grupos de colmenas con caballetes y tapas de chapa. Reservar 1,30 m de paso en el centro.','Completar el trabajo del colmenar sin cerrar el recorrido junto a la cerca.')}
GRUPOS=['Primera tanda','Segunda tanda','Tercera tanda','Piezas de exterior']
def fase(x):return 'En curso' if x in VIEJOS else GRUPOS[list(NUEVOS).index(x)//3]
def medida(d):return f"{simple(d['ancho'])} × {simple(d['fondo'])} m"
def empaquetar_archivos(p,archivos):
 assert len(archivos)==len({n.casefold()for n in archivos})
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=7)as z:
  for n,b in sorted(archivos.items()):
   assert n and not n.startswith('/')and '..'not in n and ':'not in n and '\\' not in n
   z.writestr(zipfile.ZipInfo(n,date_time=(2026,12,21,0,0,0)),b,compress_type=zipfile.ZIP_DEFLATED)
 outdata(p,buf.getvalue())
 with zipfile.ZipFile(p)as z:
  assert not z.testzip() and sorted(archivos)==z.namelist()
  for n,b in archivos.items():assert z.read(n)==b
 return sha(p)
def hoja(tabla):
 t=io.StringIO();csv.writer(t,delimiter=';',lineterminator='\r\n').writerows(tabla)
 return t.getvalue().encode('utf-8-sig')
def leer_fichas():
 d={}
 zip0=ANT/'Encargos-Baltic.zip'
 assert sha(zip0)==M['archivos_fuente'][zip0.name]
 with zipfile.ZipFile(zip0)as z:
  for ref in VIEJOS:
   n,=[n for n in z.namelist()if n.endswith(ref+'/Solar.json')]
   d[ref]=json.loads(z.read(n))
   assert d[ref]['ref']==ref
 for ref in NUEVOS:
  b=read(SOLARES/ref/'Solar.json')
  assert b['ref']==ref and b['referencia_terreno']==A['alturas']
  r=b['k']
  assert (SOLARES/ref/'Encargo.md').read_text('utf8')==brief(r)
  assert len(b['soleras'])==2 and (SOLARES/ref/'Solar.obj').read_text('utf8')==malla_guia(r)
  mt=(SOLARES/ref/'Solar.mtl').read_text('utf8')
  assert mt==material()
  obj=(SOLARES/ref/'Solar.obj').read_text('utf8')
  # Contraste del OBJ leído con las esquinas en el registro mundial.
  xyz=np.array([[float(v)for v in l.split()[1:]]for l in obj.splitlines()if l.startswith('v ')])
  indices=np.array([[int(v)for v in l.split()[1:]]for l in obj.splitlines()if l.startswith('f ')])
  assert xyz.shape==(93,3) and indices.shape==(134,3) and set(indices.flatten())==set(range(1,94))
  pts=xyz[indices-1];assert (np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])[:,1]>0).all()
  rt=np.asarray([b['eje_este'],b['eje_fondo']])
  w=xyz[:,::2]@rt+b['p']
  assert np.max(abs(elev(w[:81])-b['cota']-xyz[:81,1]))<2e-6
  assert sh.hausdorff_distance(sh.Polygon(w[81:85]),sh.Polygon(b['huella']))<.00001
  for i,s in enumerate(b['soleras']):
   p0=85+i*4;v=xyz[p0:p0+4]
   assert abs(np.ptp(v[:,(2 if ref=='GR01'else 0)])-s['ancho'])<1e-5
   assert np.max(abs(v.mean(axis=0)-[0,.008,0]-s['centro']))<.00001
  assert set(x.split()[1]for x in obj.splitlines()if x.startswith('usemtl '))==set(x.split()[1]for x in mt.splitlines()if x.startswith('newmtl '))
  with Image.open(SOLARES/ref/'Plano.png')as im:
   assert im.size==(2100,1450);im.verify()
  d[ref]=b
 return d
def listado(d):
 t=[['Orden','Estado','Código','Localidad o zona','Pieza','Ancho m','Fondo m','Altura m','Giro °','X mundo','Y mundo','Z mundo','Paso A m','Paso B m','Subida A cm','Subida B cm','Detalle']]
 for ref,b in d.items():
  g=ref in VIEJOS
  hi=b.get('altura_propuesta',1.45 if ref=='GR01'else 1.55)
  t.append([0 if g else list(NUEVOS).index(ref)+1,fase(ref),ref,b['ciudad'],b['nombre'],*[simple(n)for n in [b['ancho'],b['fondo'],hi,b['giro']]],*[num(v,3)for v in b['origen']],*[num(s['ancho'])for s in b['soleras']],*[num(s['desnivel']*100,1)for s in b['soleras']],'Ya encargado. Integrar cuando esté disponible.' if g else NUEVOS[ref][0]])
 return hoja(t)
def lista_md(d):
 t=['# Baltic · Edificios y piezas pendientes','','Hay **11 encargos nuevos** y tres edificios en curso. El orden propuesto da prioridad a los hitos que se leen desde la calle, a los pasos entre dos zonas y al acceso más desnivelado. Las dos piezas pequeñas pueden hacerse en paralelo.','','## Ya en curso','','Mantener los tres solares y sus dos llegadas. Integrar cada edificio al recibirlo.','']
 for a in VIEJOS:
  z=d[a];t.append(f"- **{a}** · {z['ciudad']} · {z['nombre']} · {medida(z)}")
 for gr in GRUPOS:
  t.extend(['','## '+gr,''])
  for a in NUEVOS:
   if fase(a)!=gr:continue
   z=d[a];t.extend([f"### {a} · {z['ciudad']} · {z['nombre']}",'',f"**{medida(z)}** · {NUEVOS[a][1]} {NUEVOS[a][0]}",'',f"[Plano](Solares/{a}/Plano.png) · [Encargo](Solares/{a}/Encargo.md) · [Terreno](Solares/{a}/Solar.obj) · [Datos](Solares/{a}/Solar.json)",''])
 t+=['## Después de esta tanda','','- El refugio occidental P08 está en superficie. El posible búnker queda pendiente de una decisión de diseño.','- San Petersburgo y la red de metro se diseñarán juntos al final de las ciudades. Moskovski ya está ubicado.','- Comprobar los modelos terminados, sus accesos y la rodadura de GR01 al incorporarlos. Regenerar la malla de navegación cuando cierre el mapa.','','## Para modelar','','Cada paquete contiene la guía de terreno en OBJ y MTL, el plano, la ficha métrica y el encargo. Usar metros, Y vertical y frente hacia −Z. El giro corresponde al eje local +Z, medido desde el norte en sentido horario. La báscula se atraviesa por X. Mantener los dos pasos abiertos. No exportar el terreno de referencia. Para AL01 y GR01, Accesos.json registra el recorrido de aproximación en coordenadas mundiales X y Z.','']
 return '\n'.join(t).encode('utf8')
def indice(d,completo):
 h=['''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Baltic · Encargos de las localidades</title><style>
*{box-sizing:border-box}body{--ink:#172e2e;--accent:#08655c;--coral:#a73c19;--line:#c9d0c3;margin:0;font:17px/1.53 "Segoe UI",sans-serif;color:var(--ink);background:#f7f6f0}header{color:#fff;background:var(--ink);border-top:6px solid #d98b52}.in,main{width:min(1220px,93%);margin:auto}header .in{padding:42px 0 34px}small,.tag{font-weight:700;letter-spacing:.13em;text-transform:uppercase;font-size:13px;color:var(--accent)}header small{color:#b4d2c2}h1{font-size:clamp(35px,5vw,63px);line-height:1.04;margin:18px 0 14px;letter-spacing:-.035em}header p{max-width:755px;font-size:19px;color:#d8e6e2}a{color:var(--accent);text-decoration:underline;text-underline-offset:3px}a:hover{color:var(--coral)}header a{color:white}header a:hover{color:#ffc99d}nav{display:flex;flex-wrap:wrap;gap:12px 24px;margin-top:27px;font-weight:600}.menu{border-bottom:1px solid var(--line);margin:0;padding:20px 0 21px;gap:8px 24px;align-items:center}.menu a{font-size:16px;text-decoration:none}.tag{color:var(--coral)}h2{font-size:30px;letter-spacing:-.025em;line-height:1.1;margin:38px 0 6px}h3{font-size:25px;line-height:1.18;margin:5px 0 10px}p{margin:8px 0}.tabla{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;padding:12px 0 28px}.tabla div{border-top:3px solid #8da49e;padding-top:10px}.tabla b{display:block}.tabla span{font-variant-numeric:tabular-nums;color:#4f6260;font-size:16px}.ficha{padding:20px 0 24px;display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:32px;align-items:center;border-bottom:1px solid var(--line);scroll-margin-top:14px}.ficha:target{background:#ffefd6;outline:10px solid #ffefd6}img{width:100%;height:auto;vertical-align:middle;border:1px solid var(--line)}.ficha nav{font-size:15px;margin-top:13px;gap:10px 20px}.small{color:#506563;font-size:15px;margin:12px 0}.principal{background:var(--accent);color:white;display:inline-block;text-decoration:none;font-weight:bold;padding:10px 15px;align-self:center}.principal:hover{background:#9e3b1a;color:white}header .principal{background:#da955e;color:var(--ink)}nav{align-items:center}strong{font-variant-numeric:tabular-nums}footer{margin:34px 0 55px;max-width:920px}.final{max-width:850px;padding:15px 0}.final p{margin-bottom:20px}summary{cursor:pointer;color:var(--accent);font-weight:600}details{font-size:16px}details[open]{margin:12px 0}details p{font-size:15px}#lista{scroll-margin:20px}.menu .sub{color:#576963;font-size:14px;font-weight:500}.lote{display:flex;align-items:baseline;justify-content:space-between;border-top:2px solid var(--ink);margin-top:16px}.lote h2{margin-top:25px}.lote a{font-size:14px}.pill{margin-left:12px;color:#516261;letter-spacing:.03em}
@media(max-width:780px){.ficha,.tabla{grid-template-columns:1fr;gap:16px}.ficha{display:flex;flex-direction:column-reverse;align-items:start}.lote h2{font-size:25px}.lote a{min-width:72px}header .in{padding:30px 0}.menu .sub{display:none}.ficha nav{gap:15px}.tabla{padding-bottom:10px}}
@media print{body{font-size:12px;background:white}header{color:var(--ink);background:white}header p,header small{color:var(--ink)}nav,.lote a,details{display:none}.ficha,.tabla{break-inside:avoid}h2,.lote{break-after:avoid}.ficha{gap:10px}.ficha h3{font-size:19px}.small{font-size:12px}.in,main{width:100%}}
</style><header id="arriba"><div class="in"><small>Baltic &nbsp; / &nbsp; Localidades exteriores</small><h1>Once piezas para completar los barrios</h1><p>Nueve edificios y dos piezas de exterior esperan modelo. Cada solar tiene sus propias medidas. Los tres edificios en curso figuran por separado para evitar encargos duplicados.</p><nav>''']
 if completo:h.append('<a class="principal" href="Encargos-Baltic.zip" download>Descargar los 11 encargos</a>')
 h.append('<a href="Pendientes.csv" download>Hoja de control</a><a href="Pendientes.md">Lista en texto</a><a href="#final">Qué queda después</a></nav></div></header><main><nav class="menu" id="lista"><span class="tag">Ir a la ficha</span>')
 for a in NUEVOS:h.append(f'<a href="#{a}">{a} <span class="sub">{esc(d[a]["ciudad"])}</span></a>')
 h.append('</nav><h2>Los tres que ya están en marcha</h2><p>El terreno está reservado. Cuando lleguen los modelos, toca ajustar sus apoyos y comprobar las dos entradas.</p><div class="tabla">')
 for a in VIEJOS:
  z=d[a];h.append(f'<div><small>{a} &nbsp; / &nbsp; {z["ciudad"]}</small><b>{z["nombre"]}</b><span>{medida(z)}</span></div>')
 h.append('</div>')
 for j,g in enumerate(GRUPOS,1):
  h.append(f'<section><div class="lote"><h2>{j:02} &nbsp; {g}</h2><a href="#lista">Al índice ↑</a></div>')
  if j==1:h.append('<p>Comenzaría por el cruce de Tosno, la entrada en pendiente de Kronstadt y la silueta de los jardines de Peterhof.</p>')
  if j==4:h.append('<p>Se pueden hacer en paralelo. Las líneas verdes en el plano indican por dónde se llega desde el camino.</p>')
  for a in NUEVOS:
   if fase(a)!=g:continue
   b=d[a];nombre=esc(b['nombre']);zona=esc(b['ciudad']);p=f'Solares/{a}/';n1=NUEVOS[a][0];n2=NUEVOS[a][1]
   aa,bb=b['soleras']
   h.append(f'''<article class="ficha" id="{a}"><a href="{p}Plano.png" title="Ampliar plano"><img width="2100" height="1450" alt="Plano acotado de {nombre} en {zona}" src="{p}Plano.png"></a><div><small>{a} &nbsp; / &nbsp; {zona}</small><h3>{nombre}</h3><span class="tag">{medida(b)}</span><p>{n2} {n1}</p>
   <div class="small"><strong>Altura que hay que salvar</strong> &nbsp; A &nbsp;{num(aa['desnivel']*100,1)} cm &nbsp; / &nbsp; B &nbsp;{num(bb['desnivel']*100,1)} cm</div>''')
   if a[:2]in TIT:
    _,_,_,_,_,forma,recorrido,mat,detalle=TIT[a[:2]]
    h.append('<details><summary>Forma, recorrido y acabados</summary>'+''.join('<p>'+esc(y)+'</p>'for y in (forma,recorrido,mat,detalle))+'</details>')
   h.append('<nav>')
   if completo:h.append(f'<a class="principal" href="Encargo-{a}.zip" download>Kit {a}</a>')
   h.append(f'<a href="{p}Plano.png">Plano</a><a href="{p}Encargo.md">Encargo</a><a href="{p}Solar.json">Cotas</a>')
   if not completo:h.append(f'<a href="{p}Solar.obj" download>Terreno OBJ</a><a href="{p}Solar.mtl" download>MTL</a>')
   h.append('</nav></div></article>')
  h.append('</section>')
 h.append('''<footer id="final"><h2>Qué queda después</h2><div class="final"><p><b>Integración.</b> El OBJ representa el terreno en metros, con Y vertical y la fachada hacia −Z. Sirve de guía para resolver los zócalos dentro de la planta útil. El modelo final debe conservar las dos llegadas. Usar geometría ligera, materiales del juego referenciados por ruta donde encajen y detalles propios en la silueta y los puntos de contacto.</p>
 <p><b>Refugio occidental.</b> El abrigo de superficie queda aparte de la decisión sobre un posible búnker en P08.</p>
 <p><b>San Petersburgo y metro.</b> Diseñar en conjunto al final. Moskovski ya está ubicado. La malla de navegación se generará después de cerrar la geometría y los pasos.</p></div><a href="#arriba">Volver arriba ↑</a></footer></main></html>''')
 return ''.join(h).encode('utf-8')
def entregables():
 d=leer_fichas()
 archivos={};sellos={}
 for ref in NUEVOS:
  p=SOLARES/ref
  partes={n:(p/n).read_bytes() for n in ['Solar.obj','Solar.mtl','Solar.json','Encargo.md','Plano.png']+(['Accesos.json']if ref in ('AL01','GR01')else [])}
  for n,b in partes.items():archivos[f'Solares/{ref}/{n}']=b
  name=f'Encargo-{ref}.zip'
  sellos[name]=empaquetar_archivos(OUT/name,{ref+'/'+n:b for n,b in partes.items()})
 archivos.update({'Pendientes.md':lista_md(d),'Pendientes.csv':listado(d)})
 for n,b in archivos.items():
  outdata(OUT/n,b)
  sellos[n]=code(b)
 h=indice(d,True)
 outdata(OUT/'Pendientes.html',h)
 sellos['Pendientes.html']=code(h)
 archivos['Pendientes.html']=indice(d,False)
 sellos['Encargos-Baltic.zip']=empaquetar_archivos(OUT/'Encargos-Baltic.zip',archivos)
 assert len(sellos)==72 and all(sha(OUT/n)==v for n,v in sellos.items())
 save(OUT/'Encargos.json',dict(kit=sellos,nuevos=list(NUEVOS),anteriores=VIEJOS,base=MP,terreno=A['alturas']))
 print('Encargos completos',len(NUEVOS),len(VIEJOS),len(sellos),sellos['Encargos-Baltic.zip'])
if __name__=='__main__':entregables()
