from ahorro import *
from chernarus import ev
def niveles():
 # Aproximación de carga. El LOD real depende del tamaño en pantalla, el motor y la oclusión.
 maximo=np.zeros(len(ns));minimo=np.zeros(len(ns))
 for j,r in cat.items():
  caras=r['caras'];assert len(caras)>0
  maximo[int(j)]=caras[0];minimo[int(j)]=caras[-1]
 return maximo,minimo
def etapa(tab,k=128):
 coords=tab['matrix'][:,[9,11]].astype('f')
 ok=(coords>=0).all(1)&(coords<12288).all(1)
 gx=(coords[ok]/k).astype(int);n=12288//k
 idx=gx[:,0]+gx[:,1]*n
 clases=especie[tab['model'][ok]];modelos=tab['model'][ok]
 def agrupar(v):
  return np.bincount(idx,weights=v,minlength=n*n).astype('int64').reshape(n,n)[::-1]
 caras,lejos=niveles()
 q={'objetos':agrupar(None),'vegetacion':agrupar(clases!=''),'caras_cerca':agrupar(caras[modelos]),'caras_lejos':agrupar(lejos[modelos])}
 for k in ['conifera','frondosa','matorral','carrizo','tronco']:q[k]=agrupar(clases==k)
 return q
def medir(tab,meta):
 # Se utiliza el mismo agrupador que para Chernarus. Los objetos que cruzan el borde quedan fuera de la comparativa.
 dtype=np.dtype([('id','<u4'),('mi','<u4'),('mat','<f4',(12,)),('shape','<u4'),('reserved','<u4')])
 filas=tab.view(dtype);assert np.array_equal(filas['mi'],tab['model'])
 general=ev.inventory(filas,[n.replace('/','\\')for n in ns],12288)
 mi0=etapa(tab);mi1=etapa(ob)
 celda=128
 def nodo(i,j):
  return dict(x=int(j)*128+64,z=12288-int(i)*128-64,**{k:int(c[i,j])for k,c in mi0.items()})
 def maximo(c):
  i,j=np.unravel_index(np.argmax(c),c.shape);return nodo(i,j)
 sectores=[]
 for i,s in enumerate(ls):
  a=i//4*24;b=i%4*24
  q=mi0['vegetacion'][a:a+24,b:b+24]
  v,u=np.unravel_index(np.argmax(q),q.shape)
  l,m=np.unravel_index(np.argmax(mi0['caras_cerca'][a:a+24,b:b+24]),q.shape)
  sectores.append(dict(id=i+1,nombre=s,vegetacion=int(q.sum()),p95=round(float(np.percentile(q,95)),2),maximo=nodo(a+v,b+u),modelo_alto=nodo(a+l,b+m)))
 riesgo=[]
 c=mi0['caras_cerca']
 for i0 in np.argsort(-c.ravel()):
  i,j=np.unravel_index(i0,c.shape);p=nodo(i,j)
  if all(math.hypot(u['x']-p['x'],u['z']-p['z'])>380 for u in riesgo):riesgo.append(p)
  if len(riesgo)==10:break
 ref=read(E/'chernarus.json')
 delta={}
 for k,a in mi0.items():
  b=mi1[k]
  delta[k]=dict(anterior=int(b.max()),actual=int(a.max()),celdas=int(np.sum(a!=b)),delta_mayor=int(abs(a-b).max()))
 return dict(resumen=general,base=ref,sectores=sectores,extremos=riesgo,delta=delta,fuente=meta,nota='Inventario estático sobre celdas completas, con mar. Los conteos de caras son sumas de LOD de vegetación, sin oclusión, no tiempos de renderizado.'),mi0
def ejecutar(root):
 meta=read(root/'wrp.json')
 file=root/WRP.name
 assert meta['wrp']==sha(file)
 tab=np.memmap(file,dtype=vv.DTYPE,mode='r',offset=meta['offset'],shape=(meta['objetos'],))
 m,z=medir(tab,meta['wrp'])
 save(root/'rendimiento.json',m)
 np.savez_compressed(root/'densidad.npz',**z)
 print('Baltic',m['resumen']['groups'],flush=True)
 for k,q in m['resumen']['hotspots'].items():print(k,q['p50'],q['p95'],q['max'])
 print('picos',m['extremos'][:2],m['delta']['vegetacion'])
if __name__=='__main__':ejecutar(D/sys.argv[1])
