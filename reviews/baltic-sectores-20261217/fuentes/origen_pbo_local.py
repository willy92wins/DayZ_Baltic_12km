from respaldo_temporal import local,marca,init,real,espacio
import comun as cm
def disponible():
 if not marca.is_file():return False
 assert marca.read_text()==str(real)
 assert espacio()<7.65 and cm.D==real
 if not (local/'cauces3/control_cauces.json').is_file():return False
 for n,pin in cm.A['archivos'].items():
  assert cm.sha(local/'base'/n)==pin
 init()
 return True
def ruta_activa(carpeta):
 x=real/carpeta
 if carpeta in ('viales2','cauces3','saba6','cauces4','saba8','saba10','cauces6','cauces7') and (local/carpeta/'obra.json').is_file() and (real/('traspaso-'+carpeta+'.sha256')).is_file():
  if cm.sha(x/'obra.json')!=cm.sha(local/carpeta/'obra.json'):raise ValueError(carpeta)
  return local/carpeta
 return x
