from pulir import *
def sitio():
 g=relieve('Z1')
 _,h,water=zWest()
 d=[add(db,h,16817686,water)for db in dbs]
 p=roundbank(g,d,'Z1',spots2['Z1'][0])
 # Fade the landing on existing dry soil rather than depositing a square shelf.
 v=p.reshape(-1,3)
 surf=suelo(g,*v[:,::2].T)
 s=np.clip((surf-2.67)/.135,0,1)
 v[:,1]=v[:,1]*(1-s)+np.minimum(v[:,1],surf-.052)*s
 keep=(p[:,:,1]>surf.reshape(-1,3)+.0001).any(1)
 p=p[keep]
 return g,np.concatenate([h,p]),water
def finalgrid():
 g=suGeo();u=sitio()[0]
 g[u!=grid]=u[u!=grid]
 return g
def validation():
 db,ad,report=dbcompiled(P/'finales')
 g=np.load(P/'alturas_finales.npy')
 progress={}
 for k in ('SU','Z1'):
  measures,w=gapsAll(k,g,db)
  progress[k]=dict(details=measures,ancho={str(d):wetcheck(k,w,d)for d in [0,.15,.23,.3,.5,.6,.75,1.]})
  print('firme/mojado',k,progress[k]['ancho'])
 rate=fit(g,db,ad,P/'finales')
 print('trayecto')
 margin=passable(db,g)
 # Measure the actual rock tops rather than excluding even submerged projections.
 i=16832978;tr=tri(obj(i).lods[5],pose(i))
 n=481;x,z,r=8426,7564,5.25;step=2*r/(n-1)
 xx,zz=np.meshgrid(x+np.linspace(-r,r,n),z-np.linspace(-r,r,n));base=suelo(g,xx,zz)
 bottom=raster(tr,x,z,step,n)
 fields=[]
 for d in db:
  w,b=d.local('laminas',x,z,r),d.local('lechos',x,z,r)
  fields.append(raster(w,x,z,step,n)-np.maximum.reduce([base,bottom,raster(b,x,z,step,n)]))
 wetdepth=np.minimum(*fields)
 stone=[]
 for level in (.04,.10):
  dt=nd.distance_transform_edt(wetdepth>level)*step
  lbl=nd.label(dt>.07)[0]
  ok=bool((set(lbl[xx<8421.4])&set(lbl[xx>8430.2]))-{0})
  stone.append([level,.07,ok])
 print('paso rocas',stone)
 save(P/'pasos.json',dict(progreso=progress,apoyos=rate,controles=report,profundidades=margin,rocas=stone))
if __name__=='__main__':validation()
