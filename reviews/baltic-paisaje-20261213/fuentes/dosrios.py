from coser import *
def preparar():
 g=base.copy()
 def put(x,z,vs):
  assert x%6==z%6==0
  for i,val in enumerate(vs):
   if val is not None:g[2047-z//6,x//6+i]=min(val,g[2047-z//6,x//6+i])
 # Link in the dry interval of river_000, from downstream to upstream. Preserve the two fir roots.
 put(2004,5106,[1.96,2.13])
 put(2004,5112,[2.14,1.76])
 put(2004,5118,[3.19,2.035,2.02,3.01])
 put(2004,5124,[3.55,2.37,1.77,2.88])
 put(2004,5130,[3.97,3.46,1.78,2.56,3.24])
 put(2010,5136,[3.43,2.03,1.87,2.96,3.41])
 put(2010,5142,[3.68,2.39,1.57,3.12,3.4])
 put(2010,5148,[3.8,2.59,1.46,3.02,3.30])
 # Bend downstream of the streambed lip. Fitted to the unchanged 1.45 m inlet and the 1.4 m pond.
 put(10050,8610,[4.10,5.75])
 put(10050,8604,[2.13,3.91,5.96,6.82])
 put(10044,8598,[1.24,1.09,1.57,3.21,5.51,6.50])
 put(10044,8592,[1.76,1.11,1.055,1.18,3.98,5.66,6.36])
 put(10050,8586,[1.86,1.21,1.038,1.21,3.86,5.75])
 put(10056,8580,[1.84,1.19,1.05,4.52])
 put(10062,8574,[1.36])
 return g
def capas(root,x,z):
 t,ids=nearby('laminas',x,z,95)
 new=np.concatenate([t[~np.isin(ids,targets)]]+[np.load(root/(str(k)+'.npy'))for k in targets if k in ids])
 return t,new,nearby('lechos',x,z,95)[0]
def plano(root,g,step=.25):
 from PIL import Image
 layers=[]
 local=np.load('cercania.npy')
 for x,z in markers:
  t,t2,bed=capas(root,x,z)
  xv,zv=np.meshgrid(x+np.arange(-42,42.01,step),z-np.arange(-45,45.01,step))
  pts=np.column_stack([xv.ravel(),zv.ravel()])
  gravel=lamina(bed,pts).reshape(xv.shape)if len(bed)else np.full(xv.shape,-80.)
  view=[]
  for w,u in [(t,base),(t2,g)]:
   level=lamina(w,pts).reshape(xv.shape)
   soil=suelo(u,xv,zv)
   floor=np.maximum(soil,gravel)
   dy,dx=np.gradient(floor,step)
   slope=(.75+(-dx*.57-dy*.48+.62)*.49/np.sqrt(1+dx**2+dy**2))
   color=np.where((level>0)[:,:,None],[183,142,95],[148,158,115])
   color=np.where((gravel>soil)[:,:,None],[190,179,174],color)
   color=color*slope[:,:,None]
   color=np.where((level>floor)[:,:,None],np.array([107,207,225])[None,None,:]-np.clip((level-floor)[:,:,None],0,1.1)*np.array([84,115,98]),color)
   view.append(np.clip(color,0,255).astype('u1'))
  layers.append(np.hstack(view))
  print('Raíces',x)
  for ob in local:
   n=names[ob['model']];ox,oy,oz=ob['matrix'][9:].astype(float)
   if not n.startswith('dz/plants') or abs(ox-x)>32 or abs(oz-z)>38:continue
   a=float(suelo(base,ox,oz));b=float(suelo(g,ox,oz))
   if b!=a and b<2.8:
    wl=lamina(t2,np.array([[ox,oz]]))[0]
    print(int(ob['ids']),round(a-b,2),round(b-wl,3))
 Image.fromarray(np.vstack(layers)).save('uniones.png')
def condiciones(g):
 l=np.load('restricciones.npz')
 adjust=g!=base
 print('nodos',adjust.sum(),'max',float((h-g).max()),[(k,int((adjust&l[k]).sum()))for k in l.files if (adjust&l[k]).any()])
 print('max slope',float(np.max(np.degrees(np.arctan(pisos(g)[mincell((~adjust).astype('u1'))==0]/6)))),'nuevas',int(((pisos(g)>4.20125)&(pisos(h)<=4.20125)).sum()))
if __name__=='__main__':
 g=preparar();condiciones(g);plano(A/sys.argv[1],g)
