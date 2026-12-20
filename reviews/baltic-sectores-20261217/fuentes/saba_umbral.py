from saba_emboque import *
def chorro(s,d):
 # Frente oblicuo y dos venas convergentes que se abren al pie. Nada periódico ni paralelo a la cuadrícula.
 return s+.43*d+.226*np.sin(1.91*d+.42)+.182*np.cos(3.43*d+.27)+.14*np.sin(2.42*s-1.6*d)
def perfil(s,d):
 u=chorro(s,d)
 ondeo=np.sin(1.58*s+.63*d)+.64*np.sin(2.59*s-1.15*d)+.55*np.cos(1.58*d+4.9*s)
 alto=1.678-.0118*s-.038*mix(s,8.,11.14)+.008*ondeo
 bajo=.452-.0078*(s-15.)+.007*ondeo
 f=mix(u,10.64,13.43)
 return alto+(bajo-alto)*f+.045*ondeo*f*(1.-f)
def z_fondo(q,t):
 s,n=sn(q);d=n-curva(s)
 u=chorro(s,d);g=suelo(q,t);an=abs(d)
 # Un estrechamiento natural, con la vena más honda ligeramente desplazada. Recorte hacia los pies de los cuatro árboles.
 alto=perfil(s,d)
 xi=mix(s,1.3,7.9)*(1.-mix(u,10.81,13.27))*(1.-mix(an,3.98,6.32))
 talla=1.69-.009*s-.62*np.exp(-np.power(an/2.42,2.7))+.073*np.sin(.92*s-2.27*d)+.08*np.cos(.9*s-.45*d)
 talla-=.75*mix(u,10.94,13.42)
 leve=np.minimum(.33,.24+np.minimum(1.,np.maximum(0.,2.34-an))*.094)
 # Levantar la meseta de arena a los lados, sin escalón en el borde, y reservar un carril profundo entre rocas.
 cota=np.where(an<1.6,np.minimum(alto-leve,talla),talla)
 cota=np.minimum(cota,np.maximum(g,alto+.11+.049*np.cos(.67*s-.74*d))+.26*mix(an,2.5,4.2))
 return cota,xi
def lecho(t,prev):
 q,it=red(4782,4824,5352,5406,1.)
 s,n=sn(q);b=suelo(q,t);g=b-.054
 a,b0=np.unique(prev.reshape(-1,3),axis=0,return_inverse=True)
 ids=cKDTree(q).query(a[:,::2]);assert ids[0].max()<1.e-6
 g[ids[1]]=a[:,1]
 e,m=z_fondo(q,t)
 h=g+m*np.maximum(0.,e-g)
 ids=it[((h[it]>b[it]).any(1))|(np.min(abs(h[it]-b[it]),1)<.005)]
 assert not np.any((h>b)&((q[:,0]<=4782)|(q[:,0]>=4824)|(q[:,1]<=5352)|(q[:,1]>=5406)))
 return np.c_[q[:,0],h,q[:,1]][ids]
def malla_agua(t,r,old,refino=1):
 a=agua_escalon(t,old)
 for j in range(refino):
  pts,k=np.unique(a.reshape(-1,3),axis=0,return_inverse=True)
  s,n=sn(pts[:,::2]);dn=n-curva(s);u=chorro(s,dn)
  sel=(abs(u-12.14)<1.86)&(abs(dn)<2.78)
  # Sólo subdividir la caída, sin uniones en T.
  vv=list(pts);arcos={};out=[]
  for x,y,z in k.reshape(-1,3):
   an=[]
   for i,l in ((x,y),(y,z),(z,x)):
    an.append(i)
    if sel[i]or sel[l]:
     key=tuple(sorted([i,l]))
     if key not in arcos:arcos[key]=len(vv);vv.append((pts[i]+pts[l])*.5)
     an.append(arcos[key])
   if len(an)==3:out.append(an)
   elif len(an)==5:
    p=next(x for x in range(5)if an[x]<len(pts)and an[(x+1)%5]>=len(pts)and an[x-1]>=len(pts))
    h,m,g,i,l=an[p:]+an[:p];out.extend([[h,m,l],[m,g,i],[m,i,l]])
   else:
    h,m,g,i,l,v=an;out.extend([[h,m,v],[m,g,i],[v,i,l],[m,i,v]])
  a=np.asarray(vv)[np.asarray(out)]
 p,k=np.unique(a.reshape(-1,3),axis=0,return_inverse=True)
 q=p[:,::2];s,n=sn(q);d=n-curva(s);u=chorro(s,d)
 y=perfil(s,d)
 ini=p[:,1];f=mix(s,1.72,5.08)*(1.-mix(s,15.,17.4))*(1.-mix(abs(d),2.26,4.28))
 h=ini+(y-ini)*f
 fondo=np.maximum(suelo(q,t),Plano(r).top(q))
 # Mantener calado suficiente sin recrecer la corriente sobre tierra seca.
 centro=(1.-mix(abs(d),1.29,2.29))*mix(s,2.5,4.9)*(1.-mix(s,15.,16.8))
 h+=np.maximum(0.,fondo+.311-h)*centro
 p[:,1]=h
 return p[k.reshape(-1,3)]
def puntas():
 a=nucleos()
 a[5]=(8.18,2.52,.62,.44,.85,.005)
 a[6]=(9.25,2.11,.48,.41,.8,.124)
 a[7]=(10.11,-2.62,1.16,.85,.77,.25)
 a[9]=(10.46,-2.11,.75,.48,-.52,.12)
 a[10]=(10.89,3.21,1.36,.96,-.77,.361)
 a[12]=(11.54,2.603,1.31,.86,-.57,.34)
 a[14]=(12.61,2.035,.81,.47,-.01,.172)
 a[17]=(13.41,1.95,.42,.33,.9,.03)
 a[23]=(15.36,-2.04,.75,.66,.17,.165)
 a[24]=(15.9,-1.854,.69,.43,.516,.149)
 a[28]=(16.76,-1.64,.47,.31,.48,.015)
 a[19]=(12.2,-3.08,.75,.56,.45,.219)
 a[20]=(12.47,-2.47,1.23,.84,-.23,.372)
 a[21]=(13.88,-2.9,1.38,.85,.65,.36)
 a[22]=(13.65,-1.944,.82,.476,-.25,.25)
 return a+[(11.29,-1.85,.61,.41,.29,.135),(10.87,1.997,.76,.44,.21,.21),(12.48,-3.77,.97,.59,.65,.161)]
def roca_umbral(t,lamina,ter):
 rng=np.random.default_rng(6768)
 gd=Plano(ter);w=Plano(lamina)
 def bed(q):return np.maximum(gd.top(q),suelo(q,t))
 def base(q):return np.maximum(w.top(q,.762),bed(q))
 rocks=[]
 for j,(s,d,a,b,theta,alto) in enumerate(puntas()):
  n=(12 if a>.74 else 9)+j%3
  centro=inv(s,d);eta=base(centro[None,:])[0]
  pts=[];h=eta+alto
  slope=rng.uniform(-.136,.135,2)
  for di,sc,ca in [(1.056,0.,0.),(.83,.20,.21),(.57,.823,-.27),(.245,.974,.09)]:
   ar=(np.arange(n)+rng.uniform(-.167,.17,n)+ca)*2.*math.pi/n;rad=di*rng.uniform(.963 if di>1 else .882,1.045,n)
   xx=np.sign(np.cos(ar))*abs(np.cos(ar))**.88*rad*a
   yy=np.sign(np.sin(ar))*abs(np.sin(ar))**.88*rad*b
   xz=inv(s+xx*np.cos(theta)-yy*np.sin(theta),d+xx*np.sin(theta)+yy*np.cos(theta))
   ht=eta+(sc+rng.uniform(-.185,.08,n))*alto+(xz-centro)@slope
   if di>1.:ht=np.minimum(ht-.13,bed(xz).min()-.122-rng.uniform(0.,.063,n))
   elif di>.69:ht=np.minimum(ht,eta-.052+.08*rng.normal(.03,.46,n))
   pts.append(np.c_[xz[:,0],ht,xz[:,1]])
  pts=np.vstack(pts)
  hull=ConvexHull(pts);ar=hull.simplices
  assert hull.volume>.001
  # Cada roca es un único volumen cerrado. La colisión no necesita un prisma independiente por triángulo.
  ip=np.unique(ar);t0=pts[ip];ix=np.searchsorted(ip,ar)
  p=t0[ix];norm=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);outward=np.sum(norm*hull.equations[:,:3],1)>0
  ix[outward]=ix[outward,::-1]
  pos=hull.equations[:,1]>.0001
  assert min(np.linalg.norm(norm,axis=1))>1.e-7
  # Los puntos del contorno se entierran. El agua y el eje libre se contrastan por separado.
  idx=ix[pos];f=np.vstack([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]]);q,k=np.unique(np.sort(f,axis=1),axis=0,return_counts=True)
  z=t0[np.unique(q[k==1])]
  borde=t0[q[k==1]]
  arco=(borde[:,0,None,:]+np.linspace(0,1,16)[None,:,None]*(borde[:,1]-borde[:,0])[:,None,:]).reshape(-1,3)
  encaje=np.max(arco[:,1]-bed(arco[:,::2]))
  rocks.append((t0,ix,pos,float(hull.volume),encaje))
 return rocks
def serie():
 t,w,old=viejo();r=lecho(t,old);e=malla_agua(t,r,old);z=np.vstack([prim()[0],e])
 rc=roca_umbral(t,z,r)
 return t,w,r,e,z,rc
def estudio():
 t,w,r,e,z,rc=serie()
 print('aristas',len(z),len(r),len(rc),'apoyos',[(i,round(v[-1],3))for i,v in enumerate(rc)if v[-1]>-.09],flush=True)
 piedras=np.vstack([a[b[c]]for a,b,c,m,x in rc])
 estudio_ceja(t,z,r,piedras)
 s=np.arange(3.,16.1,1.);j=np.arange(-4.,4.1,1.)
 x,y=np.meshgrid(s,j);q=inv(x,y+curva(x)).reshape(-1,2)
 ze=np.maximum(.75,Plano(z).top(q))
 bed=np.maximum(suelo(q,t),Plano(r).top(q))
 print('agua',ze.reshape(x.shape)[4].round(2))
 print('profundidades',np.round((ze-bed).reshape(y.shape),2))
 print('rocas emergentes',''.join('#' if k<0 else '.' for k in (ze-np.maximum(bed,Plano(piedras).top(q)))).count('#'))
if __name__=='__main__':estudio()
