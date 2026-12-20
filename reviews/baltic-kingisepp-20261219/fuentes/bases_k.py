"""Pasos continuos de los dos hitos. Rampas en cuñas y faldones bajo el terreno."""
from forma_k import *
def hilera(f,x,X,y,Y,z=0.,bajo=-2.,tec='concrete_ext',top='muelleK',base='sillarK',j=1):
 m=f.m
 f.box(x,X,y,Y,bajo,z,[None,None,base,base,base,base],'concrete',True)
 yy=np.linspace(y,Y,j+1)
 for a,b in pairwise(yy):
  p=f.p([[x,a,z],[X,a,z],[X,b,z],[x,b,z]])
  m.face(p,top,UP)
 losa(f,x,X,y,Y,z,tec)
def planta(m):
 mercado=m.k=='K01'
 f=m.en('Basamento · interior continuo')
 d=6.2 if mercado else 4.20
 hilera(f,-12,12,-d,d,0.,-1.42 if mercado else -2.13,'ceramic_tiles_int' if mercado else 'concrete_int','terrazoK'if mercado else'muelleK',j=3 if mercado else 2)
 if mercado:return
 # Andén interior y cuarto del pesador. Ninguna prolongación bajo la pista de carros.
 f=m.en('Contramuelle y suelo de la oficina')
 hilera(f,-12,12,4.2,5.92)
 hilera(f,-10.85,-4.65,5.92,7.77,tec='concrete_int')
 f=m.en('Encuentro con el andén curvo')
 borde=np.asarray(REP['labio'])
 for a,b in pairwise(borde):
  x,y,z=a;X,Y,H=b
  pts=f.p([[x,-4.2,0],[x,y-.024,z+.004],[X,Y-.024,H+.004],[X,-4.2,0]])
  # Cada extremo del andén es un nodo de la superficie física del modelo existente.
  for vs in (pts[[0,1,2]],pts[[0,2,3]]):
   m.prism(vs,-UP*1.89,None,'concrete',True)
   m.roadface(vs,'concrete_ext')
   m.face(vs,'muelleK',UP,banda_uv('muelleK',vs[:,0]/9.6+.31,.74+vs[:,1]/6.))
  A,B=pts[1:3]
  m.face([A,B,B-1.89*UP,A-1.89*UP],'sillarK',-V)
  if m.lod<=3:
   # Grueso canto de ajuste de acero envejecido. Se interrumpe en las juntas de dilatación.
   p=A+.012*U+.035*V;q=B-.012*U+.035*V
   m.face([p+.003*UP,q+.003*UP,q+.076*V+.003*UP,p+.076*V+.003*UP],'aceroK',UP)
 for n,t in ((-1,borde[0]),(1,borde[-1])):
  a=np.array([t[0],-4.2,0]);b=t+[0.,-.024,.004]
  m.face([a,b,b-1.89*UP,a-1.89*UP],'sillarK',U*n)
def valla(f,w,a,b,zA,zB,flancos=(-1,1),alto=.99,intervalo=1.87):
 m=f.m
 for side in flancos:
  x=(w-.083)*side
  v=max(2,math.ceil((b-a)/intervalo)+1)
  for y,z in zip(np.linspace(a,b,v),np.linspace(zA,zB,v)):
   if m.lod<4:
    f.box(x-.034,x+.034,y-.033,y+.033,z-.06,z+alto,'verdeK',None,True)
    if m.lod==1:f.box(x-.072,x+.072,y-.071,y+.071,z-.006,z+.044,'cobreK')
  q=f.p([[x-.035,a,zA+.01],[x-.035,b,zB+.01],[x-.035,b,zB+alto],[x-.035,a,zA+alto]])
  m.prism(q,.07*f.u,None,'guard')
  for h,rad,t in [(alto,.038,'verdeK'),(alto*.48,.023,'aceroK')]:
   if m.lod==1:f.tube((x,a,zA+h),(x,b,zB+h),rad,t,8)
   elif m.lod<4 or h==alto:viga(f,(x,a,zA+h),(x,b,zB+h),.064,.065,t)
  if m.lod<=3:viga(f,(x,a,zA+.054),(x,b,zB+.054),.134,.115,'sillarK')
def rampa(m,n,fondo,giro,l,pre,escalones=0,vallar=True):
 d=REP['accesos'][n]
 w=d['ancho']*.5;h,H=d['h']
 x,y=d['cen']
 f=m.en('Paso · '+n,x,y,0,giro)
 assert abs(f.pt(0,l,0)[:2]@f.v[:2]+fondo)<1.e-5
 t='concrete_stairs_ext' if escalones else 'concrete_ext'
 if pre>0:
  hilera(f,-w,w,l-pre,l,tec=t)
 b=l-pre
 if escalones:
  # Cantos prismáticos de peldaño y único plano de pisada, sin escalones de colisión.
  h=H=min(h,H);count=escalones
  alto=abs(h)/count
  assert .123<alto<.19 and b/count>.27
  if m.lod<=3:
   for j in range(count):
    v=h+(j+1)*alto
    a,A=j*b/count,(j+1)*b/count
    f.box(-w,w,a,A,-2.,v,['sillarK','sillarK','sillarK','sillarK',None,'sillarK'])
    if m.lod<=2:
     f.box(-w-.019,w+.019,a-.019,a+.06,v-.047,v+.003,'molduraK')
     if j in (0,count-1):f.box(-w+.18,w-.18,a+.062,a+.097,v+.004,v+.008,'senialK')
 else:
  assert max(abs(h),abs(H))/b<.149
 vs=f.p([[-w,0,h],[w,0,H],[w,b,0],[-w,b,0]])
 for p in (vs[[0,1,2]],vs[[0,2,3]]):
  m.prism(p,-2.14*UP,None,'concrete',True)
  m.roadface(p,t)
 if not escalones or m.lod>=4:
  for i in (0,1):
   q=vs[[0,i+1,i+2]]
   u=np.array([[-w,0],[w,0],[w,b],[-w,b]])[[0,i+1,i+2]]
   m.face(q,'muelleK',UP,banda_uv('muelleK',u[:,1]/9.6+.38,.5+u[:,0]/6.))
  for i,sgn in ((0,-f.v),(1,f.u),(3,-f.u)):
   p,q=vs[i],vs[(i+1)%4]
   m.face([p,q,q-2.14*UP,p-2.14*UP],'sillarK',sgn)
  if m.lod<=2 and b>2.6:
   for j in np.linspace(.10,.9,int(b/.89)):
    p,q=vs[0]*(1-j)+vs[3]*j,vs[1]*(1-j)+vs[2]*j
    # En el cambio de pendiente se conserva el nudo intermedio.
    r=vs[0]*(1-j)+vs[2]*j
    for A,B in [(p,r),(r,q)]:
     m.face([A+.005*UP,B+.005*UP,B+.016*f.v+.005*UP,A+.016*f.v+.005*UP],'colaK',UP)
 if vallar:
  for side,z in ((-1,h),(1,H)):
   valla(f,w,.08,b,z*(1-.08/b),0,(side,))
   if pre>.49 and n not in ('oficina','sur','norte'):valla(f,w,b+.01,l-.12,0,0,(side,))
def accesos(m):
 planta(m)
 if m.k=='K01':
  from borde_calle_k import central
  central(m)
  rampa(m,'ribera',6.2,180,4.28,1.64,7)
  rampa(m,'reparto',12,-90,6.50,1.55)
 else:
  rampa(m,'sur',12,-90,11.50,1.92)
  rampa(m,'norte',12,90,11.50,1.92)
  rampa(m,'oficina',5.92,180,3.20,0.,9)
  f=m.en('Cantos del patio de carga')
  for x,X in [(-11.98,-10.85),(-4.65,-1.74),(1.74,11.98)]:
   if m.lod<5:f.box(x,X,5.885,5.96,-.24,.014,'colaK')
   if m.lod<=3:
    for s in np.linspace(x+.28,X-.28,math.ceil((X-x)/2)):
     f.box(s-.11,s+.11,5.953,6.06,-.57,-.042,'grafitoK','rubber')
     if m.lod==1:
      for z in (-.433,-.153):f.circle(s,z,.031,6.063,'aceroK',6,1)
    f.box(x,X,5.82,5.888,.001,.009,'senialK')
if __name__=='__main__':
 for k in ('K01','K02'):
  m=Villa(1,k);accesos(m);print(m.counts())
