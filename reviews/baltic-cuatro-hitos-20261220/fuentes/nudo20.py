"""Reproducir la circulación del plano de Baltic como esquema de enclavamientos sin falsear un enlace."""
from campo20 import *
nom=['КИНГИСЕПП','СОСНОВЫЙ БОР','ПЕТЕРГОФ','ТОСНО','ЛЮБАНЬ','ЛУГА','ГДОВ','СЛАНЦЫ','МОСКОВСКИЙ','УСТЬ-ЛУГА','НАРВА','НОВГОРОД','МГА','ГАТЧИНА']
esperado=['Kingisepp','Sosnovy Bor','Peterhof','Tosno','Liubán','Luga','Gdov','Slantsy','Moskovski','Ust-Luga','Narva','Nóvgorod','Mgá','Gátchina']
def nudo():
 a=RED['estaciones'];v=list(map(sh.LineString,RED['tren']))
 assert [s['nombre']for s in a]==esperado and len(v)==14
 bucle=v[0];assert sh.Point(bucle.coords[0]).distance(sh.Point(bucle.coords[-1]))<3.
 registro=[]
 for i,s in enumerate(a):
  t=0 if i<8 else i-7
  p=sh.Point(s['p']);assert v[t].distance(p)<3.
  registro.append(dict(id=i,nombre=nom[i],plano=s['nombre'],p=s['p'],linea=t))
  if not t:registro[-1]['abscisa']=round(bucle.project(p),2)
 rama=[]
 for i in range(1,7):
  for j in ([0,-1] if i==6 else [0]):
   p=sh.Point(v[i].coords[j]);assert bucle.distance(p)<2.
   rama.append(dict(id='r%d'%i,abscisa=round(bucle.project(p),2)))
 orden=[str(t['id'])for t in sorted(registro[:8]+rama,key=lambda u:u['abscisa'])]
 assert orden=='0 r2 1 2 r6 r1 r5 3 4 r4 5 r6 6 7 r3'.split(),orden
 desdobles={}
 for k in range(7,14):
  dist,i=min((v[k].distance(sh.Point(q['p'])),q['id'])for q in registro)
  assert dist<14 and i not in desdobles
  desdobles[i]=k
 return dict(nudos=registro,bucle=orden,enlaces=rama,desdobles=desdobles)
if __name__=='__main__':
 t=nudo();print(t['bucle'],t['desdobles'])
 save(EV/'nudo-mga.json',t)
