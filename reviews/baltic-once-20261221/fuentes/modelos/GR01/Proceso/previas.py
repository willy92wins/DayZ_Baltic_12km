"""Vuelve a crear los PNG externos del editable desde DZ instalado en la máquina."""
from materia import *
CACHE.mkdir(parents=True,exist_ok=True)
for k,(stem,size) in roles.items():
 if stem:
  im=paa(ROOT/routes(k)[0]);im.thumbnail((1024,1024));im.save(CACHE/(k+'.png'))
paa(ROOT/'dz/structures/data/rail_warehouse_gravel_co.paa').save(CACHE/'patio.png')


from acero import previews
previews(ROOT,CACHE,paa)
