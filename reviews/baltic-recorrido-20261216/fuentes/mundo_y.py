from ribera_y import *
def construir(root,S):
 root.mkdir(exist_ok=True)
 src=a0/'baltic_trial.wrp';assert sha(src)==mdw['mundo']
 lista=names+mdw['terreno']['catalogo']
 a,recs,head,start,roads=rawscene(src,lista)
 assert np.array_equal(a['heights'],G0) and np.array_equal(S,suavizar())
 K=barreras().copy()
 # Únicamente los nodos comprobados bajo el vano y el borde exterior de la laguna.
 for x,z,b,y in read(D/'apoyos_y.json')['nodos']:
  if not (8036<=x<=8052 and 7974<=z<=7986):assert y<=b and 8220<=x<=8256 and 6690<=z<=6720
  K[where(x,z)]=False
 assert not np.any((S>G0)&(np.indices(S.shape)[0]<where(8046,7986)[0]))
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
 assert np.all(S[K]==G0[K])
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
 # El listado bruto de extremos incluye juntas internas duplicadas en dos vértices sumergidos.
 arr=extremosagua();x,y,z=arr.T
 old=suelo(G0,x,z);after=suelo(S,x,z);extra=np.minimum(old,y+.09)-after>2.e-5
 uv=np.unique(arr[extra][:,::2],axis=0)
 assert np.array_equal(uv,[[8256.,6708.],[8256.,6714.]]) and np.all(after[extra]<old[extra]) and np.all(old[extra]<y[extra]-.27)
 for k in ('vista','agua'):
  t=zonaT(k,8235,6702,64)
  f=sh.union_all(sh.polygons(t[:,:,::2]))
  assert np.all(sh.contains(f,sh.points(uv))) and np.all(sh.distance(f.boundary,sh.points(uv))>=5.99)
 estadistica.update(juntas_interiores=sum(map(int,extra)),puntos_interiores=uv.tolist(),minimo_hasta_contorno=5.99)
 print('extremos',len(arr),'bajo el agua en el interior',int(extra.sum()))
 nuevo=dict(mdw['terreno']);nuevo.update(wrp=sha(target),base=mdw['mundo'],alturas=len(r),edicion=sha(edit),objetos=len(items),plantas=len(mod),max_planta=float(abs(delta).max()),ejes=code(head[roads:a['offset']]),clases=code(head[start:roads]),sin_desplazamientos_horizontales=True,estudio=estadistica,ajuste_local=read(D/"apoyos_y.json")["nodos"],aumentos=int((S>G0).sum()))
 save(root/'terreno.json',nuevo);print('Mundo',sha(target)[:12],len(items),len(mod),estadistica)
if __name__=='__main__':construir(D/sys.argv[1],np.load(D/'relieveY.npy'))
