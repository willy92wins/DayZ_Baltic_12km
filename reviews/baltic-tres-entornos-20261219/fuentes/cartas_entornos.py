"""Superponer las caras de apoyo y las colisiones a las tres plantas conocidas."""
from pasos_entornos import *
def nueva(k,u,src,base):
 p=src/'native/output'/Path(u['path']).name
 assert u['sha']==sha(p)
 m=native(p.read_bytes());mat=np.array(u['matrix'])
 v,t=sitio_pisadas(k,mat,m)
 partes=fisica(k,mat,m)
 terreno=sh.union_all(sh.polygons(v[t,:2]))
 objetos=sh.union_all([a for a,*_ in partes])
 assert terreno.is_valid and objetos.is_valid and terreno.area>60 and terreno.area<250
 cx,cz,sc=[base[q]for q in ('cx','cz','sc')]
 def point(q):return '%.1f,%.1f'%((q[0]-cx)*sc+320,(cz-q[1])*sc+240)
 def forma(g):
  if g.is_empty:return ''
  if hasattr(g,'geoms'):return ''.join(map(forma,g.geoms))
  if g.geom_type=='Polygon':
   if g.area<.015:return ''
   return ''.join('M'+' '.join(map(point,r.coords))+'Z'for r in[g.exterior,*g.interiors])
  if g.geom_type not in ('LineString','LinearRing'):return ''
  return 'M'+' '.join(map(point,g.coords))
 lines=[]
 def draw(g,c,stroke,ancho,op=1,extra=''):
  d=forma(g)
  if d:lines.append(f'<path d="{d}" fill="{c}" fill-rule="evenodd" stroke="{stroke}" stroke-width="{ancho}" opacity="{op}" {extra}/>')
 marea=enplanta(k,terreno).simplify(.026)
 geo=enplanta(k,objetos).simplify(.009)
 draw(marea,'#eee8cd','#9b895d',1.25,1)
 draw(geo,'#ab5933','#643921',1.55)
 a=base['paths']
 cut=a.index('stroke="#faf5db"')
 cut=a.rindex('<path ',0,cut)
 assert cut>40 and len(lines)==2
 return dict(base,paths=a[:cut]+''.join(lines)+a[cut:],modelo=u['sha'],huella=terreno.area,muebles=len(partes))
def lanzar(root,sector,con):
 m=read(root/ALB);reg=read(root/'Baltic-Hitos.json')
 assert m['mundo']==reg['mundo']==read(sector/'pasos.json')['entrada']
 assert m['terreno']['nodos']==m['terreno']['movidos']==0
 assert m['terreno']['red']==OLD['terreno']['red'] and m['terreno']['alturas']==OLD['terreno']['alturas']
 base=read(FASE/'evidencia/cartografia.json')
 assert all(r['registro']['matrix']==u['matrix']for r,u in zip(reg['lotes'][1:],OLD['registros']))
 data={u['ref']:nueva(u['ref'],u,con,base[u['ref']])for u in reg['entornos']}
 assert set(data)==set(IDS)
 print('Plantas',[(k,round(v['huella'],2),v['muebles'])for k,v in data.items()])
 save(root/'cartografia.json',data)
if __name__=='__main__':lanzar(*(Z/d for d in sys.argv[1:]))
