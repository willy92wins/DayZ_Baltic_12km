from embarcaderos import *
from publicar import leer_csv
from dibuja_costera import tierra
def dec(t,x):return float(t[x].replace(',','.'))
def candidatas(rows):
 for a,b,c in zip(rows[::3],rows[1::3],rows[2::3]):
  assert a['id']==b['id']==c['id'] and [a['opcion'],b['opcion'],c['opcion']]==list('ABC')
  for t in (b,c):
   if t['entrada']=='lancha' or a['entrada']=='lancha':continue
   if t['pies_a_2_5_m_acceso']!='0':continue
   crit=['llegada_m','pendiente_acceso_pct','desnivel_local_m','vegetacion_r30m','caras_primer_lod_r128m','caras_contacto_r128m','caras_ultimo_lod_r128m','vegetacion_r256m']
   if not all(a[x] and t[x]for x in crit):continue
   if all(dec(a,x)>=dec(t,x)for x in crit)and dec(a,crit[4])>dec(t,crit[4]):yield a,t
def fichas():
 rows=leer_csv((O/'Baltic-Carga.csv').read_bytes())
 comp=list(candidatas(rows))
 assert sorted((t['id'],t['opcion'])for a,t in comp)==[('L0088','C'),('L1219','B')]
 print('Comprobación local',[(t['nombre'],t['opcion'])for a,t in comp],flush=True)
 lag=Lagunas()
 puntos=read(lag.root/'reparto5.json')
 doc=dict(mundo=read(lag.root/'wrp.json')['wrp'],inventario=sha(O/'Baltic-Carga.csv'),candidatos={})
 for i,j in comp:
  id=i['id'];s=next(q for q in puntos if q['id']==id)
  altern=s['variantes'][ord(j['opcion'])-66]
  k=doc['candidatos'][id]={}
  for fila,op in [(i,s),(j,altern)]:
   assert op['p']==[dec(fila,c)for c in('x','z')]
   c=np.array(op['p']);a=np.asarray(op.get('tramo',[op['p'],op['enlace']]))
   traza=sh.LineString(a)
   assert abs(sh.length(traza)-dec(fila,'llegada_m'))<=.055
   ids=np.array(lag.lista.query_ball_point(c,sh.length(traza)+35.),int)
   x=raices[ids].copy();x[:,::2]=lag.copas[ids]
   v=silueta(ids,x,max_alt=2.6)
   copa=bajo(ids,2.25);coords,inds=sh.get_coordinates(copa,return_index=True)
   ramas=sh.set_coordinates(copa,coords+(x[:,::2]-xz[ids])[inds])
   def libre(l):
    return [float(sh.distance(l,fr).min(initial=20.))for fr in (sh.points(x[:,::2]),v,ramas)]
   q=equi(a,.05);y,pl,ri=lag.niveles(q);cl=grid(*q.T)
   assert np.max(abs(tierra(lag.t,q)-y))<1.e-8
   dy=100*np.abs(np.diff(y))/np.maximum(leng(np.diff(q,axis=0)),1.e-8)
   ped=libre(traza);mis=libre(sh.Point(c))
   h=float(np.min(y-np.maximum(pl,ri)))
   conf=int(np.count_nonzero(lag.prot[celda(*q.T)]|lag.asfaltos['tren'][cl]))
   d=round(min(math.dist(b['p'],c)for b in puntos if b['id']!=id),3)
   # Dos discos de estudio. Ninguna edificación o tala implícita.
   prueba={}
   for rad in (6,8,12,16,24):
    offsets=np.arange(-rad,rad+.01,.5)
    uu=np.stack(np.meshgrid(offsets,offsets),-1).reshape(-1,2)
    u=uu[leng(uu)<=rad]+c
    tt,bb,rr=lag.niveles(u)
    g=grid(*u.T)
    zona=lag.prot[celda(*u.T)]|lag.asfaltos['tren'][g]|lag.asfaltos['vial'][g]|(tt<np.maximum(bb,rr))
    cerca=leng(x[:,::2]-c)<=rad
    grandes=cerca&np.isin(tipos[ids],['frondosa','conifera'])
    prueba[rad]=dict(pies=int(cerca.sum()),arboles=int(grandes.sum()),pendiente_altura=round(float(np.ptp(tt)),4),puntos=len(u),solape=int(zona.sum()))
   opid=fila['opcion']
   k[opid]=dict(nombre=s['nombre'],centro=c,tramo=a,metros=float(sh.length(traza)),fuera_del_agua_m=h,restricciones=conf,holgura_acceso=ped,holgura_centro=mis,
     pendiente_maxima=float(max(dy)),otro_lugar_m=d,entorno=prueba)
   print(id,opid,round(h,2),conf,np.round(ped,3),np.round(mis,3),round(max(dy),2),d,[(r,q['pies'],q['arboles'],q['pendiente_altura'],q['solape'])for r,q in prueba.items()],flush=True)
 save(E/'variantes-viables.json',doc)
if __name__=='__main__':fichas()
