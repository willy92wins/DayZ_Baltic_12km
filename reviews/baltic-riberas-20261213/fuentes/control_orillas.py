from comprobar import *
sites=[1,2,27,5,17,20,43,44,53,82,101,103]
def validacion(g):
 c,v=compiled()
 oldc,oldv=Visual('contacto'),Visual('vista')
 detalles={}
 for i in sites:
  x,z,r=locations[i];r+=17; lim=x,z,r
  wc=c.local('laminas',*lim);wv=v.local('laminas',*lim);b=v.local('lechos',*lim)
  rows=minimums(wc,wv,b,*lim)
  rr=near(roots,*lim)[:,::2]
  ga=suelo(g0,*rr.T);gb=suelo(g,*rr.T)
  antes=np.maximum(*[lamina(db.local('laminas',*lim),rr) for db in (oldc,oldv)])
  ahora=np.maximum(lamina(wc,rr),lamina(wv,rr))
  newly=gb-ahora<np.minimum(.07,ga-antes)-.0001
  region={}
  for xy,cap,kind in rows:
   loss=suelo(g0,*xy.T)-suelo(g,*xy.T)-cap
   region.setdefault(kind,[]).append(float(np.max(loss)))
  exposed=[]
  for t,db in [(wc,oldc),(wv,oldv)]:
   old=db.local('laminas',*lim)
   box=sh.box(x-r+4,z-r+4,x+r-4,z+r-4)
   components0=components(area(flat(t)))
   shells=[q for poly in components0 for q in [poly.exterior]+[inner for inner in poly.interiors if Polygon(inner).area>1e-8]]
   q=samples(sh.MultiLineString(shells).intersection(box),.08)
   y=heights(t,q);cap=heights(b,q)
   new=y-np.maximum(suelo(g,*q.T),cap)
   pre=heights(old,q)-np.maximum(suelo(g0,*q.T),cap)
   new=np.minimum(new,new-pre)
   sel=np.flatnonzero(new>.002)
   exposed.append(int(len(sel)))
   if len(sel):print('borde nuevo',i,len(sel),np.round(q[new.argmax()],2),round(new.max(),3),np.round(q[sel].min(0),3),np.round(q[sel].max(0),3))
  print(i,'raiz',newly.sum(),'limites',[(k,np.round(v,4).tolist())for k,v in region.items()])
  detalles[str(i)]=dict(raices=int(newly.sum()),diferencias=region,bordes=exposed)
 return detalles
def perfiles(g):
 oldc=Visual('contacto')
 c,v=compiled()
 results=[]
 for p in pts:
  mid=aix[p['ix']];line=mid[:2]+np.linspace(-15,15,121)[:,None]*mid[4:6];win=(*mid[:2],25)
  gravel=lamina(c.local('lechos',*win),line)
  water=[]
  for db,grid in ((oldc,g0),(c,g),(v,g)):
   d=np.maximum(.75,lamina(db.local('laminas',*win),line))-np.maximum(suelo(grid,*line.T),gravel)
   water.append(bool(np.max(d)>0))
  results.append(dict(n=p['n'],x=p['x'],z=p['z'],cauce=p['cauce'],nombre=p['nombre'],s=p['s'],antes=water[0],contacto=water[1],visible=water[2]))
 print('transectos',Counter((r['antes'],r['contacto'],r['visible']) for r in results))
 save(U/'perfiles116.json',results)
if __name__=='__main__':
 g=np.load(U/'alturas_finales.npy')
 perfiles(g)
 save(U/'bordes.json',validacion(g))
