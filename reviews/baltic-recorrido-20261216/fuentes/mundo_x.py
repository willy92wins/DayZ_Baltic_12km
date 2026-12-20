from perfilar import *
def construir(root,S):
 root.mkdir(exist_ok=True)
 src=a0/'baltic_trial.wrp';assert sha(src)==mdw['mundo']
 lista=names+mdw['terreno']['catalogo']
 a,recs,head,start,roads=rawscene(src,lista)
 assert np.array_equal(a['heights'],G0) and np.all(S<=G0)
 parts=a['sections'];assert list(parts)[-1]=='height'
 cut=sum(map(len,parts.values()))
 b=lzokay.compress(S[::-1].tobytes());assert lzokay.decompress(b,S.nbytes)==S[::-1].tobytes()
 target=root/'baltic_trial.wrp'
 # Trasladar solo el anclaje vertical IPL de la vegetación. Conservar orientación, clase, XY de mapa y todos los registros fijos.
 mask=np.array([n.startswith('dz/plants') for n in lista])
 p=np.flatnonzero(mask[recs['model']]);adj=recs.copy()
 x,z=recs['matrix'][p,9::2].astype(float).T;df=suelo(S-G0,x,z)
 j=p[df!=0];adj['matrix'][j,10]+=df[df!=0]
 delta=(adj['matrix'][:,10].astype(float)-recs['matrix'][:,10].astype(float))
 assert np.all(delta[~mask[recs['model']]]==0.)
 assert np.max(abs(df-delta[p]))<.000008
 h0=head[:cut-len(parts['height'])]+b+head[cut:a['offset']]
 with src.open('rb') as f:
  f.seek(a['offset']+recs.nbytes);tail=f.read()
 if not target.exists():
  with target.open('xb') as f:f.write(h0);f.write(adj);f.write(tail)
 doc,items,header,first,last=rawscene(target,lista)
 assert np.array_equal(adj,items) and np.array_equal(S,doc['heights'])
 assert doc['names']==lista and a['materials']==doc['materials']
 with target.open('rb')as f:f.seek(doc['offset']+adj.nbytes);assert f.read()==tail
 assert header[first:doc['offset']]==head[start:a['offset']]
 assert all(doc['sections'][k]==e for k,e in parts.items()if k!='height')
 assert np.all(items['matrix'][:,:10]==recs['matrix'][:,:10])and np.all(items['matrix'][:,11]==recs['matrix'][:,11])
 assert np.all(S[barreras()]==G0[barreras()])
 # Registro de edición reversible por índice original.
 r,c=np.where(S!=G0);mod=np.flatnonzero(delta)
 edit=root/'edicion.npz'
 np.savez_compressed(edit,row=r.astype('u2'),col=c.astype('u2'),antes=G0[r,c],ahora=S[r,c],id=recs['ids'][mod],y0=recs['matrix'][mod,10],y1=items['matrix'][mod,10])
 q=np.load(edit);rev=S.copy();rev[q['row'],q['col']]=q['antes'];assert np.array_equal(rev,G0)
 st=~barreras()&(rastros()['orilla']>0)
 def evaluar(t):
  cur,pend=escarpes(t)
  return dict(umbral2=int(((cur>2)&st).sum()),umbral4=int(((cur>4)&st).sum()),umbral6=int(((cur>6)&st).sum()),maximo=float(cur[st].max()),p90=float(np.percentile(cur[st],90)))
 obs=read(O/'Baltic-Natural-Fotos/indice.json')['items']
 estadistica=dict(encuadres=len(eyes),fotos=len(fotos),sitios=len(obs),muestras_ribera=int(st.sum()),metodo='Máximo de las segundas diferencias verticales en X y Z y la semidiferencia diagonal en el terreno a 6 m. Sobre nodos modificables de la orilla inicial, incluidos los que no cambian.',antes=evaluar(G0),ahora=evaluar(S),comprobaciones_de_margen=len(extremosagua()))
 control(S)
 nuevo=dict(mdw['terreno']);nuevo.update(wrp=sha(target),base=mdw['mundo'],alturas=len(r),edicion=sha(edit),objetos=len(items),plantas=len(mod),max_planta=float(abs(delta).max()),ejes=code(head[roads:a['offset']]),clases=code(head[start:roads]),sin_desplazamientos_horizontales=True,estudio=estadistica)
 save(root/'terreno.json',nuevo);print('Mundo',sha(target)[:12],len(items),len(mod),estadistica)
if __name__=='__main__':construir(D/sys.argv[1],np.load(D/'ribazos/relieve.npy'))
