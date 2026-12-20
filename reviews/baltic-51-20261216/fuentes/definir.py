from calibrar import *
from orillas import renderdata
opcion={'ZHEL':2,'ZEST':7,'ZLAGO':1,'MGAS':9,'ORER':2,'KUREYA':6,'GIRO':9,'LEMO2':2,'SABA':5,'SABAE':4,'SUYDA':2,'VRUDA':11,'CHIOR':4,'T101':11,'T102':9,'T104':5,'LY1':2,'LY3':9,'ORE2':9,'ORE3':5,'ORE4':5,'TOS1':9,'TOS2':6,'TOS3':2}
def escultura(k,d,Y):
 x,z,r,s,b,i=tramos[k];X,Z=d['x'],d['z'];G=d['h'];W=d['w'];st=d['step']
 wet=W>G+.008
 near=edt(~wet,return_distances=False,return_indices=True)
 w=ga(W[tuple(near)],.117/st)
 if k=='SABA':
  u=X-5975.39;v=Z-4486.56
  # Una poza poco profunda, con cola redonda en el sentido de llegada del arroyo.
  h=(np.hypot(np.maximum(0,(.951*u-.31*v))/2.60,(.31*u+.951*v)/1.52)-1)*1.59
  top=w+np.minimum(.157,.189*h)-.53*fade((edt(~wet)*st-.23)/.99)
  alpha=fade((X-5972.4)/2.75)*fade((5982.3-X)/1.14)*fade((4.35-abs(v))/1.85)
  Y+=alpha*(top-Y)
 return Y
def show(tag,k,x,z,side,d,out):
 be,wa=d['owner'][:2];top=be.copy();top[d['g']<=d['t']]=0
 dat={**d,'wet':d['w']>d['h']+.008,'bed':top,'water':wa,'counts':{},'floor':d['t']}
 p=np.array([x-side,0,z]);q=p
 out.append(renderdata(tag,k,dat,p,q))
def generate(folder,ks):
 folder.mkdir(exist_ok=True,parents=True)
 informe={};reg=[]
 for k in ks:
  x,z,r,s,b,i=tramos[k];p=confs[opcion[k]]
  a=topo(k,.101)
  t=fabricar(k,a,p,escultura)
  width=(r+5)*2.
  def con(i0):
   g,w,r,u=basenueva(i0)
   if i0==i:g=np.vstack([g,t]);r=np.vstack([r,t])
   return g,w,r,u
  d1=scene(x,z,width,480,con,[i])
  d0=scene(x,z,width,480,basenueva)
  row=score(k,d0,t)
  print(k,('*' if not row['ok'] else ' '),len(t),row['v'],flush=True)
  np.save(folder/(k+'.npy'),t)
  show(folder.name,k,x,z,width,d1,reg)
  informe[k]=dict(params=list(p),detalle=moderno.evaluar(k,d0,t),inicial=score(k,d0,None),final=row)
 save(folder/'resumen.json',informe)
 save(D/'planos'/folder.name/'indice.json',reg)
if __name__=='__main__':generate(D/sys.argv[1],sys.argv[2:]or list(opcion))
