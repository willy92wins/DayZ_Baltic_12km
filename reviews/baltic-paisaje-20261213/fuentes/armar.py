from dosrios import *
import construir as builder
from package_approach_terrain import copy_bytes
import _winapi
Q=A/'agua03'
meta=read(Q/'agua.json')
outpath=A/'relieve03'
def ajustar():
 g=preparar()
 g0=base
 assert sha(A/'nuevo.npy')=='8a21f0b4321cce554e0209744db9e57265eeb55efdfb86d49ebc41cc42bb9a8f'
 diff=(g!=base)
 mask=np.load('restricciones.npz')
 assert not (mask['intacto']&(~mask['grava'])&diff).any()
 for key in ['humedal','reserva','apoyos','firme','tren','ambiental','navegable']:assert not (mask[key]&diff).any()
 assert np.max(g-base)<=0
 assert not ((pisos(g)>6*np.tan(np.deg2rad(35)))&(pisos(h)<=6*np.tan(np.deg2rad(35)))).any()
 local=np.load('cercania.npy')
 for x,z in markers:
  t,tt,_=capas(Q,x,z)
  xy=local['matrix'][:,[9,11]].astype(float)
  xy=xy[(abs(xy[:,0]-x)<37)&(abs(xy[:,1]-z)<45)&np.array([names[j].startswith('dz/plants')for j in local['model']])]
  w=lamina(tt,xy);rem=suelo(g,*xy.T)-w
  rr=suelo(base,*xy.T)-lamina(t,xy)
  assert np.min(rem-np.minimum(.07,rr))>-.00001,(x,xy[rem<.07],rem.min())
  print('raíces',x,len(xy),'margen',rem.min())
 np.save('definitivo.npy',g)
 print('relieve',sha('definitivo.npy'),int(diff.sum()))
def proyecto():
 # Mirror only the edited water addon. Other authored content is pinned and read via directory junctions.
 src=V/'proyecto04';dst=A/'proyecto03'
 dst.mkdir(exist_ok=True)
 for k in ['bin','Core','DZ','baltic_stream_pilot',world]:
  target=(src/k).resolve(strict=True)
  link=dst/k;link.parent.mkdir(parents=True,exist_ok=True)
  if not link.exists():_winapi.CreateJunction(str(target),str(link))
  assert link.samefile(target)
 folder=dst/'baltic_water_v30';folder.mkdir(exist_ok=True)
 srcp=pbos[0];assert sha(srcp)==final['archivos'][srcp.name]
 repl={Path(r['name']).name:r for r in meta}
 with srcp.open('rb') as f:
  _,rows,_=pbo_table(f,srcp.stat().st_size)
  for name,row in rows.items():
   if name=='config.bin':continue
   assert name==Path(name).name
   f.seek(row.offset);buf=f.read(row.size)
   if name in repl:
    path=Q/'native/output'/name
    assert sha(path)==repl[name]['compiled']
    buf=path.read_bytes()
   dest=folder/name
   if dest.exists():assert dest.read_bytes()==buf
   else:dest.write_bytes(buf)
 return dst
if __name__=='__main__':
 ajustar()
 if 'construir' in sys.argv:
  p=proyecto()
  builder.compilar(outpath,p,A/'definitivo.npy')
