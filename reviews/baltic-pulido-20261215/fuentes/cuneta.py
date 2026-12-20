from fundir import *
sys.path.insert(0,str(Path(os.environ['BALTIC_H'])/'geo-wrp'))
import layers as ly
from PIL import Image
def piso(home):
 # La hierba que atraviesa la losa es del terreno. Rasterizar la calzada
 # directamente desde el Roadway en el vecindario fotografiado.
 ids=list(range(19399025,19399037))
 t=np.vstack([tri(obj(i).lods[-1],pose(i)) for i in ids])
 x,z=np.meshgrid(np.arange(9102.5,9149),np.arange(10323.5,10370))
 q=np.c_[x.ravel(),z.ravel()]
 fy=floor(q);y=lamina(t,q)
 under=(y>fy-.12)&(y<fy+2.85)
 # No pintar agua ni el terreno libre junto al tablero.
 wet=[materialize(obj(i),pose(i),model(i))['vista'] for i in [16821918,16821919,16821921]]
 under&=lamina(np.vstack(wet),q)<fy-.02
 print('superficie',under.sum(),flush=True)
 assert 15<under.sum()<1200
 out=home/'mascara';ly.ROOT=out
 folder=out/'entrada';folder.mkdir(parents=True,exist_ok=True)
 dest=home/'native/output';dest.mkdir(parents=True,exist_ok=True)
 assert sha(ly.EXE)==ly.TOOL
 files={};proof={};marks={}
 with src[2].open('rb') as f:
  for i in [23]:
   for j in [4,5]:
    k=ly.key('m',i,j);raw=ly.resource(f,tables(2),k)
    v=ly.read_paa(raw,0xff05)[0];arr=np.array(v)
    cx=np.floor(q[under,0]-i*384+64).astype(int);cz=np.floor(12288-q[under,1]-j*384+64).astype(int)
    assert np.all((cx>=0)&(cx<512)&(cz>=0)&(cz<512))
    before=arr.copy();arr[cz,cx,:3]=0
    delta=np.any(arr!=before,axis=2)
    if not delta.any():continue
    png=folder/(Path(k).stem+'.png')
    Image.fromarray(arr).save(png)
    working=out/'nativas';working.mkdir(exist_ok=True)
    data1,row=ly.compile_tile(raw,png,0xff05,working)
    file=working/Path(k).name
    file.write_bytes(data1)
    marks['m',i,j]=file
    files[k]=dict(path=str(file),before=code(raw),after=code(data1))
    proof[k]=row
  ly.synchronize(f,tables(2),marks,files,proof,dest)
  for k,r in files.items():
   im=np.asarray(ly.read_paa(Path(r['path']).read_bytes(),0xff05)[0])
   i,j=map(int,Path(k).stem.split('_')[1:3])
   u=(q[under,0]-i*384+64).astype(int);v=(12288-q[under,1]-j*384+64).astype(int)
   fit=(u>=0)&(u<512)&(v>=0)&(v<512)
   bad=im[v[fit],u[fit],:3].max(1)>=65
   left=q[under][fit][bad]
   print(k,'BC3',len(left),left[:6].tolist())
   assert not any(np.linalg.norm(left-[9132,10349],axis=1)<6.5)
   proof[k]['no_neutros']=left.tolist()
  print([(n,proof[n]['requested'])for n in files],flush=True)
 save(out/'prueba.json',proof)
 save(home/'capas.json',{n:dict(antes=r['before'],despues=r['after'])for n,r in files.items()})
 return files
if __name__=='__main__':piso(E/sys.argv[1])
