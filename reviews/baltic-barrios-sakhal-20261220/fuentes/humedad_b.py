"""Humedales, acceso al litoral y apoyos originales del conjunto editable."""
from solar_b import *
PROT='b30ef7c3ca7371ef7e3a3258d8977307179343f07dc64e012d714470d08ad958'
@lru_cache(1)
def terreno():
 f=T/'datos/protecciones.npz'
 if not f.exists():
  with zipfile.ZipFile(ANT/M['archivo_edicion'])as a:
   k='poblacion/datos/protecciones.npz';b=a.read(k)
   assert code(b)==PROT==json.loads(a.read("sha256.json"))[k]
   outdata(f,b)
 assert sha(f)==PROT
 with np.load(f)as m:
  agua=m['zonasv_agua']|m['litoral_wet']|m['situacion_agua']|m['situacion_navegable']|m['zonas2_agua']|m['litoral_agua']
  hum=m['hum']
  prote=m['situacion_apoyos']|m['situacion_reserva']|m['zonasv_orillas']
  return agua.astype('B')+hum.astype('B')*2+prote.astype('B')*4
def calidad(x):
 i=np.rint(x/6.).astype(int)
 return terreno()[2047-i[...,1],i[...,0]]
def celdas(s):
 x,z=np.round(s.p/6).astype(int);r=27
 a,b=np.nonzero(terreno()[2047-z-r:2047-z+r+1,x-r:x+r+1])
 i=(x+b-r)*6;j=(z+r-a)*6
 return sh.box(i-3,j-3,i+3,j+3)
