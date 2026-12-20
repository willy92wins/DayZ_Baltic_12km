from firme import *
import firme as firme0
from suavizarO import variant
import via as cv
from scipy.ndimage import gaussian_filter1d
def alt(k,n,step=1):
 arr=[]
 v=lines()[k]
 for row in sector(k)[2]:
  # Las filas del modelo compilado llevan alineación y ancho de hombros originales.
  sample=np.linspace(v['s'][row['a']],v['s'][row['b']],int(2*(row['b']-row['a'])/step)+1)
  c,r=reads(k,sample);bd=np.interp(sample,v['s'],v['width'])+[.88,.8,.68][v['cat']]
  grid0=c[:,None]+(r*bd[:,None])[:,None]*np.linspace(-1,1,n+1)[None,:,None]-.022*UP
  t=np.stack([grid0[:-1,:-1],grid0[:-1,1:],grid0[1:,:-1],grid0[1:,1:]],axis=2).reshape(-1,4,3)
  arr.extend([t[:,[0,1,2]],t[:,[1,3,2]]])
 return np.vstack(arr)
def sweep(k):
 v=lines()[k];cs=[r['s']for r in sales if r['k']==k];ds=.025
 along=np.arange(min(cs)-41,max(cs)+41,ds)
 off=np.ravel(np.array([-1.48,0,1.48])[:,None]+[-.79,.79])
 Q=cv.grid(k,along,off)
 old=cv.surfaces(Q,None)[0][0][1]
 road=cv.surfaces(Q,D/'K2/native/output')[0][0][1]
 info=[]
 alts=[('K',road)]
 for ym,st in [(.00195,2.1),(.00186,2.1),(.00177,2.1),(.00186,1.6)]:
  if st==2.1:choice=variant(k,ym,.00031,1.,st,.004)
  else:choice=variant(k,ym,.00024,1.,st,.004)
  firme0.optimize=lambda k:choice;curves.cache_clear()
  for spacing in [1.,.5]:
   alts.append((str(int(ym*1.e5))+'_'+str(st)+'_'+str(spacing),alt(k,4,spacing)))
 for name,t in alts:
  trace=calc(t,Q)
  assert trace.min()>1
  pitch=2.927;tyres=.162
  # Suavizar sobre la huella y interpolar en la posición de cada eje, sin afirmar un modelo dinámico del vehículo.
  filt=gaussian_filter1d(trace,(tyres*.5)/ds,axis=0)
  dt=int(round(pitch/ds*.5))
  ax=filt.reshape(-1,3,2)
  roll=(ax[:,:,1]-ax[:,:,0])/1.58;ax=ax.mean(2)
  r=(roll[2*dt:]+roll[:-2*dt])*.5
  p=(ax[2*dt:]-ax[:-2*dt])/pitch
  a=(ax[2*dt:]+ax[:-2*dt])*.5
  s=along[dt:-dt]
  sm=lambda q:gaussian_filter1d(q,.25/ds,axis=0)
  acc=np.gradient(np.gradient(sm(a),ds,axis=0),ds,axis=0)*14.4**2
  rs=np.degrees(np.gradient(sm(r),ds,axis=0))*14.4
  ps=np.degrees(np.gradient(sm(p),ds,axis=0))*14.4
  bend=abs(a-sm(a))
  peak=abs(np.diff(trace,n=2,axis=0)/ds)
  for centre in cs:
   vals=[]
   for width in [4,15,22,32]:
    m=abs(s-centre)<width
    vals.append([round(float(np.max(abs(h[m]))),3)for h in (acc,rs,ps)]+[round(float(np.max(peak[abs(along[1:-1]-centre)<width])*100),3)])
   info.append(dict(via=k,s=centre,modelo=name,medidas=vals))
   if centre>250:print(name,round(centre),vals[0],vals[1],vals[3],flush=True)
 return info
if __name__=='__main__':
 for k in sys.argv[1:]:save(D/('escenariosC-'+k+'.json'),sweep(k))
