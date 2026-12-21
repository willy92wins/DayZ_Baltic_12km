"""CfgPatches de los once edificios. Sólo cambia requiredAddons del mundo."""
from base_o import *
from entradas20 import cfg,CONV
def generar():
 origen=b.CFG/'config.cpp'
 assert sha(origen)==M['plantillas']and sha(b.CFG/'config.bin')==M['config']
 assert code(cfg(origen,CFG/'antiguo.bin'))==M['config']
 def incluir(v):
  a=b'"blt_vida_16"'
  assert v.count(a)==1 and b'blt_once_' not in v.lower()
  assert v.index(b'requiredAddons')<v.index(a)<v.index(b'class CfgWorlds')
  salto=b'\r\n'if b'\r\n'in v else b'\n'
  return v.replace(a,a+b''.join(b','+salto+b'\t\t\t"'+pref(k).encode()+b'"'for k in REFS))
 poner(CFG/'config.cpp',incluir(origen.read_bytes()))
 binary=cfg(CFG/'config.cpp',CFG/'config.bin')
 raw=cfg(CFG/'config.bin',CFG/'nuevo.cpp','-txt')
 antes=cfg(CFG/'antiguo.bin',CFG/'antiguo.cpp','-txt')
 assert incluir(antes)==raw
 assert all(raw.count(pref(k).encode())==1 for k in REFS)
 r=dict(antes=M['config'],config=code(binary),plantillas=sha(CFG/'config.cpp'),conversor=sha(CONV),requisitos=[pref(k)for k in REFS])
 guardar(E/'requisitos.json',r)
 print('CfgPatches del mapa',r)
def base():
 assert sha(ANT/M['fichero'])==MP
 print('ZIP anclado, leyendo el mundo y el agua',flush=True)
 with zipfile.ZipFile(ANT/M['fichero'])as z:
  assert set(z.namelist())=={q.RUTA+n for n in M['archivos']}and len(z.namelist())==27
  for n in (PBO,'baltic_water_v30.pbo'):
   p=T/'base'/n;p.parent.mkdir(parents=True,exist_ok=True)
   if not p.exists():
    with z.open(q.RUTA+n)as f,p.open('xb')as g:
     while buf:=f.read(4<<20):g.write(buf)
   assert sha(p)==M['archivos'][n]
   h,t,att=q.table(p)
   if n==PBO:
    assert att['prefix'].replace(chr(92),'/').lower()==WORLD
    with p.open('rb') as f:
     for name,pin in [('config.bin',M['config']),(WRP,WP),(q.NM,M['malla'])]:
      assert code(q.get(f,t[name]))==pin
   print('PBO de partida',n,len(t),p.stat().st_size,flush=True)
 for n,pin in M['archivos'].items():
  if n not in (PBO,'baltic_water_v30.pbo'):assert sha(b.T/'entrada'/n)==pin,n
 guardar(T/'base/verificado.json',dict(zip=MP,pbo=M['archivos'],wrp=WP))
if __name__=='__main__':
 for m in sys.argv[1:]:dict(base=base,config=generar)[m]()
