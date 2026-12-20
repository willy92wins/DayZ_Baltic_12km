from ladera import *
def prueba_agua(f,road):
 # Cota conservadora triángulo a triángulo. Toda lámina con caja proyectada común
 # ha de quedar por debajo de la cota más baja del propio triángulo cambiado.
 z,w=f.olas(road)
 lo=w[:,:,::2].min(1);hi=w[:,:,::2].max(1);top=w[:,:,1].max(1)
 mins=[]
 for t in f.post[f.touch]:
  clip=((lo<=t[:,::2].max(0))&(hi>=t[:,::2].min(0))).all(1)
  if clip.any():mins.append(float(t[:,1].min()-top[clip].max()))
 assert mins and min(mins)>.18, (road,min(mins))
 return dict(triangulos_con_lamina_posible=len(mins),margen_conservador_m=min(mins))
def comprobar(root):
 f=Frente();i=SPEC
 plan=read(I/'comparado.json');yy=read(root/'remapeo.json')
 assert sha(I/'mezcla.json')==sha(root/'mezcla.json')
 for j in siteids:
  path=Path(model(j)).name
  r=plan[str(j)]
  assert r['antes']==code(data(model(j))) and r['despues']==sha(I/'native/output'/path)and r['mlod']==sha(I/'project/tramos'/path)
  if j==i:continue
  assert r['despues']==sha(root/'native/output'/path) and r['mlod']==sha(root/'project/tramos'/path) and r['mlod']==yy[str(j)]['despues']
  assert r['mlod_no_visual_identico'] and r['roadway_por_material']
 p0=data(model(i));p1=(root/'native/output'/f.name).read_bytes()
 v0=od.ODOL.from_bytes(p0,strict=True);v1=od.ODOL.from_bytes(p1,strict=True)
 assert not v1.lod_errors and v0.resolutions==v1.resolutions and len(v1.lods)==4
 old,new=lodblocks(p0,v0),lodblocks(p1,v1)
 assert old[2]==new[2]and mask.replace('/','\\').encode()in new[0].lower()
 center=xyz(v0.model_info.bounding_center)
 assert np.array_equal(center,xyz(v1.model_info.bounding_center))
 uv0,uv1=UVs(i,v1.lods[0]);uv_err=uv1/(local('VR2')[4]/N)
 assert uv0<.009 and uv_err<.10
 dist=cKDTree(f.grid[:,:,::2].reshape(-1,2))
 def check(a,b,j):
  assert len(a.vertices)==len(b.vertices) and by_texture(a)==by_texture(b)
  A,B=[np.array([xyz(q)for q in row.vertices])+pose(i)[3]for row in [a,b]]
  assert np.array_equal(A[:,::2],B[:,::2])
  e,k=dist.query(A[:,::2]);sel0=np.flatnonzero(e<.000005)
  if j==1:assert len(sel0)==9120
  else:
   hh=np.unique([u for s in a.sections if 'gravel'in a.textures[s.texture_index] for g in sel(a,s)for u in g.vertex_indices])
   # Las caras de agua pueden compartir XZ con el lecho, nunca su índice ni su cota.
   print(j,len(hh),len(sel0),np.max(e[hh]),flush=True)
   assert len(hh)==819 and np.max(e[hh])<.000005 and set(k[hh])==set(range(819))
   assert not set(hh).intersection(u for s in a.sections if 'gravel'not in a.textures[s.texture_index]for g in sel(a,s)for u in g.vertex_indices)
   sel0=hh
  d=np.zeros(len(A));d[sel0]=f.d.ravel()[k[sel0]]
  err=abs((A[:,1]-B[:,1])-d)
  assert err.max()<.000002 and np.array_equal(A[d==0],B[d==0])
  assert np.array_equal(A.min(0),B.min(0)) and np.array_equal(A.max(0),B.max(0))
  diff=storefaces(a)-storefaces(b)
  assert all((not path if j==1 else 'gravel'in path)for path,t in diff)
  assert np.count_nonzero(d)==(288 if j==1 else 24)
  assert sum(diff.values())==(500 if j==1 else 68)
  return dict(error_vertical_max_m=float(err.max()),vertices=int(np.count_nonzero(d)),caras_modificadas=sum(diff.values()),caras_totales=len(a.faces),agua_intacta=True)
 lod={str(j):check(v0.lods[j],v1.lods[j],j)for j in [0,1,3]}
 def gravel(o,s):
  return triangles(i,o.lods[s],lambda n:'gravel'in n)
 before,after=gravel(v0,0),gravel(v1,0)
 def mesh_key(t):
  return Counter(tuple(sorted(tuple(r) for r in face))for face in t)
 assert mesh_key(before)==mesh_key(gravel(v0,3))
 assert mesh_key(after)==mesh_key(gravel(v1,3))
 geo=triangles(i,v1.lods[1],lambda n:True)
 top=cKDTree(geo.reshape(-1,3)).query(after.reshape(-1,3))[0]
 assert top.max()<.000002
 print('Caras compiladas',lod,flush=True)
 f0=f.contorno(before,after)
 assert f0['despues']['separacion_rms_recta_m']>.28 and f0['despues']['saltos_m']<=.03
 checkwater=[prueba_agua(f,k)for k in [False,True]]
 print('Cota',checkwater,flush=True)
 info=f.barrido(pair=(before,after))
 for q in info.values():
  assert q['margen_hasta_agua_m']>.95 and q['cambios_humedos']==0 and q['min_dist_abeto_m']>2.1
 # Cajas completas de firme y cara inferior del puente, incluidas las piezas de acceso.
 roads={}
 for k in [19394628,19394629,19399440]:
  t=triangles(k,odol(k).lods[0],lambda n:True)
  pre=f.pret[f.touch][:,:,::2];tt=t[:,:,::2]
  sep=np.maximum(tt.min((0,1))-pre.max((0,1)),pre.min((0,1))-tt.max((0,1)))
  assert max(sep)>.6, (k,sep)
  roads[str(k)]=dict(modelo=model(k),distancia_minima_m=float(np.linalg.norm(np.maximum(0,sep))))
 src=root/'project/tramos'/f.name
 r=plan[str(i)];assert sha(src)==yy[str(i)]['despues']
 r.update(previo_I=r['despues'],despues=code(p1),mlod=sha(src),bloques_literales=[x==y for x,y in zip(old,new)],caras_visuales_iguales=False,roadway_por_material=False,mlod_no_visual_identico=False,ajuste_seco_verificado=True,error_uv_m=uv0,error_mezcla_m=uv1,error_mezcla_texels=uv_err)
 report=dict(id=i,base=code(p0),base_I=r['previo_I'],resultado=code(p1),mlod=sha(src),desplazamientos_m=f.d[1:5,30:36].tolist(),vecinos=f.wetids,compilado=lod,bloque_memoria_igual=True,apoyo_y_vista_iguales=True,error_geom_m=float(top.max()),centro=center.tolist(),perfil=f0,superficie=info,firme=roads,limites_de_cota=checkwater)
 print(f0['antes'],f0['despues'],info['visible'],roads,flush=True)
 save(root/'salida.json',report)
 save(root/'comparado.json',plan)
if __name__=='__main__':comprobar(D/sys.argv[1])
