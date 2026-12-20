from ahorro import *
from ribera_pinar import Vuelta,nodos,caminos,equi,tfin
from flora import puntos
from respaldo_temporal import real
from importlib.util import module_from_spec,spec_from_file_location
src=real/'L1';out=real/'M1'
def superponer(o,t,ft):
 assert np.sum(t!=ft)==13 and np.all(t[celda(*nodos.T)]>ft[celda(*nodos.T)])
 d=cKDTree(nodos)
 for k in ('humedal','reserva','apoyos','navegable','tren','firme','isla'):
  assert not (campo[k]&(t!=ft)).any()
 def prueba(q):
  j=d.query(q)[0]
  assert np.min(j)>8.49 or np.array_equal(suelo(q,t),suelo(q,ft))
  return dict(n=len(j),distancia=float(np.min(j)))
 a=read(src/'reparto5.json');y=read(src/'llegadas5.json')
 fijas=dict(sendas=prueba(np.vstack([equi(p,.16)for p in caminos().values()])),
    accesos=prueba(np.vstack([equi(np.array(p),.16)for p in [v['tramo']for v in a if v.get('clase')!='lancha']+[z['p']for z in y.values()]])),
    solares=prueba(np.asarray([l['p']for e in a for l in [e,*e['variantes']]])),
    pies=prueba(o.pies[:,::2]),piedras=prueba(np.vstack([v[:,::2]for _,v,_ in o.piedra.values()])))
 assert fijas['solares']['n']==222 and len(y)==14 and len(caminos())==108
 idx=o.indice
 plant=o.plantas[:,::2]
 diff=suelo(plant,ft)-suelo(plant,t)
 puntos_id=idx[diff!=0]
 rows=sel[puntos_id]
 assert len(rows)==4 and np.array_equal(ob['ids'][rows],[19029109,19030013,19028499,19030198])
 pts=puntos(rows);q=pts[:,::2]
 new=suelo(q,ft);prev=suelo(q,t)
 assert (new>2.9).all() and (prev>new).all()and np.all(abs(pts[:,1]-prev)<.08)
 assert min(cKDTree(o.raw).query(q)[0])>9.75
 with np.load(D/'D1/vegetacion.npz')as before:
  assert sha(D/'D1/vegetacion.npz')==sha(src/'vegetacion.npz')
  antes=ob['matrix'][rows,9:].copy();despues=antes.copy()
  despues[:,1]=antes[:,1].astype(float)+new-prev
  assert np.array_equal(despues[:,::2],antes[:,::2])
  assert np.max(abs(pts[:,1]+(despues.astype(float)-antes)[:,1]-new-(pts[:,1]-prev)))<.000001
  gr=dict(ix=rows,planta=puntos_id,antes=antes,nuevo=despues,traslado=np.zeros(len(rows),bool),tipo=ob['model'][rows])
  assert set(gr)==set(before.files)
  assert not np.isin(rows,before['ix']).any()
  orden=np.argsort(np.r_[before['ix'],rows])
  ar={k:np.concatenate([before[k],gr[k].astype(before[k].dtype)])[orden]for k in gr}
  assert np.array_equal(ar['planta'][ar['traslado']],before['planta'][before['traslado']])
  assert np.array_equal(ar['nuevo'][ar['traslado']],before['nuevo'][before['traslado']])
  assert len(ar['nuevo'])==85350
  if not (out/'vegetacion.npz').exists():np.savez_compressed(out/'vegetacion.npz',**ar)
  with np.load(out/'vegetacion.npz')as v:assert all(np.array_equal(ar[k],v[k])for k in ar)
 stats=read(src/'arbolado.json')
 stats.update(archivo=sha(out/'vegetacion.npz'),solo_cota=stats['solo_cota']+4)
 assert np.all(q//3072==[1,0])and stats['sectores'][13]['sector']==14
 stats['sectores'][13]['ajustes']+=4
 save(out/'arbolado.json',stats)
 with np.load(real/'base/zonacosta.npz')as z:
  m=(z['zona']>0)&(abs(z['dc'])<14.)
  assert not np.any(ndi.maximum_filter(m,5)&(ft!=tfin))
 with np.load(real/'base/campos.npz')as z:
  for name in ('p','borde'):
   q=z[name][:,::2]
   assert np.array_equal(suelo(q,tfin),suelo(q,ft))
   fijas[name]=dict(n=len(q),distancia=d.query(q)[0].min())
 res=dict(objetos=ob['ids'][rows],prev=pts,delta_y=despues[:,1]-antes[:,1],tierra_inicial=prev,tierra_final=new,
    terreno_inicial=code(t.tobytes()),terreno_final=code(ft.tobytes()),nodos=nodos,antes=t[celda(*nodos.T)],despues=ft[celda(*nodos.T)],resguardos=fijas)
 return res
def hacer():
 out.mkdir(exist_ok=True)
 o=Vuelta()
 prev=read(src/'wrp.json');t=np.load(D/'linde/altura_prueba.npy');ft=np.load(D/'p_pinar/altura_prueba.npy')
 assert code(t.tobytes())==prev['alturas']and code(ft.tobytes())==read(D/'p_pinar/puntos.json')['alturas']
 cambios=superponer(o,t,ft)
 print(cambios['resguardos'],cambios['delta_y'],flush=True)
 put(out/'altura_prueba.npy',(D/'p_pinar/altura_prueba.npy').read_bytes())
 spec=spec_from_file_location('mundo_pinar',Path(__file__).with_name('mundo.py'))
 m=module_from_spec(spec);spec.loader.exec_module(m);m.D=real
 m.crear(out,out/'altura_prueba.npy',out/'vegetacion.npz')
 nuevo=read(out/'wrp.json')
 for k in ('base','objetos','vegetacion','movidos','simbolos','suelo','catalogo','inventario'):
  assert prev[k]==nuevo[k],k
 assert nuevo['xyz']==85350
 # Releer los objetos de L y M independientemente del constructor.
 def ver(root,q):
  return np.memmap(root/WRP.name,dtype=vv.DTYPE,mode='r',offset=q['offset'],shape=(q['objetos'],))
 a=ver(D/'vuelta',prev);b=ver(out,nuevo)
 idx=np.flatnonzero(a!=b)
 assert np.array_equal(b['ids'][idx],cambios['objetos'])
 assert np.array_equal(a['matrix'][idx,10]+cambios['delta_y'],b['matrix'][idx,10])
 copia=a[idx].copy();copia['matrix'][:,10]=b['matrix'][idx,10]
 assert copia.tobytes()==b[idx].tobytes()
 with (out/WRP.name).open('rb') as f:
  f.seek(nuevo['offset']);suma=hashlib.sha256()
  while y:=f.read(4<<20):suma.update(y)
 cambios.update(padre=prev['wrp'],wrp=nuevo['wrp'],cola=suma.hexdigest())
 save(out/'control_terreno.json',cambios)
 # Informe sectorial actualizado. Las medidas de vías se contrastan con el relieve nuevo.
 f=read(src/'perfiles.json')
 assert f['terreno']==read(real/'D1/wrp.json')['wrp']and f['obras']['restricciones']==cambios['resguardos']['p']['n']
 f['terreno']=nuevo['wrp'];f['obras']['niveles']=read(out/'arbolado.json')
 for j,r in enumerate(f['sectores']):
  u,v=divmod(j,4);k=np.s_[u*512:(u+1)*512,v*512:(v+1)*512]
  r['relieve']=int(np.sum(ft[k]!=h[k]))
  r['ajustes']=f['obras']['niveles']['sectores'][j]['ajustes']
 assert sum(r['relieve']for r in f['sectores'])==nuevo['nodos']
 assert sum(r['ajustes']for r in f['sectores'])==nuevo['xyz']
 save(out/'perfiles.json',f)
 print('Último relieve',nuevo['nodos'],nuevo['wrp'],f['sectores'][13]['relieve'],flush=True)
