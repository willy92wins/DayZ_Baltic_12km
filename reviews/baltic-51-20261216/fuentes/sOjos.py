from sOrillasODOL import *
from sitios import anchor
from arco_firme import eval2
targets={
 'LECHO25':[(12204.,8160.),(12201.4,8158.9),(12206.6,8159.9)],
 'KR':[(5879.71,1235.64),(5876.85,1238.5),(5882.12,1233.69)],
 'TC':[(11298.23,6581.69),(11295.64,6586.04),(11295.,6582.77)],
 'MGC':[(11133.06,8727.15),(11130.82,8729.18),(11134.2,8724.85)],
 'LYC':[(3145.7,4120.5),(3149.52,4122.2),(3144.15,4118.6)],
 'LYM':[(3157.,4132.5),(3156.26,4129.6),(3159.85,4135.6)],
 'LYH':[(3167.38,4145.82),(3163.63,4144.09),(3170.97,4146.95)],
 'TN':[(11279.,6562.7),(11276.2,6561.72),(11283.59,6564.56)],
 'ZS':[(1409.,1122.3),(1409.85,1125.7),(1406.67,1119.6)],
 'OD2':[(9144.82,6395.33),(9147.55,6397.52)],
 'SB':[(5976.36,4485.98),(5973.28,4486.)],
 'OA':[(7510.2,6655.9),(7508.6,6654.8)]}
orient2={'LYM':['LY3','Meandro central de la Lyuta','Centro'],'LYH':['LY3','Salida al norte de la Lyuta','Salida'],'TN':['T101','Entrada al remanso del Tigoda','Remanso'],'ZS':['ZPUNTA','Brazo inferior del Zhelcha','Brazo bajo'],'OD2':['ORE4','Ángulo interior de la confluencia','Interior'],'SB':['SABA','Borde de la poza del Saba','Poza']}
prior={v['id']:v for v in read(D/'rutaR.json')}
def marco(k,v):
 points=np.array(v)
 center=points.mean(0)
 x,z=center
 d=scene(x,z,45.,620,orilla,otrosS(x,z,23.))
 h=d['h'];w=d['w'];top=np.maximum(h,w);st=d['step']
 wet=w>h+.008
 shore=edt(~wet)*st
 interp=lambda t,u:eval2(d,t,u[...,0],u[...,1])
 u=np.arange(149)*2*np.pi/149.
 rad=np.linspace(4.4,15.28,23)
 cs=(center+np.stack([np.cos(u),np.sin(u)],1)[:,None,:]*rad[None,:,None]).reshape(-1,2)
 heights=interp(d['t'],cs)
 sl=interp(np.hypot(*np.gradient(h,st)),cs)
 obs=interp(top,cs)-heights;dry=interp(shore,cs)
 extra=interp(np.maximum(d['r'],d['u']),cs)-heights
 choose=(sl<.46)&(obs<.012)&(extra<.012)&(dry>.747)&(interp(np.hypot(*np.gradient(d['t'],st)),cs)<.405)
 choose&=interp(ndi.maximum_filter(np.maximum(top,d['j'])-d['t'],size=7),cs)<.008
 if k=='LECHO25':choose&=cs[:,1]>8166.
 assert np.sum(choose)>8,k
 cs,heights,sl,dry=cs[choose],heights[choose],sl[choose],dry[choose]
 eye=heights+1.655
 sub,tree=activos()
 obstacles=sub[tree.query_ball_point(center,18.)]
 risks=[names[r['model']]for r in obstacles]
 classes=np.array([.87 if '/t_'in r else 1.14 if '/b_'in r else 1.04 if 'rock'in r else .53 for r in risks])
 coarse=np.array([1. if '/t_'in r or '/b_'in r or 'rock'in r else .61 if 'stone'in r else .27 for r in risks])
 score=-.34*sl-.04*np.minimum(dry,4.)
 if k in prior:
  ref=np.array(prior[k]['feet'])[::2]
  if k not in ('MGC','OA'):score-=.071*lens(cs-ref)
  if k in ('MGC','OA'):score-=1.38*np.maximum(0,2.1-lens(cs-ref))
 if k=='SB':score-=.2*np.maximum(cs[:,1]-4486.,0)
 if len(obstacles):
  ps=obstacles['matrix'][:,9::2]
  dst=lens(cs[:,None,:]-ps[None,:,:])
  score-=4.*np.maximum(0.,(1.33*classes-dst)*coarse).sum(axis=1)
 fair=0
 for p in points:
  U=p-cs;l=lens(U)
  a=np.sum(U*(center-cs),axis=1)/np.maximum(.001,l*lens(center-cs))
  theta=np.arccos(a.clip(-1.,1.))
  score-=np.maximum(theta-.35,0)*5.
  y0=interp(top,p[None])[0]
  g=np.linspace(.0,.97,44)
  rays=cs[:,None,:]+U[:,None,:]*g[None,:,None]
  vis=eye[:,None]*(1.-g)+(y0+.02)*g
  clear=(vis-interp(top,rays))
  border=clear-((1.-g)*.46)
  score-=10.*np.maximum(-border.min(1),0)
  alpha=(eye-y0)/l
  score-=np.abs(alpha-.323)*1.13+4.*np.maximum(.17-alpha,0)
  score-=.0061*(l-7.5)**2+.64*np.maximum(4.22-l,0)
  if len(obstacles):
   scale=1./np.maximum(l,.001)
   dif=ps[None]-cs[:,None]
   nu=U*scale[:,None]
   proj=(dif*nu[:,None,:]).sum(2)*scale[:,None]
   side=abs(dif[:,:,1]*nu[:,0,None]-dif[:,:,0]*nu[:,1,None])
   risk=np.maximum(0.,classes*1.35-side)*coarse*((proj>0)&(proj<1.035))
   score-=3.7*risk.sum(1)
 wetness=ndi.gaussian_filter(wet.astype(float),.31/st)
 rel=center-cs;vec=rel/lens(rel)[:,None];normal=np.stack([-vec[:,1],vec[:,0]],1)
 # Agua visible y ribera opuesta.
 corr=center+np.arange(-6.,6.,.56)[None,:,None]*vec[:,None,:]
 splash=np.mean(interp(wetness,corr),1)
 score-=np.abs(splash-.54)*.98
 order=np.argsort(score)[::-1]
 best=order[0]
 alt=[]
 for idx in order[1:]:
  if lens(cs[idx]-cs[best])>1.8:continue
  if min([lens(cs[idx]-cs[u])for u in [best,*alt]])>.23:alt.append(idx)
  if len(alt)==3:break
 assert len(alt)==3
 h0=interp(top,points).mean()
 x0,z0=cs[best]
 goal=dict(id=k,feet=anchor(x0,z0),target=[x,float(h0+.12),z],alts=[anchor(*cs[i])for i in alt])
 print(k,np.round(goal['feet'],2),np.round(goal['target'],2),round(score[best],2),'s',round(sl[best],2),round(splash[best],2),flush=True)
 return goal
def evalua(si):
 k=si['id'];f=si['feet'];opts=np.array([f,*si['alts']])
 samples=opts[:,::2];x,z=samples[0]
 ids=set(reach(x,z,9.))|set(otrosS(x,z,9.))
 ts=[orilla(i)for i in ids]
 T=alturas(*samples.T)
 err=abs(opts[:,1]-T);assert np.max(err)<.00025,(k,err)
 top=[calc(np.vstack([v[j]for v in ts]),samples)if ts else np.full_like(T,-90.)for j in range(4)]
 diff=np.maximum(0.,np.maximum.reduce(top)-T)
 print(k,'sobre T',diff.round(3),flush=True)
 return diff.tolist()
def ruta():
 cambios()
 ext={n:marco(n,v) for n,v in targets.items()}
 slots=['LECHO25','KR','MGC','TC','LYC','LYM','LYH','SUYDA','ZT','ZS','ZPUNTA','ZGIRO','ZLADO','ZALTO','COMUNA','A120','SABA','SB','TI','TN','T101','T102','TOS1','TO','MGAS','ORE3','ORE4','OD2','OA','VRUDA','VC']
 final={**prior,**ext}
 val={k:evalua(final[k])for k in slots}
 print('dudosos',[k for k,t in val.items()if min(t)>.018])
 save(D/'camarasS.json',dict(entrada=[final[k]for k in slots],altura=val))
 save(D/'orientacionS.json',orient2)
if __name__=='__main__':ruta()
