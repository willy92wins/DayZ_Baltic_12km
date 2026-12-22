"""Conectar las notas de revisión manual con los fotogramas vistos, el control y la geometría sellada."""
from archivo_o import *
def local(n,d=2):
 return ('%.*f'%(d,n)).replace('.',',')
def informe(caja,caso,coche,notas):
 r,m,ed,pub=datos(caja)
 f,sesiones,conteo=verificar_fotos(r,m)
 detalles=read(T/'visuales01'/notas/'comentarios.json')
 assert detalles['mapa']==m['mapa'] and detalles['album']==sha(r/'Baltic-Album.html')
 assert detalles['mundo']==m['mundo']and set(detalles['lugares'])==set(REFS)
 ver=read(area(caso)/'once.json')
 assert ver['mundo']==m['mundo']and ver['conservados']==M['terreno']['objetos']
 rodar=read(E/coche/'rodadura/paso.json')
 assert rodar['cierre_limpio']and rodar['mapa']==m['mapa']and rodar['modelo']==dato('GR01')['modelo']
 contraste=read(E/coche/'rodadura/contraste.json')
 assert contraste['prueba']==sha(E/coche/'rodadura/paso.json')and contraste['cruce_fisico'] and len(contraste['casos'])==2
 areas_dz=read(E/'acabado/superficies.json')
 assert areas_dz['mapa']==m['mapa']and areas_dz['mundo']==m['mundo']
 informe={};nativos=set();lista=[];observ=[];errores=[];areas=0;con_sombra=[];modelos=0
 editores=read(E/'acabado/editables.json')
 assert set(editores)==set(REFS) and all(t['proceso']==sha(F/'preparar_modelo.py')and not t['fallos']for t in editores.values())
 for s,row in zip(f['sitios'],ver['nuevos'],strict=True):
  k=s['ref'];assert k==row['ref']
  d=dato(k);paquete=read(F/'modelos'/k/'contenido.json')
  assert paquete['sha256']==s['zip']==row['zip'] and d['modelo']==row['sha']==s['croquis']['modelo']
  assert d['pbo']==s['pbo']==row['pbo'] and s['pbo']==m['archivos'][pref(k)+'.pbo']
  nativos.update(d['vanilla'])
  mat=areas_dz['modelos'][k]
  assert mat['pbo']==d['pbo'] and mat['modelo']==d['modelo'] and s['tris']==[v['triangulos']for v in mat['niveles']]
  assert s['texturas']['porcentaje']==round(mat['niveles'][0]['porcentaje'],1)
  pc=local(mat['niveles'][0]['porcentaje'],1)+' %'
  assert editores[k]['sha']==d['archivos']['Modelo/'+k+'.blend']and editores[k]['codigo']==k
  if any(9990<=l['nivel']<11000 for l in d['lods']):con_sombra.append(k)
  assert any(9990<=l['nivel']<11000 for l in d['comparacion']['lods'])
  c=read(carpeta(k)/'caras.json')
  assert c['odol']==d['modelo']and c['ref']==k
  caras=c['pruebas'][-1]['detalles']
  assert all(q['vertices_fuera']==q['caras_sin_par']==0 for q in caras)
  modelos+=len(caras)
  entradas=row['encaje']['accesos']
  assert len(entradas)==2 and len(s['luz'])==2 and k not in informe
  aceptar(row['encaje']);errores.extend([a['encuentro']for a in entradas])
  areas+=sum(p['suelo_muestras'] for p in entradas)
  imagenes={p['id']:p['sha256']for p in s['fotos']}
  coords=[clave(k,j) for j in range(4)]
  assert all(k+'-'+vid in imagenes for vid in coords)
  comentario=detalles['lugares'][k]
  assert isinstance(comentario,str)and len(comentario)>35
  informe[k]=dict(lugar=s['lugar'],encargo=s['titulo'],clase=s['clase'],comentario=comentario,tomas=coords,
   origen=s['origen'],giro=s['giro'],id=row['id'],autor='Astra',modelo=s['zip'],PBO=s['pbo'],ODOL=d['modelo'],
   niveles=d['lods'],color_dz=pc,relectura=c['variante'],contraste=caras,vanilla=d['vanilla'],materiales_propios=d['materiales'],
   entradas=entradas,radio_de_paso=s['croquis']['radio'],imagenes=imagenes)
  cols=[k,s['lugar'],s['titulo'],pc,' / '.join(str(v)for v in s['tris']),' / '.join(local(v) for v in s['luz']),coords[0]+'–'+coords[-1]]
  lista.append('| '+' | '.join(cols)+' |')
  observ.append('**'+s['lugar']+'** · '+comentario)
 assert len(errores)==22
 respaldo=dict(mapa=m['mapa'],mundo=m['mundo'],anterior=m['padre'],edicion=ed['sha'],malla=m['malla'],
  sin_regenerar=True,conservados=ver['conservados'],entradas=len(errores),muestras=areas,
  error_maximo_m=max(errores),niveles=modelos,rutas_dz=sorted(nativos),sombras_10000=con_sombra,
  lugares=informe,contraste=contraste,materiales={n:v for n,v in areas_dz.items()if n!='modelos'},blender=editores,visitas=sesiones,imagenes=conteo,album=detalles['album'],rodadura=rodar,reporte=detalles['carga'])
 guardar(E/'revision.json',respaldo)
 doc=['# Baltic · Once lugares', '',
  'Nueve edificios, una báscula y un colmenar. La versión '+m['mapa'][:8]+' mantiene las 2.589.736 colocaciones de Localidades 4fed30f7 y suma los once modelos originales. Se despejó la vegetación rasante bajo los nueve interiores, en los accesos y en la senda entre las colmenas. Se conservan las alturas, las carreteras, el ferrocarril y el agua.', '',
  '## Ver las imágenes','',
  'En el [atlas 3D](Baltic-Atlas.html) elige una posición en el mapa y gira el modelo. Puedes ver la planta, bajar la altura del corte o destacar el paso entre las dos entradas. El atlas muestra los triángulos del primer nivel de cada edificio o pieza sobre sus cotas de terreno, con colores de maqueta. Pulsa «En DayZ» para ver las fotos de la misma ubicación con materiales, vegetación y entorno. En «Cámaras» puedes ver desde dónde se hizo cada toma y hacia dónde miraba el jugador.', '',
  'Abre [el álbum](Baltic-Album.html) en un navegador de escritorio o móvil. Funciona sin conexión. Puedes filtrar las '+str(conteo['juego'])+' capturas de DayZ, los '+str(conteo['modelo'])+' renders de los modelos y las once láminas generadas antes del modelado. Selecciona una foto para ampliarla, compararla o guardar el original. En el mapa puedes saltar a un lugar. Cada ficha incluye un plano desplegable de la planta baja o del paso exterior.', '',
  'El [comparador de acabados](Baltic-Cambios.html) permite repasar once detalles en los ocho modelos retocados entre las dos visitas. Arrastra la línea o pulsa «En paralelo». Se conserva la luz de cada visita.', '',
  'En las vistas de estudio solo se exporta la pieza. El suelo, la luz, la vegetación y los silos de ambientación del estudio son auxiliares. Las fotos tomadas en el juego llevan la etiqueta «En DayZ».', '',
  '## Inventario', '',
  '| Código | Lugar | Obra | Color vanilla | Triángulos por nivel visual | Pasos A / B en m | DayZ |','|---|---|---|---:|---|---|---|',*lista,'',
  'Los once autores Astra partieron de los solares y materiales de referencia de cada encargo. Los modelos utilizan '+str(len(nativos))+' rutas únicas de recursos de DayZ instalados. Las piezas incorporan además materiales propios para carteles, pintura y otros acabados. Los ZIP de autor incluyen el archivo de Blender, la fuente MLOD, el PBO, las imágenes y una ficha.', '',
  'El '+local(areas_dz['porcentaje'],1)+' % del área modelada de cerca usa color vanilla. Se han identificado '+str(areas_dz['color_paa'])+' texturas de color de DayZ y '+str(areas_dz['vanilla_paa'])+' PAA nativos al contar también los mapas de los materiales. La medición incluye las caras interiores, ocultas y de doble cara. La iluminación y la distancia cambian lo que se ve en pantalla. El [desglose](superficies.json) recoge cada textura en cada nivel de detalle.', '',
  'Las once piezas se reparten entre once lugares distintos. La suma de sus niveles de mayor detalle es de '+format(areas_dz['cerca'],',').replace(',','.')+' triángulos. A la máxima distancia de modelado baja a '+format(areas_dz['lejos'],',').replace(',','.')+', un '+local(100*(1-areas_dz['lejos']/areas_dz['cerca']),1)+' % menos. Estas cifras describen la geometría. La carga de una vista concreta depende de los objetos que entren en cámara.', '',
  '## Edición en Blender','',
  'Para ver las imágenes basta con el álbum. Para modificar una pieza, conserva el ZIP de autor y prepara una copia con [preparar_modelo.py](preparar_modelo.py). Elige el código en la tabla. El programa comprueba el ZIP elegido y prepara una copia de ese modelo con sus texturas. Respeta los ZIP originales y se detiene si ya hay una copia en el destino.', '',
  'En Windows, coloca el programa junto a Baltic-Modelos.zip o junto a las once carpetas individuales. Necesitas Python 3.10 o posterior, el catálogo local DZ y DayZ Tools. Desde esa carpeta, este ejemplo prepara el dispensario en E.', '',
  r'`python preparar_modelo.py TO01 --destino E:\Baltic-Editables`', '',
  r'El programa imprime la ruta del .blend. Si los materiales no están en `P:\dz`, añade `--dz "ruta de la carpeta dz"`. Si DayZ Tools está en otra biblioteca de Steam, añade `--tools "ruta de DayZ Tools"`. Con `--comprobar` solo se consultan los archivos necesarios. Para conservar una edición, mantén su carpeta completa. Guarda las vistas previas de las texturas de DayZ en tu equipo.', '',
  'La copia de cada .blend conserva todos los bytes del original. Sus imágenes externas se resuelven desde el catálogo local y las ilustraciones propias. La chapa de la báscula usa el relieve del juego con los ejes adaptados a Blender.', '',
  'Se reabrieron los once editables en perfiles aislados de Blender y se comprobó la carga de las imágenes de sus materiales. Para reconstruir el modelo completo, lee la Ficha.md incluida en cada ZIP de autor.', '',
  '## Revisión visual','', '\n\n'.join(observ),'',
  '## Accesos y rodadura','',
  'Se midieron los 22 encuentros con el terreno en el mundo compilado. Se tomaron '+format(areas,',').replace(',','.')+' muestras de altura en las franjas de paso. La mayor diferencia en el borde, medida 4 mm hacia el interior, fue de '+local(1000*max(errores),3)+' mm. Los planos comprueban espacio de paso por el suelo y la colisión del modelo. Las fotos son observaciones en puntos concretos. Quedan fuera de esta prueba un recorrido jugado completo de cada edificio y el comportamiento de la IA.', '']
 for q1,q2 in zip(rodar['datos'],contraste['casos'],strict=True):
  assert q1['sentido']==q2['sentido']
  estado='Cruce y parada verificados'if q2['cruce_y_parada']else' '.join(q1['alertas'])
  if 'kmh'in q1:
   estado+=' · Velocidad mediana '+local(q1['kmh'][1],1)+' km/h · '+str(q1['muestras'])+' muestras · '+str(q1['sin_contacto'])+' pérdidas de contacto · '+local(q1['angulo_abs'],2)+'° de inclinación máxima medida · '+local(q1['dano'])+' puntos de daño.'
  doc.append('- '+q1['sentido']+' · '+estado)
 if any(r['lectura_acelerador']=='inconclusa'for r in contraste['casos']):
  doc+=['','El servidor devolvió cero en GetThrottle. Se conserva esa alerta del registro original. La lectura del pedal queda inconclusa. Para el cruce físico se cotejaron el avance con la velocidad integrada, las revoluciones, el contacto, el contador de órdenes y la parada en cada sentido. Ver [comprobación física](contraste.json).']
 doc+=['','El indicador de la báscula es estático. El ensayo usa un CivilianSedan en servidor y comprueba la respuesta física a baja velocidad. No mide la sensación en la cámara de un conductor. Los registros numéricos están en [rodadura.json](rodadura.json).','',
  '## Instalación y edición','',
  'Usa el paquete completo Baltic-Once.zip en un perfil de pruebas separado. Contiene los 38 PBO de la versión. No cargues además la entrega anterior o los paquetes de autor sueltos. Mantén las dependencias de Sakhal de Localidades. La malla de navegación sigue siendo la anterior hasta que se termine el mapa. Los solares de Gátchina, Luga y Nóvgorod continúan reservados. La capital y el metro se planificarán aparte.', '',
  'Baltic-Edicion.zip reúne el proyecto de edición. Baltic-Modelos.zip agrupa los once ZIP de autor. Baltic-Fotos.zip conserva los originales y las hojas de contacto. Consulta [las huellas de los archivos](SHA256SUMS.txt).', '',
  'Se cotejaron las caras de '+str(modelos)+' niveles compilados con la fuente MLOD. '+('Los once MLOD incluyen un volumen de sombra. Binarize no conservó un nivel 10000 separado en los ODOL de esta tanda. La visita permite observar las condiciones de luz fotografiadas.' if not con_sombra else 'Los MLOD incluyen el nivel 10000. El resumen técnico indica qué ODOL retienen un nivel de sombra separado.'), '',detalles['carga'],'',
  'Mapa '+m['mapa']+'  ','Mundo '+m['mundo']+'  ','Edición '+ed['sha'],'']
 destino=REV/'LEEME.md'
 raw='\n'.join(doc).encode()
 if not destino.exists():
  with destino.open('xb') as g:g.write(raw)
 assert destino.read_bytes()==raw
 print('Guía',len(raw),'bytes',conteo,'niveles',modelos,'recursos',len(nativos),'accesos',len(errores),'borde',max(errores))
if __name__=='__main__':informe(*sys.argv[1:])
