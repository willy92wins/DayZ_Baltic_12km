from bajos_costa import *
from wrp_costa import cab,obj,fileWRP,lzokay
from copy import deepcopy
def grabar():
 a=np.load(ORIG/'altura_prueba.npy');b=np.load(DEST/'altura_prueba.npy');v=read(DEST/'bajos.json')
 assert code(b.tobytes())==v['alturas']and code(a.tobytes())==m0['alturas']
 assert (a!=b).sum()==v['nodos']==6
 src=(ORIG/fileWRP).read_bytes();assert code(src)==m0['wrp']
 c,k=cab(src);assert np.array_equal(c['heights'],a)
 assert c['count']==m0['objetos']and c['offset']==m0['offset']
 filas=obj(src,c)
 # Contrastar todos los objetos del WRP con la superficie corregida, con el centro del pie de cada modelo.
 cat=read(E/'especies.json')
 centros=np.zeros((m0['catalogo'],3))
 for j,u in cat.items():centros[int(j)]=u['centro']
 ind=np.flatnonzero(np.isin(filas['model'],np.array(list(map(int,cat)))))
 assert len(ind)==m0['vegetacion']
 org=filas['matrix'][ind].astype(float)
 pie=org[:,9:]-np.einsum('ij,ijk->ik',centros[filas['model'][ind]],org[:,:9].reshape(-1,3,3))
 cambio=ndi.maximum_filter(a!=b,5)
 p=pie[:,::2];donde=cambio[cel(p)]
 q=p[donde];y0=tierra(a,q);y1=tierra(b,q)
 assert np.max(abs(y1-y0))<1.e-7
 assert np.array_equal(org[donde,10].astype('f'),(org[donde,10]+(y1-y0)).astype('f'))
 otros=np.ones(c['count'],bool);otros[ind]=False
 qot=filas['matrix'][otros,9::2]
 dist=cKDTree(qot).query(mundo(np.flatnonzero(a!=b)))[0]
 assert dist.min()>15.,dist
 v.update(controles_en_suelo=int(donde.sum()),distancia_otros=float(dist.min()))
 print(len(q),'apoyos, máx.',np.max(abs(y1-y0)),'otros',dist.min(),flush=True)
 bloque=lzokay.compress(b[::-1].tobytes())
 assert lzokay.decompress(bloque,b.nbytes)==b[::-1].tobytes()
 inicio=src[:k-len(c['sections']['height'])]+bloque
 out=bytearray(inicio);out.extend(memoryview(src)[k:])
 off=c['offset']+len(inicio)-k
 dest=put(DEST/fileWRP,out);res=dest.read_bytes()
 assert code(res)==code(out)
 actual,k2=cab(res)
 assert k2==len(inicio)and actual['offset']==off and np.array_equal(actual['heights'],b)
 assert actual['names']==c['names']and actual['materials']==c['materials']
 assert actual['count']==c['count']and actual['map_size']==c['map_size']
 assert memoryview(res)[k2:]==memoryview(src)[k:]
 assert np.array_equal(obj(res,actual),filas)
 h0=np.load(B/'h.npy');total=int(np.count_nonzero(h0!=b))
 f=deepcopy(m0)
 f.update(wrp=code(res),bytes=len(res),offset=off,nodos=total,alturas=code(b.tobytes()))
 save(DEST/'wrp.json',f)
 v.update(terreno=f['wrp'],cola=code(memoryview(res)[off:]),objetos_sin_cambios=True)
 save(DEST/'control_terreno.json',v)
 print('Wrp',f['wrp'],f['xyz'],f['nodos'],f['offset'],flush=True)
 u=read(ORIG/'perfiles.json')
 assert u['terreno']==m0['wrp'];u['terreno']=f['wrp']
 for j,g in enumerate(u['sectores']):
  ii,jj=divmod(j,4);s=np.s_[ii*512:(ii+1)*512,jj*512:(jj+1)*512]
  g['relieve']=int(np.sum(h0[s]!=b[s]))
 assert sum(g['relieve']for g in u['sectores'])==f['nodos']
 assert sum(g['ajustes']for g in u['sectores'])==f['xyz']
 save(DEST/'perfiles.json',u)
 for nombre in ('arbolado.json','vegetacion.npz','ribera.json','reubicadas_validas.json','densidad.npz','llegadas5.json','ajuste_arcen.json','asientos.json','raices.json','lineas.json','reparto5.json','copas.json'):enlazar(ORIG/nombre,DEST/nombre)
 info=read(ORIG/'rendimiento.json');info.update(fuente=f['wrp'],cola_verificada=v['cola'],delta_final='De N a O se conserva la tabla de objetos íntegra, incluidos los asientos, los giros y los modelos.')
 save(DEST/'rendimiento.json',info)
 a=read(ORIG/'acabado.json');a.update(prueba='O',base=read(ORIG/(pack+'.json'))['mapa'])
 save(DEST/'acabado.json',a)
 put(DEST/'plano/08-Entorno.csv',(ORIG/'plano/08-Entorno.csv').read_bytes())
 print('Copia de edición completa',flush=True)
if __name__=='__main__':grabar()
