"""Entorno de las construcciones y traza en ocho piezas de cambio de nivel independiente."""
from calle_k import *
from piezas_k import exportar
from material_k import COLORES,DIR,pareja,PIEZAS
ADIC={'K03':'K01','K04':'K02'}
COMP=tuple(ADIC)+RUTAS
PARCHE={'K03':np.array([0.,-5.,1.43]),'K04':np.array([0.,7.5,1.23])}
PARCHE.update({k:np.zeros(3)for k in RUTAS})
for k in RUTAS:PIEZAS[k]='baltic_kingisepp_path_'+k[1:]
def par(k):
 if k in ('acera','camino'):return DIR+chr(92)+k+('_ca'if k=='camino'else'_co')+'.paa',DIR+chr(92)+k+'.rvmat'
 return pareja(k)
def puesto(k,offset):
 p=POSE[ADIC[k]] if k in ADIC else pose_c(k)
 return implantar(p,PARCHE[k]+np.asarray(offset)[[0,2,1]])
def rodadas(m,k,pts,w,seed):
 p=np.asarray(pts)
 ss=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
 cur=CubicSpline(ss,p,bc_type='natural')
 t=np.linspace(0,ss[-1],1+int(np.ceil(ss[-1]/[.73,1.04,1.52,2.50][m.lod-1])))
 a=cur(t);n=cur(t,1)
 v=np.stack([-n[:,1],n[:,0]],1)/np.linalg.norm(n,axis=1)[:,None]
 w=w*(1.+.037*np.cos(t*1.12+seed))[:,None]
 if k in ADIC:
  k0=ADIC[k];q=POSE[k0];a=calle(k0,a);v=v@rot(q[1])
 else:q=pose_c(k)
 uv=np.linspace(-1,1,7 if m.lod<=2 else 4)
 x=a[:,None,:]+v[:,None,:]*w[:,None,:]*uv[None,:,None]
 h=cota(x)-q[2]+.012
 z=np.dstack([local(q[0],q[1],x),h])
 m.group='Rodadas secundarias'
 for i in range(len(t)-1):
  for j in range(len(uv)-1):
   p=np.array([z[i,j],z[i,j+1],z[i+1,j+1],z[i+1,j]])
   r=np.array([[t[b]/22.793+seed,(uv[c]+1.)*.5]for b,c in [(i,j),(i,j+1),(i+1,j+1),(i+1,j)]])
   for v in ([0,1,2],[0,2,3]):Mesh.face(m,p[v],'camino',UP,r[v])
def ramales():
 return {'K03':[([[-19.82,-9.894],[-19.582,-6.36],[-19.892,-3.15],[-20.,-.057],[-20.879,1.106]],2.04)],
  'K04':[([[-24.071,.0],[-26.53,1.54],[-27.46,4.289],[-26.6,6.32],[-23.2,8.43],[-17.,10.1]],1.971),
         ([[23.68,-.258],[26.54,1.39],[27.325,4.08],[25.99,6.174],[21.5,8.508],[15.,10.128]],1.86),
         ([[14.642,18.814],[14.983,16.3],[14.67,13.3],[13.828,10.05]],1.78)],
  'C02':[([[3727.38,6882.12],[3727.658,6880.573],[3731.32,6877.842],[3735.866,6877.286],[3737.52,6879.771],[3738.,6881.27]],1.714)],
  'C06':[([[3874.48,6865.433],[3875.743,6863.867],[3877.136,6861.379],[3877.57,6859.596]],1.5)],
  'C08':[([[3914.89,6839.132],[3914.127,6842.592],[3914.584,6845.99],[3915.48,6848.126]],1.837)]}
def completar(k,i):
 m=alrededores(ADIC[k],i) if k in ADIC else carretera(k,i)
 for j,(q,w)in enumerate(ramales().get(k,[])):rodadas(m,k,q,w,j+.382)
 return m
def objetivo(raiz,mat,ant):
 maneras=(completar,PARCHE,COLORES+('acera','camino'),par,4)
 exportar(raiz,mat,COMP,maneras,ant)
if __name__=='__main__':objetivo(*(Z/a for a in sys.argv[1:4]))
