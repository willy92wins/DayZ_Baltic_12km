"""Solo dos altas Land_ en el mapa existente. El resto de piezas son objetos estáticos."""
from lote_k import *
from materiales_juego import convertir,CONV
from identidad_hitos import CFG
def declarar(original):
 a=b'units[]={';b=b'\tclass Land_water_join_bed_0: HouseNoDestruct'
 assert original.count(a)==original.count(b)==1
 defs=b'';unidades=b''
 for k,n in CASAS.items():
  assert n.lower().encode()not in original.lower()
  ruta=chr(92)+FORMAS[k].replace('/',chr(92))
  defs+=('\tclass '+n+': HouseNoDestruct\n\t{\n\t\tscope=1;\n\t\tmodel="'+ruta+'";\n\t};\n').encode('ascii')
  unidades+=('"'+n+'",').encode('ascii')
 nuevo=original.replace(a,a+unidades,1).replace(b,defs+b,1)
 assert nuevo.replace(defs,b'',1).replace(unidades,b'',1)==original
 return nuevo
def generar(d):
 assert sha(CFG/'config.cpp')==ANT['plantillas']and sha(CFG/'config.bin')==ANT['config']
 x=d/'config.cpp';y=d/'config.bin';v=d/'lectura.cpp'
 put(x,declarar((CFG/'config.cpp').read_bytes()))
 if not y.is_file():convertir(x,y)
 if not v.is_file():convertir(y,v,'-txt')
 raw=v.read_bytes().lower()
 for k,n in CASAS.items():
  assert raw.count(n.lower().encode())==2,(n,raw.count(n.lower().encode()))
  assert raw.count(FORMAS[k].replace('/',chr(92)).encode())==1
 assert b'land_baltic_moskovski_m01'in raw
 save(d/'clases.json',dict(antes=ANT['config'],antes_cpp=ANT['plantillas'],bin=sha(y),cpp=sha(x),lectura=sha(v),conversor=sha(CONV),clases=CASAS))
 print('Dos clases',sha(x),sha(y))
if __name__=='__main__':generar(Z/sys.argv[1]/'cfg')
