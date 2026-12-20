from uBank import *
def medir(i):
 a=read(U/f'reglas/{i}.json')
 n=Path(s.nombre(i)).name
 assert a['mlod']==sha(U/'project/tramos'/n)
 b=(T/'native/output'/n).read_bytes()
 assert code(b)==a['prefinal']
 cp=od.ODOL.from_bytes(b,strict=True)
 b=(U/'native/output'/n).read_bytes()
 o=od.ODOL.from_bytes(b,strict=True)
 road=i>=19000000
 assert len(cp.lods)==len(o.lods)==(3 if road else 4) and not cp.lod_errors and not o.lod_errors
 assert np.max(abs(xyz(o.model_info.bounding_center)-xyz(cp.model_info.bounding_center)))==0
 if a['asignados']:legibles(i,o,a)
 dif=[];inspect=triangles if road else lados
 for j in range(len(o.lods)):
  def ver(tex):return j>0 or 'grass'not in tex
  v,t=[inspect(i,u.lods[j],ver) for u in (cp,o)]
  e=simil(v,t)
  print(i,j,len(v),len(t),e,flush=True)
  assert e==0.,(i,j,e)
  dif.append([j,len(v),len(t),e])
  if j>0:assert len(cp.lods[j].named_selections)==len(o.lods[j].named_selections)
 t,u=[inspect(i,k0.lods[0],lambda tex:tex==meadow)for k0 in (cp,o)]
 assert len(u)-len(t)==a['brotes_U']*12,(i,len(t),len(u),a['brotes_U'])
 if a['asignados']:assert pesos.replace('/','\\').encode()in b.lower()
 a.update(despues=code(b),comparado_con_T=dif)
 return a
def control():
 cambios()
 rec=read(T/'comparado.json')
 assert len(rec)==229 and len(set(v['modelo']for v in rec.values()))==229
 for i in manchas:
  a=str(i);u=medir(i)
  assert rec[a]['despues']==u['prefinal'] and rec[a]['mlod']==u['fuenteT']
  rec[a]=u;gc.collect()
 for a,v in rec.items():
  i=int(a)
  assert v['antes']==code(data(model(i)))
  assert v['modelo']==s.nombre(i)
  p='native/output/'+Path(v['modelo']).name
  if i not in manchas:enlace(T/p,U/p)
  assert v['despues']==sha(U/p)
 save(U/'comparado.json',rec)
 save(U/'modificados.json',{str(i):rec[str(i)]['sector']for i in manchas})
 for n in ('despeje','rodadura-L','colision-L','surcos','controlR','orlas','compatibilidad','orillasR','orlasR','compatibilidadR','orillasS','orlasS','invariantesS','invariantesT','capas_T','orillasT','mundo','mezcla','orlasT','rios'):
  enlace(T/f'{n}.json',U/f'{n}.json')
 enlace(T/'baltic_trial.wrp',U/'baltic_trial.wrp')
 for name in read(U/'capas_T.json')['archivos']:enlace(T/'project'/name,U/'project'/name)
 r=read(U/'invariantesT.json')
 assert sha(U/'baltic_trial.wrp')==r['mundo_T']
 u={str(i):rec[str(i)]for i in manchas}
 pins=r['piezas_identicas']
 assert r['cruces']==17 and len(pins)==121 and set(pins).isdisjoint(u)
 for a,v in pins.items():
  assert v==(sha(U/'native/output'/Path(s.nombre(int(a))).name) if a in rec else code(data(s.nombre(int(a)))))
 summary=dict(anterior=read(T/'Baltic-Riberas51.json')['mapa'],mundo=r['mundo_T'],contacto_identico=True,pasos=17,piezas_de_cruce=len(pins),comparados={a:v['comparado_con_T']for a,v in u.items()},plantas=sum(v['brotes_U']for v in u.values()),min_agua_raices_m=min(v['distancia_agua_raices_m']for v in u.values()),min_agua_vertices_m=min(v['distancia_agua_vertices_m']for v in u.values()),min_asfalto_vertices_m=min(v['distancia_asfalto_vertices_m']for v in u.values()if 'distancia_asfalto_vertices_m'in v))
 save(U/'orillasU.json',summary)
 print('Final',summary['plantas'],summary['min_agua_vertices_m'],summary['min_asfalto_vertices_m'])
if __name__=='__main__':control()
