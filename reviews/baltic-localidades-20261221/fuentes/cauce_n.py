"""Dos estrechamientos del Orédezh, junto a Síverski. Prolongar el agua oculta antes de abrir el lecho."""
from laminas_n import *
from scipy import ndimage as ndi
from functools import lru_cache
import humedad_b
E0='b7a5204e64fe62e2a0674cc9047408ab74d753e4e88adaff5ab9dcc212b59aa1'
FRENTE={'recodo':(7916,6770,7987,6844),'huerta':(7830,6693,7873,6715)}
NIVEL=float(np.float32(3.975))
EXT={16821014:[(7932,6804),(7938,6810),(7944,6792),(7950,6798),(7956,6804),(7962,6810),
     (7944,6816),(7950,6822),(7956,6828),(7968,6816),(7926,6798),(7962,6834),(7974,6816)]}
ZONAS={'recodo':[
  (7920,6774,4.14),(7932,6774,3.843),(7938,6774,4.368),(7920,6780,4.244),(7926,6780,3.669),
  (7932,6780,3.438),(7938,6780,4.19),(7920,6786,4.808),(7926,6786,4.052),(7932,6786,3.407),
  (7938,6786,3.791),(7944,6786,4.549),(7926,6792,4.192),(7932,6792,3.396),(7938,6792,3.3301),
  (7944,6792,4.105),(7950,6792,4.7905),(7926,6798,4.816),(7932,6798,3.762),(7938,6798,2.84),
  (7944,6798,3.5069),(7950,6798,4.1842),(7956,6798,4.9354),(7932,6804,4.7423),(7938,6804,3.745),
  (7944,6804,2.84),(7950,6804,3.5368),(7956,6804,4.2872),(7962,6804,4.9724),(7938,6810,4.6982),
  (7944,6810,3.7105),(7950,6810,2.84),(7956,6810,3.5852),(7962,6810,4.247),(7968,6810,4.8618),
  (7944,6816,4.6305),(7950,6816,3.6809),(7956,6816,2.84),(7962,6816,3.4957),(7968,6816,4.1202),
  (7974,6816,4.7355),(7950,6822,4.6406),(7956,6822,3.7201),(7962,6822,2.84),(7968,6822,3.4895),
  (7974,6822,4.105),(7980,6822,4.365),(7956,6828,4.7414),(7962,6828,3.745),(7968,6828,2.84),
  (7974,6828,3.2745),(7980,6828,3.462),(7962,6834,4.8579),(7968,6834,3.835),(7974,6834,3.485),
  (7968,6840,4.9865),(7974,6840,4.399),(7980,6840,4.285)],
 'huerta':[(7848,6708,3.49),(7854,6708,3.63)]}
MARCAS={'recodo':[(7934,6793),(7976,6831)],'huerta':[(7846.95,6701.65),(7859.45,6704.95)]}
PERIFERIA={'codo':[
  (8004,6786,4.434),(8010,6786,3.6031),(8010,6780,4.5414),(8016,6780,4.2012),
  (8004,6780,4.668),(8004,6792,4.1017),(8004,6798,4.04),(7998,6786,4.5902),
  (7998,6792,4.4504),(8010,6792,3.453),(8016,6792,3.802),(8016,6798,4.1366),
  (8010,6798,3.1813)],
 'vivero':[
  (7872,6714,3.725),(7872,6708,3.335),(7878,6708,3.718),(7878,6714,3.1883),
  (7884,6714,3.5729),(7884,6708,4.1521),(7890,6714,3.398),(7890,6720,3.77),
  (7896,6720,3.673),(7902,6720,3.275),(7902,6726,3.76),(7908,6720,3.432),
  (7866,6714,4.464),(7878,6720,4.4646),(7908,6714,4.0032),(7884,6720,4.2529),
  (7896,6726,4.4165),(7884,6726,5.0278),(7890,6726,4.6543)],
 'pico':[
  (7836,6702,3.682)]}
FRENTE.update(codo=(7996,6777,8021,6805),vivero=(7866,6705,7918,6731),pico=(7833,6691,7847,6705))
MARCAS.update(codo=[(8009,6802),(8018,6787)],vivero=[(7869,6708),(7912,6726)],pico=[(7835.,6697.),(7845.,6701.)])
# Encuentros detectados al revisar el cauce desde el suelo y desde arriba.
# Las dos últimas curvas continúan fuera de los recortes de codo y vivero.
REMATES={'ladera':[(7914,6708,4.994)],
 'bosque':[
  (8034,6774,4.411),(8040,6774,4.092),(8046,6774,3.588),
  (8046,6768,4.137),(8040,6768,4.368),(8052,6768,3.375)],
 'paso':[
  (7926,6744,4.144),(7926,6738,4.166),(7926,6750,3.808),(7920,6750,3.13),
  (7920,6744,3.24),(7932,6750,4.536),(7932,6756,3.91),(7932,6762,3.797)]}
NODOS_SV=sum(ZONAS.values(),[])+sum(PERIFERIA.values(),[])+sum(REMATES.values(),[])
def cota(a,p):return cot(np.asarray(p),a)
def elige(x,z):
 assert x%6==z%6==0
 return 2047-z//6,x//6
def huella(tris):
 return sh.union_all(sh.polygons(np.asarray(tris)[:,:,::2]),grid_size=.00005)
def nuevo(items,base=H):
 a=base.copy();nodos=[]
 for x,z,w in items:
  i,j=elige(x,z);v=float(a[i,j]);a[i,j]=w
  assert abs(v-w)>.0005 and np.isfinite(w)
  nodos.append([i,j,v,float(a[i,j])])
 assert len(nodos)==np.sum(a!=base)
 return a,nodos
def celdas_agua(k):
 p=np.array(EXT[k],float)
 xyz=np.zeros((len(p),4,3))
 xyz[:,:,::2]=p[:,None,:]+[[0,0],[6,0],[6,6],[0,6]]
 xyz[:,:,1]=NIVEL
 return xyz[:,[[0,1,3],[1,2,3]]].reshape(-1,3,3)
def anadir():
 a=np.concatenate([celdas_agua(k)for k in EXT])
 m=huella(a)
 assert abs(m.area-36*sum(map(len,EXT.values())))<.001
 return a
@lru_cache(maxsize=1)
def muestras():
 assert read(T/'zona02'/'wrp.json')['wrp']==E0 and code(H.tobytes())==A['alturas']
 return encender('zona02')
def capas_locales(caso,completar):
 x,z,u,v=FRENTE[caso]
 marco=sh.box(x-6,z-6,u+6,v+6);c=[]
 for j,g in enumerate(muestras()):
  t=g.t[np.unique(g.tree.query(marco))]
  if not j and completar and caso=='recodo':
   extra=anadir()
   assert huella(t).intersection(huella(extra)).area<.001
   t=np.concatenate([t,extra])
  c.append(obtn(t))
 return c
def malla_agua(caso,antes,paso,modelos=None):
 x,z,u,v=FRENTE[caso]
 xx=np.linspace(x,u,1+round((u-x)/paso));zz=np.linspace(z,v,1+round((v-z)/paso))
 pg=np.stack(np.meshgrid(xx,zz),-1)
 lago,rio,grava=capas_locales(caso,not antes) if modelos is None else modelos
 ps=pg.reshape(-1,2)
 def arriba(mesh,base):
  if not len(mesh.t):return np.full(pg.shape[:2],base)
  return np.concatenate([mesh.top(o,base)for o in np.array_split(ps,1+len(ps)//48000)]).reshape(pg.shape[:2])
 w=np.maximum(arriba(lago,.75),arriba(rio,-100.))
 g=arriba(grava,-100.)
 return pg,w,g
def conectar(caso,pg,d,ds,prof=.08):
 ini,fin=MARCAS[caso]
 def pin(a):
  x,z=np.rint((np.array(a)-pg[0,0])/ds).astype(int);return z,x
 i,j=pin(ini),pin(fin)
 ok=d>=prof
 labels,n=ndi.label(ok)
 unidos=bool(labels[i]and labels[i]==labels[j])
 ns=ndi.sum(np.ones_like(d),labels,np.arange(1,n+1))*ds**2
 resumen=dict(conexion=unidos,piezas=int((ns>.20).sum()),superficie=float(ok.sum()*ds**2),radio=0.)
 if unidos:
  dist=ndi.distance_transform_edt(ok)*ds
  d0=0.;d1=min(9.,dist[i]+.03,dist[j]+.03)
  for _ in range(10):
   medio=(d0+d1)*.5
   reg,nn=ndi.label(dist>medio)
   if reg[i] and reg[i]==reg[j]:d0=medio
   else:d1=medio
  resumen['radio']=float(d0)
 return resumen
def eslabon(caso,pg,w,g,h,ds):
 agua=w-np.maximum(g,cota(h,pg));xx,zz=pg[0,:,0],pg[:,0,1]
 geom=profundidad_a_contorno(xx,zz,agua)
 return geom,agua,dict(area=geom.area,**{str(q):conectar(caso,pg,agua,ds,q)for q in (.01,.08,.18)})
def comprobar_borde(m,h,caja,margen=.03):
 borde=sh.union_all(m.pol).boundary.intersection(caja)
 pts=sh.get_coordinates(sh.segmentize(borde,.05))
 dif=cota(h,pts)-m.top(pts)
 assert len(pts)and np.max(abs(m.top(pts)-NIVEL))<.00005
 return float(dif.min()),pts[dif.argmin()]
def revisar(caso,h,ds=.1):
 antes=capas_locales(caso,False);md=capas_locales(caso,True)
 rec={}
 for previo in [True,False]:
  pg,w,g=malla_agua(caso,previo,ds,antes if previo else md)
  u,d,e=eslabon(caso,pg,w,g,H if previo else h,ds)
  if not previo:
   rec['aislados']=[round(float(t.area),2)for t in sh.get_parts(u)if t.area<.4*u.area]
   rec['borde']=comprobar_borde(md[0],h,sh.box(*FRENTE[caso]))
   rec['cauce']=u.simplify(.23).wkt
  rec['antes'if previo else'despues']=e
 return rec
def probar():
 for caso,pts in ZONAS.items():
  h,nodos=nuevo(pts)
  res=revisar(caso,h);linea=res.pop('cauce')
  print(caso,res,flush=True)
  print(linea[:1150],flush=True)
if __name__=='__main__':probar()
