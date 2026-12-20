"""Talla exterior de una sola pieza. Cara posterior enterrada en la fábrica."""
from fabrica import *
def moldura(f,x,z,r,n):
 # Sección de la arquivolta por la cara visible, con un chaflán a 39 grados.
 # Ninguna de sus aristas queda dentro de la otra banda.
 perfil=[(r-.023,.007),(r-.023,-.148),(r+.125,-.148),(r+.177,-.190),(r+.249,-.190),(r+.249,.006)]
 n=max(n,14) if f.m.lod==1 else n
 arcos=np.linspace(0,pi,n+1)
 def p(a,R,v):return f.pt(x+R*cos(a),v,z+R*sin(a))
 def uv(a,d):return [a*.431+.105*x,(334+d*265.)/2048.]
 dist=0.
 for (R,v),(S,w) in zip(perfil,perfil[1:]):
  t=dist+hypot(S-R,w-v)
  for a,b in zip(arcos,arcos[1:]):
   q=coords([p(a,R,v),p(a,S,w),p(b,S,w),p(b,R,v)])
   aa=(a+b)*.5
   n=(w-v)*(f.u*cos(aa)+Z*sin(aa))-(S-R)*f.v
   f.m.face(q,'marfil',n,[uv(a,dist),uv(a,t),uv(b,t),uv(b,dist)])
  dist=t
def jamba_ventana(f,x,z,h):
 # Vierteaguas y dintel existentes cierran ambas testas. El cerco exterior queda sobre el revoco.
 points=[(-.083,.004),(-.038,-.069),(.039,-.069),(.083,.004)]
 for i,((a,b),(c,d))in enumerate(zip(points,points[1:])):
  q=f.p([[x+a,b,z],[x+c,d,z],[x+c,d,h],[x+a,b,h]])
  # La arista de contacto es aguda. Las dos aristas delanteras están escuadradas.
  f.m.face(q,'marfil',f.u*(d-b)-f.v*(c-a),[[0,.176+i*.022],[0,.198+i*.022],[.738,.198+i*.022],[.738,.176+i*.022]])
def cruz(f,x,z,h,num):
 # Dos tablones de recuperación que apoyan en la propia tabla de cierre.
 # Los extremos de cada uno reciben un clavo de cabeza ancha.
 sg=-1 if num==6 else 1
 a=f.pt(x-sg*.605,.193,z+.34)
 b=f.pt(x+sg*.612,.193,h-.245)
 f.m.beam(a,b,.157,.051,'madera',f.v)
 p=f.pt(x-.656,.145,h-(.713 if sg<0 else .798))
 q=f.pt(x+.644,.145,h-(.795 if sg<0 else .665))
 f.m.beam(p,q,.142,.047,'roble',f.v)
 for c,d,t in ((a,b,.027),(p,q,.026)):
  for k in (.048,.925):
   r=c*(1-k)+d*k-f.v*t
   f.m.face([r+.015*(cos(v)*f.u+sin(v)*Z) for v in (0,pi/2,pi,3*pi/2)],'hierro',-f.v)
def marco_placa(f):
 # Rótulos con trasera negra y doble fijación a los montantes, fuera de la zona de paso.
 for a,b in ((.020,.151),(.208,.306)):
  f.box(-1.348,1.348,a,b,3.546,3.899,'pino')
