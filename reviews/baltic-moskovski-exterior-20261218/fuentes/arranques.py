"""Conserva las tres resoluciones de los carriles, la cama original y las 26 tablas de acceso."""
from darsena import *
def subfijacion(m,p):
 # p es la cara superior del durmiente, cuyo eje transversal coincide con las sujeciones.
 u=unit(p[0]-p[1]);u[2]=0.;u=unit(u)
 v=cross(Z,u)
 if u[0]<0:u=-u
 f=Frame(m,p.mean(0),u)
 for x in (-.72,.72):
  f.box(x-.158,x+.158,-.093,.093,-.012,.013,[None,'hierro','oxido','oxido','oxido','oxido'])
  for i in [-1,1]:
   b=x+i*.119
   # Cabeza biselada con grapa que pisa el borde del patín.
   p0=f.p([(b-i*.05,-.027,.023),(b+i*.022,-.027,.012),(b+i*.022,-.027,.041),(b-i*.05,-.027,.035)])
   m.prism(p0,f.v*.054,['hierro','oxido','hierro','oxido','oxido','oxido'])
def topes(m,c):
 # Un fajín adosado a cada cara del tope y las riostras que atan la viga al perfil de vía.
 vertices=np.concatenate(c)
 u=unit(c[0][3]-c[0][0])
 assert u[0]>.97 and abs(u[2])<.00001
 f=Frame(m,vertices.mean(0),u)
 assert np.allclose((np.ptp((vertices-f.o)@f.u),np.ptp((vertices-f.o)@f.v),np.ptp(vertices[:,2])),[2.46,.23,.31],atol=.001)
 for i in [-1,1]:
  f.panel(-1.225,1.225,-.152,.152,.118*i,'viajero',i,rotulo('banda',i==1))
 m.pieza('Topera • escuadras')
 for x in [-.73,.73]:
  f.beam((x,.035,-.054),(x,.654,-.642),.141,.135,'oxido')
  f.box(x-.131,x+.131,.409,.895,-.689,-.604,'hierro')
  f.box(x-.126,x+.126,-1.84,-1.368,-.717,-.628,'hierro')
  f.box(x-.159,x+.159,-.158,.158,-.189,-.147,'oxido')
  b=x/.73*.966
  f.box(b-.153,b+.153,-.151,-.114,-.146,.142,'hierro')
  if m.lod<3:
   # El lado que recibe el tren lleva el amortiguador circular y la placa de choque.
   f.tube((b,-.15,0),(b,-.291,0),.087,'oxido',10,.073)
   f.tube((b,-.287,0),(b,-.323,0),.136,'hierro',12)
   if m.lod==1:
    # Desgaste del plato concéntrico. Proyección única para evitar un abanico de manchas.
    rv=.116
    rueda=coords([[math.sin(t),math.cos(t)] for t in np.arange(19)*(math.pi/9)])
    for ii in range(18):
     q=coords([[0.,0.],rueda[ii],rueda[ii+1]])
     vv=f.p([[b+x*rv,-.327,z*rv]for x,z in q])
     st=(coords([1141+78*(b>0),1686])+q*12.98)/[4096,2048]
     m.face(vv,'viajero',-f.v,st)
   f.box(x-.076,x+.076,-.182,.16,.154,.172,'oxido')
   f.box(x-.076,x+.076,.119,.149,-.159,.163,'hierro')
   for j in [-1,1]:
    if m.lod==1:
     for z in [-.108,.104]:
      f.tube((x+.036*j,.144,z),(x+.036*j,.168,z),.015,'oxido',6)
     for y in [.49,.822,-1.76,-1.432]:
      height=-.629 if y<0 else -.607
      f.tube((x+j*.098,y,height),(x+j*.098,y,height+.027),.018,'oxido',6)
   if m.lod==1:
    f.beam((x,-.641,-.253),(x,.247,-.254),.083,.062,'hierro')
    f.beam((x,-1.33,-.517),(x,-1.33,-.644),.097,.099,'oxido')
   f.box(x-.074,x+.074,-1.542,-.396,-.65,-.591,'oxido')
 if m.lod==1:
  f.beam((-.695,-.418,-.137),(.695,-1.371,-.592),.055,.052,'oxido')
  f.beam((.695,-.419,-.209),(-.696,-1.376,-.659),.054,.051,'hierro')
  f.tube((0,-.911,-.312),(0,-.892,-.486),.028,'oxido',6)
def puntas(m,f):
 # Perfil real de forja.py:92-105. El paño terminal se apoya en una última traviesa.
 if m.lod==3:return
 for k in [-.72,.72]:
  perfil=[(-.079,.077),(-.079,.104),(-.022,.117),(-.022,.204),(-.042,.213),(-.04,.245),(.04,.245),(.042,.213),(.022,.204),(.022,.117),(.079,.104),(.079,.077)]
  if m.lod==2:perfil=[(-.055,.03),(-.055,.21),(.055,.21),(.055,.03)]
  # Sólo la testa. Cerrar desde el centro de cada hilada para no tapar el alma.
  filas=[perfil] if m.lod==2 else [[perfil[i],perfil[i+1],perfil[10-i],perfil[11-i]]for i in range(5)]
  for q in filas:f.face([[k+x,.0001,z]for x,z in q],'oxido',1)
 f.box(-1.274,1.274,-.214,-.012,-.039,.079,'durmiente',seed=2)
 if m.lod==1:
  for k in [-.72,.72]:
   f.box(k-.164,k+.164,-.198,-.019,.067,.088,'hierro')
   for i in [-1,1]:f.tube((k+i*.126,-.094,.083),(k+i*.126,-.094,.114),.017,'oxido',6)
def traviesa_terminal(m,p):
 # Murete de contención y testas remachadas contra el frente del balasto.
 u=unit(p[0]-p[1]);u[2]=0
 if u[0]<0:u=-u
 f=Frame(m,p.mean(0)+Z*(np.ptp(p[:,2])*.5),u)
 assert np.allclose(p.mean(0)[:2],f.o[:2]) and abs(np.ptp(p@f.u)-4.44)<.001
 m.pieza('Testero • maderos de guarda')
 puntas(m,f)
 for j in range(3):
  z=-.19*(j+1)
  for i in [0,1]:
   v=.368 if j==1 else -.836
   a,b=(-2.238,v-.006)if i==0 else (v+.006,2.238)
   f.box(a,b,-.012,.094,z-.004,z+.181,'durmiente',seed=i+j*2)
 for k in [-2.114,-.845,.344,2.114]:
  f.box(k-.055,k+.055,.079,.139,-.62,.015,'hierro')
  if m.lod==1:
   for j in [-.09,-.28,-.45]:f.tube((k,.136,j),(k,.159,j),.021,'oxido',6)
def transicion(m,l,tr):
 q=limite(l,tr,'wood_planks_ext')
 a=q[0];b=unit((q[0]-q[1]).mean(0))*.864
 # Los dos tablones de cada hilada articulan en el cambio de plano del DTM.
 # No se modifica la cota de ninguna tabla anterior.
 from territorio import coords as altura
 suelo=np.load(T/'alturas.npy',mmap_mode='r')
 m.pieza('Acceso • pie de tarima')
 def borde(t):return a[0]+t*(a[1]-a[0])
 ii=np.linspace(0,1,421)
 fin=borde(ii[:,None])+b
 z=altura(suelo,xz(fin[:,:2]))-H0
 corte=ii[z.argmin()]
 assert .71<corte<.87
 for x,y in [(0.,corte),(corte,1.)]:
  ini=coords([borde(x),borde(y)])
  end=ini+b;end[:,2]=altura(suelo,xz(end[:,:2]))-H0+.005
  for j in range(3):
   u=ini+(end-ini)*((j+.011)/3);v=ini+(end-ini)*((j+.992)/3)
   m.prism([u[0],u[1],v[1],v[0]],-Z*.078,'tarima',seed=5+j+(0 if not x else 1))
   t=ini+(end-ini)*((j+0.)/3);s=ini+(end-ini)*((j+1.)/3)
   m.roadface([t[0],t[1],s[1],s[0]],'wood_planks_ext')
def ajuste_de_tablas(m):
 # El fuente de las vigas llevaba testas internas a ras, en sentidos opuestos.
 # Se conservan las superficies visibles y se triangulan las caras alabeadas.
 pares={};drop=set()
 for j,(g,k,p,u)in enumerate(m.faces):
  if 'Acceso • tarima'not in g:continue
  t=tuple(sorted(map(tuple,p.round(6))))
  if t in pares:
   jj=pares[t]
   assert normal(p)@normal(m.faces[jj][2])<-.999
   drop.update((j,jj))
  else:pares[t]=j
 out=[]
 for j,(g,k,p,u)in enumerate(m.faces):
  if j in drop:continue
  if len(p)==4 and abs((p[3]-p[0])@normal(p))>.00012:
   out.extend((g,k,p[ii],u[ii])for ii in [[0,1,2],[0,2,3]])
  else:out.append((g,k,p,u))
 m.faces=out
def armazon(m,model,tr):
 l=model.lods[m.lod-1];arr=datos(l,tr)
 q=limite(model.lods[-1],tr,'gravel_small_ext')
 centro=q.mean(1)
 dists=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centro,axis=0),axis=1))]
 # El origen del UV de cada vía es la sección transversal común a los dos modelos.
 if m.n in (MUELLE,VECINA):dists-=dists[-1]
 if m.n in (VECINA,PARALELA):dists+=7.18
 dirx=(q[:,0]-q[:,1]);dirx/=np.linalg.norm(dirx,axis=1)[:,None]
 busca=cKDTree(centro[:,:2])
 def piedra(p):
  _,ix=busca.query(p[:,:2])
  lat=np.sum(dirx[ix]*(p-centro[ix]),axis=1)
  lat+=np.sign(lat)*np.abs(p[:,2]-centro[ix,2])*.34
  dv=(p[:,2]-centro[ix,2])
  # El remate vertical tiene eje distinto. En la cama se proyecta por sección.
  if len(set(ix.tolist()))==1:
   return np.stack((lat/26.5,(460+dv*257)/2048.),1)
  if np.ptp(lat)<.01:return None
  return np.stack((dists[ix]/26.5,(480+np.clip(lat,-3.064,3.064)*(936/6.2))/2048.),1)
 i=0;deck=False;tope=False;apoyo=False;start=False;plano=False;links=[]
 for key,g in itertools.groupby(l.faces,material):
  fs=list(g);num=len(fs);pts=[pt(f,arr)for f in fs];ini=i;i+=num
  if key=='concrete_panel_co' and num in [126,127]:
   assert not deck
   plataforma(m);deck=True;continue
  if key=='metal_plate_bare_co'and num==42:
   assert deck;continue
  if key=='concrete_panel_co' and num==1 and deck:continue
  if key=='metal_darkred_rusty_co' and num==12:
   tope=True;m.pieza('Topera • cartelas')
  if key=='metal_grey_rusty_co' and num==6:
   assert tope
   topes(m,pts);m.pieza('Topera • viga')
  if key=='wood_brown_co' and not tope:m.pieza('Vía • durmientes')
  if key.startswith('metal')and not tope:m.pieza('Vía • carriles')
  if key.startswith(('cp_stream','concrete')):m.pieza('Vía • balasto y cajón')
  if key.startswith(('wood','planks')) and tope:m.pieza('Acceso • tarima y largueros')
  for j,p in enumerate(pts):
   n=normal(p);uv=None
   if key in ['cp_stream_gravel_co','concrete_panel_co']:
    if key=='concrete_panel_co' and len(p)==4:
     assert not apoyo
     apoyo=True;fin=p
    uv=piedra(p)
    mat='viajero'if uv is not None else 'hierro'
   elif key=='wood_brown_co':
    mat='durmiente'
    if m.lod==1 and not tope and j%6==0:
     assert n[2]>.93
     links.append(p)
   elif key=='planksold_01_co':
    mat='tarima';plano=True
   elif key=='metal_plate_bare_co':mat='pulido'
   elif key=='metal_darkred_rusty_co':mat='oxido'
   elif key=='metal_grey_rusty_co':mat='hierro'
   else:raise KeyError(key)
   m.face(p,mat,uv=uv,seed=(j//6 if m.lod==1 else j)+17*(m.n==VECINA)+2*(m.n==EXTREMO))
 assert len(l.faces)==i
 if apoyo:traviesa_terminal(m,fin)
 if plano:transicion(m,model.lods[-1],tr);ajuste_de_tablas(m)
 if deck:espera(m)
 assert deck==(m.n in (MUELLE,EXTREMO)) and tope==apoyo==(m.n in (MUELLE,VECINA)) and plano==(m.n==MUELLE)
 if links:
  m.pieza('Vía • clavazón')
  for p in links:subfijacion(m,p)
 return m
def ensamblar(n,l=1):
 a,t,b=carga(n)
 return armazon(Taller(l,n),a,t)
if __name__=='__main__':
 for n in VIAS:
  for lod in range(1,4):
   m=ensamblar(n,lod)
   print(n,lod,m.counts()['tris'],len(m.solids),min(q[:,1].min() for g,k,p,q in m.faces),max(q[:,1].max()for g,k,p,q in m.faces),flush=True)
