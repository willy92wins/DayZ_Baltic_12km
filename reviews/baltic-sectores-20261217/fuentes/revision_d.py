from ajuste_arcen import *
from replantar import recolocar
from importlib.util import module_from_spec,spec_from_file_location
def crear(*args):
 spec=spec_from_file_location('mundo_sectores',Path(__file__).with_name('mundo.py'))
 m=module_from_spec(spec);spec.loader.exec_module(m);m.crear(*args)
from revision_c import enlazar
def cambios(root):
 t=np.load(root/'altura_prueba.npy');y=np.load(C/'hu.npy');j=t!=y
 assert np.sum(j)==read(root/'ajuste_arcen.json')['nodos']and not np.any(j&trazar())
 assert not np.any(j&ndi.maximum_filter(cierres()|campo['nucleo']|vigente()['respeto'],3))
 assert not j[1130:1172,785:821].any()
 base=read(root/'reubicadas.json')
 a=read(root/'asientos.json')
 prev=read(M/'evidencia/W/asiento.json')['ajustes'][1]['final']
 assert len(base)==7418 and a['id']==[r['id'] for r in base[-6:]] and np.sum(np.array(a['libre'])<0)==5
 assert base[-1]['id']==prev['id']==17371112 and a['libre'][-1]>.27
 assert abs(a['alturas']['gravaV'][-1]-prev['apoyo_visible_m'])<.001 and abs(a['alturas']['grava'][-1]-prev['apoyo_fisico_m'])<.001
 t0=base[:-1]
 save(root/'reubicadas_validas.json',t0)
 yy=np.array([v['pos'] for v in t0[-5:]]);ii=np.array([v['ix']for v in t0[-5:]])
 gc=celda(*yy.T)
 assert not(campo['apoyos'][gc]|campo['navegable'][gc]|hum[gc]|rv[gc]).any()
 assert np.max(np.maximum(hidrografia().top(yy,.85),plano_agua()[0].top(yy))-suelo(yy,t))<0
 a0=read(D/'B1/reparto4.json');r0=read(D/'B1/llegadas3.json')
 sol=np.array([b['p']for v in a0 for b in [v]+v['variantes']])
 assert min(cKDTree(sol).query(yy)[0])>8.
 assert np.max(abs(suelo(sol,t)-suelo(sol,y)))<.00001
 assert min(cKDTree(np.vstack([equi(v['p'],.45)for v in r0.values()])).query(yy)[0])>5.
 if not (root/'arbolado.json').exists():recolocar(t,t0,root)
 with np.load(root/'vegetacion.npz')as f:
  ix=f['planta'][f['traslado']];q=f['nuevo'][f['traslado']]-f['antes'][f['traslado']]
  p=xz.copy();p[ix]+=q[:,::2]
 fin=Path(root/'raices.json')
 if not fin.exists():
  usados,d,nivel=posibles(t,p)
  assert len(d[d<-.0006])==1 and int(ob['ids'][sel[usados[np.argmin(d)]]])==17371112
  d[np.argmin(d)]=a['libre'][-1]
  assert min(d)>-.0006,min(d)
  save(fin,dict(control=len(d),bajo_agua=int(np.sum(d<-.0006)),bajo_mar_minimo=d.min(),apoyo_anterior=prev,ultimos=t0[-5:]))
 if not (C/'hv.npy').exists():np.save(C/'hv.npy',t)
 assert sha(C/'hv.npy')==sha(root/'altura_prueba.npy')
 if not (root/'wrp.json').exists():crear(root,C/'hv.npy',root/'vegetacion.npz')
 for n in ('reparto4.json','llegadas4.json'):enlazar(D/'C1'/n,root/n)
 a=read(D/'C1/ribera.json');a.update(base_local=a['terreno'],terreno=sha(C/'hv.npy'),identica_ventana=True)
 save(root/'ribera.json',a);save(root/'acabado.json',read(D/'C1/ajuste.json')if (D/'C1/ajuste.json').exists()else read(D/'C1/acabado.json'))
 print('ajustes',np.sum(j),'movidos',len(ix),flush=True)
if __name__=='__main__':cambios(D/'D1')
