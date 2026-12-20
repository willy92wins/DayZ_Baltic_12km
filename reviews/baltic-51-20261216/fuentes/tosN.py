from zonaN import *
areaN['TOS2']=(10025.9,8638.,8.42,.85,.23,16822583)
def traces(d):
 x=10020.+np.arange(24)*.5
 for z in np.arange(8634.,8643.,1.):
  f=lambda a:medio.eval2(d,d[a],x,np.full_like(x,z))
  v,h,j,t=f('w'),f('h'),f('j'),f('t')
  print(int(z),''.join(['|' if 1.5<y-.002 else '.' for y in h]),' '.join('~~' if w>y+.008 else str(round(100*(y-1.53)))for y,w in zip(h,v)))
  print(int(z),'relieve sobre el terreno',' '.join('--'if abs(y-u)<.012 else str(round(100*(y-u)))for y,u in zip(h,t)))
if __name__=='__main__':
 aplicar();stats('TOS2');traces(sitio('TOS2',.066))
