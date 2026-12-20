from seccionesP import *
from PIL import Image
def wet0():
 f=w.parents[2]/'derived/gis/worldcover_2021_3857.tif'
 cover=np.asarray(Image.open(f))
 wet=cover==90
 assert np.array_equal(ndi.binary_dilation(wet,iterations=2),np.load(D/'limites.npz')['humedal'])
 return wet,cover,sha(f)
def informe():
 fijar()
 wet,cover,h=wet0()
 print('fuente',h)
 m=np.load(D/'limites.npz')
 print('x',*range(12138,12187,6))
 for z in range(8160,8110,-6):
  print(z,*['%02d%s:%.2f'%(cover[2047-z//6,x//6],'*'if m['humedal'][2047-z//6,x//6]else ' ',ground[2047-z//6,x//6])for x in range(12138,12187,6)])
 print('apoyos')
 for v in tab[np.hypot(tab['matrix'][:,9]-12162.,tab['matrix'][:,11]-8139.)<17.]:
  i=int(v['ids']);print(i,*np.round(v['matrix'][9:],3),Path(names[v['model']]).name)
 for i in [*range(16828856,16828862)]:
  a=geom(i,odol(i));print('LOD',i,[(len(t),t.min((0,1)).round(2).tolist(),t.max((0,1)).round(2).tolist())for t in a[:2]if len(t)])
  print('src',i in catalog,i in hcat)
if __name__=='__main__':informe()
