"""Carpinterías vistas de dentro y de fuera. El deterioro no suprime los vanos de paso."""
from forma_k import *
from fino_k import tramos,cerco
def cristal(f,x,X,h,H,y,i,rotura=0):
 m=f.m
 if m.lod>3:return
 if m.lod==1 and rotura:
  a=.21+.38*abs(sin(i*3.52));b=.48+.31*cos(i*4.73)
  trozos=[[(0,1),(a,1),(a*.66,.74),(.0,b)],[(1,0),(1,.82),(.85,.67)],[(0,0),(.46,0),(.18,.21)]]
  if rotura>1:trozos=trozos[1:2]
 else:trozos=[[(0,0),(1,0),(1,1),(0,1)]]
 for seg in trozos:
  uv=np.array(seg);p=np.array([[x+u*(X-x),y,h+v*(H-h)]for u,v in seg])
  f.face(p,'vidrio',-1,uv)
  f.face(p,'vidrio',1,uv)
def ventana(f,w,s,H,dh=0.,seed=1,n=4,nf=3,carp='verdeK',prof=.157,rotos=True,fiador=True,exterior=True):
 m=f.m;lo=m.lod;R=w/2;r=prof;a=-R;b=R;fondo=.31
 if lo>=5:
  for lado in (-1,1):f.panel(a,b,s,H,r,'ventana',lado)
  if dh>0:f.box(a,b,.024,.267,H-.006,H+dh,'hierroK')
  return
 for x in (a+.04,b-.04):f.box(x-.04,x+.04,r-.056,r+.055,s,H,carp,None,True)
 for z in [s+.04,H-.04]:f.box(a+.08,b-.08,r-.058,r+.059,z-.04,z+.04,carp,None,True)
 if exterior and lo<=3:
  f.box(a-.18,b+.18,-.204,.367,s-.153,s+.013,'sillarK',None,True)
  f.box(a-.17,b+.17,-.223,.083,s+.009,s+.041,'aceroK')
  if lo<=2:
   rastro(f,.0,max(.007,s-1.11),-.008,w+.22,min(1.11,s-.01),'humedad',bool(seed%2))
   if seed%3==2:rastro(f,a+.25,.03,-.011,.86,min(1.6,s-.04),'salitre')
 xs=np.linspace(a+.07,b-.07,n+1)
 zz=np.linspace(s+.07,H-.07,nf+1)
 if lo<4:
  for i,x in enumerate(xs[1:-1],1):
   if lo==3 and i%2==1 and n>3:continue
   p=.037 if i%2==0 else .022
   f.box(x-p,x+p,r-1.12*p,r+p,s+.064,H-.064,carp)
   if lo==1 and i%2==0:
    f.box(x-.017,x+.017,r-.055,r-.037,s+.07,H-.07,'molduraK')
  for j,z in enumerate(zz[1:-1],1):
   p=.041 if j==nf-1 else .018
   f.box(a+.065,b-.065,r-.049,r+.039,z-p,z+p,carp)
 if lo==1:
  for i,(x,X)in enumerate(pairwise(xs)):
   for j,(z,Z)in enumerate(pairwise(zz)):
    k=seed*485+31*i+113*j+3*i*j
    v=abs(sin(k*158.32))
    if rotos and v<.102:continue
    cristal(f,x,X,z,Z,r,k,(1+int(v<.18)) if rotos and v<.307 else 0)
    if lo==1 and k%13==2 and j==0:
     f.box(x+.028,x+.057,r+.036,r+.081,z+.18,z+.39,'aceroK')
     f.box(x-.006,x+.047,r+.013,r+.065,z+.169,z+.201,'aceroK')
     f.box(x-.006,x+.047,r+.013,r+.065,z+.36,z+.392,'aceroK')
 elif lo<=3:cristal(f,a+.012,b-.012,s+.03,H-.03,r,0)
 if dh>0:
  sections=tramos(m)
  b0=np.linspace(-R,R,sections+1)
  a0=H+dh*(1-(b0/R)**2)
  for j,((x,X),(u,v))in enumerate(zip(pairwise(b0),pairwise(a0))):
   if lo<=3 and j+seed!=10:
    p=[[x,r,H],[X,r,H],[X,r,v],[x,r,u]]
    if j==0:p.pop(-1)
    if j+2==len(b0):p.pop(2)
    for side in (-1,1):f.face(p,'vidrio',side)
   cerco(f,x,X,u,v,r,carp)
  if lo<=2:
   for x in xs[1:-1]:
    h=dh*(1-(x/R)**2)
    viga(f,(x*.53,r,H-.014),(x,r,H+h-.012),.075,.050,carp)
 if fiador:
  # El cerco impide trepar a través del marco. Fuego y visión conservan su propio volumen.
  f.box(a,b,r-.036,r+.038,s,H+dh*.53,None,'glass_house')
  f.box(a,b,r-.043,r+.046,s,H+dh*.53,None,'guard')
def hojas(f,w,h,vid=False,c='puertaK',long=None,ex=True):
 m=f.m
 l=m.lod
 ancho=(w*.50+.056) if long is None else long
 y=-.316 if ex else .04
 if l<=3:
  f.box(-w/2-ancho-.14,w/2+ancho+.14,y-.035,y+.336,h+.09,h+.218,'hierroK',None,True)
  f.box(-w/2-ancho-.16,w/2+ancho+.16,y-.064,y+.343,h+.212,h+.256,'aceroK')
 for sg in (-1,1):
  x=sg*(w/2+.033+ancho/2)
  a=x-ancho*.5;b=x+ancho*.5
  hh=h-.041
  ref=f.sub(x,y,.0)
  if vid:
   f.box(a,b,y,y+.092,.052,1.12,c,'wood',True)
   f.box(a,b,y,y+.092,hh-.18,hh,c,'wood',True)
   if l<=3:ventana(ref,ancho-.18,1.12,hh-.18,seed=int(h*10+sg),n=2,nf=2,prof=.073,fiador=False,exterior=False)
   else:f.box(a,b,y,y+.092,1.12,hh-.18,'ventana')
   f.box(a,b,y+.026,y+.084,1.12,hh-.18,None,'glass_house')
  else:
   if l<=2:
    nn=1;xx=np.linspace(a+.003,b-.003,nn+1)
    for j,(x0,x1)in enumerate(pairwise(xx)):
     pp=np.array([.048,hh])
     for r,(z,Z)in enumerate(pairwise(pp)):
      f.box(x0,x1,y,y+.116,z,Z,c,seed=.07*sg)
    f.box(a,b,y+.009,y+.104,.04,hh,None,'wood',True)
   else:f.box(a,b,y,y+.116,.04,hh,c)
  if l<=3:
   for u in (a+.041,b-.041):
    f.box(u-.043,u+.043,y-.024,y+.117,.048,hh,'verdeK',None,vid)
   for z in ([.154,1.01,hh-.11]if vid else[.193,hh*.48,hh-.135]):
    f.box(a+.014,b-.014,y-.043,y+.001,z-.06,z+.06,'hierroK')
    pernos(f,[(a+.14,z),(b-.14,z)],y-.046)
   f.box(a+.077,b-.077,y-.011,y+.01,.052,.25,'aceroK')
   if not vid:
    for z,Z in [(.273,hh*.48-.085),(hh*.48+.082,hh-.207)]:
     a0,b0=(a+.08,b-.08)if sg<0 else(b-.08,a+.08)
     viga(f,(a0,y-.027,z),(b0,y-.027,Z),.04,.105,'verdeK')
   if l==1:
    for u in (a+.19,b-.19):
     f.box(u-.045,u+.045,y-.061,y+.048,hh-.313,h+.18,'cobreK')
     f.tube((u,y-.089,h+.163),(u,y-.045,h+.163),.10,'grafitoK',12 if l==1 else 8)
     pernos(f,[(u,h+.163),(u,hh-.221)],y-.093,.025,'aceroK')
    u=x-sg*(ancho/2-.157)
    arco_tubo(f,[(u,y-.048,1.0),(u,y-.127,1.02),(u,y-.127,1.33),(u,y-.025,1.35)],.019,'aceroK')
    if not vid:rastro(f,x,hh*.53,y-.049,ancho*.71,.51,'estiba')
def reja(f,w,h,base):
 if f.m.lod>3:return
 for x in np.linspace(-w/2,w/2,int(w/.19)+1):
  if f.m.lod==1:f.box(x-.014,x+.014,-.136,-.105,base,base+h,'hierroK')
  else:
   for s in (-1,1):f.panel(x-.014,x+.014,base,base+h,-.125,'hierroK',s)
 for z in (base+.19,base+h-.19):
  f.box(-w/2-.157,w/2+.157,-.158,-.123,z-.021,z+.021,'aceroK')
