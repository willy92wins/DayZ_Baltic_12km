"""Original mask of flakes and dry-brush residue. The wood beneath is a separate vanilla surface."""
import numpy as np
from PIL import Image
def paint(name):
    rng=np.random.default_rng({'blue':93,'green':111,'ochre':178}[name])
    h,w=1024,1024;y,x=np.mgrid[:h,:w]
    def noise(hh,ww):
        return np.asarray(Image.fromarray(rng.normal(0,1,(hh,ww)).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
    grain=noise(550,110);crust=noise(165,222);patch=noise(15,27);fine=rng.normal(0,.62,(h,w))
    row=y%256
    edge=np.clip(1-np.minimum.reduce([x/46,(w-1-x)/46,row/16,(255-row)/16]),0,1)
    scratches=.65*noise(460,29)+.85*grain
    field=.84*patch+.56*noise(100,48)+.52*crust+.40*scratches+.14*fine-1.6*edge
    alpha=np.clip((field+.33)*5.5+.5,0,1)
    base=np.array({'blue':(86,125,133),'ochre':(170,134,76),'green':(103,117,78)}[name])
    tone=8*grain+7*crust+4*patch+4*fine+6*noise(102,16)
    rgb=np.clip(base+tone[:,:,None],0,255)
    return Image.fromarray(np.uint8(np.dstack([rgb,alpha*255])))