"""Cruzar los ejes conservados de oficios, mercado y viviendas con las huellas leídas del mundo compilado."""
from control_n import *
import conservar_b
def comprobar(zona):
 r=T/zona
 w=cargar_w(zona);m=read(r/'wrp.json')
 assert m['wrp']==code(w.buf)
 areas=[];ids=[]
 for d in read(r/'registro.json')+read(r/'ajustes.json'):
  b=w.obj[d['indice']]
  assert w.n[b['model']]==d['path']and b['ids']==d['id']and np.array_equal(b['matrix'],d['matrix'])
  if 'raiz'in d:
   j=N.index(d['path']);s=ca.GR[j];p=np.array(d['raiz'])[::2]
   g=sh.Point(p).buffer(max(s['radio'],s['radioV']*.85)*norm(np.asarray(d['matrix'][:3]))+.02)
  else:g=exterior(d)
  areas.append(g);ids.append(d['id'])
 t=sh.STRtree(areas);salida=[]
 tramos=list(conservar_b.rutas())+[('casa',str(d['id']),sh.LineString(d['acceso']))for d in CARGA if 'tipo'in d]
 p=ANT/'registro_ciudades.json';assert sha(p)==M['indices'][p.name]
 base=read(p)
 for d in base:
  for j,ac in enumerate(d.get('accesos',[])):
   tramos.append(('ciudad',d['ref']+'-'+str(j),sh.LineString(ac['p'])))
 # Verificar también los dos accesos reservados para cada uno de los tres edificios en curso.
 with zipfile.ZipFile(ANT/M['archivo_edicion'])as f:
  idx=json.loads(f.read('sha256.json'));n='ciudades/urbanizacion.json'
  buf=f.read(n);assert code(buf)==idx[n]
  for k,v in json.loads(buf).items():
   assert len(v['pasos'])==2
   for j,b in enumerate(v['pasos']):tramos.append(('reserva',k+str(j),sh.LineString(b['p'])))
 for a,n,g in tramos:
  i=t.nearest(g);distancia=t.geometries[i].distance(g)
  salida.append(dict(grupo=a,ref=n,distancia=round(distancia,3),id=ids[i]))
 recuento=collections.Counter(o['grupo']for o in salida)
 print(recuento,sorted(salida,key=lambda r:r['distancia'])[:6],flush=True)
 assert recuento==dict(oficio=27,mercado=27,piloto=2,casa=115,ciudad=122,reserva=6)
 assert min(x['distancia']for x in salida)>.78
 save(r/'continuidad.json',dict(mundo=m['wrp'],anteriores=salida,recuento=recuento))
if __name__=='__main__':comprobar(sys.argv[1])
