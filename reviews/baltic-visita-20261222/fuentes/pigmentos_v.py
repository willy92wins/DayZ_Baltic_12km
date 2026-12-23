"""Color de superficie propio para piel de limón y papeles impresos. No redistribuye los mapas de DayZ."""
from taller_v import *
from scipy.ndimage import gaussian_filter,map_coordinates
def grano(seed,w,h):
 rng=np.random.default_rng(seed)
 v,u=np.meshgrid(np.arange(h)/h,np.arange(w)/w,indexing='ij')
 def nube(dx,dy=None):
  cols,rows=dx,dy or round(dx*h/w)
  z=map_coordinates(rng.standard_normal((rows,cols)),(v*rows,u*cols),order=3,mode='grid-wrap')
  return (z-z.mean())/z.std()
 return rng,u,v,nube
def compilar(t,nombre,rgb):
 # Albedo BGR de 24 bits, origen superior. Los mipmaps los construye el compilador del juego.
 pix=np.uint8(np.clip(rgb,0,255));h,w,c=pix.shape
 assert c==3 and w&(w-1)==0 and h&(h-1)==0
 dir=t.src.parents[2]/'color';r=dir/(nombre+'_co.tga');dest=t.src/'visita'/(nombre+'_co.paa')
 dest.parent.mkdir(parents=True,exist_ok=True)
 output(r,struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,w,h,24,32)+np.ascontiguousarray(pix[:,:,::-1]).tobytes())
 logrun([BIN/'ImageToPAA/ImageToPAA.exe',r,dest],dir,dir/(nombre+'.log'))
 assert dest.is_file()and dest.stat().st_size>10000
 return pathwin(dest.relative_to(t.src.parent))
def citrico(t):
 # Poros y pecas de tono cálido. Transición al verde oliva junto al pedúnculo.
 w,h=512,512
 g,u,v,f=grano(613,w,h)
 a,b,c=f(5,6),f(16,23),f(128,142)
 polo=np.exp(-((1-v)/.182)**2)
 matiz=np.clip(polo*(.69+.08*a)+.157*a+.067*b,0,1)
 base=np.dstack((219-65*matiz,174-22*matiz,39+10*matiz))
 hue=(7.1*a+4*b+2*c+g.normal(0,2,u.shape))
 poros=gaussian_filter(g.random(u.shape),.89,mode='wrap')
 poros=(poros-poros.mean())/poros.std()
 tizon=np.maximum(.0,poros-1.02)**1.4
 zonas=np.clip((.83*f(7)+.63*f(23)+.53*c+.23*poros)-2.53,0.,1.)
 lum=hue+2.25*poros-8.8*tizon
 base+=np.dstack((lum-89*zonas,lum-97*zonas,lum*.55-21*zonas))
 raw=compilar(t,'cidra',base)
 ref='dz/gear/food/data/orange_frash.rvmat'
 assert (DZ/ref).is_file()
 return raw,pathwin(ref),.167
