from geo import *
def vista_web(db,grid,win,n=601):
 x,z,r=win
 m,w,b=scene(db,grid,x,z,r,n)
 floor=np.maximum(m,b)
 step=2*r/(n-1)
 # Values above the terrain only. Background land in relief, gravel pale, sea reference blue-grey.
 dy,dx=np.gradient(floor,step)
 light=(.56*dy+.53*dx+.64)/np.sqrt(1+dx*dx+dy*dy)
 d=nd.gaussian_filter(floor,3.8/step)-floor
 shade=np.clip(.99+.47*(light-.64)-.071*np.clip(d,-.8,1.3),.52,1.20)
 col=np.zeros((n,n,3),'f4')
 rel=np.clip(.53+(floor-np.median(floor))*.076,0,1)
 for i,(l,h) in enumerate([(200,161),(193,177),(146,134)]):
  col[:,:,i]=l+rel*(h-l)
 col=np.where((b>m)[:,:,None],[217,200,172],col)*shade[:,:,None]
 exposed=(w>floor+.001)
 water=np.clip((w-floor)/.68,.0,1)**.69
 col=np.where(((.75>floor+.001)&(w<=.75))[:,:,None],[97,135,171],col)
 col=np.where((exposed&(w>.75))[:,:,None],np.array([113,204,186])-water[:,:,None]*[98,97,67],col)
 return Image.fromarray(np.clip(col,0,255).astype('u1'))
