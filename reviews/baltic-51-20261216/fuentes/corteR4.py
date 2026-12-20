from corteR3 import *
def capR(d,p):
 r,sl,rot,blur=p
 X,Z,G,J,S,W,U,inner,outer,R,protect,pw=[d[k]for k in ('x','z','h','j','sd','lv','lf','inw','out','dist','protected','phys')]
 t=d['step']
 B,A,T,V=marcos(d)
 u=np.cos(rot)*V+np.sin(rot)*T
 a=np.sqrt(np.maximum(0,R**2+2*u*r+r*r))-r-.031
 # El círculo sostiene el extremo de tierra. Una unión blanda prolonga las tangentes.
 def sm(q,v):return ga(q,v/t)
 def mx(q,v):return maximum_filter(q,size=1+2*round(v/t))
 L=ga(S,.129/t)
 w=np.maximum(.003,blur*fade((4.03-R)/1.44))
 f=L-np.logaddexp(0.,(L-a)/w)*w
 f=sm(f,.18)
 y=W-sl*f
 smooth=sm(G,.43)
 mix=fade((outer-.08)/.61)
 h=y*(1.-mix)+mix*np.minimum(y,smooth+.033)
 h=np.minimum(h,np.maximum(G+.32,W+.094))
 cap=np.minimum(.75,mx(pw,1.17)*.565)
 core=sm(fade((pw-cap+.216)/.287),.115)
 h=np.minimum(h,U+.83*(1.-core)-.069*core+np.maximum(0.,-.12-S)*.19)
 taper=fade((protect-.335)/.751)*(1.-fade((R-min(3.,.65*r+.77))/1.49))
 h=G-.046+np.maximum(0.,h-G+.046)*taper
 h-=.24*fade((outer-.41)/.73)+.21*fade((inner-.96)/.67)
 h-=.21*(1.-fade((protect-.22)/.41))+.09*fade((R-4.1)/.61)
 return h
def fit4(name,folder=F/'R4',st=.234):
 k,i=ids0[name];d=info(k,i,.065)
 a=puesto(d)
 pre=checkR(d,[])
 options=[];best=(ranking(pre),-1,None,pre)
 for j,p in enumerate([(2.17,.23,0,.285),(1.6,.23,0,.21),(2.62,.259,0,.294),(2.15,.222,-.21,.257),(2.15,.222,.21,.257),(1.94,.229,-.077,.362),(1.94,.229,.077,.362),(1.32,.19,0,.14),(3.1,.23,0,.389)]):
  y=capR(d,p);t=moldeR(d,y,st)
  q=checkR(d,t);sc=ranking(q)
  if q['valido']and sc<best[0] and q['v']['c'][0]<pre['v']['c'][0]-3.2 and q['f']['c'][0]<pre['f']['c'][0]+6.5:best=(sc,j,t,q)
  options.append(q)
 sc,j,t,q=best
 folder.mkdir(exist_ok=True,parents=True)
 if t is not None:
  f=folder/(name+'.npy')
  if not f.exists():np.save(f,t)
  assert np.array_equal(t,np.load(f))
 record=dict(nombre=name,coordenadas=d['centro'],referencia=pre,eleccion=j,valores=q,candidatos=options)
 save(folder/(name+'.json'),record)
 print(name,round(pre['v']['c'][0]),'->',round(q['v']['c'][0]),'fis',round(pre['f']['c'][0]),round(q['f']['c'][0]),q['caras'],flush=True)
 return record
if __name__=='__main__':
 cambiar(bajo)
 for n in sys.argv[1:]or ids0:fit4(n)
