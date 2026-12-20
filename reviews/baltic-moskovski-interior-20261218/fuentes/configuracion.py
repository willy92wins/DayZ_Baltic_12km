"""Alta única en CfgPatches y CfgVehicles. El fichero de la entrega previa solo se lee."""
from materiales_juego import *
REF='55e74a4b17b8902cef736a66eee3ec605be0909fdbd887a3b3ff26d8e42a4cd5'
def alta(original):
 assert MOD.encode() not in original.lower()
 a=b'units[]={';b=b'\tclass Land_water_join_bed_0: HouseNoDestruct'
 assert original.count(a)==original.count(b)==1
 modelo='\\'+MODEL.replace('/','\\')
 decl=('\tclass '+CLASS+': HouseNoDestruct\n\t{\n\t\tscope=1;\n\t\tmodel="'+modelo+'";\n\t};\n').encode('ascii')
 un=('"'+CLASS+'",').encode('ascii')
 q=original.replace(a,a+un,1).replace(b,decl+b,1)
 assert q.replace(decl,b'',1).replace(un,b'',1)==original
 return q
def verificar():
 t=T/'config'
 t.mkdir(exist_ok=True,parents=True)
 assert sha(PARENT/'config.bin')==sha(T/'cfg-ref.bin')==REF
 dst=t/'config.cpp';bin=t/'config.bin'
 put(dst,alta(SRC.read_bytes()))
 if not bin.exists():convertir(dst,bin)
 ar=[]
 for x,y in [(PARENT/'config.bin',t/'antes.txt'),(bin,t/'despues.txt')]:
  if not y.is_file():convertir(x,y,'-txt')
  s=re.sub(rb'\s+',b'',y.read_bytes())
  ar.append(s)
 a,b=ar
 n=CLASS.encode()
 assert b.count(n)==2 and not a.count(n)
 key=b'class'+n+b':HouseNoDestruct{scope=1;model="\\'+MODEL.replace('/','\\').encode()+b'";};'
 q=b.replace(b'"'+n+b'",',b'',1)
 assert q.count(key)==1 and q.replace(key,b'',1)==a
 print(code(a),len(a),len(b),code(b),sha(bin))
 save(t/'clase.json',dict(clase=CLASS,ruta=MODEL,cpp=sha(dst),bin=sha(bin),partida=REF,config_previa_sin_espacios=code(a),resto_identico=True))
if __name__=='__main__':verificar()
