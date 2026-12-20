"""Alturas leídas en el modelo binarizado y en la colocación final de Baltic."""
from mobiliario import *
from senderos import TERMINOS
from paso import selecciones,r3,nivel as nivel_modelo
from zonas import ALTAS
def base_mapa(k,mat,v):
 # Local de pieza → XYZ del WRP → ejes del solar. Incluye la cuantización de ambos giros.
 p=sobre(v[:,[0,2,1]],mat)
 return np.column_stack((dentro(k,p[:,:2]),p[:,2]-MAT[k][10]))
def sitio_pisadas(k,mat,m):
 l=nearlod(m,3e15)
 v=base_mapa(k,mat,pts(l))
 t=np.array(list(caras(l)),int)
 return v,t
def fisica(k,mat,m):
 res=[]
 for v in selecciones(nearlod(m,1e13)):
  q=base_mapa(k,mat,v)
  res.append((sh.MultiPoint(q[:,:2]).convex_hull,q[:,2].min(),q[:,2].max(),q))
 return res
def modelo_nuevo(k,u,con):
 hit=read(con/'pieza.json')
 p=con/'native/output'/Path(u['path']).name
 data=p.read_bytes()
 assert code(data)==u['sha']==hit['ficheros'][p.stem]['odol']
 m=od.ODOL.from_bytes(data,strict=True)
 assert not m.model_info.auto_center and np.max(np.abs(r3(m.model_info.bounding_center)))<.00001
 assert len(m.lods)==8 and not m.lod_errors
 niveles=[];insumos=set()
 for i in [1,2,3,4]:
  l=nearlod(m,i)
  v=[i for s in l.sections for i in s.get_face_indices(l.faces)]
  assert len(v)==len(set(v))==len(l.faces)
  for s in l.sections:
   assert s.texture_index>=0 and s.material_index>=0
   t=l.textures[s.texture_index];rv=l.materials[s.material_index]
   k=Path(rv.material_name).stem
   assert (t,rv.material_name)==pareja(k)and t.endswith('_ca.paa')==bool(s.special&0x100)
   for r in [t,rv.material_name]+[s.texture.lower()for s in rv.stage_textures if s.texture and s.texture[0]!='#']:
    assert (con/'project'/r).is_file() or (r=='dz\\data\\data\\env_land_co.paa' and (PROJ/r).is_file()),r
    insumos.add(r)
  n=len(list(caras(l)))
  assert len(l.normals)==len(l.vertices)<32768 and n==hit['ficheros'][p.stem]['log'][i-1]['tris']
  niveles.append(dict(lod=i,vertices=len(l.vertices),triangulos=n,secciones=len(l.sections)))
 assert all(a['triangulos']>b['triangulos']for a,b in pairwise(niveles))
 r=nearlod(m,3e15)
 assert min(v.y for v in r.normals)>.615
 for mat in nearlod(m,7e15).materials:
  assert 'penetration'in mat.material_name and (PROJ/mat.material_name).is_file()
 assert len(selecciones(nearlod(m,1e13)))==len(selecciones(nearlod(m,6e15)))==len(selecciones(nearlod(m,7e15)))==hit['ficheros'][p.stem]['contactos']
 assert len(r.faces)==hit['ficheros'][p.stem]['suelo']
 assert len(m.lods)==8
 return m,dict(sha=code(data),niveles=niveles,materiales=sorted(insumos),fisica=len(nearlod(m,1e13).named_selections),pisadas=len(r.faces),suelo=r.textures)
def rango(v):return [float(np.min(v)),float(np.max(v))]
def accesos(k,u,m,ter):
 viejo,=[o for o in OLD['registros']if o['ref']==k]
 datos0=prototipo(k).read_bytes()
 assert code(datos0)==viejo['sha']
 h=native(datos0)
 apoyo=piso(h); cuerpos=bloques(h)
 mat=np.array(u['matrix'])
 v,t=sitio_pisadas(k,mat,m)
 nuevos=fisica(k,mat,m)
 sol=sh.union_all([z[0]for z in nuevos])
 # El pavimento y la marca del neumático no autorizan un salto o una invasión de la vía.
 dz,_=apoyo_exacto(k,v,t)
 assert dz.min()>.0057 and dz.max()<.056,(k,rango(dz))
 print(k,'elevación a terreno mm',np.round(np.array(rango(dz))*1000,1))
 pr=sh.polygons(v[t][:,:,:2])
 zona=sh.union_all(pr)
 assert zona.is_valid and zona.area>15
 assert abs(zona.area-np.sum(sh.area(pr)))<.0004
 assert abs(zona.area-firme(k).area)<.02
 pisos=np.concatenate([apoyo,v[t]])
 todo=cuerpos+nuevos
 # Umbrales de paso y zona de control ciego distinta en cada solar.
 vec={s:sondear(q,pisos,todo,MAT[k],ter) for s,q in EJES[k].items()}
 negativo=sondear(NEG[k],pisos,todo,MAT[k],ter)
 assert negativo['luz']<.025
 for s,a in vec.items():
  print('Umbral',s,'radio',round(a['luz'],3),'resalto mm',round(a['salto_36mm']*1000,2),a['suelo_disponible'])
  assert a['luz']>.305 and a['salto_36mm']<.06 and a['suelo_disponible'],(k,s,a)
 # Medir el último punto de losa y el primer punto real del edificio en cada arranque.
 boca={}
 for s in vec:
  c=sh.LineString(np.asarray(ENTRADAS[k][s]).reshape(2,2))
  d=sh.distance(sh.points(linea(c,.066)),zona)
  boca[s]=rango(d)
  assert max(d)<.041,(k,s,boca[s])
 vecinos0=vecinos(k)
 contraste={};cam={}
 for n,r in rutas(k).items():
  dd=sol.distance(r)
  a=[(q['paso'].distance(r),s)for s,q in vecinos0.items()if q['tipo']not in ('calle','agua','tren')and (s!=k or n not in TERMINOS[k])]
  old,s=min(a)
  radio=datos(k)['rutas'][n]['r']
  p=linea(r,.036);ter0=altura(k,p)
  cal=nivel_modelo(p,v[t])
  lado=np.maximum(ter0,cal)
  perfil=abs(np.diff(lado));antes=abs(np.diff(ter0))
  subida=perfil.max();crece=(perfil-antes).max()
  print(n,'eje',round(min(dd,old),3),'pedido',radio,'nuevo',round(dd,3),'Δ mm',round(subida*1000,3))
  assert dd>radio+.16 and old>radio-.0001 and crece<.029 and subida<.045,(n,dd,old,s,radio,subida,crece)
  contraste[n]=dict(traza=sh.get_coordinates(r),longitud=r.length,radio=radio,anterior=old,proximo=s,entorno=dd,muestras=len(p),salto_36mm=subida,adicional_36mm=crece)
 for j,q in datos(k)['cam'].items():
  o=sh.Point(q['p']);a=sol.distance(o)
  assert a>1.
  cam[j]=dict(cota_base=float(altura(k,np.array(q['p']))),lod_ruta=float(nivel_modelo(np.asarray([q['p']]),v[t])[0]),cercano=a)
 proximo=min((sol.distance(q['paso']),s)for s,q in vecinos0.items()if q['tipo']not in ('agua','calle','tren'))
 assert proximo[0]>.2
 informe=dict(intervalo=rango(dz),area=zona.area,juntas=boca,pasos=vec,itinerarios=contraste,control=negativo,cam=cam,vecino=proximo)
 if k=='U02':
  barrido=convertir(k,patio())
  acceso=convertir(k,senda().buffer(1.225))
  ds=sol.distance(barrido);ds2=sol.distance(acceso);piso0=zona.distance(barrido)
  print('Giro camión',round(ds,2),'bordes',round(piso0,2),'senda',round(ds2,2))
  assert ds>.84 and ds2>.49 and piso0>.27,(ds,ds2,piso0)
  assert acceso.intersection(zona).area<.001
  # Positivo de detección. Las marcas sí cruzan la envolvente del giro, carecen de colisión y Roadway.
  l=nearlod(m,1);a=base_mapa(k,mat,pts(l))
  tint=[]
  for s in l.sections:
   if not l.materials[s.material_index].material_name.endswith('rodera.rvmat'):continue
   for i in s.get_face_indices(l.faces):tint.append(list(l.faces[i].vertex_indices))
  tint=np.array(tint,int);assert tint.shape[1]==3
  ar0=sh.union_all(sh.polygons(a[tint][:,:,:2]))
  assert barrido.intersection(ar0).area>10. and ar0.distance(zona)>.21
  ar,t=np.unique(tint.ravel(),return_inverse=True)
  c,_=apoyo_exacto(k,a[ar],t.reshape(-1,3))
  assert c.min()>.0057 and c.max()<.043
  informe['camion']=dict(libre=ds,pavimento=piso0,al_acceso=ds2,marcas_sin_pisada=ar0.area,al_terreno=rango(c),suelo_y_trayectoria_originales=True)
 return informe
def leer_final(sector):
 w=cargar(sector)
 sel=read(sector/'seleccion.json')
 con=Z/sel['modelos']
 assert sel['entrada']==sha(con/'pieza.json')
 info={}
 for u in read(sector/'registro.json'):
  k=u['ref']
  f=w.obj[u['indice']]
  assert f['ids']==ALTAS[k]==u['id']and w.n[f['model']]==u['path']and np.array_equal(f['matrix'],u['matrix'])
  m,meta=modelo_nuevo(k,u,con)
  info[k]=dict(modelo=meta,revision=accesos(k,u,m,w.h))
 assert set(info)==set(IDS)
 print('Total',sum(len(q['revision']['itinerarios'])for q in info.values()),'itinerarios',sum(len(q['revision']['pasos'])for q in info.values()),'pasos')
 save(sector/'pasos.json',dict(entrada=code(w.buf),terreno=code(w.h.tobytes()),entornos=info,metodo='Colocaciones en WRP y ODOL finales. Perfiles de paso cada 36 mm, con pruebas negativas. Barrido estático del camión, sin prueba dinámica ni regeneración de navegación.'))
if __name__=='__main__':leer_final(Z/sys.argv[1])
