"""Cobertura de color y coste de los niveles visibles sobre el P3D compilado de cada PBO."""
from paquete_o import lote
from modelos_o import *
from correspondencia_o import lectura_estandar
def odol_real(k):
 pre=pref(k)
 o=dato(k)
 with zipfile.ZipFile(entrega(k))as z:bb=z.read('@'+pre+'/Addons/'+pre+'.pbo')
 assert code(bb)==o['pbo']
 _,tabla,_=q.pbo_table(io.BytesIO(bb),len(bb))
 info,=[i for n,i in tabla.items()if norm(n)==pre+'.p3d']
 raw=q.get(io.BytesIO(bb),info)
 comp=read(carpeta(k)/'caras.json')
 assert comp['odol']==code(raw)==o['modelo']
 with lectura_estandar(comp['variante']=='estandar',raw):
  model=ODOL.from_bytes(raw,strict=True)
  assert len(model.lods)==len(o['lods']) and not model.lod_errors
  return model,o

def medir(l,datos):
 # odol_reader.py:197-243, 823-836. Los límites de una sección son desplazamientos en bytes.
 puntos=np.asarray([(v.x,v.y,v.z)for v in l.vertices],dtype=np.float64)
 assert np.isfinite(puntos).all()
 vistos=np.zeros(len(l.faces),np.int32)
 por_textura={}
 for parte in l.sections:
  ids=parte.get_face_indices(l.faces)
  assert len(ids)>0 and 0<=parte.texture_index<len(l.textures)
  v=norm(l.textures[parte.texture_index])
  assert v.endswith('.paa') and v in datos['materiales']+datos['vanilla']
  assert v.startswith('dz/')==(v in datos['vanilla'])
  if parte.material_index>=0:assert parte.material_index<len(l.materials)
  vistos[ids]+=1
  tri=[]
  for i in ids:
   t=l.faces[i].vertex_indices
   assert 3<=len(t)<=4 and min(t)>=0 and max(t)<len(puntos)
   tri.append([t[0],t[1],t[2]])
   if len(t)==4:tri.append([t[0],t[2],t[3]])
  p=puntos[np.asarray(tri)]
  vect=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
  areas=np.linalg.norm(vect,axis=1)*.5
  assert np.isfinite(areas).all()
  s=por_textura.setdefault(v,dict(triangulos=0,superficie=0.,secciones=0))
  s['secciones']+=1;s['triangulos']+=len(tri);s['superficie']+=float(np.sum(areas))
 assert np.all(vistos==1)
 t=sum(p['triangulos']for p in por_textura.values())
 assert t==sum(len(c.vertex_indices)-2 for c in l.faces)
 sv=sum(p['superficie']for k,p in por_textura.items()if k.startswith('dz/'))
 st=sum(p['superficie']for p in por_textura.values())
 assert st>=sv>0
 return dict(nivel=l.resolution,triangulos=t,vertices=len(puntos),secciones=len(l.sections),color_vanilla=sv,superficie=st,porcentaje=round(sv*100/st,3),color=por_textura)
def test(k):
 m,o=odol_real(k)
 lods=[medir(l,o)for l in m.lods if l.resolution<1000]
 assert [l['triangulos']for l in lods]==[u['triangulos']for u in o['lods'] if u['nivel']<1000]
 assert all(l['triangulos']>n['triangulos']for l,n in zip(lods,lods[1:]))
 atlas=[p for p in o['vanilla'] if p.endswith('.paa')]
 return dict(pbo=o['pbo'],modelo=o['modelo'],vanilla=atlas,niveles=lods)
def analizar(caja):
 meta=read(lote(caja)/MAN)
 objetos={k:test(k)for k in REFS}
 assert all(meta['archivos'][pref(k)+'.pbo']==o['pbo']for k,o in objetos.items())
 difusos=set()
 recursos=set()
 for k,r in objetos.items():
  a=r['niveles'][0]
  difusos.update(n for l in r['niveles']for n in l['color']if n.startswith('dz/'))
  recursos.update(r['vanilla'])
  loc=sorted(((s['superficie']*100/a['superficie'],Path(n).name)for n,s in a['color'].items()if not n.startswith('dz/')),reverse=True)
  print(k,[s['triangulos']for s in r['niveles']],[round(s['porcentaje'],1)for s in r['niveles']],[(n,round(val,1))for val,n in loc if val>.4],flush=True)
 total=sum(s['niveles'][0]['superficie']for s in objetos.values())
 dv=sum(s['niveles'][0]['color_vanilla']for s in objetos.values())
 p0=sum(s['niveles'][0]['triangulos']for s in objetos.values())
 pf=sum(s['niveles'][-1]['triangulos']for s in objetos.values())
 assert difusos<=recursos
 x=dict(mapa=meta['mapa'],mundo=meta['mundo'],color_paa=len(difusos),vanilla_paa=len(recursos),porcentaje=round(100*dv/total,3),cerca=p0,lejos=pf,
  metodo='Área geométrica de todas las caras del primer nivel visual. Se cuentan ambos lados si se modelaron por separado y las superficies ocultas. Se usa solo la textura de color de la sección para el porcentaje. Cada cuadrilátero se divide en dos triángulos. La cifra de recursos cuenta también los mapas de los materiales.',
  modelos=objetos)
 print({k:v for k,v in x.items()if k not in ('modelos','metodo')})
 return x
if __name__=='__main__':guardar(E/('superficies.json' if sys.argv[1]=='entrega01'else'acabado/superficies.json'),analizar(sys.argv[1]))
