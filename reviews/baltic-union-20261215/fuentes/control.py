from union import *
def coord(root):
 b=(root/'native/output'/nfile).read_bytes()
 orig=actual(zt)
 m,n=load(zt),load(zt,b)
 assert np.array_equal(m.resolutions,n.resolutions)
 for j in (0,3):
  assert len(m.lods[j].faces)+(0 if j else read(root/'pieza.json')['fondo']+read(root/'pieza.json').get('caras_cantos',0))==len(n.lods[j].faces)
  if j==3:
   for ss in n.lods[j].sections:
    if 'water_ext'not in n.lods[j].textures[ss.texture_index]:continue
    normals=[xyz(n.lods[j].normals[k])[1]for ff in ss.get_face_indices(n.lods[j].faces)for k in n.lods[j].faces[ff].vertex_indices]
    print('normales contacto agua',len(normals),min(normals));assert min(normals)>.4
  assert sorted(m.lods[j].textures)==sorted(n.lods[j].textures)
 a=lodblocks(orig,m);c=lodblocks(b,n);assert a[1:3]==c[1:3]
 r=materialize(m,pose(zt),model(zt));s=materialize(n,pose(zt),model(zt))
 assert np.array_equal(r['grava'],s['grava'])
 mask=np.load(P/'limites.npz');anchors=np.mgrid[1416:1441:6,1140:1165:6].reshape(2,-1).T
 u=Path(os.environ['BALTIC_Z'])/'evidencia'
 island=sh.union_all([shape(f) for _,f,r in read(u/'islas.json')])
 note={}
 for name in ['agua','vista']:
  y=s[name];x=r[name]
  # Verificar área horizontal y bordes, independientemente de la triangulación.
  select=[close(f,1429,1155,2.95)for f in (x,y)]
  pa,pb=[sh.union_all(sh.polygons(v[:,:,::2]))for v in [x,y]]
  assert pa.symmetric_difference(pb).area<.000005
  assert np.max(abs(lamina(x,anchors)-lamina(y,anchors)))<1.e-6
  endpts=np.unique(y.reshape(-1,3),axis=0);X,Y,Z=endpts.T
  sl=(X>1426.48)&(X<1432.25)&(Z>=diag(X)-.0002)&(Z<=1158)
  allslopes=[]
  for t in np.unique(X[sl]):
   i=np.flatnonzero(sl&(X==t));i=i[Z[i].argsort()]
   allslopes.extend(np.diff(Y[i]))
  assert max(allslopes)<1.e-5
  def affected(a,b):
   p=a.reshape(-1,3)
   q=b.reshape(-1,3)
   return np.array(sorted(set(map(tuple,p))-set(map(tuple,q))))
  moved=np.vstack([affected(x,y),affected(y,x)])
  bbox=sh.box(*moved[:,::2].min(0),*moved[:,::2].max(0))
  assert island.distance(bbox)>1.25
  print(name,len(y),'area',pb.area,'separacion isla',bbox.distance(island),'caja',bbox.bounds)
  note[name]=dict(area_retriangulada_m2=pa.symmetric_difference(pb).area,huella_cambio=bbox.bounds,distancia_isla_m=bbox.distance(island),ascenso_maximo_m=max(allslopes))
 xx,zz=np.meshgrid(np.arange(1426.1,1432.52,.025),np.arange(1153.74,1158,.025))
 p=np.c_[xx.ravel(),zz.ravel()]
 soil=floor(p)
 def test(k):
  e=r if not k else s
  d=scene({zt:b}) if k else scene()
  v=np.maximum.reduce([lamina(t,p)for key,t in d.items()if water(key)and key!='arroyo'])
  g=np.maximum.reduce([lamina(t,p)for key,t in d.items()if not water(key)and key!='nativo'])
  wet=lamina(e['agua'],p)
  dry=np.maximum.reduce([soil,lamina(e['grava'],p),lamina(only('grava',16817686),p)])
  return v,g,wet,dry
 old=test(0);new=test(1)
 for label,idx in [('visible',0),('pisada',2)]:
  de0=(old[idx]-old[idx+1]).reshape(xx.shape)
  de=(new[idx]-new[idx+1]).reshape(xx.shape)
  # Seguir el paso diagonal por la cresta del terreno y la salida hacia el río.
  mid=1429.24+.84*fade((zz-1155.74)/2.14)
  lane=(np.abs(xx-mid)<.405)&(zz>=1154)&(zz<1157.95)
  dry_old=100*np.mean(de0[lane]<=0)
  minnew=de[lane].min();loss=np.sum((de0>.008)&(de<-.008))*.025**2
  print(label, 'seco anterior %',dry_old,'min actual',minnew,'sale seco',np.sum(de[lane]<=0),'perdida marginal',loss, 'delta agua',float((new[idx]-old[idx]).max()))
  note[label]=dict(seco_anterior_pct=dry_old,seco_actual_pct=100*np.mean(de[lane]<=0),muestras=int(lane.sum()),ancho_m=.81,profundidad_min_m=minnew,m2_borde_retraido=loss)
  assert dry_old>12 and minnew>.003
 common=(new[0]>new[1])&(new[2]>new[3])
 delta=new[0]-new[2]
 print('coincidencia sobre paso',np.round(np.percentile(delta[lane.ravel()],[0,50,95,100]),5),'global',delta[common].min(),delta[common].max())
 assert delta[common].min()>-.01
 assert np.max(delta[lane.ravel()])<.235
 save(root/'medidas.json',note)
 info=dict(modelo=model(zt),antes=code(orig),despues=code(b),huella_agua_identica=True,agua=len(s['vista']),contacto=len(s['agua']),caras=len(n.lods[0].faces),bloques_fisicos_sha256=[code(t)for t in c[1:]],solido_binario=a[1]==c[1],roadway_binario=a[3]==c[3],suelo_de_contacto_identico=True,comprobaciones=note)
 save(root/'inspeccion.json',{str(zt):info})
 return info
if __name__=='__main__':coord(D/sys.argv[1])
