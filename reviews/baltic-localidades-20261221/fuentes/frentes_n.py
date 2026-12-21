"""Una línea por parcela. Entrada principal hacia el ángulo pedido o hacia la calle más cercana.
Cero al sur, noventa al oeste. Las alternativas solo encajan en el interior de la misma manzana."""
MESAS={}
def barrio(k,t):
 assert k not in MESAS
 li=MESAS[k]=[]
 for txt in t.strip().splitlines():
  q=txt.strip().split()
  if not q:continue
  li.append((q[0],*[None if v=='*'else float(v)for v in q[1:]])if q[0]!='-'else None)
# 1 · El dispensario mira a la plaza. Casas colectivas junto a la línea y chalets en la salida de Postas.
barrio('TO',"""
b24/b14 -82 91 35
b21/b26/b13 -65 95 14
tienda/b13 -108 146 16
b31/b25 -137 143 -104
of/t2 -92 149 -14
v9/t1 -93 114 55
w1/v1 -109 113 140
-
cab -19 20 -13
b26/v2 -125 161 7
t1/gar -70 51 -45
v1/v2 -10 32 12
""")
barrio('MG',"""
tienda/b13 -47 51 24
b26/b21 -66 57 16
w1/b14 -81 35 196
b24/b12 -60 30 200
v2/b25 -89 63 7
t2/gar -98 35 -83
v4/v9 -110 51 -92
pub/tienda -9 -63 175
b11/b13 16 -62 176
t3/t1 40 -62 194
w3/w1 41 -31 17
v1/w2 4 -35 -26
g3/t2 -38 -68 -102
cab 30 -38 21
""")
barrio('LB',"""
tienda/b14 24 52 15
pub/w1 0 49 15
t4/t3 43 59 0
g3/t2 66 54 -4
of/t1 43 18 178
t3/v2 76 16 70
b21/b24 68 -11 88
v1/v2 50 -43 144
v7/w1 29 -56 188
w2/v9 31 -24 20
v8/v2 -25 -47 -10
v4/w1 -56 -41 207
v9/t1 -74 -31 -136
v2/v1 -57 15 -106
w1/v8 -43 34 8
cab -15 -19 11
""")
# 2 · Frente de manzana en Narva. En Ivangórod quedan los huertos y el garaje de los controles.
barrio('NA',"""
b2_corner/b14 -24 42 13
b28/b24 -47 42 -10
b31/b21 -81 21 -83
tienda/b14 -52 -1 195
b13/b25 -37 2 190
b22/b24 -64 -34 158
b26 -87 -6 -120
b12/b11 -59 70 15
b24/b25 -23 72 -12
pub/w1 30 39 15
b23/b21 54 30 9
b25 72 3 182
b14/b13 85 27 3
of/t2 107 0 164
v8/v1 28 1 -117
w2/p1 40 -32 132
t1/gar -3 -46 181
""")
barrio('IV',"""
v8/v1 -32 7 172
w1/b14 -36 32 -6
tienda/of -9 52 0
b11/v8 17 51 -13
t3/g3 46 36 14
t1/gar 32 12 135
v2/v9 57 11 158
cab -5 25 170
""")
barrio('NJ',"""
w2/v9 36 15 118
t3/v2 35 -32 186
tienda/b13 50 -26 143
v8/v1 73 -4 88
t1/gar -5 -36 22
v1/v8 0 -62 194
of/t2 65 21 86
""")
barrio('SI',"""
b24 51 12 -5
v2/b25 84 -12 54
b28/b14 24 -54 -6
tienda/b25 -6 -27 8
b2_corner/p1 -30 -43 34
b13/v1 70 -39 50
t2/gar 47 -55 168
b14 -3 -51 1
""")
# 3 · El cambio de turno se reparte entre el cruce alto y la curva baja.
barrio('SL',"""
b27/b21 85 48 4
b14/v2 41 -3 32
-
t4/t1 113 -6 99
g3/t3 119 11 26
b22/b12 103 -24 -11
b11/b13 31 -38 -3
tienda/b14 47 -65 18
b26 21 -68 4
b21/b14 -4 -66 -8
pub/w2 -44 -35 -77
w1/v8 -44 -12 -83
t1/gar -24 -66 -7
cab 4 -39 -16
""")
barrio('GD',"""
v9/v2 -89 32 -6
w2/v8 -57 45 14
t3/t1 -51 11 90
v1/v2 -81 0 -104
v8/v2 -68 -42 -60
t2/t1 -35 -29 25
w3/v7 -30 -58 173
b12/v2 9 -67 9
tienda/b13 34 -49 36
t4/t1 51 -27 58
b24/w1 59 9 88
pub/p1 49 34 113
b14 14 51 110
v2/v1 27 -12 -94
w1/v8 -34 75 -5
""")
# 4 · La costa alterna edificios de madera y frente de estación. En la isla manda el dique.
barrio('SO',"""
tienda/b14 -16 33 177
b22/b24 -44 58 22
b21/b13 6 36 168
b13/b25 -33 28 -108
v9/v2 -31 2 28
w1/b14 -60 24 -85
v8/v2 -34 -13 -14
t3/t1 -41 -41 -56
b26/w2 29 60 -34
w3/v1 -41 81 -105
p1/v7 9 100 8
v1/v2 35 86 66
t2/gar -23 -57 194
cab 30 33 12
""")
barrio('PE',"""
b2_corner/b14 17 -16 -12
b22/b24 10 -51 179
tienda/b13 39 -44 202
b31/b26 57 1 199
b11/b13 83 28 -15
w3/w1 -19 47 23
w2/p1 -39 31 -169
b25 -32 7 -85
pub/w1 41 68 -11
v9/v2 70 70 -2
v7/w1 -7 68 -57
t1/gar -7 -63 93
t3/of -34 -29 -86
b24/b14 6 36 215
cab 35 -66 -71
""")
barrio('KR',"""
b24/b13 -27 35 111
t3/t1 -32 49 67
of/t1 -25 6 12 4.5
b11/b13 -53 9 15
-
b14/b25 -57 65 21
""")
barrio('SE',"""
w2/v9 10 38 22
v1/v8 17 9 180
v7/w1 52 47 97
v4/v2 14 67 -76
v8/v2 42 79 82
t1/v9 -31 -14 11
v1/v9 -40 -31 -126
""")
# 5 · Carpintería, paso del Neva, viveros y ladrillo.
barrio('SH',"""
t4/t1 12 -23 2
v8/w1 -42 -47 -129
tienda/b13 -20 -53 172
b11/w2 5 -54 188
w3/v1 28 -47 204
t3/v2 -65 -21 -90
t2/gar -36 -15 87
""")
barrio('KI',"""
b21/b14 5 -12 7
b11/b13 -15 -38 -3
b24/v8 49 -36 38
tienda/of 64 -6 92
t3/t1 36 -55 32
g3/t1 -11 -64 -123
v1/v2 -29 -55 180
of/gar 31 -3 -81
""")
barrio('VS',"""
v8/w1 -24 -8 -9
v2/v9 -63 0 -115
v1/v4 -51 -42 -61
w2/v9 -28 17 0
tienda/t1 23 24 193
v7/v1 14 51 24
v9/v2 61 53 -8
t2/t1 55 23 154
""")
barrio('NI',"""
of/t1 57 -3 74
t3/t2 29 -15 -81
g3/t1 67 -50 4
b12/v2 5 -66 182
v1/v2 26 -68 156
v8/v2 1 -31 40
w1/b13 31 29 8
t4/t2 40 -68 -46
""")
# 6 · Las viviendas del valle ocupan el mismo escalón que el caserío anterior.
barrio('VO',"""
tienda/b14 -28 18 115
v7/w2 -21 54 -18
b11/v8 3 55 21
w1/p1 -47 47 -10
t3/g3 -102 -21 -25
of/v1 -113 11 -90
-
v9/v8 -42 -34 -170
""")
barrio('BV',"""
tienda/v2 -47 -18 -80
v1/v8 -52 -35 168
t1/gar -28 -29 191
v8/v2 -74 -38 -125
""")
barrio('VY',"""
v7/v1 -13 65 -9
w1/v8 26 40 194
v8/v9 24 4 90
v9/v8 -50 31 27
v2/w2/v8 -23 -56 140
v2/v8/w2 11 -65 95
t1/gar -16 -37 225
""")
barrio('SV',"""
-
v2/t1 -30 -59 -131
w1/v4 -70 -77 14
v9/v2 -58 -29 -69
v1/v8 -82 -46 41
t1/gar -35 -14 -75
v8/v2 -99 -53 21
""")
# 7 · Comercio ligero en los cruces forestales. El taller agrícola queda al final del patio de carga.
barrio('PL',"""
tienda/w2 -56 10 -8
v8/v1 -82 -22 -23
v9/v2 -76 8 8
of/t2 -41 -36 171
v1/w1 32 -2 211
v2/v8 53 -8 143
gar/t1 -66 -33 175
""")
barrio('SK',"""
t4/t1 -77 14 -54
t2/t1 -58 47 -98
of/gar -29 49 -20
t3/t2 -38 11 -28
v7/v1 -19 20 -29
v9/w1 -80 -9 36
v8/v2 4 54 -27
-
""")
barrio('BA',"""
g3/t3 54 50 -5
t4/t1 81 25 84
of/t1 54 10 151
t2/gar 74 -1 74
w3/w1 24 44 -12
v2/v9 25 15 177
v1/w2 -28 -28 170
v8/v2 -38 -3 2
v7/w1 -66 -16 -159
""")
# 8 · En el alto de Krásnoye se mantiene el corte del valle. La primera calle de Pushkin termina en el liceo.
barrio('KS',"""
v2/v1 -32 -11 70
b14/b13 -3 -20 32
t1/gar -51 -41 168
w2/v9 -65 -48 -172
v1/v8 -87 -35 -58
-
v8/v2 -89 -69 -39
""")
barrio('PU',"""
b21/b14 -36 26 -6
b24/b11 12 33 -20
v9/p1 30 63 18
b25 56 40 68
w1/v1 17 81 -5
b12/v2 -35 61 197
v4/v9 -66 55 -77
pub/b14 -76 23 -73
v8/v2 -26 93 -14
""")
# Los símbolos de los puestos son propios de la escena. Su catálogo se regenera en puestos_n.py.
barrio('P01',"""
faro -7 -6 -133 3
""")
barrio('P03',"""
torreta 0 -18 -176 5.3
""")
barrio('P04',"""
garita 0 0 169 4.3
""")
barrio('P07',"""
t2 -30 12 -132 5.6
gar -20 2 103
""")
barrio('P08',"""
sombra -1 -6 157 4
""")
barrio('P13',"""
tolva -6 10 -9 4.3
of -8 -12 181 4
t3 -23 -6 -128 5
""")
barrio('P14',"""
criba 5 26 -10 6
""")
barrio('P15',"""
cabaña 2 11 22 5
""")
barrio('P16',"""
secado 9 -10 28 7
""")
barrio('P18',"""
puesto 0 1 -40 3
""")
barrio('P19',"""
pinar 1 0 50 4
""")
barrio('P20',"""
aserradero 17 10 1 5
of -7 -16 184 4
""")
barrio('P21',"""
pub -9 4 -78 5
gar -5 -17 173 4
""")
barrio('P22',"""
t3 -4 10 -11 5
""")
barrio('P23',"""
sombra 1 0 90 1.4
""")
barrio('P24',"""
toldo -3 -20 157 6
toldo 16 -28 153 6
techo 8 -6 14 4
""")
barrio('P25',"""
cabaña -18 4 -24 6
""")
barrio('P26',"""
t1 -7 -1 -119 4
""")
barrio('P27',"""
g3 19 13 8 6
t4 10 -14 173 6
of 37 2 29 5
""")
