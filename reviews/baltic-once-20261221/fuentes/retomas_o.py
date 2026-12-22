"""Repetir sólo los encuadres necesarios con la misma versión instalada de Baltic."""
from base_o import *
from fusion_o import final
import vistas_o as v, banco_o as b

# Posición local y punto de interés. No se mueve la vegetación para conseguir la foto.
PUNTOS={
 'V09':((-.5,-21.5),(0.,3.8,-1.7)),      # Entre el avellano y la farola del parque.
 'V17':((8.1,-13.4),(1.0,2.24,-3.15)),   # Acercar el rótulo y apartar el sol del centro.
}

def reencuadre(nativo,sel):
 filas,datos=b.elegir(nativo,sel)
 assert [f[0]for f in filas]==sel and len(sel)==len(set(sel))
 if not set(sel)&PUNTOS.keys():return filas,datos
 w=final(nativo)
 v.vn.utilizar(w.h)
 d=read(ANT/'registro_nucleos.json')
 assert sha(ANT/'registro_nucleos.json')==M['indices']['registro_nucleos.json']
 anteriores=v.PATIO
 try:
  v.PATIO={**anteriores,**PUNTOS}
  for i,key in enumerate(sel):
   if key not in PUNTOS:continue
   j,sentido=divmod(int(key[1:])-1,4)
   ref=REFS[j]
   assert sentido<2 and datos[i]['ref']==ref
   toma,apoyo=v.a_fachada(ref,sentido,v.obstaculos(ref,d))
   assert toma[:2]==filas[i][:2]and apoyo['id']==key
   assert apoyo['clear']>1.12 and abs(apoyo['support'])<.002
   filas[i],datos[i]=json.loads(json.dumps([toma,apoyo],allow_nan=False,default=lambda x:x.tolist()))
 finally:v.PATIO=anteriores
 return filas,datos

if __name__=='__main__':
 assert len(sys.argv)==3
 b.preparar(sys.argv[1],'entrega02','zona02',sys.argv[2],selector=reencuadre)
