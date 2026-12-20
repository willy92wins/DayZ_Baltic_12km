"""Anchos y alturas de muestreo en metros. Las bandas se repiten solo en horizontal."""
from pathlib import Path
import numpy as np
DIM={'ladrillo':(4096,4096),'taller':(2048,4096),'lonja':(2048,4096),'cartel':(2048,2048),'huellas':(2048,2048)}
BANDA={'ocre':('ladrillo',0,1344,15.6,5.25),'rojo':('ladrillo',1344,2688,15.60,5.25),
 'cal':('ladrillo',2688,4096,15.6,5.5),'zincK':('lonja',0,1536,8.52,6.45),
 'terrazoK':('lonja',1536,2816,9.12,5.70),'muelleK':('lonja',2816,4096,9.60,6.0)}
# color, acabado, altura de la banda en px, ancho tileado en m y altura en m
BORDES={
 'sillarK':((133,123,103),'cemento',512,7.6,1.90),
 'maderaK':((137,101,64),'vetas',352,5.36,.922),
 'puertaK':((57,90,88),'tabla',608,5.7,1.69),
 'baldosaK':((88,135,123),'baldosa',480,5.16,1.21),
 'azulejoK':((190,183,152),'baldosa',352,4.52,.802),
 'molduraK':((195,177,139),'mortero',256,4.1,.50),
 'huesoK':((207,192,147),'metal',128,3.8,.24),
 'verdeK':((34,85,78),'metal',160,3.8,.28),
 'cobreK':((132,78,43),'oxidado',160,3.8,.28),
 'colaK':((66,55,43),'vetas',192,4.3,.40),
 'aceroK':((73,77,69),'inox',128,3.1,.21),
 'hierroK':((45,46,41),'metal',160,3.8,.28),
 'grafitoK':((28,27,24),'tinta',96,2.4,.15),
 'burdeosK':((145,53,35),'metal',128,3.8,.24),
 'senialK':((211,155,42),'metal',128,3.8,.24),
 'lonaK':((158,123,89),'tela',256,4.7,.58)
}
_fin=0
for _s,(_,_,_h,_an,_al) in BORDES.items():
 BANDA[_s]=('taller',_fin,_fin+_h,_an,_al);_fin+=_h
assert _fin==4096,_fin
GRAFICA={
 'nombre':(0,0,1248,192),'ciudad':(0,192,1248,352),'expedicion':(0,352,1248,544),'vias':(0,544,1248,704),
 'fruta':(0,704,640,848),'pescado':(640,704,1248,848),'carne':(0,848,640,992),'pan':(640,848,1248,992),
 'pesaje':(0,992,640,1136),'sector':(640,992,1248,1136),'deposito':(0,1136,640,1296),'salida':(640,1136,1248,1296),
 'etiqueta':(0,1296,384,1536),'mercancia':(384,1296,832,1536),'placa':(832,1296,1248,1536),
 'dialK':(0,1536,512,2048),'relojK':(512,1536,1024,2048),'precios':(1024,1536,1408,2048),
 'ventana':(1248,0,2048,480),'tienda':(1248,480,2048,640),'persiana':(1248,640,2048,1024),'peligro':(1248,1024,2048,1152),
 'uno':(1248,1152,1472,1376),'dos':(1472,1152,1696,1376),'sello':(1696,1152,2048,1504),
 'libro':(1408,1536,1728,1984),'hoja':(1728,1536,2048,1984),'tarifa':(1248,1376,1696,1536)}
MANCHA={'humedad':(0,0,2048,400),'hiedra':(0,400,1024,1104),'salitre':(1024,400,2048,1104),
 'sombra':(0,1104,768,1648),'desconchon':(768,1104,1536,1648),'sellado':(1536,1104,2048,1648),
 'rotoK':(0,1648,768,2048),'estiba':(768,1648,1536,2048),'flecha':(1536,1648,2048,2048)}
def rect(k,mar=6):
 x,y,u,v=(MANCHA if k in MANCHA else GRAFICA)[k]
 return np.array([[x+mar,v-mar],[u-mar,v-mar],[u-mar,y+mar],[x+mar,y+mar]],float)/2048
def banda_uv(t,u,v):
 mat,a,b,_,_=BANDA[t]
 return np.stack([u,(a+7+(b-a-14)*np.clip(v,0,1))/DIM[mat][1]],-1)
