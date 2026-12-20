"""Estimación previa de las esquinas únicas del dibujado. La prueba definitiva es leer el ODOL."""
from modelo import *
from fabrica import *
def medir(i,detalle=0):
 m=construir(i)
 agrupados=collections.defaultdict(list);texturas=collections.Counter()
 for g,k,p,uv in m.faces:
  t=normal(p)
  assert len(p)==len(uv) and np.isfinite(uv).all() and abs(uv).max()<40 and len(set(tuple(x.round(6))for x in p))==len(p)
  if len(p)==4:
   assert abs((p[3]-p[0])@t)<.0002,(g,k,p)
  for a,b in zip(p,uv):agrupados[g,k,tuple(a.round(6)),tuple(b.round(5))].append(t)
 grupos=collections.Counter();vistos=set()
 for (g,k,a,b),normales in agrupados.items():
  for n in normales:
   t=tuple(unit(sum(x for x in normales if n@x>.48)).round(5)) if len(normales)>1 else tuple(n.round(5))
   item=(atlas(k),a,b,t)
   if item in vistos:continue
   vistos.add(item);grupos[g]+=1;texturas[k]+=1
 print('nivel',m.lod,'v',len(vistos),'tri',m.counts()['tris'],'faces',len(m.faces),'grupo',len(grupos),'contacto',len(m.solids),flush=True)
 if detalle:print(grupos,texturas,flush=True)
if __name__=='__main__':
 for lod in sys.argv[1:]or ['1']:medir(abs(int(lod)),int(lod)<0)
