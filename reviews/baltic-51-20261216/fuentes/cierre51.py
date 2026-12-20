from conservar51 import *
import re
def link(title,p):
 p=Path(p)
 return f'[{title}](<{p.as_posix()}>)'
def live(body):
 marker=b'<!-- BALTIC-VRUDA16-START -->'
 start=b'<!-- BALTIC-RIBERAS51-START -->';end=b'<!-- BALTIC-RIBERAS51-END -->'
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
 name='Baltic-Riberas51'
 user=O/(name+'.md');technical=R/'README.md'
 session=V/'30_Sessions/2026-12-16-baltic-riberas51.md'
 release=read(O/(name+'.json'));m=release['mapa'];pin=m[:8]
 proof=read(O/(name+'-Visitas.json'));shots=proof['fotos'];k=R/('visita'+letter)
 a=read(O/(name+'-Fotos/indice.json'))
 src=R/'fuentes';e=R/'evidencia'/letter;zip0=next(p for p in (R/'edicion').glob('Riberas51-*.zip')if sha(p)==release['edicion'])
 assert m==sha(O/(name+'.zip'))==a['package']==proof['paquete']
 assert sha(zip0)==release['edicion']
 assert release['probado_en_cliente']and release['probado_en_servidor']
 selected={s['id']:s for s in a['items']if s['current']}
 assert len(selected)==51 and len(shots)==len(selected)+23
 j=proof['visitas'][-1]['mini'][:12];close=k/('short-views-'+j)/'close.json'
 assert read(close)['post_check']['matching']==0
 ctx=read(D/letter/'texto.json')
 allpics=O/(name+'-Fotos')
 head=' · '.join(link(a0,p)for a0,p in [('Mapa',O/(name+'.zip')),('Visor',O/(name+'.html')),('34 perfiles',O/(name+'-Perfiles-T.html')),('Conducción',O/(name+'-Conduccion.html')),('61 lugares',O/(name+'-61.pdf')),('Fotos originales',O/(name+'-Fotos.zip')),('Edición',zip0),('Pruebas',O/(name+'-Visitas.json'))])
 detail='\n'.join(f"- **{link(('Zhelcha · ' if t['id'].startswith('Z') else '')+t['title'],allpics/t['frames'][0]['file'])}** ({t['frames'][0]['version']}) · {t['note']}"for t in selected.values())
 checks=' · '.join(link(n,O/(name+s+'.jpg'))for n,s in [('Doble paso','-Doble-paso'),('Cauces','-Cauces'),('Zhelcha','-Zhelcha'),('Taludes','-Taludes'),('Tosna','-Tosna'),('Recodo','-Recodo'),('Márgenes','-Margenes')])
 files='\n'.join(f"- {n} · {d}"for n,d in release['archivos'].items())
 chart=link('Comparar las tres pasadas y la referencia',O/(name+'-Conduccion.html'))
 stats=read(O/(name+'-Coche.json'))
 visited={p['package'][:8]for p in shots.values()}
 runs='\n'.join(f"- {r['paquete'][:8]} · {len(r['candidatas'])} de {len(r['encuadres'])} imágenes válidas · {link('cierre', R/('visita'+r['visita'])/('short-views-'+r['mini'][:12])/'close.json')}" for r in proof['visitas'])
 assert stats['archivo'][:8]=='ec5b0812' and all(v['continuo']for v in stats['casos'])
 malla='La malla de navegación 724d0aff se conserva del mundo 1c1489cf. Regenerarla al cerrar la geometría. Avisar antes de abrir DayZ y usar solo el portátil.'
 drive="""El doble paso de San Petersburgo tiene dos vías separadas por 42,03 m. La calzada conserva la inclinación entre ambas. Antes el coche se inclinaba, volvía al centro y se inclinaba de nuevo al llegar a la segunda vía. Ahora hace una sola transición más larga.

| Pasada | Vía norte | Vía sur |
| --- | ---: | ---: |
| Antes por el eje | 5,41 mm | 5,75 mm |
| Ahora por el eje | 1,29 mm | 2,15 mm |
| Carril hacia el sur | 3,00 mm | 4,06 mm |
| Carril hacia el norte | 2,51 mm | 2,37 mm |

La tabla mide la variación de altura del coche respecto al plano de sus cuatro apoyos en los 15 m anteriores y posteriores a cada vía. Incluye la respuesta de la suspensión. En los cuatro metros a cada lado de los raíles, la variación máxima en las tres pasadas actuales fue de 1,43 mm. Los accesos y la salida en pendiente producen más movimiento. Al seguir el eje, el pico de aceleración vertical con los accesos baja de 0,28 a 0,11 m/s² en la primera vía y de 0,48 a 0,22 m/s² en la segunda.

La comparación por el eje se hizo a 32–38 km/h. También se recorrieron los carriles en ambos sentidos a 45–50 km/h. El sedán vacío mantuvo las cuatro ruedas apoyadas en todas las muestras de los cruces y terminó sin daños. Son registros del servidor de DayZ. No hubo conducción humana ni cámara de conductor. Otra velocidad, un coche distinto o una carga diferente pueden cambiar la sensación."""
 guide=f"""# Baltic · Riberas y pasos a nivel

{head}

{ctx['resumen']}

{checks}

## El doble paso

{drive}

{chart}

## Las imágenes

El visor abre en el doble paso. «Norte» y «Sur» muestran las dos aproximaciones. En «Comparar», arrastra la línea o pulsa «Detalle» para ampliar. Cuando la posición de cámara no coincide o una captura antigua se hizo fuera de tiempo, puedes ver las dos imágenes por separado. El código de ocho caracteres distingue la versión de cada toma.

«Recientes» reúne los {a['new']} puntos revisados en las seis visitas. «Todos» incluye también los {61-a['new']} de la entrega del Vruda. El PDF muestra los 61 lugares y los 23 ángulos adicionales. Las dos aproximaciones a la vía están en la primera página. Para consultar el historial fuera de esta carpeta, extrae el ZIP de fotografías y abre «Abrir.html». Contiene {a['total']} originales, de ellos {a['added']} nuevos. Las otras 272 fotos mantienen sus archivos originales.

{ctx['visual']}

{ctx['limite']}

## Revisión privada {pin}

Usar los tres PBO del ZIP juntos en @BalticPondShore/Addons. Para volver a la entrega anterior, usar los tres de {link('Vruda 3e4cf348',O/'Baltic-Vruda.zip')}. {malla}

{link('Edición y pruebas',technical)} · {link('Sesión',session)}

## Qué mirar en cada punto

{detail}
"""
 brief=f"""**Baltic {pin} · Riberas y pasos a nivel · 16 dic 2026** · {link('Guía',user)} · {head}

{ctx['resumen']}

{a['added']} imágenes nuevas en {a['new']} puntos, con 23 ángulos adicionales, incluidos los dos accesos al doble paso, y {a['total']} fotos en total. {ctx['visita']} {ctx['limite']}

En el portátil se hicieron tres pasadas de sedán en ec5b0812, con las cuatro ruedas apoyadas en todas las muestras de la zona. La variación máxima respecto al plano de los apoyos fue 1,43 mm dentro de los cuatro metros a cada lado de cada vía y 4,06 mm al incluir los accesos de quince metros. Sin conductor humano. {link('Último cierre de visita',close)} · {link('Edición y pruebas',technical)} · {link('Sesión',session)}. Continuar con {zip0.name}. {malla}
"""
 tech=f"""# Baltic · Riberas y pasos a nivel · {pin}

{head}

{ctx['resumen']}

## Terreno y agua

La base es el paquete 3e4cf348 del Vruda. Se conservan los 2.584.973 identificadores. Se trasladaron 13 ejemplares de vegetación dentro de su ribera para despejar los accesos, nueve en la Comuna y cuatro en la A-120. Se ajustaron 13 nodos de cota, siete en el 25b, cinco en la Lyuta y uno en el Zhelcha. Se añadieron 21 rutas de modelo propias para retocar piezas individuales sin modificar los recursos originales del juego. {link('Cambios del terreno',e/'mundo.json')} y {link('Comprobación de los accesos',e/'despeje.json')}.

El tramo principal del 25b usa trece piezas de cauce. Una curva continua gobierna el fondo ancho y los dos bordes. Los extremos enlazan a las piezas que se mantienen. En 621 secciones a lo largo de 66,60 m, el ancho visual del agua va de 2,35 a 4,19 m, y la profundidad visual sobre el eje es al menos 19,2 cm. Al comprobar el contacto a una cota 7 cm inferior se miden entre 1,97 y 3,59 m de agua. Es un arroyo somero. Esta comprobación valora la forma y la continuidad. No evalúa el paso de una lancha.

La zona media del Tigoda tenía una segunda lámina de 3.528 triángulos por encima de la superficie física. Se retiró y se rebajó la punta de grava. Se conservó la lámina de la isla del Zhelcha donde su función difiere y se revisó el paso del agua en torno a la isla. El Suyda conserva la vía y sus apoyos. La nueva máscara de mezcla de grava tiene 4.096 × 4.096 píxeles. Frente a la base del Vruda se editaron 229 modelos en total, incluidas las carreteras. Se modificaron ocho archivos de pesos de terreno en seco. Se conservaron 23.343 entradas originales de los tres PBO sin cambiar su contenido.

{link('Modelos compilados',e/'comparado.json')} · {link('Perfiles del arroyo y 23 sectores',e/'rios.json')} · {link('Comprobación de continuidad',e/'surcos.json')} · {link('Máscara de material',e/'mezcla.json')}

{ctx['tecnica']}

{link('Vegetación en seco',e/'orillasV.json')} · {link('Plantas de ribera',R/'evidencia/T/brotes.json')} · {link('Mezcla en terreno',e/'capas_T.json')} · {link('Paso del agua',R/'evidencia/T/caucesT.json')} · {link('Taludes y remansos',e/'orillasT.json')} · {link('Continuidad de calzada',e/'invariantesT.json')}

## Cruces de carretera y ferrocarril

{drive}

{chart}

El inventario contiene 17 pasos a nivel en 16 carreteras. Entre las dos vías de O-H hay 42,03 m. El siguiente par por proximidad está a 223 m en carreteras distintas. Se ajustaron 50 piezas de carretera con puntos fijos en los extremos y en las vías. La pendiente transversal entre las dos vías se conserva alrededor del 2,95 %. Se midieron el firme, las caras de colisión, los raíles y el terreno a intervalos de 2,5 cm con nueve posiciones transversales. Las 293.913 posiciones incluyen los bordes. Para comparar la superficie practicable se toman hasta 2,36 m del eje.

Con 23 m a cada lado, el máximo de curvatura vertical suavizada baja en los 17 puntos. En la vía norte de O-H pasa de 24,95 a 1,02 por kilómetro y en la sur de 28,16 a 2,08. Al mirar solo los 4 m a cada lado de la vía, siete cruces simples tienen una curvatura máxima mayor que antes. Se alargó el encuentro entre los planos de vía y carretera. En esos siete cruces el máximo central nuevo no supera 2,23 por kilómetro. El cruce distinto con mayor curvatura en la franja central es O-33a, que baja de 10,58 a 5,35 por kilómetro. Son medidas geométricas. No se condujo por los otros 15 pasos en esta ronda.

La comparación del doble paso usa un registro anterior de la misma trayectoria, con la geometría de apoyo comprobada. Se condujo un sedán de serie en ec5b0812 con pedales y volante controlados por el servidor. Se comprobó por SHA-256 que las 121 piezas de los pasos siguen idénticas en {pin}. Cada pasada terminó con el coche detenido y sin pérdida de salud. La lectura se solicitó cada 100 ms por el eje y cada 50 ms en los carriles. La aceleración se estima por diferencia de velocidad vertical dividida por el tiempo real entre muestras. Los picos más breves pueden no aparecer.

El registro conserva la altura del coche menos la media de las cuatro ruedas, que depende de la pendiente y del desfase entre el centro de los apoyos y el origen del vehículo. Para comparar se ajustó un plano a los cuatro contactos por mínimos cuadrados en cada muestra. Se evalúa ese plano en la posición horizontal del vehículo. En el campo plano_mm se conserva el rango de la diferencia vertical resultante. Se usa el mismo cálculo en las tres pasadas y en la referencia anterior.

En una iteración previa, 94e33e98, el movimiento en el centro a velocidad moderada fue algo menor. Se eligió ec5b0812 por los picos de aceleración vertical a lo largo del cruce y sus salidas. En la pasada rápida hacia el sur, en los 22 m de acceso y salida del conjunto, se redujo de 0,69 a 0,41 m/s². Hacia el norte se redujo de 0,60 a 0,32 m/s². Solo cambiaron cuatro piezas de O-H entre esas dos pruebas.

{link('Perfiles de los 17 cruces',O/(name+'-Pasos.json'))} · {link('Medición con el sedán',O/(name+'-Coche.json'))} · {link('Prueba anterior',R/'evidencia/K/contraste_cauce_g.json')} · {link('Comparación de las dos variantes',R/'evidencia/M/aceleraciones.json')} · {link('Cálculo sobre el plano de contacto',src/'apoyo_real.py')}

## Visitas en el portátil

{ctx['visita']} {ctx['visual']} {ctx['limite']}

{runs}

{ctx['banco']}

{checks}

## Continuidad del proyecto

El ZIP de prueba incluye tres PBO. La edición recoge los modelos MLOD y ODOL, los materiales y el catálogo de hashes. Para editar, partir de {link(zip0.name,zip0)} y del mapa {pin}. Usar la tabla de nombres del catálogo de edición. Las fuentes y comprobaciones de esta ronda se conservan en este directorio. La reconstrucción completa depende también del entorno local de herramientas y las capas previas. La entrega de prueba sigue siendo privada. No se creó commit ni se publicó para preservar el trabajo concurrente. {malla}

- Paquete de revisión · {m}
- Mundo · {release['mundo']}
- Archivo editable · {release['edicion']}
{files}

{link('Ficha de entrega',O/(name+'.json'))} · {link('Vista general',user)} · {link('Sesión',session)}
"""
 log=f"""# Baltic · Riberas y pasos a nivel · 16 dic 2026

{brief}
## Revisión

{ctx['tecnica']}

{ctx['visual']}

Una prueba inicial de conducción en 94e33e98 precedió al ajuste de la salida sur. Se repitieron exactamente las tres trayectorias en ec5b0812. Se conservan las mediciones de ambas variantes. La comparación de la pasada por el eje usa además una prueba previa del mismo cruce. {chart}.

{ctx['banco']}

{runs}

La entrega incluye prueba privada, catálogo editable, galería, PDF y fuentes. Sin commit ni publicación. Se conservan los cambios concurrentes. {link('Siguiente edición',zip0)} · {link('Ficha de entrega',O/(name+'.json'))}
"""
 assert all(Path(u).is_file() or Path(u)in [user,technical,session] for u in re.findall(r'\]\(<(.*?)>\)',guide+tech+brief+log))
 if not do:
  for p,t in [(user,guide),(technical,tech),(session,log)]: (D/('previa-'+p.name)).write_text(t,'utf-8')
  print(brief);return
 for p,t in [(user,guide),(technical,tech),(session,log)]:
  assert p.parent.is_dir();put(p,t.encode('utf8'))
 live(brief)
 copy(D/'cierre51.py',src/'cierre51.py')
 copy(D/letter/'texto.json',e/'texto.json')
if __name__=='__main__':finish(sys.argv[1],'--publicar-local' in sys.argv[2:])
