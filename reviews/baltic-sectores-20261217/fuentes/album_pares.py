from publicar import *
def preparar():
 root=D/'M1';gal=root/'pares'
 pin=read(root/(pack+'.json'))['mapa']
 panel=read(E/'atlas.json');docs=read(E/'capturas.json')
 assert pin=='60e570134a25d0bc3ffce8b25f862b6beb34424934391ee73ba7898ae614907e'
 assert panel['archivo']==sha(O/'Baltic-Atlas.html')and panel['fotos']==len(docs)==77 and panel['pares']==22
 base={v['archivo']:v for v in docs}
 assert len(base)==77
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
 assert len(arch)==24
 arch['Comparaciones.csv']=tabla(grupo)
 arch['LEEME.md']=(('# Baltic · 22 encuadres con varias visitas\n\nCada imagen es una captura del comparador del atlas. A la izquierda está la primera visita disponible para ese ángulo, que ya incluía parte de la obra. A la derecha está la última toma disponible de ese lugar. El desplegable y el título identifican las versiones. Las dos imágenes con sufijo «ultimo-cambio» aíslan el ajuste de los taludes de Pliussa entre los paquetes 1f17ea11 y 60e57013.\n\nLa comparativa se ve a menor escala. Para leer el terreno a resolución original abre los JPG de Baltic-Fotos.zip o el botón Original en Baltic-Atlas.html. Es posible que cambien la altura de los ojos, la vegetación y las sombras entre visitas.\n')).encode()
 paquete(O/'Baltic-Comparativas.zip',arch,pin)
 for q,n in [('V28-ultimo-cambio','Taludes'),('V21','Saba-Sectores'),('V09','Sendero-Gdov'),('V24','Estribo-Mga')]:
  put(O/('Baltic-'+n+'.jpg'),arch[q+'.jpg'])
 with zipfile.ZipFile(O/'Baltic-Fotos.zip')as fotos:
  for row in docs:
   if not row['version_final']:continue
   b=fotos.read(row['ruta']);assert code(b)==row['sha']and row['paquete']==pin
   put(O/('Baltic-Pliussa-'+row['id']+'.jpg'),b)
 put(O/'Baltic-Atlas.jpg',(root/'visor-MLKJIHGEDB/final-vista.jpg').read_bytes())
 save(E/'comparaciones.json',grupo)
if __name__=='__main__':preparar()
