from seccionesN import *
from surco25 import mark
def sector(x,z,l):
 d=scene(x,z,l,570,actual,[*extra(x,z,l),*range(16828857,16828861)])
 g=d['h'];w=d['w'];st=d['step']
 wet=w>g+.008;R=ndi.distance_transform_edt(~wet)*st
 mark(d)
 peak=np.hypot(*np.gradient(g,st))
 for k in (16828843,*range(16828857,16828860)):
  m=(d['owner'][0]==k)&(g>d['t']+.02)&~wet&(R<3.0)
  if not m.any():continue
  print(k,np.round(np.percentile(peak[m],[50,95,99,100]),3),round(st**2*m.sum(),2),np.round((g[m]-d['t'][m]).max(),3))
 for key in ('w','u'):
  wet=d[key]>d['h'if key=='w'else 'j']+.008
  print(key,'pico',peaks(d,wet,[x,z],.41*l,1.08)[0][:3],moderno.sizes(wet,d['step'])[:2])
if __name__=='__main__':
 fijar();sector(12215.,8170.,20.);sector(12164.,8140.,17.)
