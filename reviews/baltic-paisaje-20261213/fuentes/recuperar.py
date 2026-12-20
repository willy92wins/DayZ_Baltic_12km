"""Reproduce el relieve final desde la base 947b8d98 y el delta binario, sin iniciar el juego."""
from pathlib import Path
import numpy as np
import hashlib,sys,json
def reconstruir(delta,original,resultado,datos):
 h=np.load(original)
 assert h.shape==(2048,2048) and h.dtype==np.dtype('<f4')
 assert hashlib.file_digest(Path(original).open('rb'),'sha256').hexdigest()=='50b0e5b5f608df46e46fabd0bf970a11d6dc13b8f6be8207cb9886694825a56a'
 a=np.load(delta)
 m=json.loads(Path(datos).read_bytes())
 ids=a['nodo']
 assert 0<ids.size==len(np.unique(ids))==m['nodos']
 assert ids.min()>=0 and ids.max()<h.size
 assert np.array_equal(h.flat[ids],a['antes'])
 h.flat[ids]=a['ahora']
 assert hashlib.sha256(h.tobytes()).hexdigest()==m['relieve_sha']
 if resultado is not None:
  with Path(resultado).open('xb') as f:np.save(f,h)
 return h
if __name__=='__main__':
 reconstruir(*sys.argv[1:])
