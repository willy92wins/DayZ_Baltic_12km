from base import *
h0=ground.copy()
nodos=((12198,8154,2.52),(12204,8166,2.57),(12216,8166,2.48),(12174,8148,2.77),(12186,8142,2.69),(12186,8154,2.57))
def aplicar():
 k=D/'limites.npz'
 assert sha(k)=='192498488cec9139be0e3e316005ea4d76775768e9f9599038c1eed3de61c795'
 with np.load(k) as a:
  for x,z,y in nodos:
   p=2047-z//6,x//6
   assert not any(a[t][p]for t in ('firme','tren','humedal','isla','navegable','apoyos'))
   assert h0[p]>3.87 and y>2.43
   ground[p]=y
def objetos():
 x,z=tab['matrix'][:,9::2].astype(float).T
 r0=np.flatnonzero((abs(x-12204)<19)&(abs(z-8162)<19))
 x,z=x[r0],z[r0]
 ground[:]=h0;antes=alturas(x,z);aplicar();dy=alturas(x,z)-antes
 delta=tab[r0[dy!=0.]]
 print('anclajes en WRP',[(int(v['ids']),names[v['model']].split('/')[-1],float(t)) for v,t in zip(delta,dy[dy!=0.])])
 assert all(16828843<=int(i)<=16828850 for i in delta['ids'])
if __name__=='__main__':objetos()
