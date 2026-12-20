from focoR import *
frac={'KR':('KUREYA',5879.8,1235.6),'ZE':('ZEST',1416.1,1139.5),'TO':('TOS2',10029.4,8631.7),'LY':('LY3',3145.,4120.),'SU':('SUYDA',8427.,7563.),'ZI':('ZEST',1426.,1140.)}
def zonaR(key,step=.038,width=15.):
 k,x,z=frac[key]
 n=round(width/step)
 return scene(x,z,width,n,complemento,vecinosR(k))
def angular(key):
 k,x,z=frac[key]
 d=zonaR(key)
 X,Z,T,V,G,W,J,U=[d[a]for a in ('x','z','t','g','h','w','j','u')]
 wet=W>G+.008;real=U>J+.008
 outer=(W>0)&~ndi.binary_erosion(W>0)
 for tag,v in [('visual',wet),('fisica',real)]:
  st=d['step']
  print(tag,moderno.sizes(v,st),peaks(d,v,[x,z],4.8,1.08)[0][:2],flush=True)
 g=defend(x,z,7)
 print('polígono',g.distance(sh.Point(x,z)) if not g.is_empty else '-')
 print('Agua',np.unique(d['owner'][1][wet]),'grava',np.unique(d['owner'][0][(V>T)&wet]))
 print('bordes',(outer&wet).sum()*st)
 for dz in np.arange(4,-4.01,-.5):
  i=np.argmin(abs(Z[:,0]-z-dz))
  p=np.flatnonzero(wet[i])
  if not p.size:continue
  info=[(X[i,j]-x,W[i,j]-G[i,j],U[i,j]-J[i,j],W[i,j])for j in (p.min(),p.max())]
  print('%4.1f'%dz,*['%5.2f %4.2f %4.2f %4.2f'%tuple(row)for row in info],round(float((U[i]>J[i]+.008).sum()*st),2))
if __name__=='__main__':
 cambiar(bajo)
 for k in sys.argv[1:]:angular(k)
