from lindes import *
DIC={'ma':EXTRA[0],'mg':EXTRA[1],'pe':EXTRA[2],'br':EXTRA[3],'ab':EXTRA[4],'en':EXTRA[5],'ro':EXTRA[6],'rs':EXTRA[7],'sa':EXTRA[8],'sn':EXTRA[9]}
def plantar(m):
 rng=np.random.default_rng(21671229)
 n=Counter()
 def ar(loc,key,x,z,radio=1.,f=1.,grupo='seto'):
  v=int(rng.integers(0,360));s=rng.uniform(.85,1.04)*f
  n[loc]+=1
  o=m.colocar(loc+'-v'+str(n[loc]),DIC[key],x,z,v,uso='verde',serie=grupo,esc=s,radio=radio,paso=.9,mar=.65 if key[0]!='b'else .85,avisa=False)
  return o
 # Doble hilera interrumpida en las embocaduras. La escala varía pero el arbolado es de alineación.
 for i in [0,1,2,4,5,6,7,9,10,12,13]:
  x,z=marco([8722.6,9991.4],72.1,i*7.7,.32*(i%2))
  ar('M','ab',x,z,2.1,1.09,'paseo')
 for i in [0,1,3,4,6,7,8,10]:
  x,z=marco([8729.,9994.],72.1,i*7.7,.28*(i%2))
  ar('M','ab',x,z,1.8,.94,'paseo')
 for x,z,k in [(8718,10092,'br'),(8728.,10093,'ab'),(8738,10091,'ab'),(8741,10103,'pe'),(8721,10109,'mg'),
  (8735,10099.8,'br'),(8708,10158,'pe'),(8717.8,10157.,'ab'),(8727,10155,'ab'),(8741.,10150,'ab'),
  (8756.9,10102.5,'ab'),(8763.,10137.3,'ab'),(8775.3,10138.,'ab'),(8785.4,10140.,'ab'),(8800.3,10143.,'ab'),
  (8705.,10061.,'ab'),(8691.,10041.,'pe'),(8670.,10032.,'ab'),(8661.,10020.,'ab'),(8668.6,9989.,'br'),
  (8683.3,9980.,'ab'),(8701.,9981.3,'ab'),(8710.,10000.8,'br'),(8754.,10024.,'ab'),(8775.,10040.3,'ab')]:
  ar('M',k,x,z,3.8,1.10,'plaza')
 for x,z,k in [(5704.8,8120.3,'ab'),(5699.,8116.5,'pe'),(5729.6,8116.,'ma'),(5739.,8119.,'ab'),(5685.,8107.5,'br'),(5704.,8099.,'ab'),(5663.,8096.,'pe'),(5775.,8121.,'mg'),(5586.,8074.,'ab')]:
  ar('B',k,x,z,2.8,1.,'plaza')
 # Dos viejos huertos, con huecos por edad y lindes en cuña.
 for g,x,z,a,an,prof in [(1,5588.,8091.,27.,6,3),(2,5768.,8126.,3.6,4,3)]:
  for i in range(an):
   for j in range(prof):
    if (i,j)in [(2,1),(3,2)]:continue
    u,v=marco([x,z],a,i*6.35+rng.uniform(-.65,.65),j*6.8+rng.uniform(-.55,.55))
    ar('B','pe'if i==0 or g==2 and j==2 else 'ma',u,v,1.6,.93,'huerto'+str(g))
 for j,ref in enumerate(PREDIO):
  p,a,L,R,F,H=predio(m,ref)
  for i in range(3 if ref[0]=='B'else 2):
   if ref in ('Ua5','Ua4')and i>=1:continue
   lado=(-1)**(j+i);x,z=marco(p,a,lado*((L if lado<0 else R)-rng.uniform(1.7,3.4)),rng.uniform(-F+1.6,-F+3.1)if i==1 else rng.uniform(H-5.,H-1.6))
   ar(ref[0],['ma','pe','br','ab','pe'][(i+j)%5],x,z,2.4,.93,'solar')
 # Los matorrales se agrupan en extremos, sin un seto continuo ni densidad uniforme.
 for o in list(m.lista()):
  if o.uso!='cerca' or rng.random()>(.33 if o.loc=='B'else .23):continue
  lado=1 if rng.random()<.54 else -1
  for i in range(1+int(rng.random()>.43)):
   x,z=o.rel(rng.uniform(-2.2,2.2)+i*1.28,lado*rng.uniform(.96,1.88))
   ar(o.loc,rng.choice(['ro','rs','en','sa','sn'],p=[.32,.27,.25,.12,.04]),x,z,1.1,.86)
 for x,z,k in [(2991.,8593.,'ro'),(3008.,8585.,'en'),(3012.,8598.,'rs'),(3007.,8606.,'ro'),(3044.,8611.,'ro'),(3066.,8592.,'ab'),(3045.,8556.,'br'),(3091.,8565.,'ab'),(3103.,8561.,'pe'),(3072.,8543.,'br')]:
  ar('U',k,x,z,2.,.96,'puerto')
def conjunto():
 m=vallado();plantar(m)
 assert not m.omitidas,m.omitidas
 assert len(set(m.d))==len(m.d)
 return m
def trabajo():
 m=conjunto()
 reporte(m)
 print('vegetación',Counter(o.serie for o in m.lista()if o.uso=='verde'))
 for l in 'MBUP':dibujo(l,m.lista(),3.4,ref='ver')
 arch=[dict(vars0)for vars0 in [{k:getattr(o,k)for k in Pieza.__dataclass_fields__}for o in m.lista()]]
 (D0/'piezas.json').write_bytes(enc(arch))
def traer():
 return [Pieza(**p)for p in read(D0/'piezas.json')]
if __name__=='__main__':trabajo()
