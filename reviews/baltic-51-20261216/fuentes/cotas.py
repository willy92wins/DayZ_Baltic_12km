from linderos import *
from via import calc
from trias import points
@lru_cache(None)
def sin_capa(i):
 t=prim(i)
 if i in (16824012,16817669):
  return (t[0],triangles(i,odol(i).lods[0],lambda k:'normalmap1' in k), *t[2:])
 return t
def caso(k,i):
 x,z,r,s,b,m=tramos[k]
 d=region(k,.071,7.);n=len(d['x'])
 d1=region(k,.071,7.,sin_capa)
 a=d['w'];g=d1['w'];f=d['u'];h=d['h']
 xz=np.stack([d['x'],d['z']],axis=-1);sel=(a>h+.008)&(a>g+.002)
 print(k,int(sel.sum()),xz[sel].min(0),xz[sel].max(0),Counter(d1['owner'][1][sel]))
 for key,mask in [('desnivel',sel&(g>0)),('sin apoyo',sel&(f<0)),('seco',sel&(g<h+.008)),('fisico',sel&(f>0))]:
  print(key,round(float(mask.sum()*.071**2),3),np.quantile((a-g)[mask],[0,.5,1.]).round(3) if mask.any()else None,(xz[mask].mean(0)).round(2)if mask.any()else '',np.quantile((g-f)[mask],[0,.5,1.]).round(3) if mask.any()else None)
 print('componentes',[(ndi.label(np.asarray((t>h+.008),int))[1])for t in (a,g)])
 if k=='T102':
  q=np.abs(d['x']-11296.6)<.036
  for ix in np.argwhere(q&(d['z']>=6587.9)&(d['z']<=6589.81))[::3]:print(*[round(float(u[tuple(ix)]),3) for u in [d['z'],a,g,f,h]])
if __name__=='__main__':caso('T102',16824012);caso('ZHEL',16817669)
