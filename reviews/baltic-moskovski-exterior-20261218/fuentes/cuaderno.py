"""Cuaderno local con originales y comparaciones a cámara fija."""
from esquema import dibujar
from lectura_final import *
def num(x):return ('%.1f'%x).replace('.',',')
CAP=[
 ('De vuelta a la estación','La tarima queda a la izquierda de las dos toperas y conduce al vestíbulo. Sobre la puerta se ve el reloj al que le falta el minutero.'),
 ('Entrada por la plaza','El sol roza la cal junto a la primera ventana. El farol y la placa del número 7 marcan la entrada lateral abierta.'),
 ('El último postigo','Las tablas clavadas en la ventana interrumpen la fila de postigos verdes. Junto al farol se ve el extremo de la cubierta que mira a las vías.'),
 ('Al final del carril','Las dos caras de choque quedan delante de los refuerzos. Dos barras se cruzan entre los pies atornillados al carril.'),
 ('Listones de roble','El banco deja libre el paso hacia la curva. Las lamas más expuestas han perdido parte de la pintura.'),
 ('El nombre del destino','La placa esmaltada se sujeta a dos postes. El cartel pequeño identifica el andén desde el recorrido a pie.'),
 ('Bajo la marquesina','La placa cuelga de dos varillas. Mira a su derecha, donde el extremo del minutero sobresale por el borde de la chapa.'),
 ('La subida al andén','Los tablones del pie de rampa llegan a la grava. A la izquierda, dos tirantes cruzados y un travesaño a franjas cierran la vía. La línea amarilla sigue la curva.'),
 ('Las dos caras del reloj','La esfera lateral aún tiene ambas agujas. En la del andén solo queda la de las horas. La bajante del ala izquierda acaba junto al zócalo.'),
 ('Tres arcos sobre la puerta','Desde la puerta se ve el reflejo del sol en el cristal central y, debajo, la punta de latón doblada sobre el alero.'),
 ('Desde la curva','Al segundo banco le falta una lama. Desde el extremo del andén se ve cómo las vías enmarcan la estación entre las casas y los árboles.'),
 ('Detrás de la estación','En el lado de sombra se aprecian las grietas finas, el ladrillo expuesto y los restos de pintura junto al hueco cerrado.'),
 ('A ras de fachada','El grano se suaviza entre las ventanas y vuelve a levantarse junto al ladrillo visto. Por el cristal roto se ve la taquilla del vestíbulo.')]
DANTES={
 'V01':'Las dos vías terminaban en vigas simples y la tarima quedaba por encima del terreno.',
 'V02':'Primera versión del portal oeste, con el vestíbulo anterior al fondo.',
 'V07':'La chapa, los apoyos y las losas de la galería todavía tenían el primer acabado.',
 'V08':'Los raíles terminaban sobre una superficie lisa y quedaba un escalón oscuro en la tarima.',
 'V09':'Los desconchones se repetían alrededor de las ventanas y sobre el zócalo.',
 'V10':'El primer acabado de los arcos y el frente metálico vistos desde los raíles.'}
BANTES={
 'frente':'Fachada anterior con la distribución original de manchas entre ventanas.',
 'desague':'Tramo inferior de la bajante antes de detallar las abrazaderas y la boca.',
 'postigo':'Vista de la madera que cerraba la ventana del ala este.',
 'vuelo':'Encuentro de las vigas con el borde de la cubierta original.',
 'bajoluz':'Primer detalle del hierro bajo el alero y el acceso al vestíbulo.',
 'marquesina':'Vista oblicua bajo los apoyos de la marquesina original.',
 'embocadura':'Fachada oeste antes de dar espesor a los remates junto al farol.',
 'tejados':'Aspecto de las cubiertas antes de trabajar las juntas de chapa.',
 'norte':'Primer revestimiento de la fachada posterior de los viajeros.',
 'alero':'La torre ya había perdido una aguja en esta cara.',
 'minutero':'La aguja en su apoyo original, antes de renovar la chapa.',
 'muro':'Textura anterior de los paños y las molduras del ala cerrada.',
 'zocalito':'El granito a ras de calle antes de detallar sus juntas.'}
def armar():
 m=read(E/CIERRE/'prueba.json');paseo=read(E/VISITA/'prueba.json');s=paseo['prueba']
 antes=read(E/'comparacion.json')
 assert m['prueba']['estado']=='SOLO_FOTOS' and paseo['mundo']==m['mundo']==antes['mundo']
 assert s['estado']=='IDA_Y_VUELTA' and m['mapa']==read(FINAL/'Baltic-Moskovski.json')['mapa']
 assert paseo['mapa']==MARCHA and antes['mapa']==PRIMERA['mapa'] and antes['modelo_anterior']==inside['mapa']
 assert set(m['imagenes'])=={'V02','V13'} and len(paseo['imagenes'])==12
 assert read(E/'plaza/acabado.json')['diferencias']==[KEY]
 fotos=[];hashes={};pares={}
 def sumar(n,g,t,c,p,h,pareja=None):
  assert (OUT/p).is_file() and sha(OUT/p)==h and p not in hashes
  fotos.append(dict(id=n,g=g,t=t,c=c,src=p,pair=pareja))
  hashes[p]=h
  if pareja and g in ('DayZ','Estación'):pares[n]=pareja
 assert set(DANTES)==set(antes['imagenes']) and set(BANTES)==set(antes['estudio'])
 for i,(t,c)in enumerate(CAP,1):
  k='V%02d'%i
  nueva=k in m['imagenes']
  dato=(m if nueva else paseo)['imagenes'][k]
  sumar(k,'DayZ',t,c,('Plaza/'if nueva else 'DayZ/')+k+'.jpg',dato['sha256'],'A%02d'%i if k in DANTES else None)
 for g,root,letra,notas in [('Estación','Edificio','B',FACHADA),('Andén','Anden','M',ANDEN)]:
  vistas=read(OUT/root/'estudio.json')['views']
  assert list(notas)==[q['id']for q in vistas]
  for i,((k,(t,c)),vista) in enumerate(zip(notas.items(),vistas,strict=True),1):
   sumar(letra+'%02d'%i,g,t,c,root+'/'+k+'.png',vista['sha256'],'P%02d'%i if g=='Estación'and k in BANTES else None)
 for i,(t,c)in enumerate(CAP,1):
  k='V%02d'%i
  if k in DANTES:sumar(pares[k],'Antes',t,'DayZ · '+DANTES[k],'antes/'+k+'.jpg',antes['imagenes'][k]['sha256'],k)
 for i,(k,(t,c))in enumerate(FACHADA.items(),1):
  j='B%02d'%i
  if k in BANTES:sumar(pares[j],'Antes',t,'Blender · '+BANTES[k],'antes/'+k+'.png',antes['estudio'][k]['sha256'],j)
 sumar('T02','Prueba','La pared a contraluz','DayZ · En el paseo, la zona soleada entre las ventanas parecía una capa de grava. Pulsa C para ver la cal suavizada.','DayZ/V02.jpg',paseo['imagenes']['V02']['sha256'],'V02')
 for i,(k,t)in enumerate([('frente','La torre y el pórtico'),('anden','La estación desde las vías')],1):
  sumar('G%02d'%i,'Gemini',t,'Referencia de ambiente para el diseño. Gemini recibió la petición de Nano Banana 3 sin identificar el modelo de imagen empleado.','referencias/'+k+'.jpg',sha(R/'referencias'/(k+'.jpg')))
 assert len(fotos)==len({o['id']for o in fotos})==65
 assert len(set(hashes.values()))==len(hashes)==len(fotos) and len(pares)==19
 byid={o['id']:o for o in fotos}
 assert all(byid[b]['pair']==a and byid[b]['g']=='Antes' for a,b in pares.items())
 data=[(num(r)+' m',d)for r,d in zip(s['movimiento_xz_m'],('Ida hasta el andén','Vuelta a la plaza'))]+[(num(s['tiempo_s'])+' s','Tiempo total'),(str(s['hitos'])+' / 24','Puntos de paso')]
 pie='En el ensayo de marcha, el personaje entró por el lateral de la plaza, cruzó el vestíbulo y salió hacia los topes. Subió la rampa de madera hasta el andén y volvió por el mismo camino. Las dos líneas siguen las posiciones que registró el servidor.'
 plano=dibujar(read(E/VISITA/'traza.json'))
 variables={'FOTOS':json.dumps(fotos,ensure_ascii=False),'PORTADA':'"V01"','HASH':m['mapa'][:8],'WRP':m['mundo'][:8],'PLANO':plano,'PIE':pie,'DATOS':''.join('<span><b>'+a+'</b>'+d+'</span>'for a,d in data)}
 html=(R/'fuentes/visor_m01.html').read_text('utf8')
 for k,v in variables.items():
  key='%%'+k+'%%'
  assert html.count(key)==1
  html=html.replace(key,v)
 assert '%%'not in html
 for p,bb in [('recorrido.svg',plano.encode()),('index.html',html.encode()),('fotos.json',enc(dict(archivos=hashes,detalle=fotos,pares=pares,mapa=m['mapa'],anterior=antes['mapa'],ensayo=paseo['mapa'],edificio_anterior=inside['mapa'],prueba_de_grano=['V02','T02'])))]:
  target=OUT/p
  if target.exists() and target.read_bytes()!=bb:raise RuntimeError('Revisar el borrador '+p)
  put(target,bb)
 print('Galería',len(fotos),len(pares),sha(OUT/'index.html'),flush=True)
if __name__=='__main__':armar()
