"""Lectura del P3D compilado y contraste con la primera visita de campo.
UVSet.uv_data de work/ferrocarril/lector/odol_reader.py, 297-330."""
from paso import *
def prueba(original,actual,root):
 def cargar(src):
  p=src/'native/output'/Path(MODEL).name
  assert sha(p)==read(src/'odol.json')['odol']
  return od.ODOL.from_bytes(p.read_bytes(),strict=True)
 ob=cargar(actual);antes=cargar(original)
 agg=read(root/'Baltic-Moskovski.json')
 assert read(actual/'odol.json')['odol']==agg['pbo'][PBO]['recursos'][LOC+'/'+Path(MODEL).name]
 def mirar(o):
  out=[]
  for i in [1,2,3,4,5]:
   l=nearlod(o,i);p=localp(l)
   # Punto central del círculo de la esfera. En el atlas la mitad izquierda es la
   # esfera vacía y la contigua lleva ambas agujas horneadas.
   eje=(abs(p[:,0])<.001)&(abs(p[:,2]-12.437)<.001)&(p[:,1]<-4.9)
   y=p[eje,1].max()
   tex=np.array(l.uv_sets[0].uv_data).reshape(-1,2)
   u,v=tex[eje&(abs(y-p[:,1])<.001)][0]
   assert abs(v*2048-368)<2.
   t=triangulos(l);rays=[]
   # Rayos perpendiculares entre la vía y el plano de porcelana, separados del eje.
   for x,z in [(-.041,12.039),(.494,12.598),(-.49,12.602)]:
    rays.append(bool(recta(t,[x,y-.19,z],[x,y-.004,z])))
   out.append(dict(nivel=i,uv_px=[u*2048,v*2048],aguja_corta=rays[0],minutero=rays[1],lateral=rays[2]))
  return out
 old=mirar(antes);new=mirar(ob)
 assert all(abs(q['uv_px'][0]-368)<2 and q['aguja_corta']and not q['minutero']and not q['lateral'] for q in old)
 assert all(abs(q['uv_px'][0]-368)<2 and q['aguja_corta']and not q['minutero']and not q['lateral'] for q in new)
 layers={}
 for name,res in [('contacto',1e13),('marcha',3e15),('vista',6e15),('impacto',7e15)]:
  def capa(o):
   l=nearlod(o,res)
   # Binarize puede cambiar de orden las secciones de marcha y fuego.
   # Comparar cada cara con sentido, coordenadas y material efectivo, sin perder multiplicidades.
   q=localp(l)
   lista=[]
   for sec in l.sections:
    tx=l.textures[sec.texture_index] if sec.texture_index>=0 else ''
    mt=l.materials[sec.material_index].material_name if sec.material_index>=0 else ''
    for i in sec.get_face_indices(l.faces):
     vs=[tuple(v.tolist()) for v in q[list(l.faces[i].vertex_indices)]]
     ring=min(vs[j:]+vs[:j]for j in range(len(vs)))
     lista.append((tx,mt,ring))
   assert len(lista)==len(l.faces)
   return code(enc(sorted(lista)))
  assert capa(antes)==capa(ob)
  layers[name]=capa(ob)
 # Vértices próximos al alero en los tres niveles con pieza desprendida.
 hoja=[]
 for i in [1,2,3]:
  p=localp(nearlod(ob,i))
  borde=p[(p[:,1]<-8.43)&(p[:,0]>.42)&(p[:,0]<1.6)]
  assert len(borde)>10 and 3.57<borde[:,2].min()<3.78
  apoyo=p[(p[:,0]>.59)&(p[:,0]<1.05)&(p[:,1]>-8.27)&(p[:,1]<-7.66)&(p[:,2]>4.05)&(p[:,2]<4.29)]
  assert len(apoyo)>8
  diferencia=apoyo[:,2]-4.075-.155*(apoyo[:,1]+8.389)
  assert abs(diferencia.min())<.00005 and diferencia.max()<=.041 and (abs(diferencia)<.00005).sum()>=4
  hoja.append(dict(nivel=i,borde_min=borde[:,2].min(),muestras=len(apoyo),apoyados=(abs(diferencia)<.00005).sum(),separacion_min=diferencia.min(),espesor_max=diferencia.max()))
 print('esfera sur',new[0],new[-1]);print(hoja,flush=True)
 save(root/'reloj.json',dict(antes=read(original/'odol.json')['odol'],actual=read(actual/'odol.json')['odol'],mapa=agg['mapa'],inicial=old,definitiva=new,alero=hoja,caras_y_materiales_iguales=layers))
if __name__=='__main__':prueba(*(T/q for q in sys.argv[1:]))
