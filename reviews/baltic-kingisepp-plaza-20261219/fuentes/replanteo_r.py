"""Cruzar modelos ODOL con los del WRP original. Sin modificar el emplazamiento."""
import plaza as pk
from lote_k import *
from fidelidad_k import medicion,nombre
from pasos_k import revisar
from vereda_k import revisar_calle
def emplazar(root,lote):
 data=read(pk.CALLE/'obra.json')
 assert data['geometria']==firma(pk.CALLE/'caras.npz')==read(pk.E/'recorridos.json')['geometria']
 orig=read(pk.E/'registro_kingisepp.json')
 rep=read(lote/'pieza.json')['ficheros']
 add=read(pk.T/'barniz1/materia.json')['paa']['barrio_ca']['paa']
 original=table(pk.BD/PBO)[1]
 caras0=dict(np.load(pk.CALLE/'caras.npz'))
 zonas=data['zonas']
 info={}
 for i,o in enumerate(data['nuevos']):
  k=o['ref']
  if k not in ADIC:continue
  t=rep[PIEZAS[k]]
  assert o=={a:b for a,b in orig[i].items()if a not in ("indice","tesela","modelo")} and np.array_equal(o['matrix'],puesto(k,t['offset']))
  assert o['sha']==pk.A['pbo'][PBO]['recursos'][o['path'].split(WORLD+'/')[1]]
  o['sha']=t['odol']
  mod=od.ODOL.from_bytes((lote/'native/output'/Path(o['path']).name).read_bytes(),strict=True)
  c=superficies(o,lote)
  assert set(c)=={'geo','paso','vis'}
  checks=[]
  for j,u in enumerate(t['log']):
   l=mod.lods[j]
   check=medicion(k,l,u)
   for s in l.sections:
    m=l.materials[s.material_index]
    a=[nombre(l.textures[s.texture_index]),nombre(m.material_name)]
    for v in m.stage_textures:
     if v.texture and not v.texture.startswith('#'):a.append(nombre(v.texture))
    for n in a:
     if n.startswith('dz/'):assert (PROJ/n).is_file(),n
     else:
      assert n.startswith(WORLD+'/')
      r=n[len(WORLD)+1:]
      p=lote/'project'/n
      with (pk.BD/PBO).open('rb') as f:
       assert sha(p)==(add if r=='kingisepp/barrio_ca.paa' else code(get(f,original[r]))),r
   checks.append(check)
  info[k]=dict(odol=t['odol'],mlod=t['mlod'],centro=o['matrix'],lods=checks)
  for n,a in c.items():
   key=k+'_'+n
   assert key in caras0
   caras0[key]=a
   v=a
   if n=='vis':v=a[(a[:,:,2]-cota(a[:,:,:2])).max(axis=1)>.058]
   zonas[key]=unir(v).wkb_hex
  print(k,len(c['vis']),len(c['geo']),len(c['paso']),t['odol'],flush=True)
 assert set(info)==set(ADIC)
 save(root/'lods.json',info)
 with io.BytesIO()as f:
  np.savez(f,**caras0)
  grabar(root/'caras.npz',f.getvalue())
 data.update(mundo=pk.A['mundo'],geometria=firma(root/'caras.npz'),lote_exterior=sha(lote/'pieza.json'))
 save(root/'obra.json',data)
 revisar(root)
 revisar_calle(root,Z/'terreno4')
if __name__=='__main__':emplazar(*(pk.T/q for q in sys.argv[1:]))
