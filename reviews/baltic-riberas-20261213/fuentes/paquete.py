from expedir_riberas import *
root=U/'obra03'
import time
for j in range(220):
 if (root/'relectura.json').exists():break
 if (U/'build3.err').stat().st_size>30:raise RuntimeError('ver build3.err')
 time.sleep(3)
a=read(root/'relectura.json')
assert a['altura_sha']==read(U/'resumen.json')['relieve_sha']
assert a['hash_viales']==final['controles']['hash_viales'] and a['hash_clases']==final['controles']['hash_clases']
assert len(read(U/'uniones.json'))==19 and read(U/'uniones.json')['VR']['visible']['distancias']==[0,0]
assert len(read(U/'modelos02/pbo.json')['modelos'])==19
assert sha(root/'certified.wrp')==a['wrp']
print('empieza')
empaquetar(root)
