from emplazar_cantos import *
# Desnivel concentrado en una ceja de roca entre dos tramos de corriente, en el segmento fuera del canal navegable.
def agua_escalon(t,r):
 # Mallas de 0,375 m en la caída y 0,75 m en el entorno. Aristas de transición compartidas.
 x=superficie();a,b,c=x.transpose(1,0,2);d=(a+b)*.5;e=(b+c)*.5;f=(a+c)*.5
 tris=np.vstack([np.stack(qq,1)for qq in [(a,d,f),(d,b,e),(f,e,c),(d,e,f)]])
 p,k=np.unique(tris.reshape(-1,3),axis=0,return_inverse=True)
 ix=k.reshape(-1,3)
 s,n=sn(p[:,::2]);sel=(abs(s-12.65)<5.35)&(abs(n-curva(s))<3.64)
 out=[];v=list(p)
 cortes={}
 for x,y,z in ix:
  secuencia=[]
  for a,b in [(x,y),(y,z),(z,x)]:
   secuencia.append(a)
   if sel[a]or sel[b]:
    key=tuple(sorted([a,b]))
    if key not in cortes:cortes[key]=len(v);v.append((p[a]+p[b])*.5)
    secuencia.append(cortes[key])
  a=secuencia
  if len(a)==3:out.append(a)
  elif len(a)==6:out.extend([[a[0],a[1],a[5]],[a[1],a[2],a[3]],[a[5],a[3],a[4]],[a[1],a[3],a[5]]])
  else:
   assert len(a)==5
   j=next(j for j in [0,2,3]if a[j]<len(p)and a[j-1]>=len(p)and a[(j+1)%5]>=len(p))
   u,w,o,y,z=a[j:]+a[:j];out.extend([[u,w,z],[w,o,y],[w,y,z]])
 p=np.array(v);q=p[:,::2];s,n=sn(q);dn=n-curva(s)
 u=np.minimum(1.,np.maximum(0.,(p[:,1]-.54)/.7))
 h=suelo(q,t);g=np.maximum(Plano(r).top(q),h);prof=p[:,1]-g
 # Asimetría y láminas muy cortas de distinta velocidad. La zona de marea queda bajo el mar en el extremo inferior.
 alta=1.239-.035*(s-10.25)+.028*np.sin(.8*s-1.6*dn)
 ang=s+.62*dn+.37*np.sin(dn*1.72-.93)+.19*np.sin(3.1*dn+1.6)+.14*np.cos(1.87*s+dn)
 trans=mix(ang,11.31,15.46)
 y=alta*(1.-trans)+(.463-.012*(s-15))*trans
 m=.037*np.cos(3.25*s+2.06*dn)+.023*np.cos(4.72*s-1.01*dn+.73)+.01*np.sin(5.07*s+3.46*dn)
 y+=m*(.17+.83*mix(s,8.5,12.)*(1-mix(s,14.,16.8)))
 delta=(y-p[:,1])*mix(s,6.15,10.05)*(1.-mix(s,15.5,17.92))*mix(prof,.109,.34)*(1.-mix(abs(dn),1.81,3.04))
 delta=np.maximum(delta,np.minimum(0.,.236-prof))
 p[:,1]+=delta-.103*mix(s,16.75,19.67)
 return p[np.array(out)]
def nucleos():
 # s, n, dos semiejes, giro, altura por encima de la corriente. Lomas de distinta orientación, no una fila por orilla.
 return [
 (2.37,3.68,.74,.45,-.66,.08),(3.28,3.58,.33,.32,.5,.108),
 (4.29,-3.23,.66,.42,-.22,.058),(5.62,-3.4,.95,.72,-.96,.144),(5.89,-4.18,.46,.39,-.17,.23),
 (8.18,2.52,.47,.29,.87,-.026),(8.64,1.79,.31,.26,.93,-.068),
 (9.94,-2.61,.91,.53,.76,.106),(9.42,-3.23,.45,.34,-.16,.11),(10.46,-2.1,.51,.36,-.62,.02),
 (11.26,3.27,1.31,.91,-.77,.354),(10.25,3.47,.56,.47,-.25,.134),
 (11.94,2.44,1.17,.78,-.63,.304),(12.47,3.11,.57,.46,.2,.08),
 (12.68,1.83,.77,.53,-.01,.229),(13.14,2.51,.94,.56,.71,.12),
 (12.79,4.12,.87,.41,.37,.11),(13.41,1.78,.42,.33,.9,.03),(13.87,2.23,.49,.39,.31,-.049),
 (12.2,-3.08,.44,.28,.45,.005),(13.27,-2.39,1.11,.79,-.08,.309),
 (14.53,-2.64,1.4,.81,.62,.49),(14.45,-1.799,.86,.599,-.58,.29),
 (15.36,-1.93,.75,.66,.17,.165),(15.9,-1.734,.69,.43,.516,.149),
 (15.06,-3.08,1.02,.52,-.69,.236),(14.28,-3.91,.73,.45,-.52,.131),
 (16.15,-3.69,.62,.39,-.42,.157),(16.76,-1.53,.47,.31,.48,.015),
 (17.93,2.86,1.32,.97,.611,.32),(18.75,2.244,.62,.42,.743,.064),
 (19.16,3.01,.52,.32,-.71,.04),(17.36,3.76,.68,.44,.68,.121),
 (23.31,.57,.48,.32,.77,-.085)]
def roca(t,lamina,ter):
 rng=np.random.default_rng(6768)
 gd=Plano(ter);w=Plano(lamina)
 def bed(q):return np.maximum(gd.top(q),suelo(q,t))
 def base(q):return np.maximum(w.top(q,.762),bed(q))
 rocks=[]
 for j,(s,d,a,b,theta,alto) in enumerate(nucleos()):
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
def simular():
 t,w,r=viejo();e=agua_escalon(t,r);z=np.vstack([prim()[0],e])
 rc=roca(t,z,r)
 return t,w,r,e,z,rc
def estudio_ceja(t,z,r,piedras):
 gv=Plano(r);ks=Plano(piedras);ws=Plano(z)
 s=np.arange(4.,22.,.041);off=np.arange(-5.,5.001,.035)
 v,u=np.meshgrid(s,off);n=curva(v)+u;q=inv(v,n).reshape(-1,2)
 y=np.maximum(suelo(q,t),gv.top(q)).reshape(u.shape);w=ws.top(q).reshape(u.shape)
 rock=ks.top(q).reshape(u.shape)
 eje=inv(s,curva(s))
 ce=ws.top(eje,.50);ga=np.maximum(gv.top(eje),suelo(eje,t))
 mid=rock>y
 a0=abs(np.diff(ce)).max();print('dim',w.shape,'rostro',len(z),len(piedras),'salto',a0,'hueco',np.min(np.abs(u[mid])),flush=True)
 notas=[]
 for cot in [.50,.55,.65,.75,.85,.95,1.00]:
  ns=np.maximum(cot,w);d=ns-np.maximum(y,rock);m=ns-y
  franco=np.min(np.where((d<.2)&(u<0),-u,99.),axis=0)+np.min(np.where((d<.20)&(u>=0),u,99.),axis=0)-.071
  minimo=np.min(d[abs(u)<1.02]);alto=np.maximum(cot,ce)-ga
  # Mayor paso central considerando que el cauce tiene que rodear la piedra.
  ww=np.min(np.where((d<.18)&(u<0),-u,99.),axis=0);ee=np.min(np.where((d<.18)&(u>0),u,99.),axis=0)
  pasillo=(ww+ee)-.071
  giro=ndi.gaussian_filter1d(np.clip((ee-ww)*.5,-.51,.51),6.5)
  disp=d[abs(u-giro)<.92]
  techo=np.max(np.abs(np.diff(np.maximum(w,cot),axis=1)))
  notas.append(dict(cota=cot,paso_min=franco.min(),prof_min=minimo,mojado=pasillo.min(),canal_min=disp.min(),centro=alto.min(),paso_4cm=techo))
  print(cot,'libre a 20cm',round(franco.min(),3),'a 18cm',round(pasillo.min(),3),'prof',round(minimo,3),'profEje',round(alto.min(),3), 'vacío',np.sum(mid&(d<0)&(abs(u)<1.02)),flush=True)
 return notas
def inspeccion():
 t,w,r,e,z,rc=simular()
 print('apoyos',[(i,round(v[-1],3))for i,v in enumerate(rc)if v[-1]>-.09],len(rc))
 piedras=np.vstack([a[b[c]]for a,b,c,m,x in rc])
 estudio_ceja(t,z,r,piedras)
if __name__=='__main__':inspeccion()
