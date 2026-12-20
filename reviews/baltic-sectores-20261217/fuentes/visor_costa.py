from arcos import *
def costa(nombre,archivo,lugar=None,dim=254):
 nuevo=np.load(C/archivo);ant=np.load(C/'hd.npy')
 with np.load(C/'zonacosta.npz')as r:
  todo=r['sel'];dc=r['dc'];land=r['zona'];niv=r['agua']
 im=Image.new('RGB',(dim*4,dim*4),'#172e3b')
 for cat,s in enumerate(read(D/nombre)):
  cota=s['cota']
  for j,(p,ang) in enumerate(s['antes']['lugares'][:4]):
   x,z=p;L=68
   X,Z=np.meshgrid(x+np.linspace(-L/2,L/2,dim),z+np.linspace(L/2,-L/2,dim))
   q=np.stack([X.ravel(),Z.ravel()],1)
   hh=suelo(q,nuevo)
   shade=np.clip((hh-cota)*28,-60,45)
   cols=np.where((hh>cota)[:,None],np.array([107,135,83])+shade[:,None],np.array([72,137,156])+shade[:,None]*.63)
   pix=np.rint(cols).astype('uint8').reshape((dim,dim,3))
   cm=Image.fromarray(pix);d=ImageDraw.Draw(cm)
   ix=celda(*np.array(p));dot=np.zeros_like(h,dtype=bool);dot[ix[0]-8:ix[0]+9,ix[1]-8:ix[1]+9]=True
   def xy(t):return np.rint(((t-p)*[1,-1]/L+.5)*(dim-1)).astype(int)
   for a,c in [(ant,'#fab675'),(nuevo,'#ebfff2')]:
    nn,km=linea(a,cota,dot)
    for ln in nn:d.line(xy(ln).ravel().tolist(),c,2)
   for u,v in np.array(np.where(dot)).T:
    px,pz=xy(np.array([v*6,N-6*u]))
    d.ellipse((px-1,pz-1,px+1,pz+1),'#71fac6'if todo[u,v]else'#993635')
   rotulo(d,3,6,f'{s["nombre"]} {x:.0f} · {z:.0f}',pt=11)
   d.rectangle([0,0,dim-1,dim-1],outline='#153142',width=2)
   im.paste(cm,(j*dim,cat*dim))
 im.save(D/str(lugar or 'mar.png'))
if __name__=='__main__':costa(*sys.argv[1:4])
