from mapa import *
from estribo_z import *
sys.path.insert(0,str(W/'tools'))
from road_texture_inputs.consume import lzo,dds
def textura(a):
 tag=a.index(b'GGATSFFO');p=int.from_bytes(a[tag+12:tag+16],'little')
 w=int.from_bytes(a[p:p+2],'little');h=int.from_bytes(a[p+2:p+4],'little')
 n=int.from_bytes(a[p+4:p+7],'little');kind=int.from_bytes(a[:2],'little')
 c=bool(w&32768);w&=32767;assert kind in [0xff01,0xff05]
 b=a[p+7:p+7+n]
 if c:b,_=lzo.lzo1x_decompress(b,w*h*(8 if kind==0xff01 else 16)//16)
 return dds(b,w,h,kind)
p=Path(os.environ['BALTIC_V0'])/'proyecto04'
for tex in ['dz/structures/roads/panels/data/concrete_panel_co.paa','dz/structures_bliss/data/concrete/concrete_old_co.paa']:
 a=(p/tex).read_bytes()
 print(tex,len(a))
 im=np.asarray(textura(a))
 print(im.shape,np.min(im[:,:,:3]),np.mean(im[:,:,:3]<9),np.mean(im[:,:,3]<75))
 g=im[:,:,:3].mean(2);print(np.round(g.reshape(16,len(g)//16,16,g.shape[1]//16).mean((1,3)).min(0),0),np.round(g.reshape(16,len(g)//16,16,g.shape[1]//16).mean((1,3)).min(1),0))
 print('dark',np.quantile(g,[.001,.01,.05,.5]))

 dd=g<12
 print('oscuros',np.argsort(dd.mean(0))[-8:]/g.shape[1],np.argsort(dd.mean(1))[-8:]/g.shape[0]);print(np.round(dd.mean(0).reshape(32,-1).mean(1),2))
