from fondos import *
from tallar import author,bake
extend()
g=np.load(P/'alturas_finales.npy')
r=P/'entrega'
cases={m['medidas']['zona']:np.load(r/(str(m['oid'])+'.npy')) for m in read(r/'models.json')}
chosen=P/'cauces'
bake(chosen,{zones[n][4]:author(n,t)for n,t in finish(g,cases).items()})
assert 'PerfWarning' not in (chosen/'native.log').read_text(errors='replace')
a=read(chosen/'models.json')
assert len(a)==8 and all(sha(chosen/'native/output'/Path(x['name']).name)==x['compiled'] for x in a)
assert all(x['medidas']['piezas']<500 for x in a)
save(P/'cauces.json',['cauces'])
print('maximo',max(x['medidas']['piezas']for x in a))
