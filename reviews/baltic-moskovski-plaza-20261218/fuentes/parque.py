"""Siluetas y contactos de la vegetación del catálogo actual. Matrices con centro nativo."""
from rasantes import *
from catalogo import xyz
from nucleos import loc3
import circulacion as rod
from motivos import JARDIN_Z,ABEDUL_Z,TABLA,CARRO,URNAS
MODELOS={'abedul':'t_betulapendulae_2s_summer','planton':'t_betulapendulae_1s_summer',
 'silvestre':'b_betulanana_1s_summer','rosal':'b_rosacanina_1s_summer','avellano':'b_corylusheterophylla_1s_summer',
 'endrino':'b_prunusspinosa_1s_summer','peral':'t_pyruscommunis_2s_summer'}
# x,y, orientación local, escala y cota de sustrato en los dos recintos.
VEGETACION=[
 ('abedul',-10.98,-11.16,-31,.918,.062),
 ('silvestre',-11.65,-11.43,72,.54,.063),
 ('rosal',12.46,-13.21,86,.743,.264),
 ('silvestre',10.17,-12.63,-121,.63,.252),
 ('silvestre',9.04,-13.38,21,.48,.246),
 ('abedul',17.72,-15.86,32,.951,None),
 ('avellano',15.84,-16.31,213,.743,None),
 ('rosal',18.63,-13.39,169,.78,None),
 ('silvestre',16.84,-14.12,19,.667,None),
 ('silvestre',3.65,-17.67,42,.795,None),
 ('silvestre',-7.56,-20.56,77,.693,None),
 ('planton',-7.66,-22.72,111,.81,None),
 ('avellano',21.84,-5.24,-35,.805,None),
 ('silvestre',21.43,-3.96,29,.777,None),
 ('rosal',21.28,3.98,123,.859,None),
 ('silvestre',10.27,8.94,240,.657,None),
 ('rosal',11.63,9.66,-12,.738,None),
 ('silvestre',-15.19,9.27,75,.735,None),
 ('planton',-16.11,9.87,44,.855,None),
 ('silvestre',-17.26,9.32,137,.658,None),
 ('silvestre',-27.64,-16.52,98,.653,None)]
@lru_cache(1)
def nombres():return {Path(n).stem:n for n in read(DAT/'nombres.json')}
@lru_cache(15)
def asset(k):
 n=nombres()[MODELOS[k]]
 assert n.startswith('dz/plants_bliss/')
 mo,h=modelo(n)
 assert not mo.lod_errors
 center=np.array(xyz(mo.model_info.bounding_center))
 return n,h,mo,center
def anclar(k,x,y,ang,esc,nivel,i):
 n,h,mo,cc=asset(k)
 h0=float(rasante([[x,y]])[0])
 z=(h0 if nivel is None else nivel)-.038
 b=loc3(LOT['giro_x_hacia_z']+ang)*esc
 m=np.r_[b.ravel(),world([x,y,z])+cc@b].astype('f')
 a=m.astype(float)
 test=local(a[9:]-cc@a[:9].reshape(3,3))
 assert np.linalg.norm(test-[x,y,z])<.00093
 l=mo.lods[0]
 v=vs(l,a)
 geo=vs(nearlod(mo,1.e13),a)
 base=geo[(geo[:,2]<2.1+z)]
 if len(base)<3:raise ValueError((n,len(base)))
 contacto=cubierta(base)
 bajo=cubierta(v[(v[:,2]<2+z)])
 if contacto.area<.005:contacto=sh.Point(x,y).buffer(.092)
 if bajo.is_empty:bajo=contacto
 ref='M01verde%02d'%i
 row=dict(ref=ref,loc='M',uso='verde',path=n,sha=h,matrix=m,height=H0+z)
 dia=dict(ref=ref,k=k,x=x,y=y,z=z,terreno=h0,alto=bool(nivel is not None),escala=esc,orientacion=ang,
          contacto=contacto.wkt,visual=cubierta(v).wkt,baja=bajo.wkt,ext=[v.min(0),v.max(0)])
 return row,dia
def piezas():
 return list(zip(*(anclar(*args,i+1)for i,args in enumerate(VEGETACION))))
def cache():
 f=Z/'campos'/'verde.json'
 if f.exists() and read(f)['pin']==sha(Path(__file__)):return read(f)
 a,b=piezas()
 d=dict(pin=sha(Path(__file__)),filas=a,huellas=b)
 f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(enc(d))
 return read(f)
def plantas():
 for t in cache()['huellas']:
  yield {**t,**{k:sh.from_wkt(t[k])for k in ('contacto','visual','baja')}}
def banco_geom(p,w,t):
 x,y,g=p[:3]
 return af.rotate(sh.box(x-w,y-t,x+w,y+t),g)
def rastrear():
 invas=rod.diseno()
 invas.update(carro=banco_geom(CARRO,1.51,.5),placa=banco_geom(TABLA,.77,.128))
 for i,a in enumerate(URNAS):invas['urna%d'%i]=sh.Point(a[:2]).buffer(.223)
 d=inventario()
 r=sh.union_all([g['vis'] for g in d.values()if g['tipo']=='vias'])
 po=planta()['losa']
 for p in plantas():
  contactos=p['contacto']
  si=[(s,round(a.distance(contactos),2))for s,a in invas.items() if not (p['alto']and s in ('tierra0','tierra1'))and a.distance(contactos)<.29]
  follaje=p['baja'].intersection(po).area
  print(p['ref'][-2:],p['k'],round(po.distance(contactos),2),'vía',round(r.distance(p['visual']),2),'baja',round(follaje,2),'casa',round(invas['19402512'].distance(p['visual']),2),si)
  invas[p['ref']]=contactos
 rod.espacio(invas)
if __name__=='__main__':rastrear()
