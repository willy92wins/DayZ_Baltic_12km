from tTalud import *
import zipfile,io
import sBTaller as s
from base import world,tables
sitios={
 'ZS':(1409.,1116.7,8.5,7.8),'ZT':(1421.1,1133.9,8.6,10.4),'ZP':(1430.4,1151.,7.3,7.5),
 'K':(5878.3,1236.8,12.5,10.1),'KR':(5888.8,1229.7,9.,8.),'SB':(5973.5,4484.,9.,6.1),
 'TI':(11266.5,6546.7,6.6,6.),'TN':(11279.,6563.7,10.,7.7),
 'TO':(10096.,8473.,7.,6.5),'COMUNA':(9133.5,10350.,6.6,9.)}
actores={16830680:'ZT',16830684:'ZT',16817686:'ZB',16827273:'SABA',16826258:'KUREYA',16826259:'KUREYA',16819847:'KUREYA',16831519:'TI',16831520:'TI',16831523:'TI',16831538:'TOS1',19399031:'COMUNA',19399032:'COMUNA'}
catS=read(S/'Riberas51-S.json')
compS=read(S/'comparado.json')
matsS=read(S/'mezcla.json')['regiones']
entradaT=T/'entrada'
pubS=Path(r'E:\codex-tmp\baltic-51-1612\publicar\S')
def capaL(i,j):
 return world+f'/data/layers/m_{i:03}_{j:03}_lca.paa'
def zonas():
 d={}
 for k,(x,z,rx,rz)in sitios.items():
  for i in range(32):
   for j in range(32):
    if -64-rx<x-384*i<448+rx and -64-rz<12288-z-384*j<448+rz:d.setdefault((i,j),[]).append(k)
 return d
def cache():
 assert len(matsS)==36
 for i,j in zonas():
  name=capaL(i,j);p=entradaT/Path(name).name
  if p.is_file():continue
  b=data(name)
  assert b[:2]==b'\x05\xff' and textura(b).shape==(512,512,4)
  put(p,b);print(i,j,p.stat().st_size,zonas()[(i,j)],flush=True)
 with zipfile.ZipFile(pubS/'Riberas51-S.zip')as fp:
  for i,k in actores.items():
   r=catS['modelos'][str(i)]
   f=entradaT/f'{i}.p3d'
   assert i in matsS[k]['id']and r['modelo']==s.nombre(i)
   if not f.exists():put(f,fp.read('mlod/'+r['modelo']))
   assert sha(f)==r['fuente']==compS[str(i)]['mlod']
   print(i,f.stat().st_size,flush=True)
if __name__=='__main__':cache()
