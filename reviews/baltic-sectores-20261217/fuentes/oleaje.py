from comun import *
from dibuja_costera import tierra
from heapq import heappush,heappop
vuelta=D/'O1'
def config():
 meta=read(vuelta/(pack+'.json'))
 assert meta['mapa']=='2f5d8eeadecc3dc24125c53b5147e1b9fecf280a75fb0d359448e1212174b868'
 con=meta['pbo']['narva_trial.pbo']
 assert 'config.bin'not in con['recursos']
 with zipfile.ZipFile(vuelta/(pack+'.zip')) as z:
  ruta='@BalticPondShore/Addons/narva_trial.pbo'
  with z.open(ruta)as f:
   hd,ta,c=pbo_table(f,z.getinfo(ruta).file_size);assert code(hd)==con['cabecera']
   a=ta['config.bin'];assert not a.original
   f.seek(a.offset);b=f.read(a.size)
 assert code(b)=='55e74a4b17b8902cef736a66eee3ec605be0909fdbd887a3b3ff26d8e42a4cd5'
 def numero(n):
  etiqueta=b'\x01\x01'+n.encode()+b'\0'
  assert b.count(etiqueta)==1
  return struct.unpack_from('<f',b,b.index(etiqueta)+len(etiqueta))[0]
 mt=numero('MaxTide');mw=numero('MaxWave')
 assert mt==1.5 and abs(mw-.1)<1.e-7
 return dict(config=code(b),MaxTide=mt,MaxWave=mw,base=mt/2,rango=[round(mt/2-mw,3),round(mt/2+mw,3)],mapa=meta['mapa'],mundo=meta['mundo'])
def ruta(y,p,q):
 elev={p:float(y[p])};ant={};heap=[(elev[p],p)]
 while heap:
  d,t=heappop(heap)
  if d!=elev[t]:continue
  if t==q:
   pts=[q]
   while pts[-1]!=p:pts.append(ant[pts[-1]])
   return d,list(reversed(pts))
  for j,i in ((0,1),(1,1),(1,0),(0,-1),(-1,-1),(-1,0)):
   a,b=t[0]+j,t[1]+i
   if not(0<=a<y.shape[0]and 0<=b<y.shape[1]):continue
   v=max(d,float(y[a,b]))
   if v<elev.get((a,b),math.inf):elev[a,b]=v;ant[a,b]=t;heappush(heap,(v,(a,b)))
 raise RuntimeError
def preparar():
 res=config();pinned=read(vuelta/'wrp.json')
 t=np.load(vuelta/'altura_prueba.npy');orig=np.load(B/'h.npy')
 assert code(t.tobytes())==pinned['alturas']and res['mundo']==pinned['wrp']
 with np.load(B/'zonacosta.npz')as r:zona=r['zona'];nivel=r['agua']
 humedal=np.array(Image.open(gis/'worldcover_2021_3857.tif'))==90
 with np.load(B/'situacion.npz')as r:
  nav=r['navegable'];assert np.array_equal(ndi.binary_dilation(humedal,iterations=2),r['humedal'])
 with np.load(B/'zonasv.npz')as r:respeto=r['respeto']
 vistas=read(D/'rutaO1.json');actual=read(vuelta/'medidas.json')['visitas'][-1]
 assert res['mapa']==actual['paquete']
 lineas={f['id']:f['xz_medido']for f in actual['puntos']}
 fotos={}
 for o in vistas:
  id=o['id'];x,_,z=o['target'];pc=np.asarray(lineas[id])
  x0=round(x/6)-9;j0=2047-round(z/6)-6
  area=np.s_[j0:j0+13,x0:x0+19]
  assert (zona[area]==1).all() and (nivel[area]==.75).all()
  pit=t[area].astype(float);a=orig[area].astype(float)
  base=np.array([x0,2047-j0])*6.
  v=np.array([x,z])-pc;v/=np.linalg.norm(v)
  p=pc+[0.,0.];q=pc+v*28
  puntos=p+np.linspace(0.,28.,561)[:,None]*v
  assert np.max(abs(puntos-(base+[54.,-36.])),axis=0)[0]<53.99 and np.max(abs(puntos-(base+[54.,-36.])),axis=0)[1]<35.99
  h=tierra(t,puntos);h0=tierra(orig,puntos)
  assert abs(h[0]-o['feet'][1])<.006
  estudio=dict(camara=pc,mira=[x,z],extremo=q,origen=base,actual=pit,anterior=a,humedal=np.argwhere(humedal[area]),perfil=h.round(6),previo=h0.round(6))
  if id=='V31':
   def indice(x,z):return (int((base[1]-z)/6),int((x-base[0])/6))
   p0,p1=indice(4158,8940),indice(4188,8970);tri=np.array([[1,1,0],[1,1,1],[0,1,1]])
   paso={}
   for caso,y in [('actual',t),('anterior',orig)]:
    minimo,lista=ruta(y[area],p0,p1);sitios=[(int(base[0]+6*i),int(base[1]-6*j))for j,i in lista]
    assert not any(nav[2047-zz//6,xx//6]or respeto[2047-zz//6,xx//6]for xx,zz in sitios)
    ver=[]
    for corte in [.65,minimo-1.e-5,minimo+1.e-5,.75,.85]:
     grupos,_=ndi.label((y<corte)&(nivel==.75),tri)
     grupo=[int(grupos[2047-zz//6,xx//6])for xx,zz in (sitios[0],sitios[-1])]
     assert min(grupo)>0 and (grupo[0]==grupo[1])==(corte>minimo)
     ver.append([corte,grupo[0]==grupo[1]])
    paso[caso]=dict(umbral=minimo,borde=sitios,comprobaciones=ver)
   print('V31',paso,flush=True)
   assert paso['actual']['umbral']<=paso['anterior']['umbral']
   estudio.update(paso=paso)
  fotos[id]=estudio
  print(id,base,pit.shape,round(float(h[0]),3),len(estudio['humedal']),int((a!=pit).sum()),flush=True)
 res['fotos']=fotos;res['lectura']='Detalle de los 108 × 72 m representados en cada plano. Corte desde el jugador a lo largo de 28 m, cada 5 cm. Costa del golfo, sin las oscilaciones visuales de la espuma.'
 save(E/'oleaje.json',res)
if __name__=='__main__':preparar()
