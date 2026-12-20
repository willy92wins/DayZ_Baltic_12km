from superficie import *
import shapely as sh
def section(t,y):
 a=t;b=np.roll(t,-1,axis=1)
 mask=((a[:,:,1]<=y)&(b[:,:,1]>y))|((a[:,:,1]>y)&(b[:,:,1]<=y))
 if not mask.any():return sh.GeometryCollection([])
 c,d=a[mask],b[mask]
 p=c+(d-c)*((y-c[:,1])/(d[:,1]-c[:,1]))[:,None]
 return sh.convex_hull(sh.multipoints(p[:,::2]))
def cerca():
 f=next(a['frames'][0] for a in read(O/'Baltic-Recorrido-Fotos/indice.json')['items'] if a['id']=='COMUNA')
 x,y,z=f['target']
 search=np.hypot(tab['matrix'][:,9]-x,tab['matrix'][:,11]-z)
 roads=[];objs=[];tiles=[]
 for a in tab[search<90]:
  n=names[a['model']];i=int(a['ids'])
  if 'pavement/commune' not in n:continue
  o=odol(i)
  if not o.lods[0].faces:continue
  shape=triangles(i,o.lods[0],lambda q:'concrete' in q)
  if len(shape)==0:continue
  r=sh.union_all(sh.polygons(shape[:,:,::2])[sh.area(sh.polygons(shape[:,:,::2]))>1e-8],grid_size=.00005)
  if sh.distance(sh.Point(x,z),r)>26:continue
  objs.append(i);roads.append(r);tiles.append(shape)
 assert roads
 surface=sh.union_all(roads,grid_size=.00005)
 t=np.vstack(tiles);near=np.min(np.hypot(t[:,:,0]-x,t[:,:,2]-z),axis=1)<13
 print('Soportes hormigón cercano',objs,round(sh.area(surface),1),t[near,:,1].min(),t[near,:,1].max())
 rows=[]
 forward=(np.array(f['target'])-np.array(f['feet']))[::2];forward=forward/np.linalg.norm(forward)
 for a in tab[search<21]:
  i=int(a['ids']);n=names[a['model']]
  if '/tree/t_' not in n:continue
  p=pose(i)[3][::2]
  depth=(p-np.array(f['feet'])[::2])@forward
  if depth<1.:continue
  screen=800+844*(p-np.array(f['feet'])[::2])@np.array([forward[1],-forward[0]])/depth
  if screen<-45 or screen>1645:continue
  ax=sh.distance(sh.Point(p),surface)
  row=dict(id=i,x_estimado=int(round(screen)),distancia_eje_m=round(ax,3),modelo=n)
  if ax<5:
   o=odol(i)
   lod=next((l for r,l in zip(o.resolutions,o.lods)if 9e12<=r<=1.1e13 and l.faces),None)
   if lod:
    t0=triangles(i,lod,lambda q:True)
    h=np.linspace(t[near,:,1].min(),t[near,:,1].max()+1.3,18)
    hits=[(float(level),section(t0,level))for level in h]
    vals=[sh.distance(r,surface)for level,r in hits if not sh.is_empty(r)]
    if vals:row.update(distancia_geometria_m=round(min(vals),3),cortes=len(vals))
  rows.append(row)
 rows.sort(key=lambda r:r['x_estimado'])
 for r in rows:print(r['id'],r['x_estimado'],r['distancia_eje_m'],r.get('distancia_geometria_m'))
 save(D/'comuna.json',dict(mundo=A['mundo'],foto=f['sha'],modelos=objs,alturas=[float(t[near,:,1].min()),float(t[near,:,1].max()+1.3)],arboles=rows))
if __name__=='__main__':cerca()
