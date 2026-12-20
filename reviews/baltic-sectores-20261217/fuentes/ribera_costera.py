from abrigo import *
import base64
def sobre_raiz():
 a=read(RUTA/'copas.json')
 d=np.frombuffer(base64.b64decode(a['plantas']),'u1').reshape(-1,3)
 off=np.frombuffer(base64.b64decode(a['rejilla']),'<u4')
 u=np.repeat(np.arange(192*192),np.diff(off))
 # Centros de lectura por cuartos de metro. Ningún pie en las cuatro esquinas de una celda con relieve modificado.
 p=((u%192)*256+d[:,0])//24;q=((u//192)*256+d[:,1])//24
 assert len(p)==a['suma']==2560580 and not a['borde']
 ind=p+Z*(2047-q);v=np.zeros(Z*Z,bool)
 v[ind]=True
 return ndi.maximum_filter(v.reshape(Z,Z),size=(2,2),origin=(-1,0))
def huella(t,idx,nivel,disp):
 # Recortar cada triángulo con el plano de agua. Incluso en el caso en que todos los vecinos bajasen el máximo se requiere una reserva cubierta.
 nb=idx+np.array([1,Z+1,Z,-1,-Z-1,-Z])
 total=np.column_stack([np.full(len(nb),idx),nb,np.roll(nb,-1)])
 pts=mundo(total)
 dz=t.ravel()[total].astype(float)-.586*disp.ravel()[total]-nivel-.025
 pol=[]
 for q,v in zip(pts,dz):
  if np.min(v)>0:continue
  p=[]
  for j in range(3):
   a,b=v[j-1],v[j]
   if (a<=0)!=(b<=0):p.append(q[j-1]+(q[j]-q[j-1])*a/(a-b))
   if b<=0:p.append(q[j])
  if len(p)>=3:pol.append(sh.Polygon(np.asarray(p)))
 return sh.union_all(pol)
def zonas_fijas():
 t,locks,wet,zona,nv,base=bloqueos()
 a=read(WRK/'candidatos.json')
 with np.load(B/'zonasv.npz')as r:canal=ndi.maximum_filter(r['respeto'],3)
 roots=sobre_raiz()
 picos=sh.points([v['xz']for v in a if v['libres']])
 q=sh.get_coordinates(picos)
 disp=np.flatnonzero(~locks);p=mundo(disp)
 cerca=cKDTree(q).query(p,distance_upper_bound=24.)[0]<24.
 ids=disp[cerca]
 print('Candidatos',len(ids),'cauces',canal.ravel()[ids].sum(),'plantas',roots.ravel()[ids].sum(),flush=True)
 x=ids[~canal.ravel()[ids]]
 pos=mundo(x)
 # Ver si cuerpos de agua a distinta cota limitan los cambios. Exigir cobertura del plano hasta el borde de la huella de cada nodo.
 arc=P/'surface-metrics-ZA/wet-ZA.npz'
 assert sha(arc)=='78ab07a0e5744f0107875de38c7e61f1d2a64613b62b9adc6ede8b84056a1e35'
 with np.load(arc)as f:lamina=np.concatenate([f['F'],np.load(V/'wet.npy')])
 b=lamina[:,:,::2]
 lo=b.min(1);hi=b.max(1);centro=(lo+hi)*.5
 cerca=cKDTree(pos).query(centro)[0]<=np.linalg.norm(hi-lo,axis=1)*.5+11.
 pol=sh.polygons(b[cerca]);planos=lamina[cerca,:,1]
 ind=sh.STRtree(pol)
 margen=6.18 if '--cala'in sys.argv else 6.02
 rings=sh.box(*(pos-margen).T,*(pos+margen).T)
 ii,jj=ind.query(rings,predicate='intersects')
 otras=np.unique(ii[np.max(abs(planos[jj]-nv.ravel()[x[ii],None]),1)>.0009])
 valido=zona.ravel()[x]==1
 disp=np.zeros_like(t,bool);disp.flat[x]=True
 for j in np.flatnonzero(~valido):
  trozos=pol[jj[ii==j]]
  if len(trozos) and not any(~sh.is_valid(trozos)):
   area=sh.union_all(trozos)
   valido[j]=sh.covers(area,rings[j])
   if not valido[j]and '--cala' in sys.argv:
    tocada=huella(t,x[j],nv.flat[x[j]],disp)
    if not tocada.is_empty:
     valido[j]=sh.covers(area,sh.buffer(tocada,.143))
 valido[otras]=False
 print('Cobertura',len(x),int(valido.sum()),'contactos',len(otras),flush=True)
 seguro=np.zeros_like(t,bool);seguro.ravel()[x[valido]]=True
 clases={}
 for name,l in [('base',locks),('agua',~seguro),('sin_raices',~seguro|roots)]:
  libres=[v for v in a if not l.ravel()[v['vertices']].all()]
  clases[name]=[v['xz']for v in libres]
  print(name,len(libres),Counter(v['costa']for v in libres),sum(v['linea']>2. for v in libres),round(sum(v['linea']for v in libres),1),flush=True)
 out=WRK/'libres.npz'
 if not out.is_file():np.savez_compressed(out,seguro=seguro,vegetacion=roots,t=t,zona=zona,nivel=nv,humedal=wet,bloqueos=locks)
 with np.load(out)as f:
  for k,o in zip(['seguro','vegetacion','t','zona','nivel','humedal','bloqueos'],[seguro,roots,t,zona,nv,wet,locks]):assert np.array_equal(f[k],o)
 save(WRK/'posibles.json',dict(entrada=sha(out),libres=clases))
def cargar():
 p=WRK/'libres.npz';assert sha(p)==read(WRK/'posibles.json')['entrada']
 with np.load(p)as f:return {k:f[k]for k in f.files}
if __name__=='__main__':zonas_fijas()
