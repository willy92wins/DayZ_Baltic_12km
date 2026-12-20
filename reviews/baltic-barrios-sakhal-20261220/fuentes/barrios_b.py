"""Composición de cada grupo. La primera letra indica Sakhal o Chernarus, el resto es la familia."""
from solar_b import *
from patio_b import TIPOS,ruta,FRENTE,pasos,piso
PROGRAMA="""
0089 s103 c101 c108 | parque | Frente de viviendas al paso del sur
0086 s107 c102 c111 s103 | mercado | Casas entre el cruce y la salida al campo
0085 s111 c104 c102 s101 | lago | Segunda línea del embarcadero
0000 s201 c103 c101 | alto | Barrio alto de la margen oeste
0100 s102 c111 c101 | costa | Tejados bajos junto al pinar
0103 s103 | mercado | Trasera del mercado
0096 s101 c103 c108 | tren | Calle de la parada de Peterhof
2124 s111 c101 c102 | tren | Patios de ferroviarios junto al ramal
0092 s101 c108 s103 c102 | cruce | Viviendas entre el nudo y la estación
0095 s103 c101 c111 | huerto | Vecindad de los aserradores
2339 s104 c108 c103 | cruce | Casas de obreros al oeste de la cantera
0318 s104 c101 c108 | lago | Patios de pescadores tierra adentro
0104 s101 c102 | alto | Ladera de la margen este
0001 s102 c104 | costa | Pareja de casas en la desembocadura
0004 s101 c102 c108 | costa | Casas tras el paseo costero
0126 s111 c101 c104 | costa | Acceso del puerto insular
0105 s103 c108 c102 | costa | Dachas del golfo
0109 s107 c101 c104 | huerto | Borde de los viveros
0489 s104 c102 c111 | lago | Casas por encima del desembarcadero
0129 s102 c103 | cruce | Margen sur del paso del Neva
0088 s201 c108 c101 | parque | Patios abiertos de Pushkin
0110 s101 c111 c103 | cruce | Bifurcación de los talleres
0164 s111 c104 c102 | alto | Descanso en el alto del camino
0185 s107 c103 c101 | mercado | Caserío entre campos
0342 s103 c108 | cruce | Casas junto al desvío del Vruda
0186 s102 c104 c101 | lago | Casas de verano del Orédezh
2648 s104 c103 c111 | huerto | Pequeños huertos del valle
0197 s111 c101 c108 | tren | Casas del enlace sur
0317 s101 c103 c102 | mercado | Llegada del camino de monte
0266 s107 c104 c108 | bosque | Caserío maderero del sur
0098 s103 c101 | bosque | Extremo del sendero norte
0142 s101 c108 | costa | Casas bajas del golfo
0910 s111 c108 | alto | Camino de la fortaleza
1033 s102 c103 | bosque | Subida a las lagunas
1883 s103 c108 | alto | Desvío del Saba
1085 s103 c102 | bosque | Claro del camino transversal
1684 s101 c104 | bosque | Parada del Tigoda
0295 s102 c111 | lago | Casas del Peipus
2405 s104 c101 | huerto | Acceso a la granja
2525 s107 c102 | huerto | Encuentro de dos senderos
2623 s101 c103 | cruce | Desvío de la pasarela
1078 s102 c101 | bosque | Parada de bosque
0273 s103 c108 | huerto | Curva del colmenar
0708 s104 c103 | bosque | Camino occidental del Ilmen
"""
def casas():
 for l in PROGRAMA.strip().splitlines():
  a,ambiente,titulo=l.strip().split(' | ');k,*tipos=a.split()
  assert set(tipos)<=set(TIPOS)and len({i[1:]for i in tipos})==len(tipos)
  yield 'L'+k,dict(tipos=tipos,tema=ambiente,titulo=titulo)
BARRIO=dict(casas())
assert set(BARRIO)==set(POB)and len(BARRIO)==len(PROGRAMA.strip().splitlines())
def vias_para(k):
 tema=BARRIO[k]['tema']
 if tema in ('bosque','costa','lago'):return ['caminos','pistas','carreteras','principales']
 if tema in ('cruce','mercado','alto'):return ['pistas','carreteras','caminos','principales']
 return ['pistas','caminos','carreteras','principales']
if __name__=='__main__':print(collections.Counter(t for v in BARRIO.values()for t in v['tipos']))
