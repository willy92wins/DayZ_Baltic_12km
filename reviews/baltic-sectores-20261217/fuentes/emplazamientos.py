from arranques import *
def seleccion():
 base=read(D/'solar1.json')
 assert {s['id'] for s in base}=={s['id']for s in solicitudes()}
 # El primer acceso del depósito se propone junto al puerto, no sobre el casco histórico.
 cambios={'L0091':('Ust-Luga · zona portuaria','El pueblo original queda al oeste, separado por el agua. Primero desarrollar el barrio de la estación junto a Luzhitsy. El asentamiento histórico queda como referencia independiente.'),
 'P08':('Refugio occidental','Acceso tentativo al abrigo del bosque, retirado de la primera línea de playa. Decidir más adelante si admite un búnker. No presupone excavación ni botín militar.'),
 'P15':('Puesto forestal','Refugio de guardas al final del ramal, antes de la cuenca del lago. Mantener el tramo de bosque hasta el agua.'),
 'P23':('Refugio del paso oeste','Rastro de leñadores cerca de la pasarela. Evitar sus dos estribos.'),
 'P07':('Depósito del sureste','Recuperación de maquinaria en el corredor industrial hacia Kólpino.'),
 'P25':('Colmenar del sur','Pocas piezas entre arbolado al final del largo tramo sin poblaciones.')}
 for s in base:
  if s['id']in cambios:s['nombre'],s['nota']=cambios[s['id']]
  if s['id']=='P08':
   ll=s['variantes'][0].copy();s['variantes'][0]={k:s[k]for k in ll};s.update(ll)
 return base
def comprobar_arranques():
 lista=seleccion();f=terreno_final()
 plantas=xz.copy()
 with np.load(C/'vegetacion.npz')as n:
  ix=n['planta'][n['traslado']];d=n['nuevo'][n['traslado']].astype(float)-n['antes'][n['traslado']].astype(float);plantas[ix]+=d[:,::2]
 orden=cKDTree(plantas);agua_m=vigente()['agua']|vigente()['orillas']
 p=np.asarray([u['p']for u in lista]);d,k=cKDTree(p).query(p,2);assert d[:,1].min()>78
 por_id={s['id']:s for s in lista}
 assert por_id['L0000']['p'][0]<2330 and por_id['L0104']['p'][0]>2515
 assert len(p)==74 and len(set(a['osm']for a in lista if a['osm']))==47
 rutas=tablero()
 for j,s in enumerate(lista):
  s['siguiente']=lista[k[j,1]]['nombre'];s['separacion']=round(d[j,1],1)
  for b in [s]+s['variantes']:
   c=np.array(b['p']);a=np.asarray(b['enlace'])
   if b['clase']!='lancha':
    assert rutas[b['clase']].query(a)[0]<.008
    r=equi(np.array([c,a]),.30)
   else:r=c[None,:]
   xx=grid(*r.T);gg=celda(*r.T)
   assert not (agua_m[xx]|mascara2()['tren'][xx]|rv[gg]|hum[gg]|campo['navegable'][gg]|campo['apoyos'][gg]).any()
   i1,i2=celda(*c.astype(float))
   assert not agua_m[grid(*c.astype(float))] and abs(b['y']-f[i1,i2])<.001 and b['desnivel']<=1.30
   # Reservar el inventario de ejemplares y la anchura del acceso para el futuro levantamiento.
   idd=np.unique(np.concatenate([np.asarray(v,dtype=int)for v in orden.query_ball_point(r,2.50)]))
   cerca=orden.query_ball_point(c,8.)
   b['revisar']=len(idd)
   b['vegetacion8']=len(cerca)
   assert sum(tipos[t] in ('frondosa','conifera')for t in cerca)==b['arboles']
   b['sector']=1+sector(*c)
   b['grupo']=('población' if s['osm'] else 'interés')
 print('Tierra, propuestas, variantes',len(p),sum(len(a['variantes'])for a in lista))
 print('Proximidad de vegetación',Counter(a['revisar']for a in lista))
 print('Sector',Counter(a['sector']for a in lista))
 print('Pares cercanos',[(s['id'],s['siguiente'],s['separacion'])for s in lista if s['separacion']<145])
 save(D/'lotes.json',lista)
if __name__=='__main__':comprobar_arranques()
