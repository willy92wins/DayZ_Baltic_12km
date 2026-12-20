"""Materiales del juego por referencia. Cada dimensión de teselado está en metros.
P: es solo lectura. El paquete contiene las declaraciones propias y nunca incluye archivos de DZ."""
from pathlib import Path
import numpy as np
from math import hypot
BASE='dz/structures/data/'
# ruta, ancho, alto, atlas propio de respaldo para editores sin P:, especular, exponente
LIGA={
 'fabrica_arena':('bricks/g_house_briks',2.92,2.83,'ladrillo',.044,46),
 'fabrica_roja':('bricks/housev_2i_brick',2.72,2.48,'ladrillo',.045,48),
 'revoco':('plaster/coalplant_plaster_white',5.32,5.48,'ladrillo',.032,39),
 'base_muro':('concrete/concrete_old',3.92,2.51,'taller',.051,54),
 'hormigon':('concrete/concrete_bare9',4.49,4.49,'taller',.069,53),
 'losas':('concrete/concrete_floor',3.82,3.82,'lonja',.073,57),
 'terrazo':('floor/floor_white_generalstore',2.72,2.72,'lonja',.112,76),
 'cinc':('metal_plate_wave',3.08,3.52,'lonja',.184,73),
 'fibrocemento':('roof/roof_ethernit',4.54,5.25,'lonja',.079,48),
 'porton':('wood/health_cc_ext_1',3.925,3.88,'taller',.082,64),
 'tablon':('wood/wood_planks_brown_old',3.26,3.91,'taller',.061,59),
 'forja':('metal/metal_grey_rusty',3.48,3.48,'taller',.166,86)}
PINTURA={k:BASE+d[0]for k,d in LIGA.items()}
def base_de(k):return LIGA[k][3]if k in LIGA else k
def pbr(k):
 s=PINTURA[k]
 return [s+'_'+a+'.paa' for a in ('co','nohq')]+([s+'_smdi.paa']if k=='cinc'else [])
def archivo(n):
 p=Path('P:/')/n
 assert n.startswith(BASE)and '..'not in n and p.is_file()
 return p
def capilar(t,g,k,lo):
 # Los cambios de LOD no sustituyen por otro color las grandes extensiones.
 if t=='ocre':return 'fabrica_arena'
 if t=='rojo':return 'fabrica_roja'
 if t=='cal':return 'revoco'
 if t=='muelleK':return 'losas'
 if t=='terrazoK':return 'terrazo'
 if t=='zincK':return 'cinc' if k=='K01' else 'fibrocemento'
 if t=='sillarK':
  if g.startswith(('Basamento','Contramuelle','Encuentro')):return 'base_muro'
  return 'hormigon'
 if t=='puertaK'and g.startswith(('Fachada','Testero','Oficina ·')):return 'porton'
 if t in ('hierroK','aceroK')and g.startswith(('Cerchas','Vigas','Monorraíl','Bobinas','Voladizo','Bajantes','Portón','Barandas','Paso ·','Fachada','Testero','Galería','Carro','Farola','Apoyo de luz','Puesto de pesaje','Faldones','Rincón de bidones')):return 'forja'
 if t in ('maderaK','colaK')and not g.startswith(('РЫНОК','Escudos','Reloj','Cerchas','Tímpano','Fachada','Galería','Testero','Paso ·','Faldones')):return 'tablon'
 return None
def muestra_vanilla(t,p,n,g,k,lo):
 key=capilar(t,g,k,lo)
 if not key:return
 _,w,h,*_=LIGA[key]
 x,y,z=p.T
 i=np.argmax(np.abs(n));horizontal=i==2
 a=x if i==1 else y
 # La fábrica comparte hiladas entre crujías, incluso en los retornos y las dovelas.
 if key in ('fabrica_arena','fabrica_roja','revoco','base_muro','hormigon','porton'):
  if horizontal:u=x/w+.49;v=-y/h+.423
  else:
   u=a/w+(.586 if i==1 else .305)
   v=-z/h+(.384 if key=='base_muro' else .994 if key=='porton' else .249 if key=='hormigon' else .927)
   if key=='revoco':v=-z/h+.907
   if key=='porton' and i==0:u=u+.21
 elif key in ('losas','terrazo'):
  if horizontal:
   u=x/w+.502;v=-y/h+(.06 if key=='terrazo' else .734)
  else:u=a/w+.314;v=-z/h+.31
 elif key in ('cinc','fibrocemento'):
  if horizontal:
   u=x/w+.409
   if key=='cinc':v=(10.6*np.arcsin(np.clip(abs(y)/10.6,0.,.99)))/h+.047
   else:v=abs(y)*hypot(1.,.476)/h+.022
   if y.mean()<0:u=u+.28
  else:u=a/w+.416;v=-z/h+.226
 elif key=='tablon':
  # Seleccionar una tabla sin juntas transversales en listones estrechos.
  if g=='Bobinas y calzos' or max(np.ptp(x),np.ptp(z),np.ptp(y))>.30 and sorted(np.ptp(p,0))[1]>.255:
   if horizontal:u=x/w+.13;v=y/h+.229
   else:u=a/w+.43;v=-z/h+.06
  else:
   e=np.roll(p,-1,axis=0)-p
   eje=e[np.argmax(np.sum(e*e,axis=1))]
   eje=eje/np.linalg.norm(eje)
   v=-p@eje/h+.583
   eje2=np.cross(eje,n)
   r=p@eje2
   u=(r-r.mean())/w+(.036+int(abs(p.mean(0)@[6.2,15.1,14.4]))%13*.0714)
 else:
  j=(i+1)%3;d=(i+2)%3
  u=p[:,j]/w+.45;v=-p[:,d]/h+.21
 q=np.column_stack([u,v])
 assert np.isfinite(q).all() and abs(q).max()<40
 return key,q
def texturas(root,texto,anterior,destino,convertir,sha,put):
 enlaces={};rv={}
 for k,(n,w,h,atlas,espec,potencia)in LIGA.items():
  origen=pbr(k)
  for t in origen:enlaces[t]=sha(archivo(t))
  co,no=origen[:2]
  smd=origen[2].replace('/',chr(92)) if len(origen)==3 else '#(argb,8,8,3)color(1,0.22,0.64,1,SMDI)'
  antes=anterior+chr(92)+k
  datos=texto(k).decode('ascii')
  for a,b in [(antes+'_nohq.paa',no.replace('/',chr(92))),(antes+'_smdi.paa',smd),
   ('color(1,1,1,1,AS)','color(0,1,1,1)'),('forcedDiffuse[]={0,0,0,0}','forcedDiffuse[]={0,0,0,1}'),
   ('specular[]={1,1,1,1}','specular[]={'+','.join([str(espec)]*3)+',1}'),('specularPower=80;',f'specularPower={potencia};')]:
   assert datos.count(a)==1,(k,a)
   datos=datos.replace(a,b)
  x=root/'texto'/(k+'.rvmat');y=root/'materiales'/x.name
  put(x,datos.encode('ascii'))
  if not y.exists():convertir(x,y)
  raw=y.read_bytes()
  assert raw.startswith(b'\0raP')and no.replace('/',chr(92)).encode()in raw
  rv[k]=dict(cpp=sha(x),bin=sha(y),color=co,detalle=origen[1:])
 return rv,enlaces
