from cuadrilla20 import *
from trazas20 import *
BARRIL='industrial/misc/misc_barrelempty'
PEINE='industrial/misc/misc_weldingtrolley_01'
VOLANTE='industrial/misc/misc_coil'
LAMP='lamp_rail'
def detalles():
 # Cada grupo responde al oficio o a su acceso, sin tapar la silueta desde el camino.
 return [(A,[
 ('misc_bench1',2.56,5.51,179.),('misc_bench3',-3.68,5.55,177.),
 (LAMP,8.81,5.46,4.),(LAMP,-10.07,-2.14,-149.),
 ('misc_pallets1',9.75,-1.12,-4.),('misc_boxwooden',9.78,-1.92,12.),
 ('rail/misc/rail_signals',17.42,-6.37,-87.)]),
 (V,[('misc_woodreserve',5.174,2.77,-4.),('misc_woodpile1',5.56,-1.18,7.),
 ('misc_woodblock',6.412,-2.34,23.),('misc_woodpile1',-7.47,3.713,-41.),
 ('misc_bench3',-6.57,2.66,-78.),(BARRIL,-4.26,4.59,17.),
 ('wall_wood1_5',6.684,7.59,95.4),('wall_wood1_5_2',6.271,2.667,94.1),
 ('wall_wood1_5',3.971,10.097,1.2),('wall_wood1_5',-.961,10.069,-1.9),
 ('wall_wood1_5_2',-5.878,9.875,-2.6),('wall_wood2_5_d',-12.811,9.83,6.6),
 ('wall_wood2_5',-15.911,7.669,77.4),('wall_wood2_5',-16.794,2.825,82.1),
 ('wall_wood2_5',5.91,-8.04,85.3),('wall_wood1_5',-1.42,-10.81,4.4),
 ('wall_wood1_5',-6.328,-10.493,3.1),('wall_wood1_5_2',-11.206,-9.957,9.5)]),
 (T,[('misc_bench2',4.88,.97,83.5)]),
 (M,[('power_transformer_build',-25.488,2.65,-87.),(VOLANTE,-25.13,-6.732,16.56),
 ('misc_pallets2',-25.089,-3.901,13.7),('misc_pallet',-27.43,-3.561,3.6),
 ('wall_fen1_5',-29.045,-5.817,91.2),('wall_fen1_5',-28.966,-.875,90.68),
 ('wall_fen1_5',-28.886,4.061,91.15),('wall_fen1_5_hole',-26.303,6.619,1.32),
 ('misc_bench1',-8.51,-8.84,-5.),('misc_bench1',8.55,-8.94,1.1),
 (LAMP,19.65,-10.08,-7.2),(LAMP,-18.663,12.804,115.),(LAMP,17.23,16.312,91.),
 ('rail/misc/rail_signals',-27.37,17.14,91.),('rail/misc/rail_signals',26.89,17.3,-90.),
 (BARRIL,-19.05,-4.81,42.),('misc_boxwooden',-19.37,-3.792,4.)]),
 (G,[('misc_woodreserve',-4.248,1.611,1.14),('misc_woodpile1',-4.832,-2.253,12.3),
 ('misc_woodblock',-6.057,-1.29,-18.47),('misc_bench3',4.871,-3.252,85.9),
 (BARRIL,5.732,-4.225,61.4),(BARRIL,6.29,-3.74,22.53),
 ('misc_pallets1',-3.414,5.187,5.37),('misc_boxwooden',-.483,5.841,-8.),
 ('misc_bench2',3.145,5.476,174.78),
 ('wall_wood2_5',-8.218,2.95,88.78),('wall_wood2_5',-8.03,7.873,86.79),
 ('wall_wood2_5',-5.482,10.142,3.19),('wall_wood2_5_d',-.569,9.986,.84),
 ('wall_wood2_5',-3.21,-10.141,-2.6),('wall_wood2_5',1.72,-9.91,-2.75)]),
 (S,[('misc_boardspack1',-7.12,-.75,-3.8),('misc_boardspack2',-8.891,-.71,-1.25),
 ('misc_pallets1',-7.51,1.427,-5.316),('misc_pallet',-7.34,3.861,-21.6),
 (BARRIL,-5.865,5.977,-24.16),(BARRIL,-6.115,5.3,-6.46),
 ('misc_boxwooden',-6.596,-3.542,-22.78),(LAMP,-5.756,-7.349,-137.),
 ('misc_pallets2',9.733,-4.817,16.817),('misc_woodpile1',9.983,-1.457,16.7)])]
def ambientes(l):
 return {a:o for a,o in detalles()}.get(l,[])
def componer():
 tr=Brigada();tr.base()
 piezas=read(Z/LOTE/'piezas.json')
 for k,n in zip('SMAVKG','ladoga_boatyard mga_signals koporie_platform koporie_houses koporie_court gdov_yard'.split()):
  p='blc_'+n
  a=tr.pon(SIT[k],HITOS+p+'.p3d',0.,0.,h=0,t='entorno',ref='Entorno.'+k)
  assert a['sha']==piezas['ficheros'][p]['odol']
 for l,grupo in detalles():
  for n,x,z,g in grupo:tr.pon(l,n,x,z,g)
 for n,x,z,g in [(PEINE,3.316,.337,-26.),(BARRIL,3.724,4.692,2.),('misc_boxwooden',-3.453,4.793,9.711),('misc_boxwooden',-3.621,3.681,-15.86),('furniture/various/workbench_dz',3.47,2.542,90.)]:
  tr.pon(S,n,x,z,g,h=.109,t='interior')
 from frontera20 import frontera
 frontera(tr)
 for l,p in [(OES,'blc_narva_customs'),(EST,'blc_ivangorod_yard')]:
  a=tr.pon(l,HITOS+p+'.p3d',0.,0.,h=0,t='entorno',ref='Entorno.'+l.n)
  assert a['sha']==piezas['ficheros'][p]['odol']
 return tr
def planta(q,d=.04):
 s=forma(q['nombre'])
 v=s.mundo(q['matrix'],'G'if 'G'in s.v else 'V')
 return sh.convex_hull(sh.multipoints(v[:,::2])).simplify(d)
def diagnostico(t):
 for l in SIT.values():
  ps=[(q,planta(q))for q in t.objs if q['zona']==l.n and q['uso']not in ('ribera','rocas','entorno')]
  print(l.n,len(ps),flush=True)
  for j,(q,f)in enumerate(ps):
   if q['uso']!='ambiente':continue
   for r,g in ps[:j]:
    a=f.intersection(g)
    if a.area>.039:print('inter',q['ref'],q['nombre'],r['ref'],r['nombre'],round(a.area,3))
   for j1,(p,w)in enumerate(senderos(l)):
    if p.distance(f)<min(.81,w*.56):print('paso',j1,q['ref'],q['nombre'],round(p.distance(f),2))
   for tipo,p in l.red().items():
    if p.distance(f)<(2.76 if tipo=='tren' else 1.65):print(tipo,q['nombre'],round(p.distance(f),2))
if __name__=='__main__':
 t=componer();print(len(t.objs),'total');diagnostico(t)
