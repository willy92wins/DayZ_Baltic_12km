from arbolN import *
from lucesC import plant
from muestras import scene,compiled,extra,medio,edt,belts,frag,grid0,raster
from scipy.spatial import cKDTree
from todoN import escena as scene
parcelas={'A120':(10052.,8352.,89.),'COMUNA':(9123.,10342.,73.),'A12E':(10087.,8356.,32.)}
@lru_cache(6)
def obra(k,n=760):
 x,z,L=parcelas[k];scene0='A120'if k!='COMUNA'else k
 R,ids,p,q=localroads(scene0,222. if k=="A12W" else 149.)
 rr={}
 for i in ids:
  o=odol(i)
  if not len(o.lods[0].faces)or '/pavement/'not in model(i):continue
  a=triangles(i,o.lods[0],grava);rd=triangles(i,o.lods[-1],lambda t:'asphalt'in t)
  solid=triangles(i,o.lods[0],lambda t: not grava(t))
  if len(rd)or len(solid):rr[i]=(solid,rd,a)
 d=scene(x,z,L,n,compiled,list(extra(x,z,L)))
 X,Z,st=d['x'],d['z'],d['step']
 def owners(j):
  roof=np.full_like(X,-90.);who=np.zeros_like(X,int)
  for i,t in rr.items():
   a=raster(t[j],x,z,st,n)
   who[a>roof]=i;roof=np.maximum(roof,a)
  return roof,who
 down,id0=owners(0);C,id1=owners(1);H,id2=owners(2)
 water=(d['w']>d['h']+.008)|(d['u']>d['j']+.008)
 G=d['t'];H=np.maximum(H,d['h'])
 route=C>-80
 ds,ix=ndi.distance_transform_edt(~route,return_indices=True)
 W=C[tuple(ix)];dist=ds*st;F=id1[tuple(ix)]
 d.update(via=C,d=dist,top=H,f=F,water=water,near=W,idx=id2,slab=down)
 plants=[]
 shifts={f['id']:f for f in read(D/'bosqueN3.json')}
 for v in R:
  name=names[v['model']]
  if not plant(name):continue
  i=int(v['ids']);old=v['matrix'].reshape(4,3).astype(float);now=np.array(shifts[i]['actual']).reshape(4,3)if i in shifts else old
  if lens(now[3,::2]-[x,z])>L*.81:continue
  low=old[3]-bc_local(int(v['model']))@old[:3]
  high=now[3]-bc_local(int(v['model']))@now[:3]
  plants.append(dict(id=i,base=low.tolist(),actual=high.tolist(),grande='/tree/'in name))
 d['plants']=plants;return d
@lru_cache(150)
def bc_local(j):return xyz(od.ODOL.from_bytes(data(names[j]),strict=True).model_info.bounding_center)
def planta(k,d,Y=None,serie=''):
 x,z,L=parcelas[k];n=len(d['x']);st=d['step']
 A=np.empty((n,n,8),'u1')
 C=d['via'];F=d['t'];road=C>0
 H=d['top']if Y is None else np.maximum(Y,d['top'])
 top=np.where(road,C,H);fy,fx=np.gradient(top,st)
 A[:,:,0]=np.clip((d['near']-H)*52.,0,255)
 A[:,:,1]=np.clip((H-F)*61.,0,255)
 A[:,:,2]=np.clip(.77*(np.sqrt(1./(1+fx*fx+fy*fy))*(.84-.5*fx-.55*fy)*180+74),32,252)
 A[:,:,3]=np.clip(16.0*top,0,255)
 A[:,:,4]=road*200
 A[:,:,5]=d['water']*200
 A[:,:,6]=np.clip(270.*d['d'],0,255)
 A[:,:,7]=np.where(Y>d['top']+.005,255,0)if Y is not None else 0
 (D/(k+serie+'.dat')).write_bytes(A.tobytes())
 (D/(k+serie+'.json')).write_text(json.dumps(dict(id=k,x=x,z=z,n=n,step=st,plantas=d['plants'])))
if __name__=='__main__':
 aplicar()
 for k in parcelas:planta(k,obra(k),serie='v2')
