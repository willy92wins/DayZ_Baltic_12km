from base_m01 import *
from emplazamiento import odol
from catalogo import vertices,nearlod
EXT=T/'exterior'
INS=PUB.parent/'1b3d9e12'
PASE=R.parent/'baltic-moskovski-interior-20261218'
inside=read(PASE/'Baltic-Moskovski.json')
assert sha(PASE/'Baltic-Moskovski.json')=='cbe19b818823743a35e6a5b3abeb990424698257592146c0bb3d10c3b42490ba'
assert inside['mapa']=='1b3d9e1270c509c00db806633bb00f068bf73fa028cf885bd31c512c0af391ec'
vv.LARGE_MODEL_INVENTORIES.setdefault(inside['terreno']['catalogo'],inside['terreno']['inventario'])
def zona():
 wrp=T/'sector02/final'/WRP
 if not wrp.exists():wrp=ORIGINAL
 print(wrp)
 assert sha(wrp)==(BASE['mundo'] if wrp==ORIGINAL else inside['mundo'])
 with wrp.open('rb') as f:v=vv.world_sections(f.read(32<<20),wrp.stat().st_size)
 a=v[0]
 reg=np.memmap(wrp,dtype=vv.DTYPE,mode='r',offset=a['offset'],shape=(a['count'],))
 pos=reg['matrix'][:,9:]
 ids=np.flatnonzero((pos[:,0]>8700)&(pos[:,0]<8880)&(pos[:,2]>9910)&(pos[:,2]<10160))
 mid=local(pos[ids]);rel=defaultdict(list)
 with zipfile.ZipFile(INS/'Baltic-Edicion.zip')as ed:
  names=set(ed.namelist())
  for j,pt in sorted(zip(ids,mid),key=lambda q:-q[1][1]):
   x,y,z=pt;r=reg[j];n=a['names'][r['model']];stem=Path(n).stem
   if -185<=y<=22 and -35<x<29:
    rel[stem].append([int(r['ids']),n,pt,r['matrix']])
    if n.startswith(WORLD+'/rail/'):
     m=odol(n)
     print(stem,int(r['ids']),pt.round(2),'en archivo',('mlod/'+n)in names,'veces',int(np.count_nonzero(reg['model']==r['model'])))
     l=nearlod(m,3e15)
     q=local(vertices(l,np.zeros(3))@r['matrix'][:9].reshape(3,3)+r['matrix'][9:])
     print('  ',q.min(0).round(2),q.max(0).round(2),len(l.faces),[Path(tx.replace(chr(92),'/')).name for tx in l.textures],m.model_info.bounding_center)
  for n,s in sorted(rel.items()):
   if 'rail/' in s[0][1]:continue
   if 'baltic' in n or 'rampa' in n or 'anden' in n or 'm01' in n or min(abs(t[2][0]) for t in s)<14:print(n[:55],len(s),np.round([t[2] for t in s[:1]],1).tolist())
 save(EXT/'entorno.json',dict(rel))
 print('total',len(rel))
if __name__=='__main__':zona()
