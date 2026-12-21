"""Huertos de la frontera y orillas de Síverski, conservando el lote urbano y todos los identificadores."""
from ribera_n import *
# Abedules y serbales detrás de los bloques del oeste. Setos discontinuos junto al camino de la estación.
# Espacios de frutales irregulares en los patios y continuaciones cortas de monte bajo en los extremos.
GRUPOS={
 'NA':{
 'Tras el mercado':[(31,-109,6),(12,-114,2),(18,-116,-3),(57,-111,0),(20,-114,-8),(20,-120,-5),(31,-124,1),
 (23,-105,4),(22,-113,10),(19,-98,21),(479,-108,20),(18,-100,24),(20,-96,24),(57,-91,30)],
 'Quintas altas':[(191,-93,54),(12,-91,62),(31,-87,59),(12,-75,67),(22,-80,66),(18,-83,72),(20,-77,73),(15,-71,62),
 (31,-69,87),(12,-62,89),(19,-53,93),(57,-58,88),(23,-51,87),(20,-47,84),(18,-39,87),(31,-11,75),(22,-9,80),(18,-8,68)],
 'Manzanos':[(59,-110,-25),(59,-103,-29),(61,-104,-37),(59,-95,-36),(60,-94,-26),(57,-113,-34),(23,-109,-40),(22,-89,-43),
 (12,-86,-52),(12,-89,-58),(18,-84,-56),(20,-77,-48),(59,-62,-54),(61,-53,-50),(57,-57,-56)],
 'Tras la cuesta':[(140,20,-53),(59,12,-52),(61,28,-51),(61,36,-55),(23,31,-61),(20,38,-62),(18,43,-55),
 (12,54,-38),(18,55,-32),(31,48,-34),(23,54,-45),(20,47,-46),(20,28,-31),(31,25,-31),(57,-4,-51)],
 'Paseo y estación':[(31,7,48),(18,4,43),(12,4,66),(22,7,61),(19,-32,45),(20,-29,41),(57,-38,37),
 (19,42,50),(20,46,53),(22,54,50),(12,36,55),(12,69,44),(23,67,48),(14,79,41),(25,86,44),
 (12,-32,-71),(18,-28,-81),(22,-27,-73),(31,-39,-67),(20,-41,-68),(14,-42,-86),(25,-38,-84),(24,-34,-92)],
 'Camino del puente':[(23,46,-7),(18,50,-10),(61,69,-4),(22,62,-7),(12,113,24),(18,115,31),(20,106,32),(22,120,23),(59,123,14),(57,118,0),
 (18,127,-6),(20,135,-11),(19,131,-16),(22,116,-32),(12,127,-35),(18,131,-32),(20,127,-42)]},
 'IV':{
 'Perales':[(60,22,4),(59,31,2),(61,39,4),(59,27,-6),(61,37,-7),(23,44,-6),(20,42,-10),(20,30,-12),(22,38,-15),
 (18,55,-3),(31,61,-4),(57,67,-1),(20,61,1),(18,77,8),(20,72,5)],
 'Colina este':[(67,90,25),(14,94,31),(24,87,23),(12,79,35),(18,76,36),(25,81,39),(22,75,31),
 (12,90,16),(31,98,28),(67,106,35),(14,100,35),(25,95,21),(22,98,19),(24,109,31),(120,97,46),
 (18,66,44),(20,61,39),(12,55,47),(31,42,51),(57,39,48),(20,48,53),(14,34,41),(22,34,46)],
 'Lindero alto':[(479,23,55),(59,12,65),(61,19,64),(23,19,70),(19,5,71),(57,0,66),(20,13,71),(12,-15,66),(18,-9,71),(18,-24,67),
 (23,-14,59),(22,-31,63),(20,-27,61),(31,-40,69),(12,-37,74),(20,-46,65),(23,-52,60),(18,-52,55),
 (31,-25,46),(12,-30,42),(57,-40,42),(20,-49,39)],
 'Hacia el mirador':[(61,-18,-8),(61,-28,-12),(57,-33,-8),(18,-39,-1),(12,-48,2),(22,-48,9),(20,-45,5),(12,-56,31),(18,-61,34),
 (31,-64,40),(22,-67,32),(20,-58,38),(23,-55,25),(59,-9,43),(18,-8,46),(20,20,20)]}}
def guardar_vistas(k,s):
 v=read(T/'zona02'/'camaras.json')
 ejes=[sh.LineString(np.array([a[::2],b[::2]]))for (i,_,a,b),m in zip(v['filas'],v['datos'])if m['k']==k]
 tramos={'NA':[[(118,9),(171,56)],[(89,16),(180,42)],[(78,0),(210,37)]],
 'IV':[[(-55,18),(-142,-24)],[(-55,18),(-162,18)],[(-7,-22),(2,-67)],[(-81,-21),(6,-58)]]}
 return sh.union_all([g.buffer(2.2)for g in ejes]+[sh.LineString(s.p+p).buffer(3.1)for p in tramos[k]])
def completar(k,verde):
 p=Parque(k,'patios04');s=p.s
 reg=read(T/verde/(k+'.json'))
 for v in reg['altas']+reg['cambios']:
  if 'raiz'in v:p.ins(np.asarray(v['raiz'])[::2],tipo_veg(N.index(v['path']))*norm(np.asarray(v['matrix'][:3])),v['especie'])
 vistas=guardar_vistas(k,s)
 fijos=[g for j,(t,g)in s.fijos.items()if t!='ribera']
 ocupado=sh.union_all(fijos)
 # Conservar también el cono de visión de las dos aduanas y los encuadres de calle.
 p.zona=sh.STRtree([*p.zona.geometries,vistas.buffer(1.7)])
 nuevos=[];res={}
 for a,(grupo,lista)in enumerate(GRUPOS[k].items()):
  casos=[]
  for j,(md,x,z)in enumerate(lista):
   n=100*a+j+(92001 if k=='NA' else 96321)
   t=p.buscar_ajuste(n,s.p+[x,z],md)
   if not t:continue
   pt=sh.Point(t['raiz'][::2]);r=tipo_veg(md)
   if pt.distance(vistas)<r[2]or pt.distance(ocupado)<max(r)+.5:continue
   ref=f'{k}-L{a+1}{j+1:02d}'
   nuevos.append(dict(t,ref=ref,uso='vegetación',lindero=grupo))
   casos.append(ref)
  res[grupo]=casos;print(k,grupo,len(casos),'de',len(lista))
 reg['altas']+=nuevos
 print(k,len(nuevos),len({o['path']for o in nuevos}),'especies y portes',flush=True)
 assert len(nuevos)>40 and all(res.values())
 return reg,res
def cerrar(verde,dest,placa):
 assert (T/verde/'plano.json').is_file()and read(T/verde/'plano.json')['origen']=='patios04'
 cambios={};nuevas={}
 for k in GRUPOS:cambios[k],nuevas[k]=completar(k,verde)
 cambios['SV'],r=arbolado(verde)
 pl=read(T/placa/'placa.json')
 assert pl['pbo']==sha(T/placa/pl['archivo']) and pl['carpeta']==placa
 for k in BLOQUE:
  name=k+'.json'
  if k in cambios:save(T/dest/name,cambios[k])
  else:outdata(T/dest/name,(T/verde/name).read_bytes())
 save(T/dest/'plano.json',dict(origen='patios04',anterior=verde,placa=pl,ribera=r,linderos=nuevas))
if __name__=='__main__':cerrar(*sys.argv[1:])
