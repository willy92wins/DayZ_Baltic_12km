"""Menú impreso a dos tintas sobre papel de fibra expuesto al sol de la fachada."""
from pigmentos_v import *
from PIL import Image,ImageDraw,ImageFont
def carta(t):
 # Matrices nuevas de tinta. Composición tipográfica local sin incrustar las fuentes en el paquete.
 w,h=1024,1024
 g,u,v,f=grano(290,w,h)
 a,b,c=f(4,4),f(16,16),f(90,110)
 o=g.normal(0,1.9,u.shape)+f(164,490)*1.6+c*1.35
 edge=np.minimum.reduce([u,v,1-u,1-v])
 wear=np.clip(np.exp(-edge*16)*(.59+.14*b+.14*a+.09*c)+.14*a+.04*c,0,1)
 base=np.dstack((201-41*wear,185-61*wear,146-63*wear))
 # Doblez de archivo, zonas húmedas de absorción desigual y cantos quebradizos.
 fold=np.zeros_like(u)
 for z in [u-.494+.01*(v-.5)+.00031*b,v-.491-.009*u+.00036*c]:
  fold+=-27*np.exp(-((z-.0025)*183)**2)+29*np.exp(-((z+.0025)*253)**2)
 for x,y,r in ((.134,.115,.045),(.91,.237,.12),(.196,.956,.163),(.471,1.05,.11)):
  d=(np.hypot(u-x,v-y)-r)+.005*c+.021*b+.012*a
  q=np.clip(.53-11*d,0.,1.)+np.exp(-(d*111)**2)*.48
  base-=q[:,:,None]*A([18.,28.,21.])
 fox=np.maximum(0,(c*.8+.4*f(249)+.34*b)-2.4)
 base+=(o+fold+a*5.7+b*2.35-47*fox)[:,:,None]
 for k,ink in enumerate(((119,49,29),(37,50,45))):
  plate=Image.new('L',(w,h),0);d=ImageDraw.Draw(plate)
  def texto(x,y,txt,font,size,ap='mm'):
   ft=ImageFont.truetype(str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/(font+'.ttf')),size)
   d.text((x,y),txt,fill=255,font=ft,anchor=ap)
  if not k:
   for gap,lw in ((41,6),(52,2)):d.rectangle((gap,gap,w-1-gap,h-1-gap),outline=255,width=lw)
   texto(512,194,'MEREVAADE','timesbd',116)
   for i in range(3):
    d.line([(x,318+i*13+6*math.cos((x-512)*.035))for x in range(228,797)],fill=255,width=4)
   for y in (424,735):
    d.line((122,y,897,y),fill=255,width=3)
    d.rectangle((492,y-6,531,y+6),fill=255)
   texto(512,856,'SILLAMÄE','georgiab',44)
  else:
   texto(512,101,'K   O   H   V   I   K','georgiab',39)
   texto(512,276,'Avatud iga päev','georgiai',45)
   for i,(a1,a2)in enumerate([('Must kohv','0–15'),('Piimakohv','0–20'),('Tee sidruniga','0–10'),('Kaneelisai','0–12')]):
    y=477+i*66;texto(140,y,a1,'georgia',50,'lm');texto(885,y,a2,'georgia',50,'rm')
    for x in range(594,732,23):d.ellipse((x,y+12,x+4,y+16),fill=255)
   texto(512,921,'9.00     —     19.00','courbd',39)
  off=(np.indices((h,w))+A([.29*c+.48*b,.25*c+.23*a]))
  z=gaussian_filter(map_coordinates(A(plate,float)/255.,off,order=1),.46)
  z=np.clip(z*(.86+.044*c+.05*b+.06*a+.021*o-.25*wear),0.,1.)[:,:,None]
  base=base*(1-z)+z*(A(ink)+.75*o[:,:,None])
 key=compilar(t,'kohvik',base)
 return key,pathwin('dz/gear/consumables/data/loot_paper.rvmat'),.69
def papel(t):
 mat=carta(t)
 # Tablilla adosada al tabique. Solo se riza el borde inferior, lejos de las cabezas de las chinchetas.
 cx=-5.43;zc=1.521
 t.box('Base del menú','timber',(cx,3.368,zc),(.679,.024,.848),tier=3)
 vs=[];fs=[];uv={}
 a=[0,.036,.10,.34,.488,.501,.72,.90,.965,1.]
 b=[0,.033,.116,.391,.49,.502,.59,.79,.91,.957,.985,1.]
 for j,v in enumerate(b):
  for i,u in enumerate(a):
   x=cx+.62*(u-.5)+.009*(v-.5);z=zc+.791*(.5-v)+.007*(u-.5)
   if v==1:z+=[.023,.008,.0,.004,.0,.005,.002,.006,.008,.029][i]
   if u==1:x-=.003*(1+sin(j*.8))+.007*(j==9)
   y=3.353-.0015*sin(u*16+v*3)-.0018*cos(v*19)-.003*(j==5)-.003*(i==4)
   y-=max(v-.825,0.)**2*(1.16+.78*sin(5*u+.23))
   vs.append((x,min(3.355,y),z))
   if i*j:
    p=len(vs)-1;l=len(a)
    uv[len(fs)]=[(a[i-1],v),(u,v),(u,b[j-1]),(a[i-1],b[j-1])]
    fs.append((p-1,p,p-l,p-l-1))
 t.mesh('Carta del paseo',mat,vs,fs,tier=3,uv=uv,twosided=True)
 for x in (cx-.289,cx+.285):
  for z in (1.897,1.311):
   t.rod('Chincheta','oxide',(x,3.356,z),(x,3.35,z),.006,9,tier=1)
   t.rod('Chincheta','red',(x,3.35,z),(x,3.347,z),.008,12,.006,tier=1)
