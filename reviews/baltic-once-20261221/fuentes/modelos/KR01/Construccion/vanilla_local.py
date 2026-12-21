"""Crea únicamente los PNG de trabajo a partir de los PAA de la instalación local."""
from materia import *
CACHE.mkdir(exist_ok=True,parents=True)
for k,(stem,size) in roles.items():
 if not stem:continue
 p=ROOT/routes(k)[0];assert p.is_file(),p
 native([TOOLS/'ImageToPAA/ImageToPAA.exe',p,CACHE/(k+'.png')])
print(CACHE)

