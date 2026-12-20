from medidas import *
def points():
 return {'li':('LE',5652.,5394.,[1.,0.]),'le':('LE',5688.,5380.,[0,1.]),'lo':('LE',5640.,5409.,[0,1.]),'sc':('SA',6039.45,4506.,[1.,0.]),'so':('SA',5936.,4530.,[1.,0.]),'se':('SA',6132.,4419.,[0,1.]),'sm':('SA',6011.,4501.,[.707106781,-.707106781]),'sf':('SA',6059.,4500.,[1.,0.])}

# The thalweg runs along the seams between adjacent terrain facets.
# Close each exposed crease with a shallow, asymmetric gravel bed.
parameters={
 'li':(-1.06,1.51,.44,.49),
 'le':(-3.85,2.97,.45,.36),
 'lo':(-2.87,3.0,.73,.28),
 'sc':(-3.52,2.85,.373,.404),
 'so':(-2.37,4.0,.92,.35),
 'se':(-3.8,3.35,.663,.765),
 'sm':(-3.3,3.7,.32,.71),
 'sf':(-4.3,1.6,.24,.71)}
def riffle(name,g):
 k,x,z,t=points()[name]
 t=np.array(t);n=t[::-1]*[1,-1]
 a,b,l,r=parameters[name]
 steps=np.linspace(a,b,8)
 v=(steps-a)/(b-a)
 mid=np.array([x,z])+steps[:,None]*t
 thickness=(.975+.065*np.sin(v*4.43))*(.66+.34*fade(np.minimum(v,1.-v)/.24))
 span=thickness[:,None]*[-l*1.67,-l,r,r*1.67]
 q=(mid[:,None,:]+span[:,:,None]*n).reshape(-1,2)
 soil=suelo(g,*q.T)
 base=soil.reshape(len(mid),-1)
 guide=suelo(g,*mid.T)
 h=base.copy()-.055
 # Span the trough with a gently inclined facet. Cap against both water surfaces.
 cap=np.minimum(*[heights(crop(k,d)[0],q)for d in dbs]).reshape(h.shape)-.038
 h[:,1:3]=np.minimum(cap[:,1:3],base[:,1:3]+.002)
 margin=sh.distance(blocked(win[k]),sh.points(q))
 h=np.where(margin.reshape(h.shape)>.13,h,base-.075)
 assert margin.min()>0.13
 print(name,'ajuste',np.round(h[:,1:3].mean(1)-guide,3),'margen',round(margin.min(),3))
 m=h.shape[1];r0=np.arange(len(q)).reshape(h.shape)
 ix=[]
 for a0,b0 in zip(r0[:-1],r0[1:]):
  for i in range(m-1):
   ix.extend([[a0[i],b0[i],a0[i+1]],[a0[i+1],b0[i],b0[i+1]]])
 ix=np.array(ix);e=h.ravel()
 bury(q,ix,g,e,soil)
 return np.c_[q[:,0],e,q[:,1]][ix]
def finish(g,result):
 for name in parameters:
  i={'lo':'le','sm':'so'}.get(name,name)
  result[i]=np.vstack([result[i],riffle(name,g)])
 return result
