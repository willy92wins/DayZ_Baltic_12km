from base16 import *
def informe():
 d=read(E/'variantes.json')['clases'];sitios=read(E/'casas.json')
 def igual(x,y):return d[x][y]['triangulos_iguales_al_mm']
 assert {k for k in d if 'W'in d[k] and igual(k,'W')}=={'Land_House_1W02_Blue','Land_House_1W04_Yellow','Land_City_Hospital_East','Land_Village_HealthCare_East'}
 assert len(sitios)==18 and len([t for t in sitios if igual(t['alternativa'],'W')])==4
 src='https://www.bohemia.net/en/blog/dayz-frostline-out-now'
 lines=['# Edificios de Sakhal en Baltic','',
 '**Sí.** Se pueden referenciar las variantes oficiales instaladas sin pedir Frostline a quien entre en Baltic por el mero hecho de usar estos edificios. Reservaría la combinación de madera pintada y cubiertas envejecidas para casas concretas de los barrios. Esta entrega mantiene los edificios actuales.','',
 f'[Bohemia Interactive explica el uso para mapas y servidores personales de la comunidad]({src}). Para conectarse al terreno oficial Sakhal sí se exige Frostline. Para Baltic usaría las clases y rutas instaladas con el juego. No empaquetaría ningún P3D ni textura de Bohemia. La publicación no resuelve condiciones comerciales distintas del uso personal.','',
 '## Dónde empezaría','',
 '1. **Ust-Luga**. Probaría la casa azul de una planta del patio portuario, ID 19401555. Su color de madera pintada encaja con la actividad marítima.',
 '2. **Begunitsy**. Empezaría por la amarilla de una planta, ID 19401540, cerca del cine. Mantendría las casas contiguas de otro tono para que la calle no se repita.',
 '3. **Próximos equipamientos**. El consultorio y el hospital orientales coinciden con sus equivalentes en los triángulos de colisión y de suelo medidos. Hoy no hay ejemplares de sus dos bases en este WRP.','',
 'De las 18 casas del mapa con pareja de color, cuatro conservan el suelo transitable de su modelo base. Cambia la colisión en todas las familias de casas comparadas. Evitaría una sustitución global. Dejaría fuera las variantes de daño con nieve para este paisaje de temporada templada.','',
 '## Medidas sobre los modelos instalados','',
 '| Clase de Sakhal | Ejemplares del modelo base | Colisión | Suelo transitable |',
 '| --- | ---: | --- | --- |']
 for n,t in d.items():
  if 'original'not in t:continue
  si=lambda x:'Coincide'if igual(n,x)else 'Cambia'
  lines.append(f"| \x60{n}\x60 | {t['existentes']} | {si('G')} | {si('W')} |")
 lines+=['','El cotejo toma los triángulos de Geometry y Roadway con el origen real del modelo y redondea sus coordenadas al milímetro. Que cambie un triángulo no implica que la puerta falle. Para el piloto comprobaría apoyo de escalones y umbrales, apertura de puertas, paso interior, posición del botín y carga de la dependencia DZ_Structures_Sakhal. Esta comparación es de archivos. No prueba la partida con las casas sustituidas.','',
 '## Las cuatro casas con el mismo suelo','',
 '| Clase propuesta | ID de Baltic | Centro X, Z en metros |',
 '| --- | ---: | ---: |']
 for t in sitios:
  if igual(t['alternativa'],'W'):
   x,z=t['centro'];lines.append(f"| \x60{t['alternativa']}\x60 | {t['id']} | {x:.1f}, {z:.1f} |")
 lines+=['','Se han leído las clases de DZ/structures_sakhal/config.cpp y DZ/structures/residential/config.cpp, los modelos instalados correspondientes y el inventario del mapa de partida fec5cb9a. No se han importado ni redistribuido recursos de Sakhal.']
 for p in (REV,OUT):outdata(p/'Sakhal.md',('\n'.join(lines)+'\n').encode())
 print('Sakhal',len(d),len(sitios))
if __name__=='__main__':informe()
