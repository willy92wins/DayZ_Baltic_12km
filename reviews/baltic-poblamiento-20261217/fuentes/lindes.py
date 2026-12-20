from solares import *
# Los tramos se cortan en grupos. No se distribuye una anilla idéntica en cada propiedad.
CERCAS={
 'a':('wood1_5','wood1_5_2','wood1d_5','wood1d_5_2'),
 'b':('woodvil_4','woodvil_4_2'),
 'c':('wood2_5','wood2_5','wood2_5_d'),
 'd':('vilvar1_6',),
 'e':('vilvar2_4','vilvar2_4_2','vilvar2_4_d'),
 'f':('cgry_5','cgry_5','cgry_5_d'),'g':('cgrylow_5',),
 'h':('cbrk_5','cbrk_5','cbrk_5_d'),
 'i':('indvar1_5','indvar1_5_2','indvar1_5_d'),
 'j':('fen1_5','fen1_5_2','fen1_5_hole')}
def modulo(t):
 pts=cat()['wall_'+CERCAS[t][0]]['puntos']
 w=abs(pts[0][0]-pts[1][0])
 assert w in (4.,5.,6.,6.25)
 return w
def pieza(t,n,fallo):
 ks=CERCAS[t];return 'wall_'+(ks[-1] if fallo and len(ks)>2 else ks[n%min(len(ks),2)])
def cierre(m,ref,g,t,p,a,num,mal=-1,suelto=False):
 serie=[]
 w=modulo(t)
 for i in range(num):
  k=pieza(t,i,i==mal)
  assert abs(np.ptp(xz(matriz(cat()[k]['puntos'])),axis=0)[0]-w)<.005
  x,z=marco(p,a,w*(i+.5),0.)
  q=Pieza(ref+'-'+str(i),k,x,z,a,'cerca',g,'origen')
  obs=m.rechazo(q,.34,.33)
  if not obs:
   for b in m.vecinos(q,2.1):
    if b.uso=='cerca'and b.serie!=g and (abs(q.es[0]@b.es[0])>.94 and b.huella.distance(q.huella)<2.06):
     obs='doble';break
  serie.append(None if obs else q)
 for i,q in enumerate(serie):
  if q and (suelto or i>0 and serie[i-1]or i+1<num and serie[i+1]):m.insertar(q)
def cercar(m):
 for j,(ref,letra) in enumerate(zip(PREDIO,'bacdaacbdbc'+'abecabdbc'+'hb',strict=True)):
  p,a,L,R,F,H=predio(m,ref);w=modulo(letra)
  solo=ref[0]=='U';g=ref+'-patio'
  frente=[(door-p)@ejes(a).T for door,n in m[ref].puertas if n@ejes(a)[1]<-.6]
  entrada=np.median([r[0]for r in frente])if frente else 1.6
  gap=np.clip(entrada,-3.3,3.3)
  for s,A in ((-1,L),(1,R)):
   esquina=marco(p,a,s*A,-F)
   giro=a-1.6*(s if j%3==0 else -s)
   # Entradas irregulares en el lindero bajo. La linde lateral acompaña el fondo sin cercar el camino.
   n=max(0,int((A-s*gap-1.65)/w))
   mod=letra if j not in (7,13,16,19)else 'b'
   if j not in (1,9,13,15,20) and n>0:
    cierre(m,g+'f'+str(s),g,letra,esquina,a+(180 if s>0 else 0),n,0 if j%4==2 and s>0 else -1,True)
   side=mod if j not in (2,4,8,11,15,18,19)or s<0 else 'e'
   d=modulo(side)
   n=int((F+H)/d)
   if (j+s)%5==0:n=max(2,n-2)
   if j not in (0,15,19)or s==1:
    cierre(m,g+'l'+str(s),g,side,esquina,giro+90.,n,1 if (j+s)%4==0 else -1)
  if j not in (2,6,9,14,16,19):
   side='d'if j in (0,3,7,10)else letra
   d=modulo(side)
   n=int((L+R)/d)-(j%2)
   esquina=marco(p,a,-L,H)
   cierre(m,g+'b',g,side,esquina,a+(-2. if j%2==0 else 2.),n,n-1 if j%3==1 else -1)
 # Cierres en piezas concretas. Siempre queda escape lateral en los patios.
 for i,(l,k,x,z,a,n,mal)in enumerate([
 ('M','h',8656.7,10016.1,36.2,2,-1),('M','h',8660.,10032.2,36.2,4,3),
 ('M','g',8693.,10055.2,36.2,3,-1),('M','h',8686.3,10039.5,35,3,1),
 ('M','g',8676.1,9991.4,-53.8,3,-1),('M','h',8684.3,9973.6,36.2,4,0),
 ('M','g',8713.1,10057.,86.6,3,-1),('M','g',8713.1,10098.1,-13.,4,-1),
 ('M','g',8735.6,10092.8,-13.,2,-1),('M','g',8723.9,10099.4,6.,3,-1),
 ('M','f',8757.,10022.2,2,3,-1),('M','f',8773.3,10021.9,71.3,4,3),
 ('M','j',8781.1,10049.6,99.7,4,1),('M','j',8800.3,10045.2,99.7,5,-1),
 ('M','j',8795.7,10085.,99.7,4,2),('M','f',8820.,10064.,99.7,6,-1),
 ('M','g',8767.6,10069.6,70.,2,-1),('M','h',8730.8,10157.,-20.,5,2),
 ('M','h',8732.,10141.7,77.,3,-1),('M','g',8689.,10123.,96.,3,-1),
 ('B','d',5548.,8072.,25.,3,-1),('B','d',5548.,8072.,115.,5,-1),
 ('B','d',5535.3,8099.2,25.,4,-1),('B','c',5557.,8109.3,23.,5,1),
 ('B','b',5600.,8105.,33.,5,2),('B','d',5637.,8118.,32.,4,-1),
 ('B','c',5682.,8116.,110.,5,-1),('B','c',5674.,8139.5,13.,5,2),
 ('B','d',5705.,8144.1,3.,5,-1),('B','a',5734.5,8123.,88.,2,-1),
 ('B','a',5794.,8123.,96.,4,3),('B','b',5785.7,8107.8,4.,4,-1),
 ('U','e',3007.,8531.6,9.,5,2),('U','c',3028.,8534.2,3.,3,2),
 ('U','b',3066.3,8542.,3.,5,-1),('U','b',3090.,8539.5,2.,5,-1),
 ('U','a',3004.1,8584.,21.,2,-1),('U','d',2991.,8580.8,14.,2,-1),
 ('U','a',3046.,8592.,94.,3,0),('U','b',3074.4,8630.6,38.,4,-1),
 ('U','d',3111.,8565.,-12.,4,-1),('U','b',3105.,8633.,-36.,4,-1),
 ('P','j',3170.4,8744.,-7.,1,-1),('P','i',3171.3,8744.,174.,4,-1),
 ('P','i',3146.5,8746.6,84.,5,2),('P','j',3145.,8788.4,86.,9,4),
 ('P','i',3148.8,8833.,2.,8,-1),('P','j',3201.,8834.8,2.,3,-1),
 ('P','i',3215.,8835.,-93.,9,3),('P','j',3212.,8775.,-93.,6,-1),
 ('P','j',3183.3,8742.,6.,4,-1)]):
  cierre(m,l+'-cer'+str(i),l+'-muro'+str(i),k,[x,z],a,n,mal)
def vallado():
 m=barrios()
 cercar(m)
 return m
if __name__=='__main__':
 m=vallado();reporte(m)
 for j in 'MBUP':dibujo(j,m.lista(),3.4,ref='cer')
