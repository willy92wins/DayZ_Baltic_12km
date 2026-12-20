from conservar import *
import re
def link(title,p):
 p=Path(p)
 return f'[{title}](<{p.as_posix()}>)'
def live(body):
 marker=b'<!-- BALTIC-RECORRIDO16-START -->'
 start=b'<!-- BALTIC-VRUDA16-START -->';end=b'<!-- BALTIC-VRUDA16-END -->'
 addition=start+b'\n'+body.strip().encode('utf-8')+b'\n'+end+b'\n\n'
 updates=[]
 for p in (W/'HANDOFF.md',W/'ACTIVE-WORK.md',V/'10_Projects/_estado-proyectos.md'):
  a=p.read_bytes()
  assert a.count(marker)==1 and a.count(start)==a.count(end)<=1
  if start in a:assert addition+marker in a;continue
  b=a.replace(marker,addition+marker)
  assert b.replace(addition,b'')==a
  updates.append((p,a,b))
 for p,a,b in updates:
  assert p.read_bytes()==a
  with p.open('r+b')as f:
   assert f.read()==a
   f.seek(0);assert f.write(b)==len(b)
   f.flush();os.fsync(f.fileno())
  assert p.read_bytes()==b and p.read_bytes().replace(addition,b'')==a
 print('Punteros actualizados',len(updates))
def finish(letter,do=False):
 name='Baltic-Vruda'
 user=O/(name+'.md');technical=R/'README.md'
 session=V/'30_Sessions/2026-12-16-baltic-vruda.md'
 release=read(O/(name+'.json'));m=release['mapa'];pin=m[:8]
 proof=read(O/(name+'-Visitas.json'));shots=proof['fotos'];k=R/('visita'+letter)
 a=read(O/(name+'-Fotos/indice.json'))
 src=R/'fuentes';e=R/'evidencia'/letter;zip0=R/'edicion'/('Vruda-'+letter+'.zip')
 assert m==sha(O/(name+'.zip'))==a['package']==proof['paquete']
 assert sha(zip0)==release['edicion']
 assert release['probado_en_cliente']and release['probado_en_servidor']
 assert release['recibo_previo']==sha(e/(name+'.json'))
 selected={s['id']:s for s in a['items']if s['current']}
 assert len(selected)==10 and len(shots)==10
 j=proof['visitas'][-1]['mini'][:12];close=k/('short-views-'+j)/'close.json'
 assert read(close)['post_check']['matching']==0
 ctx=read(D/letter/'texto.json')
 allpics=O/(name+'-Fotos')
 head=' · '.join(link(a0,p)for a0,p in [('Mapa',O/(name+'.zip')),('Comparador',O/(name+'.html')),('61 lugares',O/(name+'-61.pdf')),('Fotos originales',O/(name+'-Fotos.zip')),('Edición',zip0),('Pruebas',O/(name+'-Visitas.json'))])
 detail='\n'.join(f"- **{link(t['title'],allpics/t['frames'][0]['file'])}** ({t['frames'][0]['version']}) · {t['note']}"for t in selected.values())
 checks=' · '.join(link(n,O/(name+s))for n,s in [('Confluencia','-Comparativa.jpg'),('Talud de la poza','-Talud.jpg'),('Lámina 1','-Visita-1.jpg'),('Lámina 2','-Visita-2.jpg')])
 files='\n'.join(f"- {n} · {d}"for n,d in release['archivos'].items())
 guide=f"""# Baltic · Las orillas del Vruda

{head}

{ctx['resumen']}

{checks}

## Qué mirar en las fotos

El visor empieza en la confluencia. Pulsa «Detalle» y mueve la línea por la orilla derecha. En «Salida de la poza» la comparación inicial muestra solo el cambio de forma del talud. Elige la segunda referencia del historial para ver también el cambio de material. En «Todos» puedes elegir cualquiera de los 61 lugares. Las fotos anteriores a esta visita se identifican con su versión. Dos fotos antiguas llevan aviso por el momento de la captura. El visor desactiva la superposición en ellas y en cualquier pareja con distinta posición de cámara, como la del meandro norte de la Chórnaya.

{detail}

## Revisión del resto

Se revisaron en láminas las 261 fotos del archivo, incluidas las versiones antiguas de los mismos lugares. Los 51 puntos de archivo conservan sus encuadres anteriores. No equivalen a una nueva visita de esos puntos. El PDF reúne la última vista disponible en cada lugar. El ZIP de fotos lleva las 272 imágenes originales verificadas, incluidas las dos nuevas tomas del talud del Vruda. Extráelo junto y abre «Abrir.html».

- En el Zhelcha, la última foto del archivo ya muestra el paso del agua por la antigua divisoria. Selecciona «Inicial» para ver el charco y el zigzag anteriores.
- En las vistas del Tosna se ven unidos los tramos de 13 y 8 m. La pieza oscura junto a la segunda entrada cambió después de esa foto.
- En el Suyda la entrada se estrecha. Al muestrear el agua, el lecho y el terreno bajo la vía se mantiene un canal continuo en la zona de la foto.
- En la Comuna, el abeto que se ve detrás de la carretera queda a unos 29 cm del borde a la altura de la calzada. Se conservó su posición.

## Versión de revisión privada

Usar los tres PBO de {pin} juntos, en la carpeta @BalticPondShore/Addons. El ZIP anterior 5b24d1d3 permite volver atrás. La malla 724d0aff se conserva del mundo 1c1489cf. Regenerarla al terminar la geometría. Esta visita comprueba las imágenes y el arranque en el portátil. No se repitieron conducción ni lancha.

{link('Ficha de edición y controles',technical)} · {link('Sesión',session)}
"""
 risks=ctx['limite']
 brief=f"""**Baltic {pin} · Vruda y revisión visual · 16 dic 2026** · {link('Guía',user)} · {head}

{ctx['resumen']} {risks}

{ctx['prueba']} Cierre del último recorrido registrado en {link('close.json',close)}. {link('Sesión',session)} · {link('Técnica y fuentes',technical)}. Para continuar, usar Vruda-{letter}.zip. Conservar la malla 724d0aff de 1c1489cf hasta cerrar la geometría. La malla actual queda pendiente de regenerar. Avisar antes de abrir DayZ y usar solo el portátil.
"""
 tech=f"""# Baltic {pin} · Acabado de la grava

{head}

{ctx['resumen']} {risks}

## Decisión y alcance

En la confluencia del Vruda se enfrentaban una grava clara del modelo 19399459 y la cubierta oscura del 19395291. Se proyectaron la vista, el lecho y las piezas vecinas antes de tocar los materiales. El resultado usa una transición ligada a la superficie del mundo. En la zona mojada domina la grava de río. La orilla seca recoge el suelo del bosque y la cubierta herbácea local. Se respetaron las cotas del cauce y los apoyos del puente.

Se ajustó el material de 23.739 caras de grava en 14 modelos de nueve encuadres. Se conservan las 296 caras de agua de esas piezas. El puente del Tigoda es el décimo encuadre y sirve como control. {ctx['extra']}

## Comprobaciones

- Fuentes y capas. fuentes/superficie.py lee la capa real del terreno y el contacto entre suelo, piezas y láminas colindantes. fuentes/mezcla.py, líneas 9-51, calcula los pesos locales y las coordenadas del atlas. La máscara de 2.048 por 2.048 se codifica con ImageToPAA. Cada bloque ocupa 672 por 672. Se ha vuelto a leer el PAA. La máscara es idéntica en las dos etapas.
- Edición. fuentes/tejer.py, líneas 11-35, solo cambia material y UV en las caras de grava del primer nivel visual. En la versión I se mantienen los otros tres niveles de origen byte a byte. El modelo 19395290 faltaba en la edición anterior. Se recuperó de baltic-stream-gravel-finish-20261120/vruda/source/baltic_stream_pilot/cs_42p0_0_1604.p3d.gz. El compilado de referencia coincide con el de la base. El editable recuperado y las huellas están en fuentes/origen1604 y fuentes/superficie.py.
- Compilación de I. fuentes/contraste.py, líneas 40-92, contrasta cada modelo compilado con el PBO de partida. En esa etapa se mantienen posiciones y orientación. Geometry y Memory son idénticos. En cuatro piezas Roadway es literal y en diez se reordenaron las secciones, con las mismas caras y propiedades por material.
- Geometría de J. Respecto a I se mantuvieron trece modelos idénticos y se replegó la grava seca de 19394389 contra la ladera del Vruda. El perfil en fuentes/ladera.py evita la primera fila seca. fuentes/retocar.py aplica el mismo cambio a 24 vértices de la superficie y de Roadway. Geometry acompaña con sus prismas de 36 cm. Se verificaron 68 caras de grava modificadas y 500 caras de sus prismas. El desfase máximo de las posiciones compiladas respecto al perfil es inferior a una milésima de milímetro. No se movieron el centro, la memoria, el agua, las piedras ni los apoyos del paso elevado. 
- Contacto. fuentes/prueba_ladera.py vuelve a leer los compilados y las siete piezas del entorno. El cambio visible afecta a unos 28,1 m² y baja un máximo de 22,3 cm sobre el terreno compuesto. En un muestreo de 1,5 cm la lámina visible y la de contacto conservan el mismo perímetro mojado en la ventana. El margen mínimo al agua expuesta es 1,02 m. También se acotaron los triángulos por encima de las láminas independientemente del muestreo. La distancia a la pieza de firme más próxima supera 1,44 m. Ver evidencia/J/salida.json. La diferencia máxima de colocación del atlas compilado es {max(q['error_mezcla_texels']for q in release['modelos_leidos'].values()):.4f} píxeles. La prueba negativa desplaza el atlas de la pieza 19399459.
- Avisos. El registro de Binarize conserva avisos sobre el número de componentes de geometría, los ajustes de precarga y la cuadrícula. Ante el aviso de lectura concurrente de stone_tex_1_super.rvmat se compararon los bloques compilados. Los 26 materiales por sección ajenos a la grava coinciden byte a byte con los anteriores. Los UV del agua se vuelven a cuantizar en la compilación. En los tres arroyos del Vruda, la diferencia máxima de V respecto a los valores de origen bajó de 0,0153 a menos de 0,0027. Ver materiales.json y agua_uv.json.
- Paquete. fuentes/paquete.py en I y fuentes/paquete_j.py en J comparan las entradas de cada PBO y el SHA-1 de cierre. Después releen los tres SHA-256 desde el ZIP. Se conservan 23.544 entradas, se reemplazan 14 modelos y se añaden un RVMAT y un PAA. WRP {release['mundo']}. Malla {release['malla']} de {release['malla_generada_con_mundo']}. Generación final pendiente.
- Cliente. {ctx['prueba']} El controlador de la visita coteja los archivos instalados antes y después. Gestiona el turno, la reserva de la sesión y el cierre. Los dos registros muestran un aviso de cross_red.emat en player_testing.xob. Ninguno menciona un fallo de carga de vruda16. La comprobación de las fotos combina la identidad de la misión con el intervalo, el objetivo, el modo de primera persona, los SHA-256 y la revisión visual. Ver fuentes/atlas.py, líneas 28-65, y reviews/baltic-pulido-20261215/fuentes/libro.py, líneas 16-54.
- Lectura visual. {ctx['medida']} El indicador es la diferencia entre las medianas de claridad digital en dos franjas fijas del JPEG. El talud se mide en x 1420-1574 e y 474-496. La grava se mide en x 1420-1574 e y 524-553. Se conserva además el salto entre ventanas separadas diez píxeles. La luz y la orientación pueden variar entre tomas. Ver fuentes/luz.py y evidencia/{letter}/analisis_luz.json.
- Talud. Al comparar la foto I y la J, la junta recta bajo el abeto deja de verse. El contraste medio de color entre las dos bandas laterales cae de 5,68 a 0,35 en distancia RGB. El grano conserva su contraste local y la luz y el ángulo varían. La comparación visual acompaña a las medidas de la curva. Ver fuentes/contraluz.py y evidencia/J/junta_color.json.
- Encuentros. En la mancha de la orilla derecha del Vruda, la lámina dibujada sigue siendo continua en la ventana estimada de 1,28 m de lado. Es inclinada, sobre un apoyo de agua horizontal. Siete muestras del extremo de esa ventana llegan al borde físico con menos de 2 mm de diferencia. No se alteró esa pieza de agua. En el estribo del Orédezh, las cuatro proyecciones de cámara probadas contra la junta dan hormigón en toda la banda muestreada. Son estimaciones de cámara, no posiciones leídas del motor. Ver evidencia/vruda_caida.json y evidencia/estribo_oredezh.json.
- Otros puntos. En la posición estimada de la marca azul del Tigoda hay unos 39 cm de agua. La superficie cubre las muestras en un radio de 80 cm. En el Suyda se comprobó la continuidad local con pasos de 5 cm y secciones cada metro. En la Comuna se comparó la sección visible del tronco a la cota del hormigón con su perímetro. Ver evidencia/TPUENTE-seccion.json, SUYDA-seccion.json y tronco.json. Las proyecciones estimadas de cinco fotos sobre los modelos compilados se recogen en evidencia/puntos_foto.json. El banco de TOS2 y la boca de ZCURVA pertenecen a piezas que cambiaron en Relieve, con posterioridad a sus fotos. Estas medidas no acreditan el comportamiento global del mapa ni de una embarcación.

## Edición y vuelta atrás

La base de esta ronda es el ZIP Baltic-Recorrido 5b24d1d3. Para continuar, usar edicion/Vruda-{letter}.zip y su JSON. Contiene 652 MLOD, sus 652 ODOL, 43 PAA y un RVMAT. sha256.json cubre las 1.348 entradas. Las rutas bajo paa/ y rvmat/ son relativas a dayz_baltic_12km_dev/tb/narva_trial. El WRP se extrae de narva_trial.pbo. Para reproducir la primera revisión, copiar fuentes a una caja limpia de E, copiar el directorio origen1604 y usar el Python del entorno con lugar.py, base.py y, en orden, mezcla.py I, tejer.py I, contraste.py I, paquete.py I y edicion.py I. Para J seguir con retocar.py J, prueba_ladera.py J, materiales.py J, agua_uv.py J, orla.py J, paquete_j.py J y edicion.py J. No ejecutar el lanzador archivado como tarea automática. Referencias y recibos del banco se conservan como evidencia.

- ZIP de revisión · {m}
- ZIP editable · {release['edicion']}
{files}

La ficha de compilación dentro de evidencia/{letter} corresponde al instante anterior al arranque. La ficha de entrega y los recibos de visita son posteriores. El visor identifica las tomas de archivo anteriores y dos referencias con incidencia. El resto del trabajo compartido se conserva. Sin commit ni publicación. {link('Guía de imágenes',user)} · {link('Sesión',session)}
"""
 log=f"""# Baltic · Revisión visual del Vruda · 16 dic 2026

{brief}
## Evidencia

{checks}

{ctx['medida']} {ctx['extra']}

La consulta de estado del banco despertó el servicio en una sesión de Windows sin escritorio. Se dejó que venciera el tiempo de inactividad. Otro servidor dedicado del puerto 2402 se inició mientras tanto. {ctx['banco']} Se usó exclusivamente el portátil para DayZ, sin cambiar permisos permanentes. La visita no modificó la malla ni otras pruebas.

La entrega se conserva como ZIP privado, originales, comparador, PDF, fuentes y recibos. Sin commit ni publicación para preservar el trabajo concurrente. La siguiente edición parte de {link('la versión editable',zip0)}.
"""
 assert all(Path(u).is_file() or Path(u)in [user,technical,session] for u in re.findall(r'\]\(<(.*?)>\)',guide+tech+brief+log))
 if not do:
  for p,t in [(user,guide),(technical,tech),(session,log)]: (D/('previa-'+p.name)).write_text(t,'utf-8')
  print(brief);return
 for p,t in [(user,guide),(technical,tech),(session,log)]:
  assert p.parent.is_dir();put(p,t.encode('utf8'))
 live(brief)
 copy(D/'cierre_docs.py',src/'cierre_docs.py')
 copy(D/letter/'texto.json',e/'texto.json')
if __name__=='__main__':finish(sys.argv[1],'--publicar-local' in sys.argv[2:])
