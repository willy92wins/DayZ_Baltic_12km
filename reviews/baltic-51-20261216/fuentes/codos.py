from giros import *
from trias import *
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize
ids25=list(range(16828843,16828851))
def borde(i):
 m=py.P3D(io.BytesIO(source(i).read_bytes()))
 a=m.lods[0];b=m.lods[-1];ori=pos(i)
 for h,tx in [(a,agua),(b,pond)]:
  pts=points(h)+ori;f=[f for f in h.faces if tx(f.texture.lower())]
  u={v.point_index:v.uv for face in f for v in face.vertices}
  s=np.asarray(list(u));v=pts[s]
  cond=(v[:,2]<8154.8) if i==16828850 else v[:,0]>12213.88 if i==16828844 else v[:,0]<12214.5 if i==16828843 else np.ones(len(s),bool)
  print(i,len(v),len(f),np.unique(v[:,1].round(5))[:11])
  print(np.c_[v[cond]-[12192,0,8154],np.asarray(list(u.values()))[cond]][:11].round(4))
 p=np.vstack([q.reshape(-1,3)for q in [prim(i)[1]]])
 print('Y',np.quantile(p[:,1],[0.,.5,1.]))
def params():
 for i in [16828850,16828844,16828843,16828845]:borde(i)
 for i in ids25:print(i,np.round(prim(i)[1].reshape(-1,3)[:,1].min(),5),np.round(prim(i)[1].reshape(-1,3)[:,1].max(),5))
 v=tab[np.max(abs(tab['matrix'][:,9::2]-[12203,8162]),axis=1)<17]
 print('objects',[(names[r['model']].split('/')[-1],r['matrix'][9:].round(1).tolist())for r in v if r['ids']not in ids25])
if __name__=='__main__':params()
