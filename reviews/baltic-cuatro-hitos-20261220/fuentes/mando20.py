"""Compilar la variante de Baltic sin modificar los originales del centro de control."""
from cuatro import *
from odol_reader import ODOL
import subprocess as sp
from campo20 import save as constancia
def construir(root):
 datos=read(root/'variante.json');d=root/'project/MGA_CTC';p=d.parent
 for f,h in datos['fuente'].items():assert sha(d/f)==h
 sec.vinculos(p)
 dst=root/'native';out=dst/'output'
 out.mkdir(exist_ok=True,parents=True)
 td=dst/'resources/mga_ctc';td.mkdir(parents=True,exist_ok=True)
 cmd=sec.cc.directory_command(p,dst,d/'MGA_CTC.p3d')
 assert cmd[6].startswith('-textures=')and Path(cmd[0])==sec.BIN and sha(sec.BIN)==sec.PINBIN
 cmd[6]='-textures='+str(td);cmd[-1]='*.p3d'
 com=sec.cc.raw_command(cmd)
 rc=dst/'motor.log'
 if not rc.exists():
  with rc.open('xb')as log:
   proc=sp.Popen(com,cwd=p,executable=str(sec.BIN),stdin=sp.DEVNULL,stdout=log,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW)
   print('Binarize',proc.pid,flush=True)
   ret=proc.wait()
  assert ret==0,ret
 assert {f.stem.lower()for f in out.glob('*.p3d')}=={'mga_ctc','mga_equipos','mga_servicio'}
 cambios={'mga_ctc.p3d':out/'MGA_CTC.p3d','mga_equipos.p3d':out/'MGA_Equipos.p3d'}
 origen=read(EV/'origen5.json')['archivos']['mga_ctc']
 panel=d/'data/panel_co.paa'
 informe={}
 def vec(a):return np.array([a.x,a.y,a.z])
 for k,nuevo in cambios.items():
  anterior=PRO/'mga_ctc'/k
  assert sha(anterior)==origen['compilado'][k]
  a,b=[ODOL.from_bytes(x.read_bytes(),strict=True)for x in [anterior,nuevo]]
  assert not a.lod_errors and not b.lod_errors and np.array_equal(a.resolutions,b.resolutions)
  assert np.max(abs(vec(a.model_info.bounding_center)-vec(b.model_info.bounding_center)))<.00001
  def atributos(l):
   # El compilador ordena por material. Exigir también las caras de cada componente
   # con la misma orientación de sus vértices y la misma multiplicidad.
   polys=[tuple(f.vertex_indices)for f in l.faces]
   sel={s.name:(tuple(s.selected_vertices),s.vertex_weights,sorted(polys[i]for i in s.selected_faces))for s in l.named_selections}
   assert len(sel)==len(l.named_selections)
   return dict(v=np.asarray([vec(q)for q in l.vertices],'<f4').tobytes(),t=sorted(polys),prop=l.named_properties,grupos=sel)
  iv=[]
  for x,y in zip(a.lods,b.lods):
   print(k,x.resolution,len(x.faces),len(y.faces),flush=True)
   if x.resolution>25:
    assert atributos(x)==atributos(y),(k,x.resolution)
   else:
    assert sorted(z.name.lower()for z in x.named_selections)==sorted(z.name.lower()for z in y.named_selections)
    assert len(y.faces)-len(x.faces)==(9 if k=='mga_ctc.p3d'else 0)
   iv.append([float(x.resolution),len(x.faces),len(y.faces)])
  assert b'panel_co.paa'in nuevo.read_bytes().lower()
  informe[k]=iv
 orig=BASE/'mga_ctc.pbo'
 assert sha(orig)==origen['pbo']
 h,nativos,atr=table(orig);t={k.lower():v for k,v in nativos.items()};assert len(t)==len(nativos) and h[-21:]==bytes(21) and 'data/panel_co.paa' not in t
 cab=bytearray(h[:-21])
 for n,f in cambios.items():
  assert not t[n].original
  struct.pack_into('<I',cab,t[n].fields+16,f.stat().st_size)
 cab+=b'data\\panel_co.paa\0'+struct.pack('<5I',0,0,0,0,panel.stat().st_size)+bytes(21)
 mc=root/'modelos/mga_ctc';hashes={}
 with orig.open('rb') as src:
  for n,o in t.items():
   raw=get(src,o)
   assert code(raw)==origen['compilado'][n] and not o.original
   b=cambios[n].read_bytes()if n in cambios else raw
   grabar(mc/n,b);hashes[n]=code(b);cab+=b
 b=panel.read_bytes();cab+=b
 grabar(mc/'data/panel_co.paa',b);hashes['data/panel_co.paa']=code(b)
 for n in ('config.cpp','model.cfg','$PBOPREFIX$'):grabar(mc/n,(d/n).read_bytes())
 pbo=grabar(root/'mga_ctc.pbo',cab+b'\0'+hashlib.sha1(cab).digest())
 _,final,at=table(pbo);tt={k.lower():v for k,v in final.items()};assert len(tt)==len(final) and at==atr and list(tt)==list(hashes)
 with pbo.open('rb')as f:
  for n,o in tt.items():assert code(get(f,o))==hashes[n]
 assert {k for k in hashes if hashes[k]!=origen['compilado'].get(k)}==set(cambios)|{'data/panel_co.paa'}
 perfil=dict(origen,pbo=sha(pbo),compilado=hashes,fuente=datos['fuente'])
 constancia(EV/(root.name+'.json'),dict(padre=origen['pbo'],paquete=perfil,cambios=informe,config=hashes['config.bin'],detalle=datos,bin=sec.PINBIN,log=sha(rc)))
 print('Variante',perfil['pbo'])
if __name__=='__main__':construir(Z/sys.argv[1])
