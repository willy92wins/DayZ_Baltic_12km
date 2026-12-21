from calles_z import *
DD=Path('E:/codex-tmp/baltic-poblamiento-1712/taller/datos')
ct=read(DD/'modelos.json')
STEM={'b'+s:'houseblock_'+s[0]+'f'+s[1:]for s in ('11','12','13','14','21','22','23','24','25','26','27','28','29','2_corner','31')}
STEM.update({'w'+str(i):'house_2w0'+str(i)for i in range(1,5)})
STEM.update({'p'+str(i):'house_2b0'+str(i)for i in range(1,5)})
STEM.update({'t'+str(i):'workshop'+str(i)for i in (1,2,3,4)})
STEM.update({'v'+str(i):'house_1w0'+str(i)for i in (1,2,4,7,8,9)})
STEM.update(pub='village_pub',tienda='village_store',gar='garage_small',of='garage_office',g3='garage_row_small',cab='busstation_building',rec='repair_center',wb='house_2w03_brown',wy='house_2w04_yellow')
# Puntos de salida medidos desde la caja visual y orientados en la base original.
# Las tiendas y el taller 3 no traen entradas en Paths. Se usan las puertas de su Geometry.
EXTRA={'tienda':[(1.2,-7.08,0,-1),(-5.3,4.5,-1,0)],'t3':[(2.8,2.9,1,0),(2.8,.7,1,0),(-2.8,5.,-1,0)],
 'p1':[(-5.3,-3.6,-1,0),(7.15,1.8,1,0)],'w1':[(4.5,-5.24,0,-1),(-5.4,5.24,0,1)],
 'of':[(2.1,-7.1,0,-1),(1.1,6.6,0,1)],'p2':[(0,8.5,0,1),(0,-8.5,0,-1)]}
def extraer(n):
 d=ct[STEM[n]];f=forma(d['path'])
 assert f.sha==d['sha'] and 'W'in f.v and 'G'in f.v,n
 a,b=np.array(d['visual']);c0=(a+b)*.5;c0[1]=0
 vv=f.v['W'][f.f['W']]
 s1=np.abs(np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,1])[:,1])*.5;ys=vv[:,:,1].mean(1)
 y=np.round(ys[(ys>=-.027)&(ys<1.6)&(s1>.16)&(np.ptp(vv[:,:,1],axis=1)<.021)],2)
 sz=[(z,s1[abs(ys-z)<.013].sum()) for z in np.unique(y)]
 sup=max([s for z,s in sz],default=0.)
 piso=min([z for z,s in sz if s>=max(2.5,sup*.2)],default=.08)
 if n in ('gar','tienda','pub','w1','b11','b31','cab'):piso=dict(gar=.11,tienda=.74,pub=.53,w1=.0,b11=.21,b31=.21,cab=.16)[n]
 l=np.vstack([f.v['G'],f.v['V']])-c0
 bb=(b-a)[::2]
 pol=sh.convex_hull(sh.multipoints(l[:,::2])).simplify(.02)
 y0=vv[(abs(ys-piso)<.084)&(s1>.09)&(np.ptp(vv[:,:,1],axis=1)<.055)]-c0
 if len(y0)>0:
  pe=sh.convex_hull(sh.multipoints(y0.reshape(-1,3)[:,::2])).simplify(.04)
 else:pe=pol.buffer(-.85)
 bases=l[(l[:,1]<-.28)]
 assert len(bases)>0 or n in ('rec',),n
 base=sh.convex_hull(sh.multipoints(bases[:,::2])).simplify(.03) if len(bases)>0 else pol
 puertas=[]
 for pt in d['entradas'].values():
  x,h,z=np.asarray(pt)-c0
  if h<-.11 or h>.6:continue
  j=np.argmax(abs(np.array([x,z])/bb))
  eje=np.eye(2)[j]*np.sign([x,z][j])
  p=np.array([x,z])
  if min([norm(p-np.array(t[:2]))for t in puertas],default=999.)<1.45:continue
  puertas.append([x,z,*eje])
 if n in EXTRA:puertas=EXTRA[n]
 assert len(puertas),n
 portales=[]
 for x,z,i,j in puertas:
  p=np.array([x,z]);e=np.array([i,j]);li=sh.LineString([p-e*6.,p+e*5])
  pts=sh.get_coordinates(li.intersection(pol))
  # Asegurar la reserva hasta fuera del alero y el paso por el lado correcto, sin asumir que el origen es la puerta.
  q=p+e*max(-2.6,np.max((pts-p)@e,initial=-.01 if not len(pts)else -30.))
  if not len(pts):q=p
  portales.append([*q,i,j])
 info=dict(path=d['path'],sha=d['sha'],angulo=0.,modelo=STEM[n],c=f.c,cen=c0,bb=bb,piso=piso,
  profundidad=abs(l[:,1].min()),pol=sh.get_coordinates(pol)[:-1],salidas=portales,base=sh.get_coordinates(base)[:-1],
  pisada=sh.get_coordinates(pe)[:-1],alto=float(l[:,1].max()),icono=f.icon)
 print(n,' '.join('%.2f'%v for v in [*bb,piso,l[:,1].min()]),' / '.join(','.join('%.1f'%v for v in t[:2])+('O'if t[2]<0 else'E'if t[2]>0 else'N'if t[3]>0 else'S')for t in portales),flush=True)
 return info
if __name__=='__main__':
 dt={}
 for n in STEM:
  try:dt[n]=extraer(n)
  except Exception as x:print('ERROR',n,repr(x))
 if len(dt)==len(STEM):save(T/'datos/portales.json',dt)
