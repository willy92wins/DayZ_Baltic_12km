"""Releer las matrices de la entrega y los sólidos nativos, y medir los recorridos tras el empaquetado."""
from acceso_b import *
from paquete_b import cargar_w
def filas(w,datos):
 orden=np.argsort(w.obj['ids']);v=w.obj['ids'][orden];assert (v[1:]>v[:-1]).all()
 clases={o[3]%0x400000:o for o in w.atributos}
 for d in datos:
  o=w.obj[d['indice']]
  assert w.n[o['model']]==d['path'] and o['ids']==d['id']and np.array_equal(o['matrix'],d['matrix'])and o['shape']==2 and o['reserved']==0
  if 'tipo'in d:
   cl=clases[d['id']%0x400000]
   assert cl[0].lower()==d['clase'].lower()and cl[1]==d['path'] and np.max(abs(np.array(cl[2])-o['matrix'][9:]))<.00005
  if 'especie'in d:
   r=ca.raiz(o);assert dist(r-d['raiz'])<.001 and abs(r[1]-cot(r[::2],H))<.001 and calidad(r[::2])==0
   if 'antes'in d:assert np.array_equal(o['matrix'][:9],d['antes'][:9]) and dist(r[::2]-np.array(d['raiz_anterior'])[::2])<62.1
  d['matrix']=o['matrix'].tolist()
 cambio=np.array([i['id']for i in datos if 'antes'in i])
 puntos=cKDTree(w.obj['matrix'][:,9::2])
 def por_localidad(k):
  s=Solar(k)
  # Los objetos no editados de la ventana original deben seguir coincidiendo bit a bit.
  old=s.filas[~np.isin(s.filas['ids'],cambio)]
  now=w.obj[orden[np.searchsorted(v,old['ids'])]]
  assert np.array_equal(old,now)
  objetos=w.obj[puntos.query_ball_point(s.p,219)]
  return objetos[np.isin(objetos['model'],list(ca.GR))]
 return por_localidad
def validar(out):
 ref=[p['id']for p in out]
 assert len(out)==len(set(ref))==115 and set(p['k']for p in out)==set(POB)
 assert len(set(p['tipo']for p in out))==len(TIPOS)
 for v in out:
  for k,lim in dict(margen=.40,externos=1.25,fachada=.4,arbol=.9,copa=.2,apoyo_min=.08,suelo_min=.009).items():
   assert v[k]>lim,(v['ref'],k,v[k])
  for k,lim in {'pendiente':.165,'peldaño':.16,'salto_vial':.19}.items():
   assert v[k]<lim,(v['ref'],k,v[k])
  for p in v['puertas']:
   assert p['mueble']>.04 and p['arbol']>.8 and p['vecino']>.8 and p['frente']>.41
   if p['fuera_jamba_m2']>1.e-5:
    # Comprobar que sólo interviene el propio tabique del marco. Ninguna pieza exterior participa.
    cc=prototipo(v['tipo']);hoja=next(q for q in cc.doors if q.i==p['n'])
    cerca=[(k,g)for k,g in cc.solid.items()if g.intersects(hoja.giro())]
    # La distancia al plano de la puerta cerrada no mide la invasión del hueco.
    # Proyectar el contacto en la dirección del vano. Sólo puede entrar el remate lateral.
    eje=2*(np.asarray(hoja.area.centroid.coords[0])-hoja.pivote)
    largo=dist(eje);it=sh.LineString(ruta(v['tipo']));marcos=[]
    for j,g in cerca:
     h=g.intersection(hoja.giro());t=(sh.get_coordinates(h)-hoja.pivote)@(eje/largo)
     invasion=max(0.,min(t.max(),largo-t.min()))
     assert invasion<.025 and h.distance(it)>.50,(v['ref'],p['n'],j,invasion,h.distance(it))
     marcos.append(dict(pieza=j,invasion_m=invasion,paso_m=h.distance(it)))
    p['tabique']=marcos
 assert sum(len(v['puertas'])for v in out)==351
def medir(nativo):
 root=T/nativo;w=cargar_w(nativo)
 datos=read(root/'registro.json')+read(root/'ajustes.json')
 assert MODS(datos)
 resultado=revisar(datos,filas(w,datos))
 cifras(resultado)
 validar(resultado)
 # Un objeto ajeno que tape el recorrido debe hacer fallar el control.
 falso=[dict(q)for q in resultado];falso[0]['externos']=0
 try:validar(falso)
 except AssertionError:pass
 else:raise AssertionError('obstáculo artificial no detectado')
 save(root/'accesos.json',dict(mundo=code(w.buf),terreno=code(w.h.tobytes()),casas=resultado,control_negativo=True))
if __name__=='__main__':medir(*sys.argv[1:])
