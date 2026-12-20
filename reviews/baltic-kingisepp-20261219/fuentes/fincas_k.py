"""Anexos y jardines en los claros. No se empotra ningún modelo del juego en los archivos."""
from barrio_k import *
from scipy.spatial import cKDTree
def restos():
 lista=[]
 def add(k,tag,tipo,datos):
  for j,(n,x,y,a) in enumerate(datos):lista.append((tag+' '+str(j+1),n,k,x,y,a,tipo))
 add('K01','Plaza','calle',[
 ('garbage_bin',7.281,-17.693,6),('misc_noticeboard1',-15.856,-23.607,37),('misc_bench3',-4.815,-17.644,181),
 ('misc_pallet',-6.092,-31.491,3),('misc_boxwooden',-8.57,-31.4,-11),
 ('misc_well_pump_blue',9.622,-25.846,187),('misc_woodpile1',12.485,-26.115,-6)])
 add('K01','Barrio alto','anexo',[
 ('shed_w1',-34.682,-24.284,-12),('misc_greenhouse',-45.655,-33.822,6),('shed_m1',-59.318,-34.36,88.5),
 ('misc_woodreserve',-58.34,-27.65,7),('misc_woodpile1',-68.271,-19.643,94),('misc_woodblock',-66.142,-20.127,9),
 ('misc_woodpile1',-51.316,-33.318,86),('misc_bench1',-42.267,-20.202,-2),('garbage_bin',-36.668,-21.817,23),
 ('shed_w3',-44.837,-2.712,-27),('misc_woodpile1',-43.365,-6.322,-101),('misc_noticeboard2',-36.15,-7.135,-38)])
 add('K01','Reparto','calle',[
 ('misc_pallets2',-15.06,5.756,4.),('misc_boxwooden',-15.939,3.951,9.),('garbage_bin',-16.086,-3.246,-46),
 ('misc_bench3',-6.49,8.603,10),('misc_pallet',-12.217,8.271,36)])
 add('R','Patio del taller','anexo',[
 ('shed_m2',3747.614,6886.884,-17),('misc_woodpile1',3745.114,6885.262,-5),
 ('wreck_sed02_aban1_grey',3721.832,6884.066,-19),('misc_boxwooden',3724.322,6881.266,-8),
 ('misc_pallets2',3733.692,6884.421,17),('misc_tirepile',3733.488,6881.748,23),
 ('misc_woodpile1',3744.423,6881.298,-21),
 ('misc_boxwooden',3742.69,6878.419,26)])
 add('R','Vivienda ferroviaria','anexo',[
 ('shed_w1',3885.782,6871.54,8.2),('misc_woodreserve',3881.568,6872.757,-18),
 ('misc_woodblock',3883.318,6868.671,0),('misc_woodpile1',3868.74,6863.701,61),('misc_bench1',3879.111,6864.23,1.)])
 add('R','Reparación','anexo',[
 ('wreck_truck01_aban2_orange',3907.022,6836.306,-13),('misc_tirepile',3911.964,6832.008,13),
 ('misc_boxwooden',3920.192,6841.817,17),('misc_pallets1',3922.022,6840.774,66)])
 add('K02','Patio ferroviario','anexo',[
 ('shed_m1',10.48,30.09,-9),('misc_timbers1',-15.03,18.691,2),
 ('misc_pallets3',8.14,20.248,17),('garbage_bin',18.862,21.393,0),
 ('misc_boxwooden',7.659,16.414,17),('misc_pallets2',-12.19,16.06,2),
 ('misc_woodpile1',4.025,20.584,79),('misc_pallet',6.81,18.19,86.3)])
 add('K01','Cierres de madera','cerca',[
 ('wall_wood1_5',-40.942,-37.328,-2),('wall_wood1_5',-46.014,-37.175,-1.7),
 ('wall_wood1_5_2',-51.05,-36.939,-3.6),('wall_wood2_5',-61.883,-38.171,3.8),
 ('wall_wood2_5',-66.963,-38.418,1.9),
 ('wall_woodvil_4',-37.18,-33.867,86),('wall_woodvil_4',-36.981,-29.768,88),
 ('wall_wood2_5',-55.786,4.611,2.52),('wall_wood2_5_d',-60.81,4.794,-6)])
 add('R','Cierre del guardés','cerca',[
 ('wall_wood1_5',3865.567,6875.004,85),
 ('wall_wood1_5_2',3865.172,6869.909,86),('wall_wood1_5',3864.916,6864.812,88),
 ('wall_wood1_5',3868.976,6878.884,5),('wall_wood1_5',3874.061,6879.249,3.4),
 ('wall_wood1_5_2',3879.134,6879.251,-3.4)])
 return lista
def de_serie():return fincas()+restos()
def vis_V(n):
 q=catalogo()[n]
 return q['visual'][0][1]
def situar(l):
 o=referencia(l);p=o['p'];g=o['g'];n=o['modelo'];c=o['c'];uso=o['uso']
 q=catalogo()[n]
 mat=implantar((p,g,0.),np.zeros(3))[:9].astype(float).reshape(3,3)
 dif=o['dh']
 inclina=False
 dh={'garage_small':-.004,'houseblock_1f1':.03,'busstop_village':-.005,'city_stand_news1':-.005,'workshop2':-.015}.get(n,0.)
 if uso in ('vivienda','comercio','servicio','taller')or n.startswith('shed_'):
  # El máximo local calza la fachada, el faldón existente absorbe el desnivel.
  altura=o['hmax']+dh
  if n=='house_1w02':altura=o['hmax']-.022
  if n=='garage_small':altura=o['hmax']-min(.090,.017+.50*dif)
  if n=='workshop1':altura=o['hmax']-.036
 elif n.startswith(('misc_well','misc_notice','garbage_bin','misc_greenhouse')):
  altura=o['cota']-(.032 if 'notice'in n else .014 if 'garbage'in n else 0.)
 else:
  inclina=True
  opt=sh.get_coordinates(sh.segmentize(o['base'],.34))[:-1]
  pos=np.vstack([opt,p]);lo=local(p,g,pos)
  valores=cota(pos)
  co=np.linalg.lstsq(np.c_[lo,np.ones(len(lo))],valores,rcond=None)[0]
  if uso=='cerca':co[1]=0.
  inc=co[:2]*min(1.,.112/max(np.linalg.norm(co[:2]),.00001))
  mat[0,1]=inc[0];mat[2,1]=inc[1]
  mat[0]/=np.linalg.norm(mat[0])
  mat[1]=np.cross(mat[2],mat[0]);mat[1]/=np.linalg.norm(mat[1]);mat[2]=np.cross(mat[0],mat[1])
  altura=np.quantile(valores-lo@inc,.32)-(.027 if uso=='cerca'or n.startswith('wreck_')else .015)
 pivot=[p[0],altura,p[1]]+(np.array(q['centro'])-[c[0],0,c[1]])@mat
 mat=np.r_[mat.ravel(),pivot].astype('f')
 o.update(altura=float(altura),m=mat,path=q['path'],sha=q['sha'],inclina=inclina)
 return o
def diagnostico(serie):
 s=[]
 for l in serie:
  if l[1]not in catalogo():print('No disponible',l[1]);continue
  o=situar(l);g=o['vis']
  razones=[(u['ref'],round(u['vis'].distance(g),3))for u in s if g.distance(u['vis'])<(.014 if 'cerca'==o['uso']==u['uso']else .301)]
  if min(o['acera'],o['sendero']-1.65,o['pista']-1.87,o['tren']-1.2)<.39 or o['mascara'] or razones:
   print(o['ref'],o['modelo'],'acera, camino, pista',np.round([o['acera'],o['sendero'],o['pista']],2),'prot',o['mascara'],*razones)
  s.append(o)
 print('Total',len(s),'distancia mínima',round(min(o['acera']for o in s),2),round(min(o['sendero']for o in s),2))
 return s
if __name__=='__main__':diagnostico(de_serie())
