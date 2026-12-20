from bordesP5 import *
from pieN import reduce
from editaN import marcoN
outp=D/'P25f'
def variables(k):
 d=zona(k)
 m=-.10 if k=='arriba'else .16
 t=cubre(k,d,banda(k,d,m))
 b,delta=reduce(t,.009 if k=='arriba'else .0042,.71 if k=='arriba'else .31)
 print(k,'reducción',len(t),len(b),round(delta,5))
 califica(k,d,b)
 x,z,l=spots[k];st=d['step']
 loc=(12215.59,8170.09)if k=='arriba'else (12163.21,8140.73)
 buf=raster(b,x,z,st,len(d['x']))
 edge=np.hypot(d['x']-loc[0],d['z']-loc[1])<(4.48 if k=='arriba'else 1.8)
 G=d['h'];W=d['w'];H=np.maximum(G,buf)
 report=dict(lugar=loc,antes=len(t),triangulos=len(b),delta_m=delta)
 assert not any((edge&(H>G+.001)&m).any() for m in belts(d).values())
 if k=='abajo':
  assert b[:,:,0].min()>12159 and b[:,:,0].max()<12165 and b[:,:,2].min()>8139. and b[:,:,2].max()<8145
 for c,g in [('w','h'),('u','j')]:
  wet=d[c]>d[g]+.008;now=d[c]>np.maximum(buf,d[g])+.008
  p=lambda v,j:peaks(d,v,loc,3.8 if k=='arriba'else 1.8,j)[0][0][2]
  print(c,'giros',[[j,p(wet,j),p(now,j)]for j in (.36,.68,1.08,1.78)])
  assert len(moderno.sizes(wet,st))==len(moderno.sizes(now,st))==1
  w1=ndi.distance_transform_edt(now)*st
  r1=ndi.label(w1>.65)[0]
  if k=='abajo':q=[[12162.0,8138.15],[12166.,8142.]]
  else:q=[[12210.,8166.],[12218.,8172.]]
  v=[int(r1[np.unravel_index(np.argmin(np.hypot(d['x']-i,d['z']-j)),now.shape)])for i,j in q]
  print('pasos',v,'tamaño',np.bincount(r1.ravel())[1:].tolist()[:4])
  assert len(set(v))==1 and v[0]>0
  report[c]=dict(giros=[[j,p(wet,j),p(now,j)]for j in (.36,.68,1.08,1.78)],reduccion_m2=float((wet^now).sum()*st**2))
 return b,report
if __name__=='__main__':
 fijar();outp.mkdir(exist_ok=True)
 for k,i in [('arriba',16828843),('abajo',16828856)]:
  b,r=variables(k)
  from cajaP import libre
  r['anchos']=libre(k,b,.022)
  uv1('GIRO',b[:,:,::2].reshape(-1,2))
  f=outp/f'{i}.npy'
  if not f.exists():
   with f.open('xb') as fh:np.save(fh,b)
  else:assert np.array_equal(np.load(f),b)
  save(f.with_suffix('.json'),r)
