from rotulista_k import *
def hoja_trepadora(s):
 h,w=s;r=np.random.default_rng(349)
 im=Image.new('RGBA',(w,h),(64,74,45,0));d=ImageDraw.Draw(im)
 def rama(x,y,a,m,res):
  for i in range(m):
   u,v=math.sin(a),math.cos(a)
   j=r.uniform(12,21)
   X=x+u*j;Y=y+v*j
   if min(X,w-X,Y,h-Y)<22:break
   d.line([(x,y),(X,Y)],(63,52,30,232),res+1)
   if res and i<m*.82 and r.random()<.30:rama(X,Y,a+r.choice([-1,1])*r.uniform(.6,1.3),int((m-i)*.51)+2,res-1)
   x,y=X,Y
   a=a*.87+r.uniform(-.42,.42)
   if r.random()<.22:continue
   for sign in (-1,1):
    if r.random()<.28:continue
    q=a+sign*r.uniform(.65,1.62);u,v=math.sin(q),math.cos(q)
    largo=r.uniform(11,25);f=r.uniform(.48,1.27)
    def p(i,j=0):return x+largo*(u*i-v*j),y+largo*(v*i+u*j)
    d.polygon([p(0),p(.15,-.4),p(.39,-.31),p(.51,-.47),p(.63,-.25),p(1.09),p(.67,.24),p(.58,.42),p(.41,.28),p(.20,.39)],tuple(int(z*f)for z in [87,95,48])+(252,))
    d.polygon([p(.03),p(.17,.28),p(.53,.37),p(1)],tuple(int(z*f)for z in [61,71,37])+(232,))
    d.line([p(.0),p(.72,.02)],(126,127,68,227),1)
 # Las guías parten de grietas con alturas y caídas distintas.
 for x,y,z,n in [(167,78,27,3),(329,34,36,6),(662,68,16,2),(786,42,25,4)]:
  for i in range(n):
   dx=r.uniform(-35,35)
   rama(x+dx,y+r.uniform(-5,62),r.uniform(-1.25,1.3),int(r.integers(int(z*.49),z+2)),1+(i==2))
 return np.array(im)
def degradar(k,w,h):
 r=np.random.default_rng(8512+len(k)*71+w)
 s=h,w
 p=fractal(r,s,[(74,.56),(22,.41),(7,.34),(2,.26)])
 q=r.standard_normal(s,dtype='f')
 st=lluvia(r,s)
 x,y=ejes(s);x/=w;y/=h
 borde=sm(.01,.054,np.minimum(x,1-x))*sm(.011,.069,np.minimum(y,1-y))
 c=tin(color([63,52,35]),7*p+9*q+5*st)
 if k=='hiedra':
  b=hoja_trepadora(s);b[:,:,3]=entero(b[:,:,3]*borde);return b
 if k=='humedad':
  alpha=sm(.55,.02,y+.12*p+.24*st+.037*q)*.66
 elif k=='salitre':
  c=tin(color([197,179,128]),9*p+17*q)
  alpha=sm(.98,1.61,.71*p+.45*q+.56*st+.6*(1-y))*.61
 elif k=='sombra':
  c*=.39;alpha=sm(1.,.51,((x-.5)/.5)**4+((y-.5)/.5)**4+.053*p+.035*q)*.61
 elif k=='desconchon':
  # Árido expuesto bajo el revoco. Se conserva el albedo de la fábrica a ambos lados.
  poro=fractal(r,s,[(42,.53),(17,.68),(7,.39),(2,.31)])
  junt=rotura(s,4801,22,.55)
  disp=np.hypot((x-.48)*2.46+.22*np.sin(y*8),(y-.5)*2.04)+.22*p+.149*poro+.085*q+.08*st
  isla=sm(.926,.692,disp)
  piedra=tin(color([98,88,69]),15*q+11*p+15*poro-24*junt+6*st)
  cal=tin(color([153,144,122]),16*q+8*p+14*poro-18*junt)
  c=mix(piedra,cal,sm(.67,.89,disp))
  alpha=sat(isla*(.765+.197*poro+.115*q)+junt*.689*sm(1.11,.68,disp))
 elif k=='rotoK':
  a=rotura(s,9183,12,.8);alpha=a*.84
  c*=.55
 else:
  b=Image.new('L',(w,h));d=ImageDraw.Draw(b)
  if k=='flecha':
   d.polygon([(49,178),(309,178),(309,93),(477,200),(309,307),(309,222),(49,222)],255)
  elif k=='estiba':
   texto(b,'ТАРА   48 кг',[40,75,w-40,193],255)
   texto(b,'КГП   ·   0374',[92,222,w-92,315],255,'consolab')
   c*=.41
  else:
   texto(b,'02',[39,41,w-39,285],255)
   texto(b,'КИНГИСЕПП',[66,316,w-66,363],255)
  if k!='estiba':c=tin(color([219,202,152]),12*p+19*q)
  alpha=np.asarray(b,dtype='f')/255*sm(1.19,.33,.62*q+.69*p+.21*st)*.91
 return entero(np.dstack([c,alpha*borde*255]))
def desgaste(dest):
 atlas=np.zeros((2048,2048,4),dtype='u1')
 for k,(x,y,X,Y)in MANCHA.items():atlas[y:Y,x:X]=degradar(k,X-x,Y-y)
 png(atlas,dest,'huellas_ca')
 print('Patinas',np.round(np.mean(atlas,axis=(0,1)),2))
if __name__=='__main__':desgaste(Z/sys.argv[1]/'texturas')
