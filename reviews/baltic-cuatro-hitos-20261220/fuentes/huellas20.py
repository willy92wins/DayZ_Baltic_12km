"""Superficies de uso junto a los oficios. Bordes irregulares en tierra y en los accesos."""
from puestos20 import DIEZ
from sembrar20 import PLAN6
from solares20 import sh,np,giro
def huellas():
 lugares=PLAN6+[(l,0.,0.,0.)for l in DIEZ.values()]
 areas=[
 (-3.55,-1.85,3.55,1.52),(-1.88,-1.76,1.92,1.25),(-.58,-.59,.66,.23),(-.93,-1.91,2.,1.78),(-2.49,-1.35,2.52,1.02),(-.89,-.62,.93,.12),
 (-1.53,-.6,1.5,.15),(-.52,-.72,.47,.42),(-2.29,-1.4,2.29,1.37),(-.27,-.55,1.62,.29),
 None,(-2.09,-1.76,2.21,.96),(-.72,-.63,.8,.08),(-.26,-.59,.92,.3),(-1.22,-.69,1.29,.49),(-1.77,-1.21,1.84,.77)]
 tonos={2:(86.,82.,70.),4:(75.,74.,66.),8:(115.,101.,81.),9:(126.,113.,87.),11:(111.,95.,71.),12:(79.,77.,72.),13:(72.,68.,50.),14:(80.,71.,49.),15:(98.,83.,60.)}
 # Arranques descentrados donde se alcanza una senda o un acceso existente.
 pasos={1:[[.35,-1.53],[.08,-2.62],[.25,-3.39],[1.27,-4.47],[1.75,-5.61]],
 2:[[-.12,-1.57],[.28,-2.26],[1.18,-2.41],[2.5,-2.18]],
 3:[[.12,-.45],[-.34,-1.32],[-.17,-2.38]],4:[[-.14,-1.54],[.28,-2.16],[.09,-3.33]],
 5:[[1.6,-.7],[1.33,-2.2],[1.85,-3.52]],6:[[-.1,-.38],[.55,-1.1],[1.67,-1.86]],
 7:[[.74,-.45],[.36,-1.1],[.48,-1.77]],9:[[.34,-1.22],[.56,-2.21],[.23,-3.11]],
 10:[[.27,-.45],[.08,-1.23],[-.82,-2.19]],11:[[.05,-1.14],[-.23,-2.79],[.14,-3.46]],
 12:[[.07,-1.64],[.51,-2.74],[1.38,-4.11],[1.28,-5.81]],13:[[.24,-.58],[.62,-1.31],[.05,-2.4]],
 14:[[-.18,-.34],[.19,-1.18],[.16,-1.79]],15:[[.11,-.48],[.64,-1.31],[.47,-2.02]],16:[[-.41,-.5],[-.29,-1.6],[-.83,-2.72]]}
 result=[]
 for i,((l,x,z,g),lim) in enumerate(zip(lugares,areas,strict=True),1):
  color=np.array(tonos.get(i,(94.,82.,65.)))
  def a_mundo(q):return l.w(np.asarray(q)@giro(g)+[x,z])
  tag='O%02d'%i
  if i==11:
   q=sh.union_all([sh.Point(a_mundo([0.,0.])).buffer(2.94),sh.Point(a_mundo([2.43,-1.34])).buffer(.82)])
  else:q=sh.Polygon(a_mundo(sh.get_coordinates(sh.box(*lim))))
  result.append((tag,q,.61 if i in (1,4,9,12)else .53,1.12 if i in (1,8,9,15)else .92,color))
  if i in pasos:result.append((tag+'-pisada',sh.LineString(a_mundo(pasos[i])),.87 if i in (1,2,4,5,12)else .59,1.08,color))
 return result
def teselas(leyenda,ancho):
 bordes=[pol.envelope.buffer(w+p+3.1)for _,pol,w,p,rgb in leyenda]
 return {(i,j)for i in range(32)for j in range(32)if sh.intersects(bordes,sh.box(*ancho(i,j))).any()}
