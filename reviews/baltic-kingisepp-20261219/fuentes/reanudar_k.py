"""Solo para una entrada de Binarize interrumpida después de fijar su huella."""
from sector_k import *
def terminar(caja,plan):
 root=Z/caja/'intervencion'
 p=root/'project'
 meta=read(root/'entrada.json');res=read(root/'sector.json');info=read(root.parent/'seleccion.json')
 assert meta['input']==sha(root/WRP)=='3af6a2b3bce5f13edd6806ff606e33250a8326c5d7506d14bbfee72d1bc3c282'
 assert meta['exe']==PINBIN and info['obra']==plan and meta['objetos']==5241
 assert res['nuevos']==info['nuevos']and res['cambios']==info['cambios']and res['toca']==info['toca']
 assert sha(p/WORLD/'config.cpp')==res['config']
 a=ens.Mundo(MAPA);assert code(a.buf)==ANT['mundo']
 radio=ens.expandir(info['toca'],3)
 vec=np.concatenate([a.grupo(i) for i in np.flatnonzero(radio[ens.orden])])
 mover={o['id']:o['matrix']for o in info['cambios']}
 q=[dict(path=a.n[r['model']],matrix=mover.get(r['ids'],r['matrix']),id=r['ids'])for r in vec]+res['nuevos']
 assert code(fuente(a,q))==meta['input']
 assert set(res['modelos'])==set(o['path']for o in q)
 print('Entrada de sector recuperada',len(q),flush=True)
 binarizar(root,a,p,q)
if __name__=='__main__':terminar(*sys.argv[1:])
