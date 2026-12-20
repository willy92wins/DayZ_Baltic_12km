from ribete import *
from entrega import espacio
dest=D/'compilaY'
cambios=sorted({m[0]for m in ajustes.values()})
if __name__=='__main__':
 espacio(224<<20)
 for n in (mask,mat,mat.replace('.rvmat','_arena.rvmat'),mat.replace('.rvmat','_ribera.rvmat')):
  put(dest/'project'/n,(YROOT/'project'/n).read_bytes())
 for i in cambios:
  n=Path(model(i)).name
  r=read(YROOT/f'reglas/{i}.json')
  assert sha(put(dest/'project/tramos'/n,(YROOT/'project/tramos'/n).read_bytes()))==r['mlod']
 taller.native(dest)
 for i in cambios:
  n=Path(model(i)).name;p=dest/'native/output'/n
  a=odol(i).lods[3];b=od.ODOL.from_bytes(p.read_bytes(),strict=True).lods[3]
  print(i,'orden igual',[s.vertex_indices for s in a.faces]==[s.vertex_indices for s in b.faces],sha(p)[:12])
