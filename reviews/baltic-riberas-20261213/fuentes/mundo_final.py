from preparar_mundo import *
from leer_definitivo import sellar
target=U/'obra03'
assert not target.exists()
assert sha(mod/'baltic_water_v30.pbo')==read(mod/'pbo.json')['ahora']
for item in read(mod/'agua.json'):
 path=prj/item['name']
 assert sha(path)==item['compiled']
assert sha(prj/world/'config.cpp')==read(B/'inputs.json')['config']
builder.compilar(target,prj,U/'alturas_finales.npy')
sellar(target)
