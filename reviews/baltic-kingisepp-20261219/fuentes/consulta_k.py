"""Visualizar los materiales de la instalación local. Solo comunicación en memoria con la escena."""
import sys,struct,contextlib
with contextlib.redirect_stdout(sys.stderr):
 from kingisepp import *
 from materiales_juego import mip
 from revestir_k import pbr,archivo,LIGA
def stream(keys):
 dst=sys.stdout.buffer
 for k in keys:
  assert k in LIGA
  # El editor sigue siendo portátil, sin extraer PAA al sistema de archivos.
  for j,n in enumerate(pbr(k)[:2]):
   p=archivo(n)
   b=p.read_bytes()
   a,f,r=mip(b,0)
   if j:
    assert f=='0xff05' and b'GGATZIWS'in b
    a[:,:,0]=255-a[:,:,3];a[:,:,1]=255-a[:,:,1]
   a[:,:,3]=255
   dst.write(struct.pack('<II',*r[0]));dst.write(bytes.fromhex(code(b)))
   dst.write(np.ascontiguousarray(a[::-1]).tobytes());dst.flush()
if __name__=='__main__':stream(sys.argv[1:])
