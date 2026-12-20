"""Reutilizar el catálogo del sector si solo se cambió una cerca y se devolvió un arbusto."""
from sector_k import *
from sector_k import _winapi
from testigo_k import preparar
def ejecutar(base,root,plan):
 preparar(base,root,plan)
 info=operacion(plan)
 doc=read(base/'seleccion.json')
 assert info['lotes']==doc['lotes']
 v={x['id']:x for x in doc['cambios']}
 arbusto=v.pop(17627731)
 assert arbusto['tipo']=='matorral'and list(v.values())==info['cambios']
 assert len(info['nuevos'])==len(doc['nuevos'])==91
 assert [(a['id'],a['ref'])for a,b in zip(info['nuevos'],doc['nuevos'])if a!=b]==[(19402625,'P069')]
 for a,b in zip(info['nuevos'],doc['nuevos']):
  assert a==dict(b,matrix=a['matrix'])
 save(root/'seleccion.json',info)
 a=ens.Mundo(MAPA)
 assert code(a.buf)==ANT['mundo']
 u=base/'intervencion';s=root/'intervencion';s.mkdir(exist_ok=True,parents=True)
 m=read(u/'sector.json');d=read(u/'recibo.json')
 assert d['codigo']==0 and d['entrada']==sha(u/WRP)and d['salida']==sha(u/'nativo/output'/WRP)
 assert m['config']==sha(plan/'cfg/config.cpp')and m['entorno']==3 and m['original']==ANT['mundo']
 assert m['toca']==info['toca'] and m['nuevos']==doc['nuevos']and m['cambios']==doc['cambios']
 p=s/'project';src=u/'project'
 assert p.parent.resolve().parent.parent==Z.resolve()and src.resolve().parent.parent.parent==Z.resolve()
 assert src.is_dir()and not src.is_junction() and not src.is_symlink()
 if not p.exists():_winapi.CreateJunction(str(src.resolve(strict=True)),str(p))
 assert p.is_junction()and p.samefile(src)
 assert sha(p/WORLD/'config.cpp')==m['config']
 radio=ens.expandir(info['toca'],3)
 vec=np.concatenate([a.grupo(i) for i in np.flatnonzero(radio[ens.orden])])
 def objetos(serie):
  mover={o['id']:o['matrix']for o in serie['cambios']}
  assert set(mover)<=set(vec['ids'])
  return [dict(path=a.n[r['model']],matrix=mover.get(r['ids'],r['matrix']),id=r['ids'])for r in vec]+serie['nuevos']
 assert code(fuente(a,objetos(doc)))==d['entrada']
 q=objetos(info)
 assert set(m['modelos'])==set(o['path']for o in q)
 assert all(o['sha']==m['modelos'][o['path']]for o in info['nuevos'])
 save(s/'sector.json',dict(m,nuevos=info['nuevos'],cambios=info['cambios']))
 print('Relación de modelos idéntica.',len(q),'objetos.',flush=True)
 binarizar(s,a,p,q)
if __name__=='__main__':ejecutar(*(Z/n for n in sys.argv[1:]))
