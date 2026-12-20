from origenS import *
import vanilla
@lru_cache(140)
def tablaS(i):
 if i in catalog or i in abrigo()or i in range(16828843,16828863):return final(i)
 if model(i).startswith('dz/water/'):return vanilla.normal(i)
 return geom(i,odol(i))
@lru_cache(360)
def ampliar(x,z,r):
 p=tab[np.array([n.startswith('dz/water/')for n in names])[tab['model']]]
 dz=p[np.max(abs(p['matrix'][:,9::2]-[x,z]),axis=1)<r+27.]
 ids=set(int(y['ids'])for y in dz)|set(zones(x,z,r+3.1))|set(reach(x,z,r+.21))
 if x>12120:ids.update(range(16828843,16828863))
 if x>7490. and x<7520.:ids.add(16820631)
 result=[]
 for i in sorted(ids):
  if i in catalog:continue
  if any(len(clipped(t,x,z,r+.11))for t in tablaS(i)):result.append(i)
 return result

def ray(n,fov=83.,elev=1.605):
 v=anchorR[n];A=np.array(v['feet'])+[0.,elev,0.];B=np.array(v['target'])
 def unit(v):return v/np.linalg.norm(v)
 f=unit(B-A);r=unit(np.cross([0.,1.,0.],f));up=np.cross(f,r)
 rotation=np.stack((r,-up,f),axis=1);ff=800./np.tan(np.deg2rad(fov*.5))
 def project(q):
  c=(q-A)@rotation
  S=c[...,:2]*ff/np.maximum(.001,c[...,2:])
  return S+[800.,450.]
 def unproject(p):
  return np.concatenate([p-[800.,450.],np.full((len(p),1),ff)],axis=1)@rotation.T
 return A,project,unproject
@lru_cache(4)
def visualS(n,R=42.,res=935):
 eye,_,_=ray(n)
 target=np.array(anchorR[n]['target']);t=target-eye
 x,z=(eye+((R*.27)/np.linalg.norm(t[::2]))*t)[::2]
 plus=list(reach(x,z,R*.51))
 if x>12120:plus.extend(range(16828843,16828863))
 if n in ('ORER','OT','OA'):plus.append(16820631)
 d=scene(x,z,R,res,tablaS,ampliar(x,z,R*.5))
 return d
def picos(k,fov=83.,fn=visualS,limit=9):
 d=fn(k,58.,1067)
 G=d['h'];W=d['w']
 c=contours(d,W>G+.006,1.20)
 eye,project,up=ray(k,fov)
 c2=np.c_[c[:,0],eval2(d,G,*c[:,:2].T),c[:,1]]
 screen=project(c2)
 ok=(screen[:,0]>-120.)&(screen[:,0]<1690.)&(screen[:,1]>115.)&(screen[:,1]<890.)&(lens(c2-eye)<34.)
 c2=c2[ok];screen=screen[ok];c=c[ok];print(k,anchorR[k]['target'])
 count=0
 while len(c):
  pos=int(np.argmax(c[:,2]));Cl=c[pos]
  xx,zz=Cl[:2];q=c2[pos];dist=np.linalg.norm(q-eye)
  if Cl[2]<16:break
  print(f'{xx:.2f} {zz:.2f} {Cl[2]:.1f}°',screen[pos].round().astype(int).tolist(),f'{dist:.1f}m')
  keep=lens(c[:,:2]-Cl[:2])>2.25
  c2,screen,c=c2[keep],screen[keep],c[keep]
  count+=1
  if count>=limit:break
if __name__=='__main__':
 cambiar(bajo)
 for n in sys.argv[1:]:picos(n)
