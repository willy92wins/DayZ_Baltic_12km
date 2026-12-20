from comun import *
from scipy.optimize import minimize
RUTA=D/'M1';WRK=D/('llanura' if '--cala' in sys.argv else 'tangente' if '--caras' in sys.argv else 'franja');WRK.mkdir(exist_ok=True)
Z=2048;NN=12282.
def cel(q):
 return tuple(np.rint(q/[6,-6]+[0,2047]).astype(int).clip(0,2047).T[::-1])
def mundo(k):return np.stack([k%Z,2047-k//Z],-1)*6.
def area(q):
 a,b=map(float,q['d']);t=math.radians(q['giro'])
 return a*b*math.sin(t)/math.hypot(a+b*math.cos(t),b*math.sin(t))
def corte(q,t):
 pt=np.array(q['xz']);nivel=q['cota'];j,i=cel(pt)
 d=Z*j+i
 # Localizar la arista de la malla en la que se apoya el vértice, con los dos terceros nodos incidentes.
 ids=np.array([[-1,0,-Z-1,Z],[0,1,-Z,Z+1],[-Z,0,-Z-1,1],[0,Z,-1,Z+1],[-Z-1,0,-1,-Z],[0,Z+1,1,Z],[-1,Z,0,Z-1],[-Z,1,1-Z,0]])+d
 ids=ids[(ids.min(1)>=0)&(ids.max(1)<Z*Z)]
 a=t.ravel()[ids].astype(float)-nivel
 mask=(a[:,0]*a[:,1]<=0)&(a[:,0]!=a[:,1]);a=a[mask];ids=ids[mask]
 f=a[:,0]/(a[:,0]-a[:,1]);p=mundo(ids)
 x=p[:,0]*(1-f[:,None])+p[:,1]*f[:,None]
 err=np.linalg.norm(x-pt,axis=1)
 ix=err.argmin()
 assert err[ix]<.002,(pt,nivel,err.min())
 return ids[ix],err[ix]
def bloqueos():
 wc=gis/'worldcover_2021_3857.tif'
 assert sha(wc)=='2305690ebdfa08210a02d0ddbde282e92b7297e08ff18dd962c78e82b1b987b3'
 wet=np.array(Image.open(wc))==90
 with np.load(B/'situacion.npz')as r:
  assert np.array_equal(ndi.binary_dilation(wet,iterations=2),r['humedal'])
  cap=np.logical_or.reduce([r[k].astype(bool)for k in('reserva','isla','navegable','apoyos','firme','tren','nucleo')])
  cerca=(r['dvial']<18)|(r['dtren']<18)
 with np.load(B/'zonacosta.npz')as r:
  zona,nivel,dc=r['zona'],r['agua'],r['dc']
 with np.load(B/'litoral.npz')as r:
  real=r['y'];g=r['agua'];wet0=r['wet']
 t=np.load(RUTA/'altura_prueba.npy');assert code(t.tobytes())==read(RUTA/'wrp.json')['alturas']
 ant=np.load(B/'hv.npy')
 assert np.all(t[abs(dc)<14]==ant[abs(dc)<14])
 # Ocupan como máximo 6 m desde el vértice hacia cada lado. Se conserva el píxel húmedo de 6 m y todo el contacto con su contorno.
 agua_independiente=(wet0&((abs(real-nivel)>.002)|(g==0)))|((real<nivel-.01)&(t<nivel+.095))
 base={1:.75,2:float(np.float32(1.425)),3:float(np.float32(2.65)),4:2.125}
 esperado=np.choose(zona,[0.,*base.values()])
 locks=(abs(dc)>=21)|cerca|(abs(nivel-esperado)>.002)
 if '--caras' in sys.argv:
  # El soporte de una base lineal en la malla NW-SE es un hexágono. Los otros dos píxeles diagonales solo tocan la arista de peso cero.
  locks|=ndi.maximum_filter(cap|agua_independiente,3)|ndi.maximum_filter(wet,footprint=np.array([[1,1,0],[1,1,1],[0,1,1]],bool))
 else:locks|=ndi.maximum_filter(wet|cap|agua_independiente,3)
 locks[:2]=True;locks[-2:]=True;locks[:,:2]=True;locks[:,-2:]=True
 # Ninguna modificación en las inmediaciones de una cámara, núcleo propuesto o itinerario.
 nodos=[f['p']for v in read(RUTA/'reparto5.json')for f in [v,*v['variantes']]]
 nodos+=[v['p']for v in read(RUTA/'reparto5.json')]
 for v in read(RUTA/'llegadas5.json').values():nodos.extend(v['p'])
 guias=read(RUTA/'lineas.json')
 for v in guias['caminos']:nodos.extend(v)
 for v in read(E/'capturas.json'):nodos.extend([[v['x'],v['z']],[v['dir_x'],v['dir_z']]])
 i=np.flatnonzero(~locks);locks.ravel()[i[cKDTree(nodos).query(mundo(i))[0]<16.]]=True
 return t,locks,wet,zona,esperado,base
def clasificar(t,locks,wet,informar=True):
 perfil=read(D/'hv_litoral.json')
 assert perfil['calidad']==read(RUTA/'litoral.json')['final']['frentes']
 todo=[v for v in perfil['picos']if v['giro']>60]
 assert len(todo)==499
 ok=[];seg=[];err=[]
 for v in todo:
  ij,e=corte(v,t);can=~locks.ravel()[ij]
  err.append(e);seg.append(ij)
  v.update(linea=float(area(v)),vertices=ij,libres=int(can.sum()),en_humedal=int(wet.ravel()[ij].sum()))
  if can.any():ok.append(v)
 if informar:
  print('Aristas',len(todo),'error máximo',max(err),'participan',Counter(t['libres']for t in todo),'entorno húmedo',Counter(t['en_humedal']for t in todo),flush=True)
  print('Mixtos',Counter(t['costa']for t in ok),Counter(tuple(t['lim'])for t in ok),flush=True)
  for v in sorted(ok,key=area,reverse=True)[:8]:
   g=v['vertices']
   print(v['costa'],np.round(v['xz'],1),'giro',round(v['giro']),'salida',round(v['linea'],2),'cotas',np.round(t.ravel()[g]-v['cota'],2),'libre',np.int32(~locks.ravel()[g]),flush=True)
 return todo
if __name__=='__main__':
 t,l,w,z,n,k=bloqueos()
 a=clasificar(t,l,w)
 save(WRK/'candidatos.json',a)
