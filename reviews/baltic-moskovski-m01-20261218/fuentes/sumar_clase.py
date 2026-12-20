"""Añadir solo la clase y la unidad de M01 a una fuente Baltic compatible.

Uso: python sumar_clase.py origen/config.cpp salida/config.cpp
La salida debe ser nueva. No escribe en el origen ni elige identificadores del WRP.
"""
from pathlib import Path
import sys
MODELO=r'\dayz_baltic_12km_dev\tb\narva_trial\moskovski\baltic_moskovski_m01.p3d'
CLASE='Land_baltic_moskovski_m01'
def ampliar(buf):
 if b'baltic_moskovski_m01'in buf.lower():raise ValueError('M01 ya existe. Examinar la clase antes de integrar.')
 eol='\r\n' if b'\r\n' in buf else '\n'
 units=b'units[]={'
 anchor=b'\tclass Land_water_join_bed_0: HouseNoDestruct'
 if buf.count(units)!=1 or buf.count(anchor)!=1:
  raise ValueError('Las anclas de Baltic han cambiado. Revisar la declaración y los bloques a mano.')
 decl=('\tclass '+CLASE+': HouseNoDestruct\n\t{\n\t\tscope=1;\n\t\tmodel="'+MODELO+'";\n\t};\n').replace('\n',eol).encode('ascii')
 entry=('"'+CLASE+'",').encode('ascii')
 result=buf.replace(units,units+entry,1).replace(anchor,decl+anchor,1)
 if result.replace(decl,b'',1).replace(entry,b'',1)!=buf:raise ValueError('Cambios fuera de la clase')
 return result
def main(argv):
 src,out=map(Path,argv)
 if (src.name.lower(),out.name.lower())!=('config.cpp','config.cpp'):raise ValueError('Se espera config.cpp de entrada y salida')
 result=ampliar(src.read_bytes())
 with out.open('xb') as f:f.write(result)
 if out.read_bytes()!=result:raise OSError('Lectura tras guardar')
 print('Alta de '+CLASE+' en '+str(out))
if __name__=='__main__':main(sys.argv[1:])
