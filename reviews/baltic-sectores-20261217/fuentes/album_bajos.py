from publicar_bajos import *
def preparar():
 root=D/'O1';gal=root/'pares'
 pin=read(root/(pack+'.json'))['mapa']
 panel=read(E/'atlas_O.json');docs=read(E/'capturas_O.json')
 assert pin==read(E/'edicion-O.json')['mapa']
 assert panel['archivo']==sha(O/'Baltic-Atlas.html')and panel['fotos']==len(docs)==87 and panel['pares']==27
 base={v['archivo']:v for v in docs}
 assert len(base)==87
 grupo=read(gal/'comparaciones.json');arch={}
 for row in grupo:
  code0=row['id'];a=base[row['izquierda']];b=base[row['derecha']]
  assert code0==a['id']==b['id'] and a['titulo']==b['titulo']==row['titulo']
  assert a['sha']!=b['sha'] and b['ultima_del_punto'] and not a['ultima_del_punto']
  f=gal/row['archivo'];assert sha(f)==row['sha'] and f.parent==gal
  with Image.open(f)as im:
   assert im.width in range(1580,1601)and im.height in range(593,790)
   im.verify()
  arch[f.name]=f.read_bytes()
 assert len(arch)==29
 arch['Comparaciones.csv']=tabla(grupo)
 arch['LEEME.md']=(('# Baltic · 27 encuadres con varias visitas\n\nCada imagen es una captura del comparador del atlas. A la izquierda está la primera visita disponible para ese ángulo, que ya incluía parte de la obra. A la derecha está la última toma disponible de ese lugar. El desplegable y el título identifican las versiones. Las dos imágenes con sufijo «ultimo-cambio» aíslan el ajuste de los taludes de Pliussa entre los paquetes 1f17ea11 y 60e57013.\n\nLa comparativa se ve a menor escala. Para leer el terreno a resolución original abre los JPG de Baltic-Fotos.zip o el botón Original en Baltic-Atlas.html. Es posible que cambien la altura de los ojos, la vegetación y las sombras entre visitas.\n')).encode()
 paquete(O/'Baltic-Comparativas.zip',arch,pin)
 for q,n in [('V28-ultimo-cambio','Taludes'),('V21','Saba-Sectores'),('V09','Sendero-Gdov'),('V24','Estribo-Mga'),('V30','Kingisepp'),('V31','Nezhnovo'),('V32','Sabsk'),('V33','Brazo'),('V34','Costa')]:
  put(O/('Baltic-'+n+'.jpg'),arch[q+'.jpg'])
 with zipfile.ZipFile(O/'Baltic-Fotos.zip')as fotos:
  for row in docs:
   if not row['version_final']:continue
   b=fotos.read(row['ruta']);assert code(b)==row['sha']and row['paquete']==pin
   put(O/('Baltic-Golfo-'+row['id']+'.jpg'),b)
 put(O/'Baltic-Atlas.jpg',(root/'visor-ONMLKJIHGEDB/final-vista.jpg').read_bytes())
 for suffix,title in [('bajos','Bajos'),('nezh','Agua-baja'),('nezh-alto','Agua-alta'),('aldea','Begunitsy'),('ilmen','Ilmen'),('entrada','Llegadas'),('elegir','Opciones'),('carga','Carga'),('album','Capturas')]:
  put(O/('Baltic-'+title+'.jpg'),(root/('visor-ONMLKJIHGEDB/final-'+suffix+'.jpg')).read_bytes())
 b=(root/'visor-ONMLKJIHGEDB/final-seleccion.csv').read_bytes()
 rows=leer_csv(b)
 assert len(rows)==74 and len(set(t['ID']for t in rows))==74 and all(t['Paquete']==pin and t['Elegida']==('B'if t['ID']=='L1219'else'A')for t in rows)
 with zipfile.ZipFile(O/'Baltic-Plan.zip')as f:
  opciones={(a['id'],a['opcion']):a for a in leer_csv(f.read('02-Variantes.csv'))}
  for fila in rows:
   q=opciones[fila['ID'],fila['Elegida']]
   assert q['nombre']==fila['Nombre']
   for key,col in [('X','x'),('Y','y'),('Z','z'),('Enlace X','enlace_x'),('Enlace Z','enlace_z'),('Metros','llegada_m')]:
    assert float(fila[key].replace(',','.'))==float(q[col].replace(',','.'))
 put(O/'Baltic-Seleccion.csv',b)
 save(E/'comparaciones_O.json',grupo)
if __name__=='__main__':preparar()
