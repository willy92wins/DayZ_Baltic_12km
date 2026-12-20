from casos import *
refm=m0
root=P/'obra03';U=P;parent=refm;g0=grid
a=read(root/'relectura.json')
assert sha(root/'certified.wrp')==a['wrp']
assert sha(P/'origen/certified.wrp')==refm['mundo']
d0,m0,_,_,_=escena(P/'origen/certified.wrp')
d1,m1,_,_,_=escena(root/'certified.wrp')
assert len(m0)==len(m1)==a['objetos']
assert np.array_equal(d0['heights'],g0)
g=d1['heights'];ch=g!=g0
i,j=np.nonzero(ch&freeze)
assert not np.any(ch&freeze)
assert not any((ch&fixed[t]).any()for t in fixed if t not in ('tren','apoyos'))
grid=g0.copy()
diff=np.load(U/'cambios.npz')
assert np.array_equal(grid.ravel()[diff['nodo']],diff['antes'])
grid.ravel()[diff['nodo']]=diff['ahora']
assert np.array_equal(grid,d1['heights']) and np.array_equal(grid,np.load(U/'alturas_finales.npy'))
remap={n:i for i,n in enumerate(d1['names'])}
mapper=np.array([remap[n]for n in d0['names']])
idx=np.full(int(m1['ids'].max()-m1['ids'].min()+1),-1,dtype='i4')
idx[m1['ids']-m1['ids'].min()]=np.arange(len(m1))
rows=idx[m0['ids']-m1['ids'].min()]
assert (rows>=0).all() and np.array_equal(m0['ids'],m1['ids'][rows])
assert np.array_equal(mapper[m0['model']],m1['model'][rows])
isplant=np.array([n.startswith('dz/plants')for n in d0['names']])[m0['model']]
for col in range(12):
 if col!=10:assert np.array_equal(m0['matrix'][:,col],m1['matrix'][rows,col])
dy=m1['matrix'][rows,10].astype(float)-m0['matrix'][:,10]
assert not (dy[~isplant]!=0).any()
change=np.flatnonzero(dy!=0)
expected=suelo(grid.astype(float)-g0,m0['matrix'][:,9].astype(float),m0['matrix'][:,11].astype(float))
assert float(np.max(np.abs(dy[isplant]-expected[isplant])))<.00001
models=read(P/'cauces/models.json')
assert {r['oid']for r in models}=={19400239,16817686,16819810,16819811,16819886,16819887,16819910,16819922} and len(models)==8
for item in models:
 idx=np.flatnonzero(m1['ids']==item['oid']);assert len(idx)==1
 assert np.array_equal(m1['matrix'][idx[0]].reshape(4,3),np.array(item['pose']))
 assert d1['names'][m1['model'][idx[0]]]==item['name']
 assert (m1['model']==m1['model'][idx[0]]).sum()==1
assert all(a[k]==parent['controles'][k] for k in ('hash_viales','hash_clases','viales','clases','objetos'))
note=dict(anterior=parent['mundo'],actual=a['wrp'],nodos=len(diff['nodo']),conservados=len(m1),cambios_horizontales=0,cambios_verticales_fuera_de_plantas=0,plantas_reajustadas=len(change),bajada_plantas_max_m=float(-dy.min()),agua_poses_conservadas=len(models)-1,tren_poses_conservadas=1,registrados_una_vez=len(models),subida_plantas_max_m=float(dy.max()),viales_y_clases_identicos=True)
save(U/'comparacion3.json',note)
np.savez_compressed(U/'vegetacion3.npz',id=m0['ids'][change],antes=m0['matrix'][change,10],ahora=m1['matrix'][rows[change],10])
print(note)
