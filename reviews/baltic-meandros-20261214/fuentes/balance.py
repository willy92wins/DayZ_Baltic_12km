from medidas import *
def verify():
 extend()
 angles=read(P/'margen_final.json')
 joins=deepcopy(m0['uniones']);controls={}
 g=np.load(P/'alturas_finales.npy')
 assert not np.any((grid!=g)&freeze)
 model=read(P/'modelos_leidos.json')
 notes=read(P/'cauces/models.json')
 assert set(model)==set(str(m['oid']) for m in notes) and len(notes)==8
 assert all(np.isfinite(v[0]) and v[0]<.000011 and v[2]>0 and v[2]<=v[3] for r in model.values()for v in r.values())
 assert all(r[t][1]==r[t][2] for r in model.values()for t in ('gravaV','grava','col'))
 ref=read(P/'invariantes.json')
 db,ad,report=dbcompiled(P/'cauces')
 assert json.loads(json.dumps(report))==ref['grava']
 assert ref['grava']['rail']==[0,52,52,52] and ref['anclajes']==[[2.0354,.72],[3.1433,.72]]
 assert all(v[0]<0 for item in read(P/'anclajes.json').values() for v in item['ahora'])
 hilo=read(P/'hilo.json')
 assert all(r['hueco_total_m']<1.e-8 and r['profundidad_minima_m']>.20 and r['altura_libre_minima_m']>1.75 for r in hilo['capas'])
 for k in ['SU','Z1','LE','SA']:
  water=[];checks=angles[k]
  assert all(q['fuera']==q['fuera_total']==q['hoja']['n']==q['pie']['n']==q['raices']==0 and q['antes']==q['ahora'] and not q['bolsas'] and not q['islas_nuevas']for q in checks['limites'])
  if k=='SU':assert checks['despues']['1']['max']<32
  if k in ['LE','SA']:assert checks['despues']['1']['max']<60 and checks['antes']['1']['max']>90
  for i,t in enumerate(['contacto','visible']):
   ends=endsets(k,i);dist=ends[0].distance(ends[1]);assert dist>.1
   now=river(db[i],k,g);water.append(now)
   parts=components(now)
   idx=[max(range(len(parts)),key=lambda i:parts[i].intersection(p).area)for p in ends]
   a,b=[parts[i]for i in idx]
   body=dict(unida=idx[0]==idx[1],indices=idx,solape=[round(o.intersection(j).area,3)for o,j in zip(ends,[a,b])],distancias=[round(o.distance(j),6)for o,j in zip(ends,[a,b])],distancia_entre_partes=round(a.distance(b),4),corte_anterior_m=round(dist,4))
   print(k,t,body)
   assert body['unida'] and min(body['solape'])>1
   joins[k][t]=body
  shared=water[0].intersection(water[1])
  start,end=endsets(k,0)
  minimum=.65 if k in ['LE','SA']else 1.
  def test(w,r):
   return any(p.intersection(start).area>minimum and p.intersection(end).area>minimum for p in components(w.buffer(-r)))
  radii=(0,.15,.25,.3,.5,.6,.7,.8,1.,1.25)
  controls[k]={str(r):test(shared,r)for r in radii}
  assert controls[k]['0']
  if k in ('LE','SA'):assert controls[k]['0.7']
  else:
   cc=shared.buffer(.000012).buffer(-.000012)
   controls[k]['tolerancia_12um']={str(r):test(cc,r)for r in radii}
   assert controls[k]['tolerancia_12um'][{'Z1':'1.0','SU':'0.25'}[k]]
  print(k,controls[k])
  checks['paso']=controls[k]
 assert len(joins)==19 and all(r[t]['unida']for r in joins.values()for t in ('contacto','visible'))
 save(P/'uniones.json',joins);save(P/'solapes.json',controls);save(P/'margen_final.json',angles)
 save(P/'resumen.json',dict(relieve_sha=hashlib.sha256(g.tobytes()).hexdigest(),nodos=int((grid!=g).sum()),zonas=zones,sectores=angles,perfiles_base=116,cortes_base=19,reparados_antes=19,reparados=19,revisados_ahora=4,modelos=len(model),apoyos=ref['anclajes'],capas_suyda=hilo['capas'],clases_y_reservas=sorted(fixed)))
 print('conexiones',len(joins))
if __name__=='__main__':verify()
