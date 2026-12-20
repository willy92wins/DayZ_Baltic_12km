"""Firme, accesos agrícolas y patios de servicio. Todas las cotas se leen del mundo final."""
from replanteo import *
@dataclass
class Paso:
 nom:str
 firme:str
 ancho:float
 xy:list
 @cached_property
 def linea(self):return sh.LineString(self.xy)
 @property
 def loc(self):return self.nom[0]
 @cached_property
 def libre(self):return self.linea.buffer(self.ancho*.5,join_style='round')
@lru_cache(1)
def calles():
 calles=[]
 def add(n,t,w,*p):calles.append(Paso(n,t,w,list(p)))
 # Entradas y encuentro de tres calles. La acera está a ambos lados de la calzada central.
 add('M-mercado','calzada',5.7,(8616,9994),(8659.8,9998.3),(8667.5,10001.6),(8732.4,10048.65))
 add('M-oeste','calzada',6.2,(8639.8,9919.),(8679.,9950.),(8707.5,9982.),(8717,9999.6),(8732.4,10050.5),(8733.6,10057.1),(8734,10067),(8731.2,10078.6),(8725.2,10087.4),(8708.2,10105.8),(8703.7,10113.9),(8700.8,10126.3),(8701.4,10165))
 add('M-paseo','calzada',6.1,(8715,9958),(8732.6,9997.2),(8767.2,10098.5),(8769.6,10106.4))
 add('M-estación','calzada',5.6,(8732.4,10050.5),(8752,10087.7),(8758.6,10094.4),(8766.4,10098.3))
 add('M-plaza','calzada',5.3,(8701.4,10148.8),(8717.7,10148.5),(8725.6,10146.1),(8733.6,10139.1),(8747.9,10132.3),(8755.7,10130.4))
 add('M-patio','arena',3.3,(8671,10004.0),(8679.4,9993.4),(8688.2,9991.4),(8703.5,10002.4),(8711.8,10008.8),(8719.5,10009.1))
 add('M-pasaje','arena',2.4,(8717.8,10040.3),(8708.0,10056.6),(8706.2,10072.2),(8709.1,10084.3),(8723.7,10088.5))
 add('M-jardín','arena',2.6,(8707.5,10106.1),(8720.8,10100.6),(8740.5,10096),(8757.3,10092.5))
 add('M-taller','arena',2.7,(8808.5,10111.),(8803.,10090.),(8800.8,10077.4),(8804.4,10057.))
 add('M-andén','arena',2.9,(8740.5,10014.9),(8757,10009.9),(8774.2,10009.0),(8786.5,10011.6),(8794.1,10018.4))
 add('M-reloj','arena',3.3,(8775.3,10114.1),(8773.0,10107.4),(8778.8,10099.6))
 # La curva conserva el canto de tierra y el futuro pórtico mira a la bomba.
 base=sh.LineString(plano()[1]['pistas'][131])
 seg=base.intersection(sh.box(5522,7970,5870,8154))
 assert seg.distance(sh.Point(5707,8108.8))<1.6
 add('B-camino','tierra',4.95,*list(seg.simplify(.65).coords))
 add('B-era','tierra',3.65,(5566.8,8034.6),(5575.1,8051.3),(5575.1,8061.4),(5578.4,8069.1))
 add('B-plaza','arena',2.65,(5696.4,8104.6),(5700.5,8112.7),(5709.4,8117.4),(5722.,8116.1),(5734.8,8111.0))
 add('B-porche','arena',1.8,(5720.,8121.0),(5720.5,8116.3))
 # Dos calles estrechas de pescadores y un paso al varadero fuera de la franja húmeda.
 add('U-playa','tierra',3.95,(2984.7,8528),(3007,8544),(3044,8566),(3092,8612),(3101.,8624.),(3130.5,8683.1),(3140.3,8695.8),(3158.3,8714.7))
 add('U-bar','tierra',3.85,(3040.7,8564.2),(3055.9,8560.1),(3071.7,8559.7),(3086.,8561.9),(3109,8558.5),(3123,8550.3))
 add('U-colina','tierra',3.25,(3101.6,8559.4),(3099,8576),(3105,8587.7),(3118.4,8602.2))
 add('U-redes','arena',2.4,(3014.,8555.5),(3010.1,8567.8),(3022.3,8580.6),(3027.4,8586.9),(3041.6,8589.5),(3053,8586.8))
 add('U-varadero','arena',2.65,(3022.3,8580.6),(3010.6,8591.),(2997.,8592.8))
 add('U-estación','arena',2.8,(2976.,8543.2),(2984.6,8545.8),(2997.9,8546.1),(3009.5,8545.4))
 add('U-baliza','arena',2.65,(3056,8562),(3052.7,8570),(3051,8600),(3050.2,8606.8),(3044,8612),(3032,8624.1))
 add('P-carga','grava',6.4,(3171.5,8722.6),(3178.3,8747.8),(3179.8,8776.9),(3180.4,8824.4))
 add('P-giro','grava',4.2,(3179.6,8774),(3183.7,8758.4),(3190.8,8754.3),(3196.5,8755),(3196.3,8758.6))
 add('P-playa','arena',2.45,*plano()[2]['puntos']['P09']['plano'])
 return calles
@lru_cache(4)
def patios(loc):
 # Superficies muy gastadas. No se convierte toda la parcela en una losa.
 patios={
 'M':[(8778.7,10123.2,9.67,48,25,'grava'),(8769,10107,9.7,20,7,'grava'),(8746,10101,158,14,9,'plaza'),(8708,10150,-2,10,9,'grava'),(8732,10045,70,21,18,'grava'),(8728,10003,70,34,11,'plaza'),(8691,9992,36.2,21,16,'grava'),(8807,10078,80.3,27,17,'grava')],
 'B':[(5704,8115.6,17,22,9,'tierra'),(5716,8115.,3.,15,5.6,'tierra'),(5576.8,8073,24.,18,12,'tierra'),(5692.4,8114.4,18,12,5,'arena')],
 'U':[(2981.6,8538.,-1.6,23,11,'grava'),(3032,8603,16.,15,6,'arena'),(3018.,8540.,32.,18,10.,'tierra'),(3083,8558.,5.,19,8.,'arena'),(3001.,8590.,15.,12.,6.,'arena')],
 'P':[(3181.,8794.,-4.,39,61,'grava'),(3194.8,8760.,-4.,26,24,'grava'),(3164.,8768.,-5.,18.,18.,'grava'),(3158,8807,90,35,19,'grava')]}
 return [(rect([x,z],a,w,d),t)for x,z,a,w,d,t in patios[loc]]
@lru_cache(4)
def calles_loc(loc):return [p for p in calles()if p.loc==loc]
@lru_cache(4)
def reservas_vias(loc):
 sal=[]
 for nom,li in pasos(loc).items():
  for j,l in li:sal.append((nom+str(j),l.buffer(R0[nom])))
 for p in calles_loc(loc):sal.append((p.nom,p.libre))
 return sal
def solapes(pzs):
 for obj in pzs:
  for calle in calles_loc(obj.loc):
   d=obj.huella.distance(calle.linea)-calle.ancho*.5
   if d<.85 and obj.uso!='calle':
    print(obj.ref,calle.nom,round(d,2),round(obj.huella.intersection(calle.libre).area,1))
if __name__=='__main__':solapes(edificios())
