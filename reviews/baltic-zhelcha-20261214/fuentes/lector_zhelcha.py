"""Lector del mundo con la nueva pieza. Usar rawscene con catálogo aprobado, separado del catálogo base de 16.673 nombres."""
import hashlib
from pathlib import Path
import json
from aforo import rawscene
from fuente import cat as base
extra='baltic_water_v30/p31_zhelcha_boca_16817669.p3d'
catalogo=[*base,extra]
digest=hashlib.sha256(b''.join(n.encode('ascii')+b'\0'for n in sorted(catalogo))).hexdigest()
def escena_zhelcha(wrp,control):
 assert len(catalogo)==16674 and control['catalogo_sha256']==digest
 with Path(wrp).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==control['wrp']
 d,m,r,x,z=rawscene(Path(wrp),catalogo)
 i,=(m['ids']==16817669).nonzero()[0]
 assert d['names'][m['model'][i]]==extra and (m['model']==m['model'][i]).sum()==1
 return d,m,r,x,z
if __name__=='__main__':
 import sys
 estado=json.loads(Path(sys.argv[2]).read_bytes())
 d,m,_,_,_=escena_zhelcha(sys.argv[1],estado.get('controles',estado))
 print(len(d['names']),len(m),digest)
