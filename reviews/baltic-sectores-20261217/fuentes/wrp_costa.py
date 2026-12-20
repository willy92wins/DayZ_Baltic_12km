from vigilar_costa import *
from copy import deepcopy
sys.path.insert(0,str(D/'micros'))
import lzokay
fileWRP='baltic_trial.wrp'
def cab(buf):
 inv='0b7d297cf1acda3dff65e4f7715b5e24fc389b4e1db3e0434745d619f33aff23'
 assert vv.LARGE_MODEL_INVENTORIES.setdefault(16728,inv)==inv
 v=vv.world_sections(bytes(buf[:(32<<20)]),len(buf))[0]
 assert code(b''.join(n.encode('ascii')+b'\0'for n in sorted(v['names'])))==inv
 pos=sum(len(s)for s in v['sections'].values())
 assert v['sections']['height']==list(v['sections'].values())[-1]
 assert buf[:pos]==b''.join(v['sections'].values())
 return v,pos
def obj(buf,c):
 return np.frombuffer(buf,dtype=vv.DTYPE,offset=c['offset'],count=c['count'])
def efecto(filas,a,b,s,original,ident):
 # Control independiente de la lista provisional. Releer todos los modelos vegetales y sus orígenes verdaderos.
 cat=read(E/'especies.json')
 c=np.zeros((meta0['catalogo'],3))
 for j,u in cat.items():c[int(j)]=u['centro']
 idx=np.flatnonzero(np.isin(filas['model'],np.array(list(map(int,cat)))))
 assert len(idx)==meta0['vegetacion']
 cambio=ndi.maximum_filter(a!=b,5)
 tr=filas['matrix'][idx].astype(float);mod=filas['model'][idx]
 plantas=tr[:,9:]-np.einsum('ij,ijk->ik',c[mod],tr[:,:9].reshape(-1,3,3))
 q=plantas[:,::2]
 assert np.all(q>=0.)and np.max(q)<12288.
 primaria=np.flatnonzero(cambio[cel(q)])
 k=q[primaria]
 assert np.max(k)<12282.
 ha=tierra(a,k);hb=tierra(b,k)
 ys=tr[primaria,10].astype('f')
 yb=(ys.astype(float)+(hb-ha)).astype('f')
 u=np.where(yb!=ys)[0];r=primaria[u];tabla=idx[r]
 delta=yb[u]-ys[u]
 assert len(r)>0 and np.max(np.abs((yb.astype(float)-ys)-(hb-ha)))<1.e-6
 assert np.max(np.abs(hb-ha))<=.17401 and np.min(hb[u])>.94999
 assert np.max(abs(plantas[r,1]-ha[u]))<.13
 assert np.array_equal(filas['ids'][tabla],s['id'][np.isin(s['fila'],tabla)])
 assert np.array_equal(plantas[r],s['pie'][np.isin(s['fila'],tabla)])
 print('Asientos',len(r),'error de altura conservada',float(np.max(np.abs((yb.astype(float)-ys)-(hb-ha)))),flush=True)
 # Excluir todos los objetos que no sean plantas ni las láminas de los lagos.
 ot=np.flatnonzero(~np.isin(filas['model'],np.array(list(map(int,cat)))))
 p=mundo(ident)
 dm=cKDTree(p).query(filas['matrix'][ot,9::2])[0]
 cer=ot[dm<17.]
 grupos=Counter(original['names'][filas['model'][v]].split('/')[0] for v in cer)
 print('Otros objetos',grupos,flush=True)
 for v in cer:
  name=original['names'][filas['model'][v]]
  assert name.startswith('baltic_water_v30/p31_'),name
 return dict(filas=tabla,plantas=r,objetos=filas['ids'][tabla],nueva=yb[u],inicial=ys[u],cambio=delta,pie=plantas[r],suelo=ha[u],resultado=hb[u],otros_a_17_m=grupos)
def tabla_delta(filas,meta):
 v=read(RUTA/'arbolado.json')
 assert v['archivo']==sha(RUTA/'vegetacion.npz')
 with np.load(RUTA/'vegetacion.npz')as f:ant={k:f[k]for k in f}
 assert np.array_equal(filas['matrix'][ant['ix'],9:],ant['nuevo'])
 f=meta['filas']
 extra=~np.isin(f,ant['ix'])
 antiguo=filas['matrix'][f,9:].copy();despues=antiguo.copy();despues[:,1]=meta['nueva']
 assert np.array_equal(antiguo[:,1],meta['inicial'])
 nuevo0=ant['nuevo'].copy()
 indices=np.searchsorted(ant['ix'],f[~extra])
 assert np.array_equal(ant['ix'][indices],f[~extra])
 assert np.array_equal(ant['nuevo'][indices],antiguo[~extra])
 print('Coinciden con variaciones previas',len(indices),'nuevas',int(sum(extra)),flush=True)
 ant['nuevo'][indices]=despues[~extra]
 z1=dict(ix=f,planta=meta['plantas'],antes=antiguo,nuevo=despues,traslado=np.zeros(len(f),bool),tipo=filas['model'][f])
 ordenar=np.argsort(np.r_[ant['ix'],f[extra]])
 reg={k:np.concatenate([a,z1[k][extra].astype(a.dtype)])[ordenar] for k,a in ant.items()}
 assert np.all(np.diff(reg['ix'])>0)
 assert np.all(np.any(reg['antes']!=reg['nuevo'],1))
 assert np.array_equal(np.any(reg['antes'][:,::2]!=reg['nuevo'][:,::2],1),reg['traslado'])
 assert np.array_equal(nuevo0[:,::2],reg['nuevo'][np.searchsorted(reg['ix'],ant['ix']),::2])
 assert int(sum(reg['traslado']))==7417
 loc=nuevo/'vegetacion.npz'
 if not loc.exists():np.savez_compressed(loc,**reg)
 with np.load(loc)as d:
  for k,o in reg.items():assert np.array_equal(d[k],o)
 v.update(solo_cota=v['solo_cota']+int(extra.sum()),archivo=sha(loc))
 # Cada cambio adicional es vertical. Los movimientos se siguen contando por sector del origen.
 add=meta['pie'][extra]
 num=add[:,0]//3072+4*((12288-add[:,2])//3072)
 for j,u in enumerate(v['sectores']):
  u['ajustes']+=int(np.sum(num==j))
 assert sum(u['ajustes']for u in v['sectores'])==len(reg['ix'])
 assert v['solo_cota']+v['traslados']==len(reg['ix'])
 save(nuevo/'arbolado.json',v)
 return v,reg
def producir():
 x,a,b,idx=cargar_par()
 assert (nuevo/'altura_prueba.npy').exists()and np.array_equal(b,np.load(nuevo/'altura_prueba.npy'))
 v=read(WRK/'final/resguardo.json');s=datos()
 src=(RUTA/fileWRP).read_bytes();assert code(src)==meta0['wrp']
 print('Leyendo mundo',code(src),flush=True)
 c,k=cab(src);assert np.array_equal(c['heights'],a)
 assert c['count']==meta0['objetos']and c['offset']==meta0['offset']
 filas=obj(src,c)
 e=efecto(filas,a,b,s,c,idx)
 stats,p=tabla_delta(filas,e)
 assert abs(len(e['filas'])-v['plantas'])<=2
 # El bloque de alturas cambia de longitud. Mantener todos los bytes restantes salvo la Y de las plantas que toca reasentar.
 bloque=lzokay.compress(b[::-1].tobytes())
 assert lzokay.decompress(bloque,b.nbytes)==b[::-1].tobytes()
 inicio=src[:k-len(c['sections']['height'])]+bloque
 out=bytearray(inicio);out.extend(memoryview(src)[k:])
 dst=memoryview(out)
 off=c['offset']+len(inicio)-k
 fil=np.frombuffer(dst,dtype=vv.DTYPE,count=c['count'],offset=off)
 fil['matrix'][e['filas'],10]=e['nueva']
 assert np.array_equal(fil['matrix'][p['ix'],9:],p['nuevo'])
 dest=put(nuevo/fileWRP,out);res=dest.read_bytes()
 assert code(res)==code(out)
 actual,k2=cab(res)
 assert k2==len(inicio)and actual['offset']==off and np.array_equal(actual['heights'],b)
 assert actual['names']==c['names']and actual['materials']==c['materials']
 assert actual['count']==c['count']and actual['map_size']==c['map_size']
 # Releer y reconstruir M a partir de N sin confiar en el empaquetador.
 tablas=obj(res,actual)
 assert np.array_equal(np.flatnonzero(tablas!=filas),e['filas'])
 assert np.array_equal(tablas['matrix'][e['filas'],10],e['nueva'])
 rep=bytearray(res[k2:]);r=np.frombuffer(rep,dtype=vv.DTYPE,count=c['count'],offset=off-k2)
 r['matrix'][e['filas'],10]=e['inicial']
 assert rep==memoryview(src)[k:]
 h0=np.load(B/'h.npy');total=int(np.count_nonzero(h0!=b))
 f=deepcopy(meta0)
 f.update(wrp=code(res),bytes=len(res),offset=off,xyz=len(p['ix']),solo_vertical=stats['solo_cota'],nodos=total,alturas=code(b.tobytes()))
 save(nuevo/'wrp.json',f)
 v.update(terreno=f['wrp'],cola=code(res[off:]),modificaciones=e,indice=idx,antes=a.flat[idx],despues=b.flat[idx])
 save(nuevo/'control_terreno.json',v)
 print('Wrp',f['wrp'],f['xyz'],f['nodos'],f['offset'],flush=True)
 v=read(RUTA/'perfiles.json')
 assert v['terreno']==meta0['wrp']
 v['terreno']=f['wrp'];v['obras']['niveles']=stats
 for j,u in enumerate(v['sectores']):
  ii,jj=divmod(j,4);s=np.s_[ii*512:(ii+1)*512,jj*512:(jj+1)*512]
  u['relieve']=int(np.sum(h0[s]!=b[s]));u['ajustes']=stats['sectores'][j]['ajustes']
 assert sum(u['relieve']for u in v['sectores'])==f['nodos']
 assert sum(u['ajustes']for u in v['sectores'])==f['xyz']
 save(nuevo/'perfiles.json',v)
 for nombre in ('ribera.json','reubicadas_validas.json','densidad.npz','llegadas5.json','ajuste_arcen.json','asientos.json','raices.json','lineas.json','reparto5.json','copas.json'):enlazar(RUTA/nombre,nuevo/nombre)
 info=read(RUTA/'rendimiento.json');info.update(fuente=f['wrp'],cola_verificada=code(res[off:]),delta_final=f"Entre M y N sólo cambian {len(e['filas'])} valores Y en la tabla de objetos. Conservados todos los XZ, modelos y cantidades.")
 save(nuevo/'rendimiento.json',info)
 a=read(RUTA/'acabado.json');a.update(prueba='N',base=read(RUTA/(pack+'.json'))['mapa'])
 save(nuevo/'acabado.json',a)
 put(nuevo/'plano/08-Entorno.csv',(RUTA/'plano/08-Entorno.csv').read_bytes())
 print('Copia de edición completa',flush=True)
if __name__=='__main__':producir()
