"""Transición de tierra a fábrica. Alturas en el firme y en la triangulación del mapa."""
from mobiliario import *
from cultural import sala
from capitania import rada
from terminal import patio_carga
from ajardinar import geometria
from shapely import union_all
# Centro, semiejes de la mancha, dirección, matas candidatas y altura. Se dejan claros transitables.
JARDIN={
 'B01':[(-20.36,-14,1.51,.31,88,24,.46),(-16.91,-11.06,1.03,.22,8,15,.39),(-16.27,-16.31,1.2,.26,83,16,.381),(-12.224,-14.53,1.26,.42,-9,24,.502),
 (-19.95,-18.454,.74,.22,-23,10,.236),(-12.37,-22.67,1.86,.372,5,21,.319),(-1.322,-22.956,1.524,.316,2,18,.24),
 (4.38,-17.185,1.409,.34,13,16,.446),(5.15,-19.444,1.213,.26,81,12,.306),(1.541,-14.33,1.57,.32,17,14,.314),
 (15.278,-11.48,1.428,.245,89,22,.39),(16.633,-6.843,.934,.265,80,12,.35),(16.117,-3.381,1.22,.321,-35,12,.452),
 (4.524,13.587,1.328,.17,3,14,.344),(10.033,13.662,1.61,.288,3,22,.581),(-6.026,13.604,1.76,.23,3,13,.497),(-15.403,12.172,1.404,.244,99,15,.517)],
 'U01':[(-22.67,-7.914,1.976,.471,-6,32,.562),(-18.91,-9.873,1.46,.292,19,17,.42),(-13.207,-9.137,1.41,.335,-6,18,.364),
 (-8.105,-14.052,1.852,.615,-5,18,.37),(-4.071,-14.521,1.469,.272,-6,18,.475),(.61,-14.651,1.169,.264,-15,19,.482),
 (4.011,-14.715,1.468,.292,12,16,.345),(8.232,-14.71,1.231,.318,20,19,.514),(13.093,-8.603,.918,.314,-13,15,.371),(16.381,-7.817,1.281,.331,6,21,.273),(19.45,-8.124,1.165,.156,-27,11,.485),
 (-23.36,-3.808,1.231,.222,89,16,.384),(-24.258,-7.668,.62,.22,52,9,.284),(-23.34,2.411,1.221,.356,81,20,.577),
 (-17.311,11.19,.942,.287,23,11,.355),(-14.11,9.183,1.683,.381,-13,24,.443),(-10.429,8.205,1.594,.381,16,19,.46),(-5.141,8.789,1.774,.353,9,21,.467),(-2.992,9.769,1.021,.336,5,13,.247),(9.198,8.342,1.016,.246,66,9,.415)],
 'U02':[(-17.836,-7.841,1.269,.262,55,17,.381),(-15.354,-4.29,1.533,.205,91,17,.381),(-16.11,3.456,1.341,.378,65,21,.571),
 (-14.81,-7.311,1.946,.223,12,18,.302),(-12.072,-6.889,1.457,.197,9,15,.384),(-15.258,-10.433,.66,.222,73,9,.316),(-9.21,-10.112,.816,.222,64,16,.301),
 (10.182,-7.654,1.227,.252,15,12,.316),(14.479,-7.168,1.419,.242,11,14,.37),(15.198,-3.73,1.531,.224,94,19,.388),(16.828,3.22,.951,.213,62,15,.366),(13.41,-11.86,1.062,.288,-6,12,.307),
 (3.621,6.852,1.026,.319,4,22,.429),(-3.817,6.87,1.261,.243,-4,18,.391),(-7.888,6.859,2.676,.38,-2,32,.474)]}
def raiz(m):
 if m.lod>2:return
 k=m.k;r=np.random.default_rng(72631+IDS.index(k)*251)
 # El dibujo es igual en ambos niveles. En la distancia solo quedan los grupos de mayor porte.
 paso=union_all([g.buffer(datos(k)['rutas'][n]['r']*.78)for n,g in rutas(k).items()])
 corte=union_all([vecinos(k)[k]['paso'].buffer(.054),paso]+([convertir(k,patio()).buffer(.095)]if k=='U02'else[]))
 firm=firme(k)
 sh.prepare(corte);sh.prepare(firm)
 m.group='Herbazal en los bordes'
 def poner(x,y,h,t,id,a,i):
  if sh.contains_xy(corte,x,y)or (m.lod==2 and (i%3!=1 or h<.195)):return
  z=vivo(k,x,y)
  brote(m,x,y,z-min(.065,h*.166),h*t,h,a,int(id),2 if m.lod==1 else 1)
 for u,v,aa,bb,an,nums,h in JARDIN[k]:
  for i in range(nums):
   ang=r.uniform(0,pi*2);rad=sqrt(r.uniform(.014,1));x=aa*cos(ang)*rad;y=bb*sin(ang)*rad
   co=cos(radians(an));si=sin(radians(an));x,y=u+x*co-y*si,v+x*si+y*co
   if sh.contains_xy(firm,x,y):continue
   paso1=[1,3,4,7,9,12,13,15]if k=='B01' and sin(ang*3)>0 else [0,1,2,2,3,7,7,10,12,13,14,15]
   poner(x,y,h*(1.15-.42*rad)*r.uniform(.52,1.22),r.uniform(.932,1.525),r.choice(paso1),r.uniform(0,pi),i)
 m.group='Hierba en las juntas'
 # Constantes de tonos_patio.acabado. Solo sobre una junta real próxima al borde.
 for n,g in pav(k).items():
  dx,dy,i,j={'B01':(.91,.653,-.98,.72),'U01':(2.766,1.7,-.98,.72),'U02':(1.661,1.254,-.98,.72)}[k]if n!='foro'else(.591,.588,-4.90,-20.35)
  x,y,a,b=g.bounds
  for s in range(int(g.length*.446)):
   xx,yy=r.uniform(x,a),r.uniform(y,b)
   al=r.integers(2)
   if al:xx=i+dx*round((xx-i)/dx)
   else:yy=j+dy*round((yy-j)/dy)
   if not g.contains(sh.Point(xx,yy))or g.boundary.distance(sh.Point(xx,yy))>.76:continue
   for l in range(3):
    q=r.uniform(-.135,.135)
    x1,y1=xx+q*(1-al),yy+q*al
    if not g.contains(sh.Point(x1,y1)):continue
    poner(x1,y1,r.uniform(.066,.153),r.uniform(.72,1.15),r.choice([0,2,7,14,15]),r.uniform(0,pi),l)
def hacer(k,i):
 m=Barrio(i,k)
 colocar_suelo(m)
 {'B01':sala,'U01':rada,'U02':patio_carga}[k](m)
 raiz(m)
 return m
if __name__=='__main__':
 for k in IDS:
  for i in range(1,5):
   m=hacer(k,i);d=geometria(m)
   print(k,i,d['caras'],d['tris'],d['materiales'],d['colision'],d['sombras'],d['suelo'],flush=True)
