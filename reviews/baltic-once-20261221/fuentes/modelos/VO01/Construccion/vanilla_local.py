"""Crea únicamente los siete PNG de trabajo a partir de los PAA de la instalación local."""
from materia import *
CACHE.mkdir(exist_ok=True,parents=True)
for k,(stem,size) in roles.items():
 if not stem:continue
 p=ROOT/routes(k)[0];assert p.is_file(),p
 im=paa(p);im.thumbnail((1024,1024));im.save(CACHE/(k+'.png'))
print(CACHE)

