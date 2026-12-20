from contacto import *
@lru_cache(1)
def hidrografia():
 t=P/'surface-metrics-ZA/wet-ZA.npz';assert sha(t)=='78ab07a0e5744f0107875de38c7e61f1d2a64613b62b9adc6ede8b84056a1e35'
 v=np.load(t);return Plano(np.concatenate([v['F'],np.load(V/'wet.npy')]))
@lru_cache(1)
def mascara2():
 with np.load(C/'zonas2.npz')as r:return {k:r[k] for k in r.files}
def actualizacion():
 reg=read(D/'accesos.json')
 tbl=read(D/'embarque2/obra.json')['objetos']
 for a in reg:
  if a['aplicar']:a['tipo']='arcén'
  else:
   v,=[k for k in tbl.values() if k['nombre']==a['nombre']]
   a['tipo']='tablado';a['inicio']=v['fin']
 return reg
def detallar(x,z,L,dim=840,verde=False,caminos=(),tag=True):
 y=np.linspace(-L/2,L/2,dim)
 X,Z=np.meshgrid(x+y,z-y)
 M=celda(X,Z);g=grid(X,Z)
 pix=foto[M].astype(float)*2.5+[10,10,10]
 if verde:
  pix=(pix*.45+[62,55,50])*np.clip((1-.53*denso[M][...,None]),.3,1)
  pix[:,:,1]+=denso[M]*28
 arr=np.stack(np.gradient(h,6.),-1)[M]
 pix*=np.clip(1.-1.7*arr[:,:,0]-1.2*arr[:,:,1],.62,1.3)[...,None]
 pix[mascara2()['agua'][g]]=[64,129,161]
 im=Image.fromarray(np.uint8(np.clip(pix,0,255)));d=ImageDraw.Draw(im)
 def xy2(q):return np.rint(((np.asarray(q)-[x,z])*[1,-1]/L+.5)*(dim-1)).astype(int)
 def coord(q):return xy2(q).ravel().tolist()
 def vis(q,m=2):return np.logical_and(np.min(q,axis=0)<[x+L*.5+m,z+L*.5+m],np.max(q,axis=0)>[x-L*.5-m,z-L*.5-m]).all()
 for ii,q in ejes.items():
  if not vis(q):continue
  d.line(coord(q),'#a68755',max(2,round(5*dim/L)));d.line(coord(q),'#faca85',max(1,round(2.5*dim/L)))
  if tag:
   for t in equi(q,230.):
    if np.max(abs(t-[x,z]))<L*.48:rotulo(d,*coord(t),str(ii),'#ffdf95',12)
 for name,q in rail.items():
  if not vis(q['p']):continue
  d.line(coord(q['p']),'#372533',max(3,round(6*dim/L)));d.line(coord(q['p']),'#bc5476',max(1,round(2*dim/L)))
 t=fisico()
 for ix in obras().query(sh.box(x-L*.5,z-L*.5,x+L*.5,z+L*.5)):
  d.polygon(coord(t[ix,:,::2]),'#ebe7d5')
 for a in actualizacion():
  j=int(a['id'][:-1])-1;p=np.asarray(a['inicio'])
  if np.max(abs(p-[x,z]))>L*.54:continue
  u=np.array(a['normal']);v=np.array(a['salida'])
  d.line(coord([p,p-14*v]),'#ff9560',max(3,round(4*dim/L)))
  rotulo(d,*coord(p+v*6),a['id'])
 for e in caminos:
  p=np.array(e['p'])
  if not vis(p):continue
  d.line(coord(p),'#12263a',max(3,round(4*dim/L)));d.line(coord(p),'#6bffe7',max(1,round(2*dim/L)))
  rotulo(d,*coord(p[-1]),str(e['id']),'#b2ffdd',12)
 if tag:
  paso=100 if L<1000 else 200
  for i0 in range(int((x-L/2)//paso),int((x+L/2)//paso)+1):
   u,w=coord([i0*paso,z]);rotulo(d,u,0,str(i0*paso))
  for j0 in range(int((z-L/2)//paso),int((z+L/2)//paso)+1):
   u,w=coord([x,j0*paso]);rotulo(d,0,w,str(j0*paso))
 return im
if __name__=='__main__':
 for n,x,z,L in [('neva',8810,10000,1290),('luga',3670,6420,1020),('saba',4740,5480,600),('ms',6740,4380,810)]:
  detallar(x,z,L,720,True).save(D/(n+'.jpg'),quality=92)
