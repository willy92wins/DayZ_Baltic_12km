"""Lectura independiente de la ocupación final sobre la proyección de las caras Geometry del ODOL."""
from paquete16 import *
from trazas16 import *
class Evaluar:
 def __init__(self,nativo):
  self.root=T/nativo;self.esc=read(self.root/'seleccion.json')
  self.p=T/self.esc['piezas']/'native/output'
  self.w=cargar_w(nativo);nuevos=read(self.root/'registro.json')
  self.filas={}
  for o in nuevos+read(self.root/'ajustes.json'):
   r=self.w.obj[o['indice']];assert r['ids']==o['id'] and self.w.n[r['model']]==o['path']and np.array_equal(o['matrix'],r['matrix'])
   self.filas[int(r['ids'])]=r
 def cargar(self,i):
  self.l=l=lugar(i);site=self.esc['lugares'][i-1]
  assert site['numero']==i
  self.geos={};self.plantas={};self.visual={};self.titulares=set(l.ids)
  nuevos=[site['id']]+site['plantas']
  for row in [*l.area,*[self.filas[j]for j in nuevos]]:
   uid=int(row['ids']);row=self.filas.get(uid,row)
   path=self.w.n[row['model']]
   if row['model']in ca.GR:
    pos=l.l(ca.raiz(row)[::2]);gr=ca.GR[row['model']];r=gr['radio']*float(np.linalg.norm(row['matrix'][:3]))
    if max(abs(pos))<30:self.plantas[uid]=(pos,r)
    continue
   if uid not in l.fijas and uid!=site['id']:continue
   if uid==site['id']:
    assert path==site['modelo']
    f=Forma(path,(self.p/Path(path).name).read_bytes())
    assert f.sha==next(t['sha'] for t in self.esc['nuevos']if t['id']==uid)
   else:f=forma(path)
   def tris(t):
    v=f.mundo(row['matrix'],t);v[:,::2]=l.l(v[:,::2]);v[:,1]-=l.xyz[1]
    return v[f.f[t]]
   if uid==site['id']or uid in l.ids:self.visual[uid]=tris('V')
   if 'G'not in f.v:continue
   geo=tris('G')
   z=geo[:,:,1]-l.h(geo[:,:,[0,2]])
   p=geo[(z.min(1)<1.819)&(z.max(1)>.186)]
   if len(p):
    u=sh.convex_hull(sh.multipoints(p[:,:,[0,2]]))
    self.geos[uid]=sh.union_all(u,grid_size=.0003)
  self.nuevo=site['id']
 def distancia(self,g):
  geo=min((g.distance(h),uid)for uid,h in self.geos.items()if not h.is_empty)
  veg=min((g.distance(sh.Point(a))-r,uid)for uid,(a,r)in self.plantas.items())
  return geo,veg
 def paso(self,j):
  l=self.l;a=muestras(l.i,j,.068)[0];g=sh.LineString(a)
  h=l.h(a)
  dx=np.linalg.norm(np.diff(a,axis=0),axis=1);slope=abs(np.diff(h)/dx)
  ge,ve=self.distancia(g)
  return dict(id=j+1,eje=a[::6].round(3),fin=a[-1].round(3),largo_m=round(g.length,2),cota_min_m=round(float(h.min()+l.xyz[1]),3),pendiente_por_ciento=round(float(slope.max())*100,2),pendiente_p95=round(float(np.percentile(slope,95))*100,2),radio_m=round(float(ge[0]),4),geometria=ge[1],vegetacion_m=round(float(ve[0]),4),planta=ve[1],distancia_nuevo_m=round(float(g.distance(self.geos[self.nuevo])),4))
def revisar(nativo):
 proc=Evaluar(nativo);res=[];pend=[]
 for i,ls in PASOS.items():
  proc.cargar(i);t=[proc.paso(j)for j in range(len(ls))]
  for r in t:
   if min(r['radio_m'],r['vegetacion_m'])<.375:pend.append((i,r['id'],r['radio_m'],r['geometria'],r['vegetacion_m'],r['planta']))
  r=dict(indice=i,nombre=proc.l.d['nombre'],seccion=proc.l.d['localidad'],pasos=t)
  res.append(r)
  print(i,[(v['largo_m'],v['radio_m'],v['vegetacion_m'],v['pendiente_por_ciento'])for v in t],flush=True)
 print('Revisar',pend)
 assert not pend,pend
 save(proc.root/'accesos.json',dict(mundo=code(proc.w.buf),puntos=res,huellas=sum(len(t['pasos'])for t in res),metros=sum(v['largo_m']for t in res for v in t['pasos']),alcance='Cilindro horizontal de 0,75 m de diámetro frente a geometría proyectada y plantas catalogadas. Comprobación geométrica, sin simular la marcha.'))
if __name__=='__main__':revisar(sys.argv[1])
