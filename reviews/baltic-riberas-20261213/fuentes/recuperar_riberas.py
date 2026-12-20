"""Reproduce the exact revision terrain from the parent 2048x2048 float array. No game processes."""
from pathlib import Path
import numpy as np
import hashlib,sys
def recuperar(entrada,delta,salida):
 g=np.load(entrada,allow_pickle=False)
 def digest():return hashlib.sha256(g.tobytes()).hexdigest()
 if g.shape!=(2048,2048) or digest()!='97a133ea3a780de496f772c5ea0dbde4fadd42c4105e85d3a05afe276cfab838':
  raise ValueError('Se requiere la altura leída del WRP de Baltic-Paisaje 9dcc4fc2')
 with np.load(delta,allow_pickle=False) as patch:
  i=patch['nodo']
  if np.unique(i).size!=653 or i.size!=653 or not np.array_equal(g.flat[i],patch['antes']):
   raise ValueError('Las alturas no corresponden al ajuste archivado')
  g.flat[i]=patch['ahora']
 if digest()!='a93f3c2f063570348674bbcbcf31523bf390b72c892f9558f4735fe1aecb5f12':
  raise ValueError('Altura resultante distinta del WRP entregado')
 with Path(salida).open('xb') as f:np.save(f,g,allow_pickle=False)
 print(digest())
if __name__=='__main__':recuperar(*sys.argv[1:])
