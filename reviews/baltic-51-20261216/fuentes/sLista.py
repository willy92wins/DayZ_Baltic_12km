from sFondo import *
from sPiezas import matsR
tags={
'TI':[(11276.27,6561.72),(11284.62,6565.45),(11273.88,6545.62),(11268.15,6546.16),(11285.43,6562.43),(11277.09,6558.04),(11287.48,6564.69)],
'TC':[(11298.23,6581.69),(11295.64,6586.04),(11287.79,6580.2),(11303.77,6585.98)],
'ORE3':[(7850.84,6700.88),(7854.66,6704.13),(7832.85,6692.39),(7832.72,6698.74),(7827.04,6692.63),(7838.,6694.87),(7852.07,6703.98),(7839.82,6698.56)],
'ORE4':[(9152.27,6404.44),(9144.73,6395.15)],
'TO':[(10103.90,8471.17),(10099.59,8470.13),(10109.39,8485.62)],
'SABA':[(5976.75,4485.9)],
'ZT':[(1406.48,1119.78),(1413.97,1123.93),(1417.79,1138.11),(1409.7,1123.1),(1405.82,1123.65)],
'ZP':[(1431.3,1152.16),(1425.73,1142.20),(1428.44,1139.57),(1430.59,1155.60)],
'VC':[(5120.34,5829.73),(5112.87,5825.25)],
'MGAS':[(11101.49,8716.75)],
'ORER':[(7500.79,6635.06),(7503.69,6644.37)],
'MGC':[(11133.04,8727.01),(11136.27,8729.85),(11135.86,8727.32),(11128.66,8722.01)],
'LYC':[(3154.54,4123.50),(3160.56,4135.56),(3157.54,4132.43),(3145.57,4120.66),(3142.56,4122.1)]}
lista={f'{name}_{i}':t for name,a in tags.items()for i,t in enumerate(a)}
def datos(caso,st=.053,half=6.9,fn=prev):
 x,z=lista[caso]
 n=int(half/st)*2+1
 d=scene(x,z,n*st,n,fn,vec(x,z,half+1.))
 X,Z,G,J,W,U=[d[q]for q in ('x','z','h','j','w','u')]
 wet=W>G+.008;real=U>J+.008
 near=edt(~wet,return_distances=False,return_indices=True)
 n2=edt(~real,return_distances=False,return_indices=True)
 lv=ga(W[tuple(near)],.081/st)
 lf=ga(U[tuple(n2)],.081/st)
 inn=edt(wet)*st;out=edt(~wet)*st
 true=edt(real)*st
 sd=inn-out-np.where(wet,1,-1)*st*.5
 h=ga(sd,.141/st)
 rm=np.hypot(X-x,Z-z)
 guard=defend(x,z,half)
 protect=np.full_like(X,12.)
 if not guard.is_empty:
  sh.prepare(guard)
  m0=sh.intersects_xy(guard.buffer(.035),X,Z)
  if m0.any():protect=edt(~m0)*st
 d.update(centro=[x,z],wet=wet,real=real,lv=lv,lf=lf,inw=inn,out=out,phys=true,sd=h,dist=rm,protected=protect,guard=guard)
 return d
def describir(n):
 d=datos(n,.079)
 i=len(d['x'])//2
 a=puesto(d)
 q=d['dist']<3.65
 near=np.unique(d['owner'][1][q&d['wet']])
 patch=np.unique(d['owner'][0][q&~d['wet']&(d['h']>d['t']+.001)])
 earth=(d['h']>d['t']+.001)[i,i]
 a.update(x=d['centro'][0],z=d['centro'][1],agua=near.tolist(),bancos=patch.tolist(),grava=bool(earth))
 print(n,round(a['angulo'][0]),round(a['fisica'][0]),round(a['tipo'],1),round(a['libre'],2),str(a['agua'])[:36],str(a['bancos'])[:26],flush=True)
 return a
if __name__=='__main__':
 cambiar(bajo)
 a={n:describir(n)for n in sys.argv[1:]or lista}
 if len(sys.argv)==1:save(S/'sitios.json',a)
