from resaltes import *
from scipy.ndimage import gaussian_filter as ga,distance_transform_edt as edt
# Franja de 3 a 5 m en los giros donde alternan las diagonales del terreno.
sitios={
 16821774:(9036,7944,35,'Chórnaya · brazo norte'),
 16821048:(7986,90,32,'Mshaga · cauce sur'),
 16819708:(5418,1944,31,'Chórnaya · curva sur'),
 16818405:(2658,480,29,'Chórnaya · brazo oeste'),
 16820613:(7506,6534,29,'Orédezh · codo'),
 16821310:(8223,6696,26,'Orédezh · junto al tren'),
 16823665:(11100,8730,27,'Mgá · orilla sur'),
 16822627:(10098,8532,28,'Tosna · garganta'),
 16820538:(7440,9811,20,'Laguna del norte'),
 16821152:(8040,7987,21,'Laguna del bosque'),
 16823928:(11245,8349,17,'Laguna oriental'),
 16821103:(8010,8921,19,'Laguna del talud'),
 16821662:(8880,8832,18,'Laguna alta')}
def relieve2(i,b,T):
 x,z,r,n=sitios[i];v=2*r+20;step=.25;h=int(2*v)+1
 xx,zz=np.meshgrid(x+np.arange(-h,h+1)*step,z-np.arange(-h,h+1)*step)
 n=len(xx);R=h*step
 gt=suelo(T,xx,zz);init=suelo(G0,xx,zz)
 w=raster(zonaT('vista',x,z,R),x,z,step,n)
 g=raster(zonaT('gravaV',x,z,R),x,z,step,n)
 u=raster(zonaT('agua',x,z,R),x,z,step,n)
 y=raster(b,x,z,step,n)if b is not None else -80
 return xx,zz,gt,init,w,g,u,y,step
def curva(i,T):
 x,z,r,n=sitios[i]
 xx,zz,t,ant,w,g,u,_,st=relieve2(i,None,T)
 wet=w>np.maximum(t,g)
 orig=w>np.maximum(ant,g)
 ambos=(w>-60)&(u>-60)
 if not np.any(wet):return np.empty((0,3,3))
 level=w[tuple(edt(~ambos,return_distances=False,return_indices=True))]
 l=ga(level,1.3/st)
 # Eje suave con una banda de grava que se pierde antes del núcleo mojado.
 grande=i in (16821774,16819708,16821048,16818405)
 lago=i in (16820538,16821152,16823928,16821103,16821662)
 p=ga(wet.astype(float),(3.62 if grande else 2.45)/st);p0=ga(orig.astype(float),(3.26 if grande else 2.1)/st)
 per=.45*p+.55*p0
 sec=np.sin(.64*xx-.37*zz)+.64*np.sin(.66*zz+.32*xx)+.47*np.cos(.92*xx+.57*zz)
 aa=(.508 if grande else .475 if lago else .425)+.016*sec
 target=l+np.clip((aa-per)*1.78,-.90,.325)
 # No estrechar el paso donde el cauce tiene menos de 4 m.
 d=edt(orig)*st;paso=edt(wet)*st
 keep=ndi.maximum_filter(paso,39)
 f=fade((d-(1.26 if grande else .51))/.92)
 if not lago:f=np.maximum(f,fade((3.3-keep)/1.25)*fade((d-.04)/.5))
 top=np.minimum(target,l+.49-1.42*f)
 # La banqueta se adapta a la ladera original. Retirarla gradualmente bajo la superficie en los bordes.
 dist=edt(~wet)*st
 banda=fade((r-np.hypot(xx-x,zz-z))/6.0)*fade((3.11-dist)/1.74)*fade((4.25-paso)/1.89)
 if not lago:banda*=fade((keep-1.99)/1.04)
 banda*=fade((l+.54-t)/.32)
 for k in ('rail','firme','gravaV'):
  obj=zonaT(k,x,z,r+9)
  if len(obj):
   flag=raster(obj,x,z,st,len(t))>-60
   if flag.any():banda*=fade((edt(~flag)*st-2.2)/2.3)
 # No insertar grava sobre zonas de reserva o de navegación.
 hold=M['reserva']|M['navegable']|M['humedal']|M['nucleo']|M['apoyos']
 block=hold[where(xx,zz)]
 if block.any():banda*=fade((edt(~block)*st-1.21)/2.72)
 # Pie de grava cóncavo en el lado de tierra, sin dejar una segunda cresta al retirarse.
 mezcla=fade((dist-.72)/1.84)
 top=top+mezcla*(np.minimum(t-.135,top)-top)
 fuera=ndi.maximum_filter(ndi.gaussian_filter((orig|wet).astype(float),.5/st),3)
 top=np.minimum(top,np.maximum(l+.226,t+.226-.14*mezcla))
 if i==16822627:banda*=fade((paso+keep-3.5)/1.32)
 objetivo=t-.17+banda*(top-t+.17)
 # Limitar el espesor al entrar en el agua y mantener sumergida la arista interior.
 objetivo=np.minimum(objetivo,t+2.25)
 # Corregir charquitos aislados por el solape entre la grava y el suelo original.
 for j in range(3):
  v0=objetivo[::3,::3]
  rx,rz=np.meshgrid(np.arange(len(t))/3,np.arange(len(t))/3)
  val=ndi.map_coordinates(v0,[rz,rx],order=1,mode='nearest')
  zonas,num=ndi.label(wet&(val<w))
  areas=np.bincount(zonas.ravel());minor=(areas[zonas]<690)&(zonas>0)
  if not minor.any():break
  a=fade((1.68-edt(~minor)*st)/1.08)*fade((banda-.08)/.32)
  objetivo=objetivo+np.maximum(0,l+.14-objetivo)*a
 cap=objetivo[::3,::3].copy();xx=xx[::3,::3];zz=zz[::3,::3];base=t[::3,::3]
 vertices=np.stack([xx,cap,zz],2).reshape(-1,3)
 ix=np.asarray(st31.strip_faces(*cap.shape));s=vertices[ix]
 dif=(cap-base).ravel()[ix]
 valid=(dif.max(1)>-.13)&(dif.mean(1)>-.154)
 s=s[valid];assert len(s)<4850,(i,len(s))
 return s
def controle(i,b,T,calc=True):
 x,z,r,n=sitios[i];xx,zz,t,ant,w,g,u,y,step=relieve2(i,b,T)
 base=np.maximum(t,g);wet=w>base
 v=np.maximum(y,base);new=w>v
 before=w>np.maximum(ant,g)
 d=edt(before)*step
 m=(before&~new)
 # No producir tapones ni elevar la parte central. Los componentes diminutos se revisan aparte.
 def cuerpos(a):return sum(np.bincount(ndi.label(a)[0].ravel())[1:]>18)
 result=dict(viejo=int(before.sum()),previo=int(wet.sum()),actual=int(new.sum()),ocupado=int(m.sum()),maxmetro=float(d[m].max()) if m.any()else 0.,ramas=[int(cuerpos(q))for q in (before,wet,new)])
 print(i,n,len(b),result['ocupado'],round(result['maxmetro'],2),result['ramas'])
 return result
def prelim():
 root=D/'arenas4';root.mkdir(exist_ok=True)
 T=np.load(D/'ribazos/relieve.npy')
 for i in sitios:
  b=curva(i,T);np.save(root/(str(i)+'.npy'),b);controle(i,b,T)
def plano(folder,fn,T):
 lim=294;tab=np.full((4*(lim+27),4*(lim+3),3),239,'u1')
 for j,i in enumerate(sitios):
  x,z,r,n=sitios[i];a,w,g=relieve(x,z,r,lim,T);b=np.load(folder/(str(i)+'.npy'))
  y=raster(b,x,z,r*2/(lim-1),lim);f=np.maximum.reduce([a,y,g]);p,q=(j//4)*(lim+27)+25,(j%4)*(lim+3)
  tab[p:p+lim,q:q+lim]=colores(np.maximum(w,f),w-f,r*2/(lim-1),np.median(w[w>f]))
 im=Image.fromarray(tab);g=ImageDraw.Draw(im);font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',16)
 for j,(_,_,_,n) in enumerate(sitios.values()):g.text(((j%4)*(lim+3)+5,(j//4)*(lim+27)+1),n,fill=(35,59,68),font=font)
 im.save(D/(fn+'.png'))
if __name__=='__main__':prelim();plano(D/'arenas4','orillas4',np.load(D/'ribazos/relieve.npy'))
