from replantar import *
# XZ de los pies y XZ de la mirada. La última columna es altura de mirada sobre el terreno de destino.
sitios_visita=[
 ('M','La calle del mercado',8669.8,10003.3,8702.2,10029.4,2.7),
 ('M','Patios y garajes',8712.1,10008.8,8691.6,9994.9,1.45),
 ('M','Paseo junto a la vía',8740.7,10020.5,8755.7,10056.0,2.55),
 ('M','Quiosco de la plaza',8760.6,10096.3,8739.2,10115.5,2.12),
 ('M','Cabecera y solar del reloj',8796.7,10111.0,8758.,10111.3,1.77),
 ('B','Entrada de las huertas',5613.6,8059.7,5647.,8081.9,1.4),
 ('B','El granero y el huerto',5575.,8054.,5586.,8089.,1.64),
 ('B','Tienda y plaza del pueblo',5728.,8111.,5697.,8118.,1.33),
 ('B','Parada y salida al campo',5767.,8113.5,5733.,8107.8,1.58),
 ('U','Estación de Ust-Luga',2998.,8540.,2975.,8535.,2.05),
 ('U','Calle de los pescadores',3101.5,8624.,3076.,8593.,1.4),
 ('U','La taberna del cruce',3058.5,8560.1,3084.0,8554.0,1.86),
 ('U','Desde la bajada al golfo',3052.,8591.,3028.,8603.,.94),
 ('U','Varadero y playa',2988.,8595.8,3009.,8601.,.98),
 ('P','Llegada al aserradero',3174.,8739.8,3180.,8779.,1.94),
 ('P','Madera y zona de transferencia',3179.8,8787.5,3180.,8816.,2.33),
]
def objetivos():
 h,g=firme();li=traer()
 ar=obstaculos()
 resultado=[]
 for i,(k,t,x,z,X,Z,dy)in enumerate(sitios_visita):
  obj=[v for v in li if v.loc==k and not v.futuro and v.uso!='calle']
  pt=matriz([x,z]);dest=matriz([X,Z])
  aux=un(dest-pt)
  radio=np.arange(-4.,4.04,.4)
  du,dv=np.meshgrid(radio,radio);p=pt+np.stack([du.ravel(),dv.ravel()],axis=-1)
  puntos=sh.points(p)
  g0=coords(h,p)
  dif=norm(p-pt)
  despeje=np.full(len(p),5.)
  for o in obj:
   if norm(o.p-pt)>44.:continue
   extra=.82 if o.uso=='verde'else 0.
   despeje=np.minimum(despeje,sh.distance(o.solido,puntos)-extra)
  for a in ar[k]:
   if a.distance(sh.Point(pt))<9.5:despeje=np.minimum(despeje,sh.distance(a,puntos)-.82)
  for t1 in ['tren','carreteras']:
   for _,a in pasos(k)[t1]:
    if a.distance(sh.Point(pt))<11.:despeje=np.minimum(despeje,sh.distance(a,puntos)-(2.4 if t1=='tren'else 3.2))
  for v in li:
   if v.loc==k and v.uso=='calle':despeje=np.minimum(despeje,sh.distance(v.huella,puntos))
  ok=(despeje>.84)&(g0>1.24)
  score=dif+np.maximum(2.-despeje,0.)
  score[~ok]=np.inf
  ix=[]
  for j in np.argsort(score):
   if not np.isfinite(score[j]):break
   if ix and min(norm(p[ix]-p[j]))<.55:continue
   ix.append(j)
   if len(ix)==5:break
  assert len(ix)==5,(k,t,float(max(despeje)))
  j=ix[0];gaze=[X,round(float(coords(h,dest)+dy),6),Z]
  puntos=[[round(float(p[i,0]),4),round(float(g0[i]),6),round(float(p[i,1]),4)]for i in ix]
  hits=sorted((r.ref,round(r.huella.distance(sh.Point(p[j])),1))for r in obj if sh.intersects(r.huella,sh.LineString([p[j],dest])))
  print(i+41,k,t,p[j],round(despeje[j],1),hits[:6])
  resultado.append(dict(id='V'+str(i+41),loc=k,nombre=t,feet=puntos[0],target=gaze,alts=puntos[1:]))
 return resultado
if __name__=='__main__':
 lista=objetivos()
 (TALLER/sys.argv[1]/'recorrido.json').write_bytes(enc(lista))
