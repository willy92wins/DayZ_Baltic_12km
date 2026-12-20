"""Plaza de Moskovski. Unidades métricas de M01 sobre la entrega exterior d95adf91."""
from pathlib import Path
import sys
EXTERIOR=Path(__file__).resolve().parents[2]/'baltic-moskovski-exterior-20261218'
sys.path.insert(0,str(EXTERIOR/'fuentes'))
from base_m01 import *
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'fuentes'))
E=R/'evidencia'
ANTERIOR=OUT
OUT=ROOT/'outputs/Baltic-Moskovski-Plaza'
Z=T/'accesos'
IN=PUB.parent/'d95adf91'
MADRE=read(EXTERIOR/'Baltic-Moskovski.json')
PIN='bc14ecd3d25ce9a1df441bbb914567b6f35aaa52f2405a64d2a0c601b42a3e18'
MAP='d95adf916ee85553a1fb2589e45d294b5b02c8cbc3ae3e0bbcb097897694b7d1'
assert sha(EXTERIOR/'Baltic-Moskovski.json')==PIN
assert MADRE['mapa']==MAP and MADRE['actualiza'][:8]=='1b3d9e12' and MADRE['malla_sin_regenerar']
assert MADRE['terreno']['alturas']==BASE['terreno']['alturas'] and MADRE['registro']['id']==19402512
assert MADRE['mundo']=='e9a4afa559ada296cd2b0d7b783e0fc1c13ced9b46e0ca2bb966ecbca895f6cd'
assert MADRE['edicion']=='274cfa7edb58f2d3b941f6607651ecbec8d9eb03632707af73c7aab839564f42'
assert MADRE['malla']==BASE['malla']
vv.LARGE_MODEL_INVENTORIES.setdefault(MADRE['terreno']['catalogo'],MADRE['terreno']['inventario'])
DAT=Z/'datos'
MAPA=DAT/WRP
from territorio import coords
PRIV=Z/'origen'
def grabar(p,b):
 # Mantener creación exclusiva y verificación de la entrega. Limitar el tamaño de cada petición al disco.
 if p.exists() or len(b)<(4<<20):return put(p,b)
 p.parent.mkdir(parents=True,exist_ok=True)
 view=memoryview(b)
 with p.open('xb') as f:
  for i in range(0,len(view),1<<20):
   parte=view[i:i+(1<<20)]
   if f.write(parte)!=len(parte):raise OSError(str(p))
 return p
def extraer():
 assert sha(IN/'Baltic-Moskovski.json')==PIN
 for k in ('Baltic-Hitos.json','EDICION.md'):
  assert sha(IN/k)==MADRE['material_entrega'][k]['sha256']
 assert read(IN/'Baltic-Hitos.json')['lotes'][0]==LOT
 PRIV.mkdir(parents=True,exist_ok=True)
 assert sha(IN/MADRE['fichero'])==MAP
 print('Mapa',MAP[:16],flush=True)
 with zipfile.ZipFile(IN/MADRE['fichero'])as ar:
  assert sorted(ar.namelist())==sorted(RUTA+k for k in MADRE['archivos'])
  for k,h in MADRE['archivos'].items():
   path=PRIV/k
   if not path.exists():
    if k!=PBO and sha(PARENT/k)==h and PARENT.drive==PRIV.drive:path.hardlink_to(PARENT/k)
    else:
     with ar.open(RUTA+k)as f,path.open('xb') as g: shutil.copyfileobj(f,g,4<<20)
   assert sha(path)==h
   print(k,h[:13],flush=True)
   if k!=PBO:continue
   hd,ta,attrs=table(path)
   assert attrs['prefix'].replace(chr(92),'/').lower()==WORLD
   assert len(ta)==12574
   cfg=MADRE['cambios']['comunes']['config.bin']
   with path.open('rb') as f:
    for key,pin in [(NM,MADRE['malla']),(WRP,MADRE['mundo']),('config.bin',cfg)]:
     bb=get(f,ta[key])
     assert code(bb)==pin
     if key!=NM:put(DAT/key,bb)
     del bb
   save(DAT/'tabla.json',dict(atributos=attrs,archivos={k:[u.offset,u.size]for k,u in ta.items()}))
 print('Datos listos',flush=True)
 assert sha(IN/MADRE['archivo_edicion'])==MADRE['edicion']
 save(E/'partida.json',dict(mapa=MAP,mundo=MADRE['mundo'],malla=MADRE['malla'],edicion=MADRE['edicion'],config=cfg,pbo=MADRE['archivos'],solar=LOT))
 print('Origen verificado',flush=True)
def cabeza():
 assert sha(MAPA)==MADRE['mundo']
 with MAPA.open('rb')as f:header=vv.world_sections(f.read(32<<20),MAPA.stat().st_size)[0]
 assert code(header['heights'].tobytes())==BASE['terreno']['alturas']
 ob=np.memmap(MAPA,dtype=vv.DTYPE,mode='r',offset=header['offset'],shape=(header['count'],))
 assert len(ob)==MADRE['terreno']['objetos']
 return header,ob
def capturar():
 h,ob=cabeza()
 pos=ob['matrix'][:,9:]
 idx=np.flatnonzero((pos[:,0]>X0-180)&(pos[:,0]<X0+175)&(pos[:,2]>Y0-208)&(pos[:,2]<Y0+160))
 loc=local(pos[idx])
 hechos={}
 for j,p in zip(idx,loc):
  x,y,z=p
  if not (-136<x<110 and -157<y<100):continue
  q=ob[j];n=h['names'][q['model']]
  hechos[str(q['ids'])]=dict(path=n,m=q['matrix'],p=p)
 assert 19402512 in map(int,hechos)
 save(DAT/'vecinos.json',hechos)
 save(DAT/'nombres.json',h['names'])
 buf=io.BytesIO();np.save(buf,h['heights'],allow_pickle=False);put(DAT/'suelo.npy',buf.getvalue())
 print('objetos',len(hechos),'clases',len(set(i['path']for i in hechos.values())),flush=True)
@lru_cache(None)
def suelo():
 a=np.load(DAT/'suelo.npy',allow_pickle=False)
 assert code(a.tobytes())==MADRE['terreno']['alturas']
 return a
def rasante(ab):return coords(suelo(),xz(np.array(ab)))-H0
def vecinos():
 return {int(i):dict(path=u['path'],m=np.asarray(u['m']),p=np.asarray(u['p']))for i,u in read(DAT/'vecinos.json').items()}
if __name__=='__main__':extraer();capturar()
