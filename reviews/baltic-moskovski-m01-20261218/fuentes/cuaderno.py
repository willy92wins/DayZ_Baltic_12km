"""Galería portátil de M01. Solo originales con su huella. Los recorridos son muestras del servidor."""
from esquema import dibujar
from base_m01 import *
from revision_blender import NOTAS
def num(x):return ('%.1f'%x).replace('.',',')
CAP=[
 ('Desde el andén','La torre se ve completa por encima del rótulo y de los tres arcos. En su esfera queda una sola aguja.','El haya que bordeaba la rampa tapaba la torre y gran parte de la fachada.'),
 ('Portal de la plaza','Acceso lateral al ala de espera, por la placa n.º 7.','La puerta oeste de partida. Se conservan el umbral y la orientación.'),
 ('De la plaza a las vías','La salida queda al otro lado del arco. Los marcos se ven ahora por dentro y por fuera.','El reflejo del cielo cubría casi toda la carpintería de las ventanas laterales.'),
 ('El reloj de la sala','La taquilla está en la esquina. La puerta de servicio está cerrada con dos tablones y el reloj cuelga sobre la sala.','La primera cámara cortaba la parte superior del reloj. La segunda visita se aleja para incluirlo entero.'),
 ('Vuelta hacia la ciudad','La maleta y el banco de madera quedan al margen de la diagonal de paso.','Antes del cambio de marcos y de reflejos en el ala de espera.'),
 ('Salida a los trenes','El vano central permanece abierto. El cristal roto de la derecha conserva fragmentos irregulares en el marco.','Los restos de cristal de la ventana derecha repetían el mismo diente triangular.'),
 ('Marquesina del andén 1','La cubierta descansa sobre ménsulas de hierro fijadas a la pared. El paso no tiene pilares.','Primer montaje de la marquesina y del indicador de vía.'),
 ('Entre los topes y la rampa','Al salir hacia las vías se sube por la rampa de madera, a la derecha de los topes. El haya queda en la franja verde.','La copa y el tronco estaban pegados a la rampa.'),
 ('Desde la explanada','En la esfera de frente falta el minutero. La de la izquierda mantiene sus dos agujas.','La vista anterior se hizo desde la zona en la que ahora se encuentra el haya. La segunda visita se acerca a la explanada.'),
 ('Bajo el minutero','La punta se asoma por encima de la entrada. En las vistas de Blender se ve el resto de la pieza sobre el zinc.','')]
VISTAS={'alero':'De la esfera al alero','minutero':'El minutero desprendido','huella':'El eje de la esfera sur','torre':'Las dos caras del reloj','frente':'Fachada y ala de espera','plaza':'Entrada oeste','cruce':'El arco de paso','sala':'Taquillas y horarios','taquilla':'Ventanilla y archivo','inverso':'Hacia la plaza','marquesina':'Hierro, zinc y vidrio','norte':'Fachada posterior','planta':'Las cubiertas'}
REFS={'frente':'Fachada de referencia','sala':'Sala de referencia','anden':'Andén de referencia','sala_a':'Variante de la sala','anden_a':'Variante del andén'}
def armar():
 m=read(E/'visita03/prueba.json');s=m['prueba']
 antes=read(E/'visita02/prueba.json')
 assert m['mapa'].startswith('16685721') and s['estado']=='IDA_Y_VUELTA'
 fotos=[];hashes={}
 def sumar(n,g,t,c,p,h,pareja=None):
  assert (OUT/p).is_file() and sha(OUT/p)==h and p not in hashes
  fotos.append(dict(id=n,g=g,t=t,c=c,src=p,pair=pareja))
  hashes[p]=h
 for i,(t,c,a)in enumerate(CAP,1):
  k='V%02d'%i
  sumar(k,'DayZ',t,c,'DayZ/'+k+'.jpg',m['imagenes'][k]['sha256'],'A%02d'%i if i<10 else None)
 b=read(OUT/'definitivo/estudio.json')
 assert set(VISTAS)==set(NOTAS)=={v['id']for v in b['views']}
 for i,(k,t)in enumerate(VISTAS.items(),1):
  vista,=[q for q in b['views']if q['id']==k]
  sumar('B%02d'%i,'Blender',t,NOTAS[k],'definitivo/'+k+'.png',vista['sha256'])
 for i,(t,c,a)in enumerate(CAP[:-1],1):
  k='V%02d'%i
  sumar('A%02d'%i,'Antes',t,a,'antes/'+k+'.jpg',antes['imagenes'][k]['sha256'],k)
 for i,(k,t) in enumerate(REFS.items(),1):
  sumar('G%02d'%i,'Gemini',t,'Concepto para el diseño, generado con Gemini. Se solicitó Nano Banana 3. La herramienta no indicó la versión de imagen utilizada.','referencias/'+k+'.jpg',sha(R/'referencias'/(k+'.jpg')))
 assert len(fotos)==len({o['id']for o in fotos})==37
 assert len(set(hashes.values()))==len(hashes)
 data=[(num(r)+' m',d)for r,d in zip(s['movimiento_xz_m'],('Ida hasta el andén','Vuelta a la plaza'))]+[(num(s['tiempo_s'])+' s','Tiempo total'),(str(s['hitos'])+' / 24','Puntos de paso')]
 pie='El personaje entró por el lateral de la plaza, cruzó el vestíbulo y salió hacia los topes. Subió la rampa de madera hasta el andén y volvió por el mismo camino. El plano recoge las posiciones registradas en el servidor, sin alisar la traza. Las cámaras se colocaron después del recorrido.'
 plano=dibujar(read(E/'visita03/traza.json'))
 variables={'FOTOS':json.dumps(fotos,ensure_ascii=False),'PORTADA':'"V01"','HASH':m['mapa'][:8],'WRP':m['mundo'][:8],'PLANO':plano,'PIE':pie,'DATOS':''.join('<span><b>'+a+'</b>'+d+'</span>'for a,d in data)}
 html=(R/'fuentes/visor_m01.html').read_text('utf8')
 for k,v in variables.items():
  key='%%'+k+'%%'
  assert html.count(key)==1
  html=html.replace(key,v)
 assert '%%'not in html
 for p,bb in [('recorrido.svg',plano.encode()),('index.html',html.encode()),('fotos.json',enc(dict(archivos=hashes,detalle=fotos)))]:
  target=OUT/p
  if target.exists() and target.read_bytes()!=bb:raise RuntimeError('Revisar el borrador '+p)
  put(target,bb)
 print('Galería',len(fotos),sha(OUT/'index.html'),flush=True)
if __name__=='__main__':armar()
