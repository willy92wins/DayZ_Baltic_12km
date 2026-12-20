from via import *
from scipy.ndimage import gaussian_filter1d
def medir(c,root=None,dx=.025):
 k=c['k'];s=float(c['s']);v=lines()[k];u0=float(v['width'][c['i']])
 offsets=np.array([-u0+.04,-2.36,-1.55,-.81,0,.81,1.55,2.36,u0-.04])
 offsets=np.unique(np.clip(offsets,-u0+.04,u0-.04));ns=int(24/dx);d=np.arange(-ns,ns+1)*dx
 Q=grid(k,s+d,offsets)
 surfaces_,ids=surfaces(Q,root)
 (rd,rg,viz),(td,tg,vizt)=surfaces_
 plane=calc(rd,Q)
 assert plane.min()>-50,(k,plane.min(),np.argwhere(plane<0)[:5])
 T=alturas(Q[:,:,0],Q[:,:,1]);body=calc(rg,Q);trk=calc(td,Q);solid=calc(tg,Q)
 front=calc(viz,Q);metal=calc(vizt,Q)
 def gap(z):return round(float(np.min(plane-z)*1e3),3)
 def rng(z):return [round(float(f(z)),3)for f in (np.min,np.max)]
 scope=(abs(d)<4);central=abs(offsets)<=min(u0,2.5)
 rd0=plane[:,central]
 def lin(y):return gaussian_filter1d(y,.38/dx,axis=0,mode='nearest')
 def summary(r):
  grade=np.diff(r,axis=0)/dx
  shear=np.abs(np.diff(grade,axis=0))
  diff=lin(r)
  bend=np.abs(np.diff(diff,n=2,axis=0))/dx**2
  idl=d[1:-1]
  def peak(x,e):
   m=(abs(idl)<e);a,b=np.unravel_index(x[m].argmax(),x[m].shape)
   return [round(float(x[m][a,b]),5),round(float(idl[m][a]),3),round(float(offsets[central][b]),3)]
  return dict(slope_pct=rng(grade*100),slope_change_pct=peak(shear*100,23.),abrupt_mm=peak(shear*dx*1000,23.),curvature_km=peak(bend*1000,23.),zone_km=peak(bend*1000,4))
 mat=np.maximum.reduce([T,body,trk,solid,plane])
 r=dict(key=k,rail=c['train'],width=u0,s=s,dx=dx,samples=Q.shape[0]*Q.shape[1],models=ids,road_g=gap(body),rail_rd=gap(trk),rail_g=gap(solid),terrain=gap(T),road_visible=rng(1000*(front-plane)[scope]),rail_visible=rng(1000*(metal-plane)[metal>=0]),drive=summary(mat[:,central]),road=summary(rd0),width_samples=offsets.tolist())
 print(k,c['train'],r['road_g'],r['rail_rd'],r['rail_g'],r['terrain'],r['road_visible'],r['rail_visible'],r['drive']['slope_change_pct'],r['drive']['curvature_km'],r['drive']['zone_km'],flush=True)
 assert sum((trk>0).flat)>50 and (solid>0).sum()>50
 return r
def all_(tag,root=None,delta=.025):
 rows=[medir(c,root,delta)for c in sales]
 save(D/('rodadura-'+tag+'.json'),dict(rows=rows,wrp=A['mundo'],samples=sum(t['samples']for t in rows)))
if __name__=='__main__':all_(sys.argv[1],Path(sys.argv[2])if len(sys.argv)>2 else None)
