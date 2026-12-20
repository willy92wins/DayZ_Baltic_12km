from verRiosR import *
from sitios import anchor
from arco_firme import eval2
targets={'KR':[[5879.71,1235.64],[5876.85,1238.5],[5882.12,1233.69]],'ZT':['ZEST-0'],'TC':['T102-0','T102-2'],'TO':['TOS1-0','TOS1-2'],'TI':['T101-0','T101-1'],'OT':['ORER-0','ORER-2'],'OA':['ORER-1'],'OC':['ORE2-0'],'OD':['ORE4-0','ORE4-1'],'LYC':['LY3-0'],'MGC':['MGAS-0'],'CHC':['CHIOR-0'],'VC':['VRUDA-0']}
orient={"KR":["KUREYA","Afluente del Kureya","Afluente"],"ZT":["ZPUNTA","Brazo oriental","Brazo este"],"TC":["T102","Curva y lengua de grava","Curva"],"TO":["TOS1","Margen al sur","Al sur"],"TI":["T101","Dos entrantes al norte","Al norte"],"OT":["ORER","Talud del rápido","Talud"],"OA":["ORER","Entrada de agua","Entrada"],"OC":["ORE2","Giro del cauce","Giro"],"OD":["ORE4","Orilla del sur","Sur"],"LYC":["LY3","Codo de la Lyuta","Codo"],"MGC":["MGAS","Curva del Mgá","Curva"],"CHC":["CHIOR","Cauce al noreste","Noreste"],"VC":["VRUDA","Borde de la orilla","Borde"]}
def marco(k,v):
 loc=read(root/'orillasR.json')['entradas']
 if k=='KR':site='KUREYA';points=np.array(v)
 else:
  site=loc[v[0]]['tramo']
  points=np.array([[loc[t]['x'],loc[t]['z']]for t in v])
 center=points.mean(0)
 x,z=center
 d=scene(x,z,38.,490,final,incluye(site))
 h=d['h'];w=d['w'];top=np.maximum(h,w);st=d['step']
 wet=w>h+.008
 shore=edt(~wet)*st
 interp=lambda t,u:eval2(d,t,u[...,0],u[...,1])
 u=np.arange(128)*2*np.pi/128.
 rad=np.linspace(4.4,13.7,17)
 cs=(center+np.stack([np.cos(u),np.sin(u)],1)[:,None,:]*rad[None,:,None]).reshape(-1,2)
 heights=interp(d['t'],cs)
 sl=interp(np.hypot(*np.gradient(h,st)),cs)
 obs=interp(top,cs)-heights;dry=interp(shore,cs)
 choose=(sl<.55)&(obs<.13)&(dry>.52)
 cs,heights,sl,dry=cs[choose],heights[choose],sl[choose],dry[choose]
 eye=heights+1.655
 sub,tree=activos()
 obstacles=sub[tree.query_ball_point(center,18.)]
 risks=[names[r['model']]for r in obstacles]
 classes=np.array([.87 if '/t_'in r else 1.14 if '/b_'in r else 1.04 if 'rock'in r else .53 for r in risks])
 coarse=np.array([1. if '/t_'in r or '/b_'in r or 'rock'in r else .61 if 'stone'in r else .27 for r in risks])
 score=-.34*sl-.04*np.minimum(dry,4.)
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
if __name__=='__main__':
 cambiar(bajo)
 extras=[marco(k,v)for k,v in targets.items()]
 save(D/'otrosR.json',extras)
 save(D/'orientacionR.json',orient)
