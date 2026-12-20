"""Estadísticas de separación y uso del inventario instalado. Solo salen agregados."""
from territorio import *
sys.path.insert(0,str(ROOT/'tools/performance'))
import compare_static_worlds_ev112 as ev
def calcular():
 p=read(BRO/'chernarus.json')['fuente']
 raw,props,arch=ev.read_pbo(ev.CH)
 assert code(raw)==p['paquete']
 key,=[k for k in arch if k.endswith('.wrp')]
 b=arch[key];del arch,raw
 assert code(b)==p['wrp']
 v=read(D0/'testigo.json');assert sha(D0/'testigo.json')==p['referencia']
 anchor=dict(name=v['shape'],xyz=[float(v[k])for k in ('x','y','z')])
 filas,nn,r=ev.locate(b,rb'dz\\[^\x00]{1,200}\.p3d\x00',anchor)
 assert r==p['lector']
 ns=[t.replace('\\','/')for t in nn]
 dic=Counter(filas['mi'].tolist())
 idx=np.isin(filas['mi'],[j for j,s in enumerate(ns)if s.startswith('dz/structures/')])
 sel=filas[idx]
 a=sel['mat'].astype(float);p2=a[:,9::2]
 nombres=np.array(ns)[sel['mi']]
 def clase(n):
  n=Path(n).stem
  if n.startswith(('houseblock','tenement_')):return 'urbano'
  if n.startswith(('house_1w','house_2w','house_2b')):return 'rural'
  if n.startswith('wall_'):return 'cierre'
  if n.startswith(('barn_','shed_', 'garage_','workshop')):return 'anexo'
  if n.startswith('misc_'):return 'detalle'
  if n.startswith(('city_st','village_store','office','house_1b','village_pub')):return 'comercio'
  return 'otros'
 cl=np.array([clase(t) for t in ns])[sel['mi']]
 def perc(v):return np.percentile(v,[10,25,50,75,90]).round(2).tolist()
 ref={'fuente':p,'percentiles':[10,25,50,75,90],'intervalos':{}}
 for g in ['urbano','rural']:
  mask=cl==g;ps=p2[mask];dist,id2=cKDTree(ps).query(ps,k=2)
  # comparar orientaciones en módulo 90 grados, y distancias en el plano
  ang=np.rad2deg(np.arctan2(a[mask,6],a[mask,8]));dif=abs((ang-ang[id2[:,1]]+45)%90-45)
  y=dist[:,1]
  f={'n':len(y),'vecino':perc(y),'angulo_menor_50m':perc(dif[y<50])}
  for rad in [20,35,60]:
   f[rad]={t:perc(cKDTree(p2[cl==t]).query_ball_point(ps,rad,return_length=True)-(t==g))for t in np.unique(cl)}
  ref['intervalos'][g]=f
  print(g,f,flush=True)
 ref['uso']={k:int(dic[j])for j,k in enumerate(ns) if k.startswith('dz/structures/')}
 save(E/'referencia.json',ref)
 print('recursos de entorno',len(ref['uso']))
if __name__=='__main__':calcular()
