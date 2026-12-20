from ahorro import *
from simbolos import cartografia
def crear(root,relieve=None,plantilla=None):
 root.mkdir(parents=True,exist_ok=True)
 src=WRP;dest=root/WRP.name
 verf=read(D/'equivalentes.json')
 assert sha(src)==A['mundo'];ini,sc,cut=cabecera(src);corte=sc['offset']
 assert np.array_equal(h,sc['heights'])and np.all(np.isfinite(h))
 assert corte==info['offset']and sc['count']==len(ob)
 nm,g,baja,detalle,per=equivalentes(sc)
 assert code(g)==verf['tabla'] and baja==verf['retirados']
 assert ini[cut:cut+len(nombres(sc['materials']))]==nombres(sc['materials'])
 tail=ini[cut+len(nombres(sc['materials'])):corte]
 fin=terreno_final()if relieve is None else np.load(relieve);assert h.shape==fin.shape and fin.dtype==h.dtype and np.isfinite(fin).all()
 bloque=lzokay.compress(fin[::-1].tobytes());assert lzokay.decompress(bloque,fin.nbytes)==fin[::-1].tobytes()
 partes={**sc['sections'],'height':bloque,'materials':g}
 data=b''.join(partes.values())+nombres(nm)+tail
 buf=np.array(ob,copy=True)
 zonas=np.load(C/'vegetacion.npz'if plantilla is None else plantilla)
 ix=zonas['ix'];t=zonas['traslado'];antes=zonas['antes'];nuevo=zonas['nuevo']
 assert len(ix)==len(np.unique(ix))and np.all(especie[buf['model'][ix]]!='')
 assert np.array_equal(buf['matrix'][ix,9:],antes)
 assert np.array_equal(buf['model'][ix],zonas['tipo'])
 assert np.all(np.floor(nuevo[:,::2].astype(float)/48.)==np.floor(antes[:,::2].astype(float)/48.))
 assert np.all(np.any(nuevo!=antes,axis=1))and np.array_equal(np.any(nuevo[:,::2]!=antes[:,::2],axis=1),t)
 assert np.isfinite(nuevo).all()
 buf['matrix'][ix,9:]=nuevo
 final,resultado=cartografia(sc,buf,ix,t)
 tam=len(data)+buf.nbytes+len(final)
 assert len(final)==sc['map_size']
 if not dest.exists():
  with dest.open('xb') as f:
   f.write(data);buf.tofile(f);f.write(final)
 assert dest.stat().st_size==tam
 print('WRP generado',tam,len(nm)-1,len(ix),int(sum(t)),flush=True)
 a,st,end=cabecera(dest)
 assert st['offset']==len(data) and st['count']==len(ob)and st['map_size']==len(final)
 assert np.array_equal(fin,st['heights'])and st['materials']==nm
 assert st['names']==sc['names']and st['max_id']==sc['max_id']
 assert a[end+len(nombres(nm)):st['offset']]==tail
 for k in ('persistent','subdivision','names','map_tiles','object_tiles'):assert np.array_equal(st[k],sc[k]),k
 for k,v in partes.items():assert st['sections'][k]==v,k
 # La huella que el consumidor resuelve para cada celda debe ser la misma que en el paquete padre.
 def codigo_m(x):
  d=['-']
  src,hd,tab,p=tabla()
  with src.open('rb') as f:
   for raw,b in x['materials'][1:]:
    n=raw.decode('ascii').replace('\\','/').lower();assert n.startswith(world+'/')
    z=tab[n[len(world)+1:]];f.seek(z.offset);d.append(code(f.read(z.size)))
  return np.asarray(d,dtype='S64')[rejilla(x['sections']['materials'])]
 z=codigo_m(st)
 assert np.array_equal(z,codigo_m(sc))and (z!=b'-').all()
 obj=np.memmap(dest,dtype=vv.DTYPE,mode='r',offset=st['offset'],shape=(len(ob),))
 assert buf.tobytes()==obj.tobytes()
 assert all(np.array_equal(obj[k],ob[k])for k in ob.dtype.names if k!='matrix')
 assert np.array_equal(obj['matrix'][:,:9],ob['matrix'][:,:9])
 idx=np.flatnonzero(np.any(obj['matrix'][:,9:]!=ob['matrix'][:,9:],axis=1))
 assert np.array_equal(idx,np.sort(ix))
 with dest.open('rb') as f:f.seek(st['offset']+obj.nbytes);assert f.read()==final
 resumen=dict(base=A['mundo'],wrp=sha(dest),bytes=tam,offset=st['offset'],objetos=len(obj),vegetacion=len(sel),xyz=len(ix),solo_vertical=int((~t).sum()),movidos=int(t.sum()),
  nodos=int(np.count_nonzero(h!=fin)),alturas=code(st['heights'].tobytes()),catalogo=len(ns),inventario=code(tail),simbolos=resultado,
  suelo=dict(antes=len(sc['materials'])-1,despues=len(nm)-1,retirados=len(baja),ahorro_datos=sum(x['bytes']for x in baja.values()),tabla=len(nombres(sc['materials']))-len(nombres(nm)),verificados=z.size,contenido=code(z.tobytes())))
 print(resumen,flush=True)
 save(root/'wrp.json',resumen)
if __name__=='__main__':crear(D/sys.argv[1])
