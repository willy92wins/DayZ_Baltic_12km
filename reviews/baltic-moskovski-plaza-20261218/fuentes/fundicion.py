"""Mobiliario civil hecho para M01. Sección real a ras de jugador."""
from albanil import *
def cuello(f,camino,radio,k,n=6):
 # Un único tubo curvado con ingletes compartidos. Perfil en el plano x/z.
 p=f.p(camino)
 tang=np.diff(p,axis=0);tang=np.array([unit(u)for u in tang])
 an=np.linspace(0,2*pi,n+1)
 a=0
 for i,o in enumerate(p):
  t=unit(tang[max(0,i-1)]+tang[min(i,len(tang)-1)])
  giro=cross(f.v,t)
  rg=o+radio*(np.cos(an)[:,None]*giro+np.sin(an)[:,None]*f.v)
  if i:
   b=a+np.linalg.norm(o-p[i-1])
   lo,hi,L,H=BANDAS[k]
   uvx=np.arange(n+1)*2*pi*radio/(n*L)+.604
   y1=lo+6+(hi-lo-12)*i/(len(p)+1)
   y0=lo+6+(hi-lo-12)*(i-1)/(len(p)+1)
   for j in range(n):
    q=np.array([old[j],old[j+1],rg[j+1],rg[j]])
    uv=np.array([(uvx[j],y0/2048),(uvx[j+1],y0/2048),(uvx[j+1],y1/2048),(uvx[j],y1/2048)])
    f.m.face(q,k,q.mean(0)-(o+p[i-1])*.5,uv)
   a=b
  old=rg
def farola(m,pose):
 x,y,g,i=pose
 f=m.en(pose,nivel(x,y)-.004)
 m.group='Farolas de fundición'
 l=m.lod;alto=4.62 if i!=2 else 4.12
 if l<=2:
  cuerpo=[(-.113,.216),(.078,.216),(.083,.184),(.15,.168),(.71,.126),(.741,.148),(.796,.148),(.861,.099),(1.17,.085),(1.207,.065),(alto-.31,.050),(alto-.28,.076),(alto-.19,.076),(alto-.17,.057),(alto,.056),(alto+.082,.013)]
  pieza_cil(f,0,0,cuerpo,['cantera','negro','esmalte','esmalte','esmalte','negro','esmalte','esmalte','negro','esmalte','negro','esmalte','negro','esmalte','herrumbre'],10 if l==1 else 7)
 else:
  pieza_cil(f,0,0,[(-.09,.194),(.826,.107),(.86,.074),(alto,.058)],'esmalte',6)
 if l==1:
  f.box(-.111,.111,-.111,.111,-.017,.787,None,'castiron',True)
  f.box(-.064,.064,-.064,.064,.781,alto,None,'castiron',True)
  for t in range(8):
   th=pi*(t+.5)/4
   q=f.sub(a=th)
   q.beam((.166,0,.172),(.13,0,.701),.023,.018,'negro')
  # Puerta de registro, cerradura y dos tornillos en la peana.
  f.box(-.062,.062,-.164,-.101,.29,.494,'negro')
  f.panel(-.052,.052,.299,.485,-.166,'esmalte')
  for a in [.317,.466]:f.tube((0,-.165,a),(0,-.174,a),.009,'herrumbre',5)
 for j in ([-1,1] if i!=2 else [1]):
  rota=(i==1 and j>0)
  tira=.812 if i!=2 else .65
  z=alto-.45-(.04 if rota else 0)
  a=[(.0,alto-.82),(.164,alto-.565),(.359,alto-.351),(.568,alto-.234),(.759,alto-.217),(.91,alto-.297),(1.,alto-.478)]
  if l==1:
   pts=np.array(a)
   a=[pts[0],*np.stack([pts[:-1]*.735+pts[1:]*.265,pts[:-1]*.265+pts[1:]*.735],axis=1).reshape(-1,2),pts[-1]]
  if l>=3:a=[a[0],a[3],a[4],a[-1]]
  cuello(f,[(j*tira*h,0,s-.04*h*rota)for h,s in a],.039 if l<3 else .047,'herrumbre' if rota else 'esmalte',6 if l==1 else 5)
  xx=j*tira
  if l==1:
   ang=np.linspace(-.71,4.76,10)
   cuello(f,[(j*(.204+.153*cos(t)),0,alto-.42+.155*sin(t))for t in ang],.016,'esmalte',5)
   f.beam((.03*j,0,alto-.915),(.535*j*tira,0,alto-.286),.027,.023,'negro')
  if l<3:
   pieza_cil(f,xx,0,[(z-.257,.292),(z-.244,.302),(z-.219,.298),(z-.113,.122),(z-.105,.085),(z-.039,.081),(z-.023,.049)],['negro','herrumbre','esmalte','esmalte','negro','esmalte'],14 if l==1 else 8)
  else:
   pieza_cil(f,xx,0,[(z-.257,.286),(z-.095,.10),(z-.021,.053)],'esmalte',6)
  if not rota:
   # Globo opalino aplanado. La parte de entrada está por dentro de la campana.
   ring=[(z-.452,.040),(z-.426,.114),(z-.378,.174),(z-.306,.207),(z-.243,.209)]
   if l>1:ring=ring[::2]
   n=12 if l==1 else 6
   ang=np.linspace(0,pi*2,n+1)
   for ii,((h,r),(H,R)) in enumerate(pairwise(ring)):
    for t,b in pairwise(ang):
     st=np.array([[1851+(t/(2*pi))*176,2032-188*ii/(len(ring)-1)],[1851+(b/(2*pi))*176,2032-188*ii/(len(ring)-1)],
       [1851+(b/(2*pi))*176,2032-188*(ii+1)/(len(ring)-1)],[1851+(t/(2*pi))*176,2032-188*(ii+1)/(len(ring)-1)]])/2048.
     q=f.p([(xx+r*cos(t),r*sin(t),h),(xx+r*cos(b),r*sin(b),h),(xx+R*cos(b),R*sin(b),H),(xx+R*cos(t),R*sin(t),H)])
     m.face(q,'ornato',q.mean(0)-f.pt(xx,0,z-.253),st)
     if ii==0:m.face(f.p([(xx,0,h-.006),(xx+r*cos(b),r*sin(b),h),(xx+r*cos(t),r*sin(t),h)]),'negro',-UP)
   if l==1:
    f.box(xx-.191,xx+.191,-.15,.15,z-.316,z-.172,None,None,True)
    for dx in [-.044,.044]:
     cesta=f.sub(x=xx+dx,a=pi*.50)
     contorno=[(-.225,0,z-.241),(-.22,0,z-.307),(-.188,0,z-.389),(-.120,0,z-.439),(-.045,0,z-.466)]
     cuello(cesta,contorno+[(-a,0,b)for a,_,b in contorno[::-1]],.0078,'negro',4)
  elif l<3:
   f.tube((xx,0,z-.251),(xx,0,z-.341),.052,'herrumbre',8,.036)
   if l==1:
    for s in (-1,1):
     f.beam((xx+.024*s,0,z-.329),(xx+.048*s,-.013,z-.43+.011*s),.009,.008,'negro')
def pedestal(m,x,y,t):
 f=m.en((x,y,t),nivel(x,y))
 m.group='Papeleras'
 l=m.lod
 pieza_cil(f,0,0,[(-.054,.211),(.061,.21),(.086,.145),(.554,.234),(.624,.244)],
           ['cantera','negro','esmalte','herrumbre'],12 if l==1 else 8,False)
 n=12 if l==1 else 8
 for a,b in pairwise(np.linspace(0,2*pi,n+1)):
  def q(t,r,h):return f.pt(r*cos(t),r*sin(t),h)
  m.face([q(a,.244,.624),q(b,.244,.624),q(b,.205,.624),q(a,.205,.624)],'esmalte',UP)
  m.face([q(a,.205,.624),q(b,.205,.624),q(b,.17,.278),q(a,.17,.278)],'negro',f.pt(0,0,.55)-q(a,.21,.56))
  m.face([q(a,.17,.278),q(b,.17,.278),f.pt(0,0,.278)],'negro',UP)
  if l==1:
   f.beam((.15*cos(a),.15*sin(a),.104),(.233*cos(a),.233*sin(a),.54),.019,.014,'negro')
 if l==1:f.box(-.156,.156,-.156,.156,-.014,.576,None,'ironplate',True)
def asiento(m,pose):
 x,y,g,i=pose
 m.group='Banco '+str(i+1)
 l=m.lod
 base=m.en(pose,0)
 # Cada testero se apoya en el pavimento útil. Durmientes de apoyo de fundición y patas en curva.
 def suela(t,k):
  return nivel(*base.pt(t,k,0)[:2])
 z0=(suela(-.773,0)+suela(.773,0))*.5
 f=m.en(pose,z0)
 for j in [-1,1]:
  t=.773*j
  for s in [-1,1]:
   yy=.22*s
   dz=suela(t,yy)-z0
   if l<=2:
    f.box(t-.074,t+.074,yy-.056,yy+.056,dz-.023,dz+.05,'negro')
    f.beam((t,yy,dz+.022),(t,yy*.66,.298),.077,.06,'esmalte')
    f.beam((t,yy*.66,.298),(t,yy,.386),.064,.063,'esmalte')
   else:f.box(t-.036,t+.036,yy-.037,yy+.037,dz-.025,.39,'negro')
  f.box(t-.037,t+.037,-.264,.255,.35,.391,'negro')
  if l<=2:
   f.beam((t,.16,.28),(t,.365,.861),.056,.045,'esmalte')
   f.beam((t,-.211,.383),(t,-.193,.619),.035,.051,'esmalte')
   f.box(t-.044,t+.044,-.241,.288,.603,.645,'esmalte')
  if l==1:
   ang=np.linspace(-2.44,2.4,11)
   for a,b in pairwise(ang):
    f.beam((t,.103*cos(a)-.064,.230+.103*sin(a)),(t,.103*cos(b)-.064,.230+.103*sin(b)),.024,.019,'negro')
   f.tube((t-.05,.141,.32),(t+.05,.141,.32),.036,'herrumbre',8)
   f.box(t-.051,t+.051,-.23,.281,.645,.669,'tablilla',seed=i+j+12)
   f.box(t-.062,t+.062,-.25,.25,min(-.05,suela(t,0)-z0-.014),.394,None,'castiron',True)
   f.box(t-.047,t+.047,-.21,.225,.392,.638,None,'castiron',True)
 if l>=3:
  f.box(-1.04,1.04,-.251,.226,.398,.442,'lamas',seed=i)
  f.beam((0,.239,.458),(0,.342,.878),2.057,.05,'lamas')
  return
 for j,u in enumerate([-.236,-.118,0.,.118]):
  altura=.391+abs(u)*.046
  f.box(-1.045,1.045,u,u+.108,altura,altura+.049,'lamas',seed=j+2*i)
  if l==1:
   for t in [-.773,.773]:f.tube((t,u+.054,altura+.044),(t,u+.054,altura+.053),.012,'negro',6)
 for j in range(3):
  v=.219+.039*j;w=.496+.127*j
  xs=[(-1.046,1.046)]
  if i==1 and j==2:xs=[(-1.046,-.293),(.131,1.044)]
  for lo,hi in xs:
   f.section([(lo,w),(hi,w),(hi,w+.112),(lo,w+.112)],v,v+.047,'tablilla' if i==1 and j==1 else 'lamas')
  if l==1:
   for t in [-.773,.773]:f.tube((t,v+.006,w+.056),(t,v-.007,w+.056),.013,'herrumbre',6)
   if len(xs)==2:
    f.section([(-.293,w),(-.172,w+.012),(-.293,w+.043)],v+.002,v+.041,'tablilla')
    f.section([(.131,w+.024),(.131,w+.106),(.014,w+.087)],v+.005,v+.039,'tablilla')
 if l==1:
  f.box(-1.024,1.024,-.241,.217,.364,.435,None,'wood',True)
  f.beam((0,.23,.47),(0,.322,.861),2.038,.052,None,phys='wood',shade=True)
  f.beam((-.777,.125,.318),(.777,.125,.318),.036,.044,'herrumbre')
def hierro_patio(m):
 for p in LUZ:
  if clave(*p[:2])in PARTES[m.parte]:farola(m,p)
 if m.parte=='plazoleta':
  for p in ESPERA:asiento(m,p)
  for p in URNAS:pedestal(m,*p)
