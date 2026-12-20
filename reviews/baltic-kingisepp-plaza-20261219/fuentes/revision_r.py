"""Control localizado después de ver el carro, el abeto, el patio y la carretera a altura de jugador."""
from cotas_r import *
import plaza as pk
from contencion_r import VIA,PIN_CAL,orilla
from collections import Counter
from lote_k import FORMAS
def comparacion(anterior,obra,sector):
 assert firma(anterior/'caras.npz')==read(anterior/'obra.json')['geometria']
 assert firma(obra/'caras.npz')==read(obra/'obra.json')['geometria']
 assert pk.sha(VIA)==PIN_CAL
 plantas=read(obra/'plantas.json')
 assert plantas['geometria']==read(obra/'obra.json')['geometria']
 t=read(sector/'wrp.json')
 assert t['base']==pk.A['mundo']and t['ajuste_plaza']['bytes_modificados']==1
 # Contrastar las caras del ODOL cargado en la primera visita y del ODOL del remate.
 visita=read(pk.EV/'visita24/prueba.json')
 assert visita['mapa']==read(pk.T/'entrega2'/pk.MAN)['mapa'] and visita['mundo']==pk.A['mundo']
 for k in ('K03','K04'):
  assert read(anterior/'lods.json')[k]['odol']==read(pk.T/'entrega2'/pk.MAN)['pbo'][pk.PBO]['recursos'][FORMAS[k][len(pk.WORLD)+1:]]
 def normalizar(q,k):
  w=q.copy()
  w[:,:,:2]=taller(k,w[:,:,:2]);w[:,:,2]-=POSE[k][2]
  return w
 def resta(v,w):
  key=lambda p:p.tobytes()
  falta=Counter(map(key,v))-Counter(map(key,w))
  return np.array([key(x)in falta for x in v],dtype=bool)
 x=np.load(anterior/'caras.npz');y=np.load(obra/'caras.npz')
 rep={}
 for i,k in [('K03','K01'),('K04','K02')]:
  for su in ['vis','geo','paso']:
   key=i+'_'+su
   v,w=x[key],y[key]
   quita,pon=resta(v,w),resta(w,v)
   menos,mas=normalizar(v[quita],k),normalizar(w[pon],k)
   q=np.concatenate([menos,mas])
   h=dict(antes=len(v),actual=len(w),retirados=len(menos),incorporados=len(mas))
   if len(q):
    xy=q[:,:,:2]
    h['zona']=[xy.min((0,1)),xy.max((0,1))]
    if su=='vis':
     from cierre_grava_r import capas,circunscribir
     prev=capas('obra2',i)[quita]
     new=capas('obra5',i)[pon]
     h['bordes_y_hierbas']=circunscribir(q,i,new,prev)
    elif k=='K02':assert xy[:,:,1].min()>5.7,(key,h)
    else:assert np.max(xy.mean(1)[:,1])<.9,(key,h)
   rep[key]=h
   print(key,len(v),len(w),len(q),h.get('zona','igual'),flush=True)
 a=next(q for q in arbustos()if q[0]==17626119)
 p=sh.Point(a[1]);distancias={}
 for pref,j in [('previo',x),('actual',y)]:
  for forma in ['geo','vis']:
   q=j['K03_'+forma]
   # Rechazar suelo, hierba y manchas en la acera. Incluir el rótulo, el mango y las ruedas.
   q=q[q[:,:,2].max(1)>4.91]
   d=np.min(sh.distance(p,sh.polygons(q[:,:,:2])))
   distancias[pref+'_'+forma]=float(d)
 print('abeto',distancias,flush=True)
 assert distancias['previo_vis']<.62 and min(distancias['actual_geo'],distancias['actual_vis'])>1.8
 # Comparación contra la huella de las calles, incluyendo el carril del fondo de la parcela.
 s=huella('pavement')
 # La base horizontal de la acera comparte una costura con el asfalto. Medir aparte
 # los triángulos nuevos, lo que sobresale del firme y lo que no se puede pisar.
 geo=y['K03_geo']
 cambio=geo[resta(geo,x['K03_geo'])]
 assert len(cambio)==rep['K03_geo']['incorporados'] and len(cambio)>0
 costura=unir(geo).intersection(s)
 losa=unir(y['K03_paso'])
 solape=unir(cambio).intersection(s).area
 arriba=unir(geo[geo[:,:,2].max(1)>4.95]).intersection(s).area
 resto=costura.difference(losa).area
 print('calzada, incorporado / elevado / sin losa / total',solape,arriba,resto,costura.area,flush=True)
 assert max(solape,arriba,resto)<.003 and costura.area<.30
 r,b,c=orilla()
 muro=sh.LineString(calle('K01',(r+.116*b)[:,:2]))
 datos=read(obra/'obra.json')
 vecinos={o['ref']:muro.distance(sh.from_wkb(o['vis'])) for o in datos['plan']}
 assert min(vecinos.values())>.25
 # A todas las alturas conservamos la banda libre de la curva y los fondos públicos.
 cuerpo=dict(origen=PIN_CAL,metros=muro.length,altura_max=float((r[:,2]-c).max()),coincidencia_con_calzada_m2=solape,elevado_m2=arriba,fuera_de_losa_m2=resto,junta_completa_m2=costura.area,margen_a_vecinos=min(vecinos.values()),vecino=min(vecinos,key=vecinos.get))
 for k in ('K03','K04'):
  lods=read(obra/'lods.json')[k]['lods']
  assert len(lods)==4 and all(l['vertices']<32768 for l in lods)
  assert all(a['triangulos']>b['triangulos']for a,b in zip(lods,lods[1:]))
 info=dict(geometria=plantas['geometria'],mapa_inicial=visita['mapa'],mundo=t['wrp'],muro=cuerpo,diferencias=rep,abeto=distancias)
 save(obra/'revision.json',info)
 print(cuerpo)
if __name__=='__main__':comparacion(*(pk.T/q for q in sys.argv[1:]))
