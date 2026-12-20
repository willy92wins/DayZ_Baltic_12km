"""Resolver las clases de las casas desde el addon instalado. La capa de mapa solo incorpora una dependencia."""
from casas_s import *
from entradas20 import cfg,CONV
import xml.etree.ElementTree as ET
CFG=T/'config01'
SK='DZ_Structures_Sakhal'
def clases():
 s=DZ/'DZ/structures_sakhal/config.cpp'
 b=DZ/'DZ/structures/residential/config.cpp'
 assert sha(s)==VAR['config_sakhal']and sha(b)==VAR['config_residencial']
 conf=s.read_text('utf8',errors='replace')
 res=b.read_text('utf8',errors='replace')
 assert re.search(r'class\s+CfgPatches\s*\{\s*class\s+'+SK+r'\s*\{',conf)
 piezas=[]
 mision=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZServer/mpmissions/dayzOffline.sakhal/mapgroupproto.xml')
 proto=ET.parse(mision).getroot()
 for uid in OBJ:
  d=desc(uid);c=d['clase'];fund=d['base']
  firm=re.search(r'class\s+'+c+r'\s*:\s*'+fund+r'\s*\{\s*model\s*=\s*"([^"]+)";\s*\};',conf)
  assert firm and firm[1].replace('\\','/').lstrip('/').lower()==d['nueva']
  a=res.index('class '+fund+': HouseNoDestruct')
  ini=res.index('class Doors',a)
  part=res[ini:res.index('class DamageSystem',ini)]
  comp=re.findall(r'component="([^"]+)";',part)
  sonidos=re.findall(r'soundPos="([^"]+)";',part)
  assert comp==['Doors'+str(i+1)for i in range(5 if uid==19401555 else 3)]
  assert sonidos==[u.lower()+'_action' for u in comp]
  nums={}
  for n in (c,fund):
   hijos=proto.findall(".//group[@name='"+n+"']")
   assert len(hijos)==1
   puntos=hijos[0].findall('.//point')
   assert len(puntos)>0
   coords=np.array([list(map(float,p.get('pos').split()))for p in puntos])
   f=forma(d['nueva'] if n==c else d['original'])
   # Ejes del grupo. Validar el giro con las mesas reales de las cuatro viviendas.
   local=coords[:,[2,1,0]]*[-1.,1.,1.]+f.c
   assert np.all(local>=f.aabb()[0]) and np.all(local<=f.aabb()[1])
   z=fm.od.ODOL.from_bytes((DZ/f.r).read_bytes(),strict=True)
   geo,=[u for u in z.lods if abs(u.resolution/1e13-1)<.00001]
   mesa,=[u for u in geo.proxies if Path(u.model).name=='kitchen_table_a']
   p=np.array(fm.xyz(mesa.transformation.position))+f.c
   dif=local-p
   ok=(np.linalg.norm(dif[:,::2],axis=1)<.55)&(abs(dif[:,1]-.775)<.015)
   assert ok.any()
   nums[n]=dict(puntos=len(puntos),sobre_mesa=int(ok.sum()))
  piezas.append(dict(id=uid,clase=c,base=fund,modelo=d['nueva'],linea=conf.count('\n',0,firm.start())+1,base_linea=res.count('\n',0,a)+1,componentes=comp,puntos=sonidos,puntos_prototipo_oficial=nums))
 return dict(estructuras=sha(s),residencial=sha(b),prototipo_oficial=sha(mision),componentes=piezas)
def generar():
 definicion=clases()
 con=OT/'config10/config.cpp';x=con.read_bytes()
 assert code(x)==M['plantillas']and sha(OT/'config10/config.bin')==M['config']
 assert cfg(con,CFG/'antiguo.bin')==contenido(PBO,'config.bin')
 donde=b'"DZ_Surfaces"'
 assert x.count(donde)==1 and x.count(SK.encode())==0 and x.index(donde)<x.index(b'class CfgWorlds')
 def incluir(y):
  sep=b'\r\n'if b'\r\n'in y else b'\n'
  assert y.count(donde)==1
  return y.replace(donde,donde+b','+sep+b'\t\t\t"'+SK.encode()+b'"')
 outdata(CFG/'config.cpp',incluir(x))
 binary=cfg(CFG/'config.cpp',CFG/'config.bin')
 after=cfg(CFG/'config.bin',CFG/'nuevo.cpp','-txt')
 before=cfg(CFG/'antiguo.bin',CFG/'antiguo.cpp','-txt')
 assert before!=after and incluir(before)==after and after.count(SK.encode())==1
 print('Dependencia',SK,'verificada',code(binary),flush=True)
 save(E/'dependencia.json',dict(antes=M['config'],config=code(binary),plantillas=sha(CFG/'config.cpp'),conversor=sha(CONV),requisito=SK,**definicion))
if __name__=='__main__':generar()
