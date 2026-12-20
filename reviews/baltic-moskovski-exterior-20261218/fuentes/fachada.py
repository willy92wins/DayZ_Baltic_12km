"""Mapa del revoco por superficies construidas, en metros. Las marcas siguen las cornisas,
vierteaguas y bajantes reales de cada paño."""
from materia import *
# Frentes de alas, extremos, cuerpos altos, cuerpos laterales, zócalo de torre y paños del reloj.
def recta(i):
 if i<6:
  u=(i%3)*1365
  return u,1024*(i//3),1365+(i%3==2),1024,(-6.60,6.60,-.50,6.28)
 if i<8:return (i-6)*1536,2048,1536,1280,(-6.50,6.50,-.53,10.55)
 if i<10:return (i-8)*2048,3328,2048,768,(-6.73,6.73,5.55,9.74)
 i-=10
 return 3072+(i%2)*512,2048+(i//2)*640,512,640,(-2.51,2.51,9.18,14.82)
def proyeccion(g,q):
 a,b,h=q.mean(0)
 x,y,z=q.T
 if abs(np.ptp(x))<.000001 and abs(a)>18.4:
  i,u=(4,-y) if a<0 else (5,y)
 elif abs(np.ptp(y))<.000001 and abs(a)>6.18 and abs(b)>5.8 or g.startswith(('Galería · fachada','Equipajes · fachada')):
  e=a>0;n=b>0
  i=int(e)+2*int(n)
  u=(x-12.35*(1 if e else -1))*(-1 if n else 1)
 elif g=='Plaza · acceso oeste':i,u=4,-y
 elif g=='Equipajes · cierre este':i,u=5,y
 elif g.startswith('Torre'):
  k=np.argmin(np.ptp(q,axis=0))
  dy=y+2.95
  if k==1:i,u=(10,x)if b< -2.95 else (12,-x)
  elif k==0:i,u=(11,dy) if a>0 else (13,-dy)
  else:
   return np.column_stack([.875+x*.022,.59+(y+2.95)*.015])
 elif abs(np.ptp(x))<1e-6 and abs(abs(a)-6.2)<.55 and z.min()>5.54 and z.max()<9.6:
  i,u=(8,-y) if a<0 else (9,y)
 elif abs(np.ptp(x))<1e-6 and abs(abs(a)-6.2)<.55:
  i,u=(7,-y*.95)if a<0 else (6,y*.95)
 elif b<0:i,u=6,x
 else:i,u=7,-x
 X,Y,w,d,(l,r,B,H)=recta(i)
 uv=np.column_stack([X+w*(u-l)/(r-l),Y+d*(H-z)/(H-B)])
 if not ((uv.min(0)>=[X+2,Y+2]).all() and (uv.max(0)<=[X+w-2,Y+d-2]).all()):
  raise ValueError((g,i,q.round(3),uv.round(1)))
 return uv/4096.
def panel(i,plaza=True):
 X,Y,w,h,(l,r,b,H)=recta(i)
 s=h,w
 R=np.random.default_rng(4332+i*387)
 X,Y=ejes(s);x=(X+.5)*((r-l)/w)+l;z=H-(Y+.5)*((H-b)/h)
 por=R.standard_normal(s,dtype=F)
 fino=ruido(R,s,2.4)
 tex=fractal(R,s,[(7,.49),(3,.31),(1.6,.18)])
 man=fractal(R,s,[(312,.48),(152,.31),(53,.22),(22,.15),(10,.081)])
 mota=fractal(R,s,[(87,.7),(34,.46),(15,.31),(7,.22),(3,.12)])+.115*fino
 rain=lluvia(R,s)
 stream=.63*ruido(R,s,15,243)+.37*ruido(R,s,4,125)+.21*ruido(R,s,1.8,45)
 cra=ndi.gaussian_filter(rotura(s,1115+i*3,9 if i<10 else 4,.66),.48)
 def dec(t,w):return np.exp(-np.abs(t)*(1./w))
 def bul(x0,z0,L,D):return np.exp(-((x-x0)/L)**2-((z-z0)/D)**2)
 def fr(a,b,c,d,soft=.045):return escalon(-soft,.015,np.minimum(np.minimum(x-a,b-x),np.minimum(z-c,d-z)))
 top=5.43 if i<6 else 8.90 if i<10 else 13.99
 envel=np.maximum(0,top-z)
 oc=dec(top-z,.16)*.24+dec(top-z,.032)*.13
 hum=escalon(.38,1.71,rain+.34*man)*dec(envel,.84)*1.12
 oc=np.broadcast_to(oc,s).copy()
 ox=np.zeros(s,dtype=F)
 base=dec(z-.88,.47)
 hum+=np.broadcast_to(base,s)*(.33+.32*sat(mota+.5))
 fallo=.22*base+.18*hum+0*x
 des=np.zeros(s,dtype=F)
 # Pendiente del agua bajo apoyos, alféizares y guardapolvos.
 def chorro(x0,h0,ancho,longitud,w=1.):
  a=x-x0+.007*mota+.006*rain
  return dec(a,ancho)*dec(np.maximum(0,h0-z),longitud)*escalon(h0+.015,h0-.035,z)*w*sat(.79+.51*stream+.31*rain)
 def contacto(a,b,c,d,r=.124):
  return dec(np.hypot(np.maximum(0,np.maximum(a-x,x-b)),np.maximum(0,np.maximum(c-z,z-d))),r)
 if i<6:
  pos=([-4.194,-1.398,1.398,4.194] if i<4 else [-1.69,1.295,4.28] if i==4 else [-3.75,0.,3.75])
  for j,u in enumerate(pos):
   oc+=.25*contacto(u-.80,u+.80,1.101,4.168,.068)
   oc+=.084*contacto(u-.95,u+.95,4.12,4.20,.089)
   for dir in (-1,1):
    hum+=chorro(u+dir*.84,4.185,.047,.74,.56)
    hum+=chorro(u+dir*.715,1.117,.085,.293,.8)
    fallo+=bul(u+dir*.744,1.15,.42,.31)*(.18+.21*R.random())
    fallo+=bul(u+dir*.85,4.14,.36,.33)*(.14+.24*R.random())
    if (i,j,dir) in [(0,2,1),(3,1,-1),(5,0,1),(1,3,-1),(4,1,-1)]:
     a=chorro(u+dir*.84,4.2,.091,1.71)
     ox+=a*.53;fallo+=a*.29
  if i<4:
   k=[-1,1,1,-1][i];p=k*5.036
   oc+=dec(x-p,.095)*.24+dec(x-k*5.88,.24)*.22
   hum+=bul(p,2.31,.32,4.81)*.61
   ox+=chorro(p,5.31,.10,4.,.70)
   for altura in [4.72,2.24]:ox+=chorro(p,altura,.048,.58)
   fallo+=bul(p,1.07 if i==0 else .7,.50,.92)*.88
   if i==0:
    # El tubo roto descarga sobre el encuentro de granito y revoco.
    des+=bul(p+.14,1.156,.335,.396)*1.41
    hum+=bul(p+.2,1.044,.48,1.)*1.29
   if i in (0,1):
    centro=-k*5.237
    oc+=contacto(centro-.098,centro+.098,2.22,4.36,.136)*.47
    hum+=chorro(centro,4.53,.237,1.96,.97)
    ox+=chorro(centro,2.35,.052,.78,.85)
    oc+=fr(centro-1.10,centro+1.10,.75,4.461,.35)*.095
  else:
   oc+=.23*dec(abs(x)-5.88,.225)
  if i==4:
   oc+=contacto(-6.3,-3.324,-.1,4.018)*.32
   ox+=chorro(-3.317,4.14,.085,1.401)
   hum+=chorro(-3.045,2.174,.054,1.26,.62)
   fallo+=bul(-3.05,1.08,.40,.68)*.59
  if i in (1,5,3):
   # Gran bloque de pintura reparada sobre el muro ciego del servicio.
   des+=fr(1.079,3.124,.98,2.87,.07)*.105
 elif i<8:
  for a in [-5.893,-1.94,1.94,5.893]:
   oc+=dec(abs(x-a)-.224,.134)*.198*escalon(7.98,7.63,z)
   hum+=chorro(a-.22,7.05,.081,2.13,.77)+chorro(a+.22,7.05,.081,2.10,.64)
   fallo+=bul(a,1.255,.57,1.109)*.47
   if i==6:
    oc+=contacto(a-.2,a+.2,2.25,4.422,.152)*.39
    ox+=chorro(a+.108,2.33,.038,.62,.92)
    ox+=chorro(a-.114,2.37,.054,.89,.83)
    hum+=chorro(a,4.44,.224,1.17,1.1)
  for a in (-3.88,0,3.88):
   d=np.hypot(x-a,np.maximum(z-5.248,0))
   oc+=dec(d-1.616,.09)*.243*escalon(1.,1.4,z)
   hum+=chorro(a-.421,6.793,.193,.42,.44)
  oc+=dec(z-7.212,.17)*.21+dec(z-8.51,.19)*.195+contacto(-5.279,5.279,7.475,8.361,.137)*.14
  if i==6:oc+=dec(z-4.348,.74)*.27
  for a in (-5.21,5.21):ox+=chorro(a,7.45,.064,.819,.37)
 elif i<10:
  oc+=dec(z-(7.64-abs(x)*.25),.184)*.24
  hum+=dec(z-(7.64-abs(x)*.25),.51)*(.5+rain*.28)
 else:
  oc+=dec(np.hypot(x,z-12.437)-1.393,.098)*.31+dec(abs(x)-1.659,.15)*.25
  hum+=chorro(0,11.081,.089,.38,.78)
  ox+=chorro(.107,11.132,.043,.487,.43)
 # Focos aislados dibujados a escala, no un mosaico por metro.
 foco=[[(4.98,4.54,.695,.812,1.32),(-.26,1.18,.838,.362,.719)],
  [(-5.68,2.84,.77,1.49,1.27),(1.051,5.136,.773,.452,.67)],
  [(4.18,4.76,.66,.85,1.25),(-2.71,1.23,.971,.55,.72)],
  [(-3.15,3.48,.61,1.22,1.31),(3.8,1.10,1.395,.322,.84)],
  [(-2.72,4.43,.655,.46,1.0),(2.65,1.354,.85,.656,.65)],
  [(1.89,2.591,.946,1.06,1.41),(-2.22,1.179,.75,.45,.799)],
  [(-5.53,6.35,.714,.57,.957),(2.21,1.38,.38,.89,.783)],
  [(-5.134,3.11,.63,1.14,1.16),(2.132,7.132,.968,.45,.69)]]
 if i<8:
  for vals in foco[i]:des+=bul(*vals[:4])*vals[-1]
 if i in (8,9):des+=bul(3.41 if i==9 else -5.215,7.815,1.043,.927)*1.182
 if i>=10:fallo+=bul(-1.351,13.191,.32,.502)*.58
 c=mezcla(color([177,144,99]),color([199,176,139]),sat(.40+.41*man+.15*rain+.17*mota))
 c=tono(c,9.1*man+5.73*por+4.0*tex+2.91*rain-(i%3)*1.6)
 c=mezcla(c,color([153,132,100]),fr(-6.71,6.61,.91,1.55,.18)*.18)
 mojado=sat(hum*(.92+.32*stream+.28*man)+.39*escalon(.83,1.77,stream+.54*man))
 c=mezcla(c,tono(color([75,71,55]),mota*8.+tex*12.23),mojado*.545)
 c=mezcla(c,tono(color([113,64,33]),tex*6.13+rain*9),sat(ox)*.82)
 # La cal, el mortero y el ladrillo se descubren por capas. El mortero tiene espesor real en la normal.
 deterioro=des+.71*fallo+.28*mojado+.19*cra+.28*mota+.127*man+.069*rain+.049*tex+.034*por
 pelado=escalon(.688,.774,deterioro)
 levantado=escalon(.954,1.011,deterioro)
 ladr=escalon(1.217,1.296,deterioro+.088*mota)
 canto=escalon(.632,.67,deterioro)-pelado
 pix=(r-l)/w
 colores,relieve=ladrillos((x+.0016*tex)/pix+13,(z+.00165*tex+.001*rain)/pix+7,.257/pix,.084/pix,.38*tex+.152*por)
 c=mezcla(c,tono(color([183,170,146]),por*11.+mota*9+tex*9),pelado)
 c=mezcla(c,tono(color([129,117,99]),por*9+tex*16.+mota*15),levantado)
 c=mezcla(c,colores,ladr)
 c*=np.clip(1.-oc-.095*canto-.135*levantado*(1.-ladr)-cra*(.44+.17*escalon(.54,1.,deterioro))-.16*base,.29,1.)[...,None]
 ht=.059*por+.072*fino+.131*tex+.186*man+.049*rain-.169*pelado-.533*levantado-1.36*ladr+ladr*relieve*.76-.46*cra+.143*canto
 if plaza and i==4:
  # Con el sol de costado, el relieve de la cal sana competía con las faltas
  # de mortero en la plaza. Mantener el espesor de las roturas y el escurrido.
  borde=np.minimum(np.minimum(X,Y),np.minimum(w-1-X,h-1-Y))
  sana=(1-escalon(.49,.84,deterioro))*escalon(9.,19.,borde)
  ht-=sana*(.028*por+.039*fino+.074*tex+.034*man)
 ru=np.clip(.821+.058*pelado+.023*man-.061*mojado-.013*rain+.022*tex,.55,.998)
 spec=3.10+1.26*sat(fino)+1.5*mojado+1.2*levantado
 return entero(c),ht,ru,spec
def revocar(dest):
 s=(4096,4096);c=np.zeros(s+(3,),np.uint8)
 h,r,q=(np.zeros(s,dtype=F)for _ in range(3))
 footprint=np.zeros(s,dtype='uint8')
 for i in range(14):
  X,Y,w,d,_=recta(i)
  sl=np.s_[Y:Y+d,X:X+w];footprint[sl]+=1
  c[sl],h[sl],r[sl],q[sl]=panel(i)
 assert np.all(footprint==1)
 escribir(dest,'revoco',c,h,r,q,1.24)
if __name__=='__main__':
 dest=T/sys.argv[1]/'texturas';dest.mkdir(parents=True,exist_ok=True)
 revocar(dest)
