"""Cuaderno local con originales y comparaciones a cámara fija."""
from esquema import dibujar
from lectura_final import *
from revision_blender import NOTAS
def num(x):return ('%.1f'%x).replace('.',',')
CAP=[
 ('El ala de la plaza','Las dos ventanas iluminan el radiador de hierro. El friso de pintura y la cenefa recorren la galería.'),
 ('Equipaje sin recoger','La maleta queda junto a las lamas de madera y los brazos curvos del banco, lejos del paso.'),
 ('Del portal al vestíbulo','El arco enmarca la diagonal entre la entrada oeste y la puerta del andén.'),
 ('Bajo el reloj','La cornisa recorre los tres arcos del testero. El mostrador, la puerta y los horarios ocupan el mismo paño.'),
 ('Regreso a la plaza','La bóveda deja paso a un techo más bajo al entrar en la galería de espera.'),
 ('Salida hacia las vías','La cenefa de terrazo cruza el umbral en línea con el asiento de piedra de la puerta.'),
 ('La taquilla de esquina','El frente se quiebra para atender al viajero que entra desde el andén.'),
 ('La ventanilla','La reja se interrumpe en el vano de latón. El libro queda detrás de la reja, cerca del billete y la bandeja.'),
 ('El despacho cerrado','La puerta de cuarterones lleva dos tablones atravesados. Al lado sigue expuesto el horario de salidas.'),
 ('Las seis y doce','Los tirantes del reloj nacen en el centro del rosetón. Los arcos de la bóveda descansan sobre las pilastras.')]
VISTAS={'sala':'La sala de viajeros','mostrador':'El mostrador de nogal','boleto':'Bandeja y billete','boveda':'Nervios y rosetas','plazadentro':'Desde la entrada oeste','andendentro':'Vista hacia la ciudad','espera':'El banco del ventanal','maleta':'Destino Tosno','archivo':'Puerta de servicio','lateral':'El lateral de la taquilla','zocalo':'Pintura y fundición','dintel':'Encuentro de los arcos','mosaico':'El umbral de terrazo'}
VISTAS.update(vano='El hueco de la ventana',umbral_oeste='Sobre la salida a la plaza',paso='Canto del paso interior')
HUECOS=[('El remate de las ventanas','El dintel de piedra llega hasta el marco azul. Desde abajo se distingue el borde exterior.'),
 ('El umbral de la plaza','El revestimiento une las dos jambas por debajo de la señal de salida.'),
 ('Bajo el rótulo de la ciudad','La piedra continúa por el techo del paso hasta la galería.')]
REFS={'sala':'El vestíbulo de referencia','sala_a':'Otra propuesta de sala'}
DANTES={
 'V03':'La galería tenía un techo plano y la humedad se repetía en distintas partes de la pared.',
 'V04':'Faltaba volumen en el testero y el damero era uniforme de un extremo a otro.',
 'V05':'El banco, el equipaje y los huecos de la galería se veían más angulosos.',
 'V06':'La franja de rombos atravesaba las juntas. Las baldosas claras tenían el mismo brillo en la puerta y junto al zócalo.'}
BANTES={
 'sala':'El techo de la sala era plano. La pared de los horarios no tenía la galería superior de arcos.',
 'mostrador':'El hueco era rectangular y la madera tenía tiras verticales en lugar de paneles.',
 'boleto':'La ventanilla se abría a un interior casi vacío.',
 'boveda':'Vista hacia el techo anterior, antes de apoyar los nervios en las pilastras.',
 'plazadentro':'La entrada de la plaza con el acabado anterior del suelo y los paramentos.',
 'andendentro':'Desde el andén se ve el banco y la maleta junto a la ventana.',
 'espera':'Las lamas y los herrajes de los asientos tenían un perfil más sencillo.',
 'archivo':'La puerta de servicio apenas tenía relieve en sus paneles.',
 'zocalo':'Detalle anterior del radiador y del enlucido a los pies de dos ventanas.',
 'mosaico':'El adorno pasaba por encima de las juntas y cortaba las filas de baldosas antes de llegar al andén.'}
def armar():
 m=read(E/VISITA/'prueba.json');paseo=read(E/PASEO/'prueba.json');s=paseo['prueba']
 assert m['prueba']['estado']=='SOLO_FOTOS' and paseo['mundo']==m['mundo']
 antes=read(E/'comparacion.json')
 sala=read(E/SALA/'prueba.json');detalle=read(E/'comparacion-detalle.json')
 assert sala['mapa']==detalle['mapa']!=m['mapa'] and sala['mundo']==m['mundo']
 assert m['mapa']==read(sector/'Baltic-Moskovski.json')['mapa']!=antes['mapa']
 assert s['estado']=='IDA_Y_VUELTA' and m['mundo']==antes['mundo']and antes['mapa']==PRIMERA['mapa']
 fotos=[];hashes={};pares={}
 def sumar(n,g,t,c,p,h,pareja=None):
  assert (OUT/p).is_file() and sha(OUT/p)==h and p not in hashes
  fotos.append(dict(id=n,g=g,t=t,c=c,src=p,pair=pareja))
  hashes[p]=h
  if pareja and g in ('DayZ','Blender'):pares[n]=pareja
 assert set(DANTES)==set(antes['imagenes']) and set(BANTES)==set(antes['estudio'])
 for i,(t,c)in enumerate(CAP,1):
  k='V%02d'%i
  actual=k in m['imagenes']
  dato=(m if actual else sala)['imagenes'][k]
  sumar(k,'DayZ',t,c,('cierre/'if actual else 'DayZ/')+k+'.jpg',dato['sha256'],('A%02d' if k in DANTES else 'T%02d')%i)
 for i,(t,c)in enumerate(HUECOS,11):
  k='V%02d'%i
  sumar(k,'DayZ',t,c,'cierre/'+k+'.jpg',m['imagenes'][k]['sha256'])
 b=read(OUT/'definitivo/estudio.json')
 assert set(VISTAS)==set(NOTAS)=={v['id']for v in b['views']}
 for i,(k,t)in enumerate(VISTAS.items(),1):
  vista,=[q for q in b['views']if q['id']==k]
  sumar('B%02d'%i,'Blender',t,NOTAS[k],'definitivo/'+k+'.png',vista['sha256'],'P%02d'%i if k in BANTES else 'D%02d'%i if k in DETALLES else None)
 for i,(t,c)in enumerate(CAP,1):
  k='V%02d'%i
  if k in DANTES:sumar(pares[k],'Antes',t,'DayZ · '+DANTES[k],'antes/'+k+'.jpg',antes['imagenes'][k]['sha256'],k)
 for i,(k,t)in enumerate(VISTAS.items(),1):
  j='B%02d'%i
  if k in BANTES:sumar(pares[j],'Antes',t,'Blender · '+BANTES[k],'antes/'+k+'.png',antes['estudio'][k]['sha256'],j)
 notas=['El grano del revoco resalta incluso en la pintura sana.',
        'Primer acabado del banco y la maleta bajo las ventanas.',
        'La bóveda y la galería ya tienen sus tres tramos y sus casetones.',
        'La sala completa durante la prueba del recorrido.',
        'En la vuelta se ven los lados rectos de las lámparas.',
        'La cenefa y el umbral ya están en su posición definitiva.',
        'Vista amplia de la taquilla durante la primera prueba.',
        'La tapa del libro atravesaba la reja junto al arco de latón.',
        'El relieve de la pintura verde se marca demasiado junto a la puerta.',
        'La placa de los tirantes del reloj quedaba fuera del centro del rosetón.']
 for i,((t,_),nota)in enumerate(zip(CAP,notas,strict=True),1):
  k='V%02d'%i
  sumar('T%02d'%i,'Ensayo',t,'DayZ · '+nota,'ensayo/'+k+'.jpg',paseo['imagenes'][k]['sha256'],k if k not in DANTES else None)
 for i in [1,3,5]:
  k='V%02d'%i
  nota='En las ventanas de la derecha asoma una línea de luz bajo el dintel.'if i==3 else 'El dintel todavía tenía el revestimiento incompleto.'
  sumar('S%02d'%i,'Ensayo',CAP[i-1][0],'DayZ · '+nota,'DayZ/'+k+'.jpg',sala['imagenes'][k]['sha256'])
 defecto={'vano':'Sobre la madera queda un hueco oscuro bajo el guardapolvo.','umbral_oeste':'Se ve el revés del muro sobre la puerta de la plaza.','paso':'Falta el tramo central entre las dos molduras.'}
 for i,(k,t)in enumerate(VISTAS.items(),1):
  if k not in DETALLES:continue
  j='B%02d'%i
  sumar(pares[j],'Ensayo',t,'Blender · '+defecto[k],'ensayo/'+k+'.png',detalle['estudio'][k]['sha256'],j)
 for i,(k,t)in enumerate(REFS.items(),1):
  sumar('G%02d'%i,'Gemini',t,'Concepto para la distribución y la luz de la sala. Gemini recibió la petición de Nano Banana 3 sin identificar el modelo de imagen empleado.','referencias/'+k+'.jpg',sha(R/'referencias'/(k+'.jpg')))
 assert len(fotos)==len({o['id']for o in fotos})==61
 assert len(set(hashes.values()))==len(hashes) and len(pares)==23
 byid={o['id']:o for o in fotos}
 assert all(byid[b]['pair']==a and byid[b]['g']in ('Antes','Ensayo') for a,b in pares.items())
 data=[(num(r)+' m',d)for r,d in zip(s['movimiento_xz_m'],('Ida hasta el andén','Vuelta a la plaza'))]+[(num(s['tiempo_s'])+' s','Tiempo total'),(str(s['hitos'])+' / 24','Puntos de paso')]
 pie='En el ensayo de marcha, el personaje entró por el lateral de la plaza, cruzó el vestíbulo y salió hacia los topes. Subió la rampa de madera hasta el andén y volvió por el mismo camino. Las dos líneas siguen las posiciones que registró el servidor.'
 plano=dibujar(read(E/PASEO/'traza.json'))
 variables={'FOTOS':json.dumps(fotos,ensure_ascii=False),'PORTADA':'"B01"','HASH':m['mapa'][:8],'WRP':m['mundo'][:8],'PLANO':plano,'PIE':pie,'DATOS':''.join('<span><b>'+a+'</b>'+d+'</span>'for a,d in data)}
 html=(R/'fuentes/visor_m01.html').read_text('utf8')
 for k,v in variables.items():
  key='%%'+k+'%%'
  assert html.count(key)==1
  html=html.replace(key,v)
 assert '%%'not in html
 for p,bb in [('recorrido.svg',plano.encode()),('index.html',html.encode()),('fotos.json',enc(dict(archivos=hashes,detalle=fotos,pares=pares,mapa=m['mapa'],anterior=antes['mapa'],ensayo=paseo['mapa'],sala=sala['mapa'])))]:
  target=OUT/p
  if target.exists() and target.read_bytes()!=bb:raise RuntimeError('Revisar el borrador '+p)
  put(target,bb)
 print('Galería',len(fotos),len(pares),sha(OUT/'index.html'),flush=True)
if __name__=='__main__':armar()
