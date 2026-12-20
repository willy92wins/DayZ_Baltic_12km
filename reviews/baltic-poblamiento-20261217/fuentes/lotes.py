from replantar import *
from calzada import CARPETA
from catalogo import caras as indices_malla
def viales(root):
 reg=read(root/'registro.json')
 out=[]
 for c in reg.values():
  if c['uso']!='rodadura':continue
  p=TALLER/CARPETA/'native/output'/c['nombre']
  assert sha(p)==c['sha']
  m=od.ODOL.from_bytes(p.read_bytes(),strict=True);l=m.lods[0]
  puntos=xz(vertices(l,matriz(c['matrix'][9:])))
  tri=sh.polygons(puntos[np.array(list(indices_malla(l)))])
  out.append(sh.union_all(tri))
 return sh.union_all(out)
def muestreo(cuerpo):
 u,v,X,Z=cuerpo.bounds
 ix=np.arange(math.floor(u/6),math.ceil(X/6)+1)*6
 iz=np.arange(math.floor(v/6),math.ceil(Z/6)+1)*6
 # Extremos exactos de una función afín a trozos recortada con el polígono.
 segmentos=[]
 for x,z in itertools.product(ix[:-1],iz[:-1]):
  segmentos.extend([[(x,z),(x+6,z)],[(x,z),(x,z+6)],[(x,z+6),(x+6,z)]])
 segmentos.extend([[(ix[0],iz[-1]),(ix[-1],iz[-1])],[(ix[-1],iz[0]),(ix[-1],iz[-1])]])
 datos=sh.get_coordinates(sh.intersection(cuerpo,sh.multilinestrings(np.array(segmentos))))
 return np.vstack([datos,sh.get_coordinates(cuerpo)])
def medidas(caja):
 h,g=firme();a=traer()
 suelos=viales(TALLER/caja)
 for q in a:
  if not q.futuro:continue
  via=suelos.intersection(q.huella)
  y=coords(h,muestreo(q.huella))
  verts,co,ix,es,sc,rad=finales(q.zona)
  dd=sh.distance(sh.points(xz(co)),q.huella)
  print(q.ref,'asolado',via.area,via.bounds,'cotas m',round(min(y),4),round(max(y),4),'distancias al tronco',round(min(dd-rad[:,2]),2),'y copa',round(min(dd-rad[:,0]),2),flush=True)
if __name__=='__main__':medidas(sys.argv[1])
