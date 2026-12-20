from tierra import *
# Los dos últimos tramos del remanso y la orilla externa, vistos desde la cámara contraria.
XROOT=D/'X'
mas={
 'SC':(5969.12,4490.65,5.51,3.8,.46,.91),
 'SD':(5975.45,4489.74,5.4,4.1,.37,.93),
 'TN':(11280.7,6565.9,5.9,4.75,.39,.86),
 'TS':(11280.84,6560.75,4.55,3.33,.49,.79),
 'ZC':(1426.2,1150.85,3.91,4.28,.44,.73),
 'ZJ':(1429.98,1148.91,2.52,4.39,.31,.91),
 'KC':(5882.63,1242.0,5.65,5.17,.54,.71)}
def extiende():
 for k,(x,z,a,b,wood,gain)in mas.items():
  centros[k]=(x,z,a,b);fuerza[k]=gain;bosque[k]=wood
 fuerza['KO']=.72
 bosque['KO']=.60
 fuerza['KR']=.75
 bosque['KR']=.49
 fuerza['SB']=.76
def repasa():
 extiende()
 result=fabricar(XROOT/'v3')
 old=read(work/'v2/terreno.json')['capas']
 assert set(result)==set(old)
 for a in result:
  if any(k in a for k in ('m_028_009','m_029_009')):assert result[a]['resultado']==old[a]['resultado']
 print('Relectura margen de apoyo y vuelta del Saba.')
if __name__=='__main__':repasa()
