"""Inspección de ODOL, materiales, superficies de marcha, obstáculos y visual desde los accesos."""
from base_m01 import *
from territorio import coords
from catalogo import vertices,nearlod,caras
from materiales_juego import DIR,pareja
from fabrica import MAPAS
RUTA_PIE=np.array([[-23.23,4.8],[-18.5,4.8],[-16.268,4.28],[-6.181,-1.62],[-1.85,-3.93],[0,-5.51],[0,-6.50],[0,-8.948],[-4.18,-15.31],[-4.31,-25.72],[-4.231,-31.62],[-3.822,-37.32],[-3.782,-39.51]])
def r3(v):return [v.x,v.y,v.z]
def localp(l):return vertices(l,np.zeros(3))[:,[0,2,1]]
def triangulos(l):return localp(l)[np.array(list(caras(l)),int)]
def selecciones(l):
 p=localp(l)
 v=np.zeros(len(p),dtype=int)
 arr=[]
 for s in l.named_selections:
  assert s.name==('component%04d'%(len(arr)+1)) and len(s.selected_vertices)>3
  pts=p[list(s.selected_vertices)]
  arr.append(pts);v[s.selected_vertices]+=1
 assert v.min()==v.max()==1
 return arr
def bloques(l):
 # Proyección conservadora completa de los sólidos que coinciden con la altura de paso.
 return [sh.MultiPoint(p[:,:2]).convex_hull for p in selecciones(l) if p[:,2].max()>.079 and p[:,2].min()<2.205]
def nivel(q,tris):
 out=np.full(len(q),-1e4)
 for pts in tris:
  t=np.array(pts)
  for i in range(2,len(t)):
   a,b,c=t[[0,i-1,i]]
   dx=b-a;dy=c-a
   d=dx[0]*dy[1]-dx[1]*dy[0]
   if abs(d)<1.e-6:continue
   v=q-a[:2]
   s=(dy[1]*v[:,0]-dy[0]*v[:,1])/d
   u=(-dx[1]*v[:,0]+dx[0]*v[:,1])/d
   ok=(s>=-.00001)&(u>=-.00001)&(s+u<=1.00001)
   out[ok]=np.maximum(out[ok],a[2]+s[ok]*dx[2]+u[ok]*dy[2])
 return out
def recta(t,a,b):
 # Möller-Trumbore con caras por los dos lados.
 u=np.asarray(a);d=np.asarray(b)-u
 x=t[:,1]-t[:,0];y=t[:,2]-t[:,0];z=u-t[:,0]
 q=np.cross(d,y);det=(x*q).sum(1)
 keep=np.abs(det)>1.e-9;r=1./np.where(keep,det,1.)
 s=(z*q).sum(1)*r
 w=np.cross(z,x)
 h=(d*w).sum(1)*r
 k=(y*w).sum(1)*r
 ok=keep&(s>=-1.e-6)&(h>=-1.e-6)&(s+h<1.000001)&(k>=0.)&(k<=1.)
 return sorted(k[ok].tolist())
def evaluar(src,mat):
 ar=read(src/'odol.json')
 path=src/'native/output'/(MOD+'.p3d')
 assert sha(path)==ar['odol']and sha(mat/'materia.json')==ar['materia']
 obj=od.ODOL.from_bytes(path.read_bytes(),strict=True)
 model=obj.model_info
 assert not model.auto_center and r3(model.bounding_center)==[0,0,0]
 ref=od.ODOL.from_bytes((DZ/'structures/rail/houses/rail_station_big.p3d').read_bytes(),strict=True)
 assert model.min_shadow==ref.model_info.min_shadow==3 and model.map_type==ref.model_info.map_type
 vis=[nearlod(obj,i)for i in [1,2,3,4,5]]
 geo,road,view,fire=[nearlod(obj,i)for i in (1e13,3e15,6e15,7e15)]
 assert len(obj.lods)==9 and all(vis)
 levels=[];mats={}
 for i,l in enumerate(vis,1):
  p=localp(l)
  assert len(l.normals)==len(p)<32768 and np.isfinite(p).all()
  assert np.max(abs(p[:,:2]),axis=0)[0]<=21. and np.max(abs(p[:,1]))<=9.
  assert all(t.startswith(DIR+'\\') for t in l.textures)
  v=[i for s in l.sections for i in s.get_face_indices(l.faces)]
  assert len(v)==len(set(v))==len(l.faces)
  for s in l.sections:
   a=l.textures[s.texture_index];b=l.materials[s.material_index]
   assert s.material_index>=0 and s.texture_index>=0
   k=Path(b.material_name).stem
   assert (a,b.material_name)==pareja(k)
   assert a.endswith('_ca.paa')==bool(s.special&0x100)
   deps=[s.texture.lower()for s in b.stage_textures if s.texture and s.texture[0]!='#']
   for n in [a,b.material_name]+deps:
    if n.startswith(DIR+'\\'):assert (mat/'materiales'/Path(n).name).is_file()
    else:assert n=='dz\\data\\data\\env_land_co.paa'and (PROJ/n).is_file()
   mats[k]=[a,b.material_name,*deps]
  levels.append(dict(lod=i,vertices=len(p),triangulos=len(list(caras(l))),secciones=len(l.sections),min=p.min(0).round(5),max=p.max(0).round(5)))
 assert set(mats)==set(MAPAS)|{'vidrio','calado'}
 assert all(a['triangulos']>b['triangulos'] for a,b in pairwise(levels))
 assert [levels[0]['max'][2],levels[0]['min'][0]]==[18.384,-20.76]
 fmat=[m.material_name for m in fire.materials]
 assert all('penetration' in t and (PROJ/t).exists()for t in fmat)
 assert set(Path(t).stem for t in road.textures)=={'stone_ext','concrete_ext','ceramic_tiles_int'}
 assert min(v.y for v in road.normals)>.99
 rt=triangulos(road)
 suelo=np.load(T/'alturas.npy')
 assert code(suelo.tobytes())==BASE['terreno']['alturas']
 frente=read(T/'anden.json')
 assert frente['mundo']==BASE['mundo']
 linea=sh.LineString(RUTA_PIE)
 util=sh.LineString(RUTA_PIE[:8])
 tramos=[sh.LineString([a,b]) for a,b in pairwise(RUTA_PIE)]
 dist=np.arange(0,linea.length,.04)
 pos=sh.get_coordinates(sh.line_interpolate_point(linea,dist))
 alturas=coords(suelo,xz(pos))-H0
 sobre=nivel(pos,rt)
 via=nivel(pos,frente['via'])
 anden=nivel(pos,frente['plataforma'])
 h=np.maximum.reduce([alturas,sobre,via,anden])
 salto=abs(np.diff(h))
 est=dist<util.length
 interior=(pos[:,0]>-18.49)&(pos[:,1]>-6.49)
 assert np.max(abs(h[interior]-.075))<.0001
 print('puntos',len(pos),'salto interior',salto[:np.where(est)[0][-1]].max(),'salto global',salto.max(),pos[salto.argmax()],flush=True)
 assert np.max(salto[est[:-1]])<.008
 assert salto.max()<.075 and anden[-1]>.32
 joint=np.flatnonzero((via[:-1]>-5)&(anden[1:]>-5))
 assert len(joint)>0 and max(abs(anden[joint+1]-via[joint]))<.01
 tab={}
 # El contraejemplo atraviesa un muro de carga, no una lámina de cristal.
 for clave,l in [('contacto',geo),('vista',view),('fuego',fire)]:
  mu=sh.union_all(bloques(l))
  claro=util.distance(mu)
  control=sh.LineString([[-23,3.012],[-16.,3.012]])
  libre=sh.LineString([[-23.,4.8],[-16.,4.80]])
  print(clave,claro,libre.distance(mu),flush=True)
  assert claro>.69 and mu.intersects(control) and libre.distance(mu)>1.12
  tab[clave]=dict(margen=claro,componentes=len(l.named_selections))
 # Rayos a la altura de la vista, visual y barreras. Línea desde el marco al andén y contraprueba.
 for key,l in [('visual',vis[0]),('geo',geo),('vista',view),('impacto',fire)]:
  t=triangulos(l)
  # Eje entre umbrales, con ojos a 1.606 m de la solera. Se prolonga a ambos lados.
  # La recta al centro de la explanada no equivale al hueco. Debe cortar el muro junto al ventanal.
  assert recta(t,[-18.826,4.8,1.681],[.74,-8.13,1.681])
  for a,b in [([-18.826,4.8,1.681],[2.65,-8.13,1.681]),([.014,-6.739,1.681],[-19.56,5.183,1.681])]:
   hits=recta(t,a,b)
   if hits:print(key,a,b,'hits',np.array(a)+hits[0]*(np.array(b)-a))
   assert not hits,(key,hits)
  assert len(recta(t,[-21,3.012,1.75],[-13.,3.012,1.75]))>0
 puerta={}
 for k,a,b in [('oeste',[-18.49,4.8],[-18.25,4.8]),('sur',[0,-6.48],[0,-6.27])]:
  A=sh.LineString([a,b])
  puerta[k]=2*A.distance(sh.union_all(bloques(geo)))
 assert puerta['oeste']>=2.36 and puerta['sur']>=2.59
 print('pasos',puerta,'longitud',linea.length,flush=True)
 out=dict(odol=ar['odol'],map_type=model.map_type,primer_lod_de_sombra=model.min_shadow+1,referencia='rail_station_big',niveles=levels,materiales=mats,impacto=fmat,analisis=tab,ancho_centrado=puerta,viajes_visuales='libres en los dos sentidos',control_muro='intersección en todas las capas',recorrido_m=linea.length,local=RUTA_PIE,mapa_xz=xz(RUTA_PIE),muestras=len(pos),max_delta_04=float(salto.max()),max_delta_04_estacion=float(salto[est[:-1]].max()),ultimo_punto_anden=float(anden[-1]))
 save(src/'paso.json',out)
if __name__=='__main__':evaluar(T/sys.argv[1],T/sys.argv[2])
