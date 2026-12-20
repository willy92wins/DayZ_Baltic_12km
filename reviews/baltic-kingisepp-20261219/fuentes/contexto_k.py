"""Cubrir de nuevo los objetos y analizar el primer árbol de celdas, sin escribir mundo."""
from mapa_celdas_k import *
def medir(root):
 esc=read(root/'seleccion.json')
 a,b,c=[ens.Mundo(p)for p in (MAPA,root/'intervencion/nativo/output'/WRP,root/'testigo/nativo/output'/WRP)]
 x,y,z=[w.s['tiles'][0].ravel()for w in (a,b,c)]
 print('frecuencias mundo', [(hex(v),int(np.sum(x==v)))for v in [0xcc10,0xce10,0xd410,0xd610,0x9404,0x9604,0x8404,0x8c04,0xc604]])
 reg=ens.expandir(esc['toca'],3)
 print('cambios',np.sum(x!=z),'dentro de radio 3',sum(reg&(x!=z)))
 print('centro, anotadas las diferencias',flush=True)
 for j in range(139,151):
  print(j,' '.join(('%04x'%x[j*256+i])+('>'+'%04x'%z[j*256+i]if x[j*256+i]!=z[j*256+i]else '     ')for i in range(73,85)))
 for radio in (3,4,6,9,13):
  zone=ens.expandir(esc['toca'],radio)
  vec=np.concatenate([a.grupo(i) for i in np.flatnonzero(zone[ens.orden])])
  md=np.unique(vec['model']);names=[a.n[i]for i in md]
  print('contexto',radio,zone.sum(),len(vec),len(md),Counter(n.split('/')[0]for n in names))
 print('histograma primer árbol',Counter((hex(r),hex(t))for r,t in zip(x[reg],z[reg])if r!=t).most_common(8))
 print('comparación sin objetos',[(hex(z[j]),hex(x[j]),len(grupos(c,j)),len(grupos(a,j)))for j in [36941,37197,37198]])
 print('Cantidad 0200 set',np.sum(x&0x200>0),np.sum(z&0x200>0))
if __name__=='__main__':medir(Z/sys.argv[1])
