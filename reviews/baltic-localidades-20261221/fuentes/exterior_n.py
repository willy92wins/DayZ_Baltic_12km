"""Contraste de las dos prolongaciones y de la ladera del vivero en el WRP terminado."""
from cauce_n import *
from paquete_n import cargar_w
from relieve_n import superficie,recortar
from scipy import ndimage
ZONAS_FINALES={
 'bosque':([8034.,6778.],[1.,-1.],-24,24,23),
 'paso':([7924.,6754.],[.31,1.],-22,28,21)}
def rec(m,lim):
 a,b,c,d=lim;xz=m[:,:,::2]
 return m[((xz.min(1)<=np.array([c,d]))&(xz.max(1)>=np.array([a,b]))).all(1)]
def malla(m,x0,u,v,xs,zs):
 # Proyecta sobre la cuadrícula transversal local. Conservar la cota superior.
 t=x0+np.array([[xs[0],zs[0]],[xs[-1],zs[0]],[xs[0],zs[-1]],[xs[-1],zs[-1]]])@np.array([u,v])
 a=rec(m,(*t.min(0),*t.max(0)))
 X=(a[:,:,::2]-x0)@np.column_stack([u,v]);Y=a[:,:,1]
 z=np.full((len(xs),len(zs)),-100.,float)
 lx=np.searchsorted(xs,X[:,:,0].min(1)-1e-8);lx1=np.searchsorted(xs,X[:,:,0].max(1)+1e-8,'right')
 ly=np.searchsorted(zs,X[:,:,1].min(1)-1e-8);ly1=np.searchsorted(zs,X[:,:,1].max(1)+1e-8,'right')
 for k in np.flatnonzero((lx1>lx)&(ly1>ly)):
  i,j,g,h=lx[k],lx1[k],ly[k],ly1[k]
  u1=xs[i:j,None]-X[k,0,0];v1=zs[None,g:h]-X[k,0,1]
  (ux,uz),(vx,vz)=X[k,1:]-X[k,0]
  det=ux*vz-uz*vx
  if abs(det)<1.e-9:continue
  p=(u1*vz-v1*vx)/det;r=(ux*v1-uz*u1)/det
  wv=Y[k,0]+p*(Y[k,1]-Y[k,0])+r*(Y[k,2]-Y[k,0])
  np.maximum(z[i:j,g:h],np.where((p>=-1.e-7)&(r>=-1.e-7)&(p+r<=1.+1.e-7),wv,-100.),out=z[i:j,g:h])
 return z
def reducir(t,e=.25):
 if len(t)<3:return t
 u=t[-1]-t[0];dot=(t-t[0])@u/max(1e-8,u@u);r=np.linalg.norm((t-t[0])-dot.clip(0,1)[:,None]*u,axis=1)
 i=r.argmax()
 if r[i]<=e:return t[[0,-1]]
 return np.r_[reducir(t[:i+1],e)[:-1],reducir(t[i:],e)]
def pares(a):
 t=np.diff(a,axis=0)
 v=t/np.linalg.norm(t,axis=1)[:,None]
 r=np.rad2deg(np.arccos(np.clip((v[:-1]*v[1:]).sum(1),-1,1)))
 if len(r)==0:return [0.,None]
 return [float(r.max()),a[int(r.argmax())+1].tolist()]
def linea_humeda(q,xs,zs,u,v,fondo,agua):
 # Calcular la anchura del tramo mojado continuo más ancho, descartando brazos separados.
 # Exigir que un mismo componente de la lámina alcance ambas secciones extremas.
 datos={}
 for dep in (.01,.08,.18):
  agua_real=agua-fondo>=dep
  m,n=ndimage.label(agua_real)
  j=set(m[0])&set(m[-1])-{0}
  assert len(j)==1
  mojado=m==j.pop()
  r=np.diff(np.pad(mojado.astype('i1'),((0,0),(1,1))),axis=1)
  row,ini=np.nonzero(r==1);fin=np.nonzero(r==-1)[1]
  assert np.all(fin>ini)
  anchos=np.zeros(len(xs),int);np.maximum.at(anchos,row,fin-ini-1)
  assert anchos.min()>0 and not np.any(mojado[:,[0,-1]])
  a=datos[str(dep)]={'ancho_minimo':round(anchos.min()*.05,3),'varios':int(np.sum(np.bincount(row)>1)),'brazos_aislados':int(n-1)}
  if dep==.01:
   assert n==1 and not a['varios']
   a['giros']=[]
   for ix in (ini,fin-1):
    xy=q+xs[:,None]*u+zs[ix,None]*v
    a['giros'].append(pares(reducir(xy,.275)))
 return datos
def bordes(W,V,xy):
 m=W>-50
 k=np.zeros_like(m)
 for axis in (0,1):
  for j in (1,-1):k|=m&~np.roll(m,j,axis=axis)
 k[[0,-1]]=False;k[:,[0,-1]]=False
 val=(V-W)[k]
 assert val.min()>.03
 return [float(val.min()),xy[k][val.argmin()].tolist()]
def revisar(k,secciones,grava,agua):
 c,d,a,b,z=ZONAS_FINALES[k];c=np.array(c);u=d/np.linalg.norm(d)
 v=np.array([-u[1],u[0]]);xs=np.arange(a,b+.001,.05);zs=np.arange(-z,z+.001,.05)
 xy=c+np.stack(np.meshgrid(xs,zs,indexing='ij'),axis=-1)@np.array([u,v])
 res=dict(cortes=len(xs),paso=.05,tolerancia=.275,centro=c.tolist(),eje=u.tolist(),ventana=[a,b,z])
 w,wc,g,gc=[malla(h,c,u,v,xs,zs)for h in (*agua,*grava)]
 assert np.max(abs(w-wc))<1.e-5
 for tag,h in secciones.items():
  H1=malla(superficie(h),c,u,v,xs,zs)
  assert np.max(abs(H1-cota(h,xy)))<.00001
  suelo=np.maximum(H1,g);apoyo=np.maximum(H1,gc)
  a=linea_humeda(c,xs,zs,u,v,suelo,w)
  a['borde']=bordes(w,suelo,xy)
  a['desfase']=float(abs(suelo-apoyo).max())
  a['contacto']=linea_humeda(c,xs,zs,u,v,apoyo,wc)
  res[tag]=a
  print(k,tag,[(n,round(a[n]['ancho_minimo'],2),a[n]['varios']) for n in ('0.01','0.08','0.18')], [round(m[0],2)for m in a['0.01']['giros']],round(a['desfase'],6),flush=True)
  assert a['desfase']<.0005
  assert all(a[n]==a['contacto'][n]for n in ('0.01','0.08','0.18'))
 for dep in ('0.01','0.08','0.18'):
  assert res['actual'][dep]['ancho_minimo']>=res['previo'][dep]['ancho_minimo']
 for i in [0,1]:
  antes=res['previo']['0.01']['giros'][i][0];ahora=res['actual']['0.01']['giros'][i][0]
  if i==0:assert antes>50 and ahora<31
  else:assert ahora<=antes+.01
 return res
def partida(caja):
 from paquete_n import referencias,localizar
 from fusion_n import WRP_FIJO
 f,info,a=referencias(caja)
 assert a['base']==WP==info['origen']and a['wrp']==WRP_FIJO
 assert vv.LARGE_MODEL_INVENTORIES.setdefault(a['catalogo'],a['inventario'])==a['inventario']
 w=ens.Mundo(f)
 h,n=nuevo(sum(ZONAS.values(),[])+sum(PERIFERIA.values(),[]))
 assert code(w.buf)==WRP_FIJO and len(n)==93 and n==info['nodos']
 assert code(w.h.tobytes())==info['terreno']==a['alturas']=='8247bc41c6e573a95c46a3ca29c9720d4076d7ec3ffcccd358b1f2656ea69912'
 assert np.array_equal(w.h,h) and code(w.carretera)==A['red']==a['red']
 localizar(w,info)
 return w
def preparar(plan,base):
 # A partir del último censo aceptado, calcular el orden por tesela antes de abrir el compilador.
 # Las únicas diferencias admisibles respecto a ese censo son las raíces afectadas por la ladera.
 a=partida(base)
 from fusion_n import WRP_FIJO
 assert code(a.buf)==WRP_FIJO and len(a.obj)==2589736
 esc=read(T/plan/'obra.json');act=read(T/base/'seleccion.json')
 assert esc['nuevos']==act['nuevos']
 assert set(esc['toca'])>=set(act['toca'])
 print('Teselas',len(act['toca']),len(esc['toca']),sorted(set(esc['toca'])-set(act['toca'])),flush=True)
 anteriores,actuales=[{x['id']:x for x in d['cambios']}for d in (act,esc)]
 assert set(anteriores)<=set(actuales)
 zona=ens.expandir(esc['toca'],0)[ens.orden]
 sel=np.flatnonzero(np.repeat(zona,np.diff(a.limobj)))
 filas=np.searchsorted(a.limobj,sel,side='right')-1
 copia=a.obj[sel].copy();ix={int(d['ids']):i for i,d in enumerate(copia)}
 assert len(ix)==len(copia) and set(actuales)<=set(ix)
 mov=[]
 for key,u in actuales.items():
  i=ix[key];f=copia[i];ant=anteriores.get(key)
  pose=ant['matrix']if ant else u['antes']
  assert a.n[f['model']]==u['path']and np.array_equal(f['matrix'],pose)
  if u['matrix']==pose:continue
  assert u['motivo']=='ribera' and u['k']=='SV'
  assert np.array_equal(f['matrix'][:9],u['matrix'][:9])
  assert int(ens.orden[filas[i]])==int(ens.tile(f['matrix']))
  fin=np.flatnonzero(np.asarray(ens.orden)==u['tesela'])
  assert len(fin)==1 and zona[fin[0]]
  mov.append({'id':key,'anterior':int(ens.orden[filas[i]]),'actual':u['tesela'],'antes':pose,'ahora':u['matrix']})
  filas[i]=fin[0];f['matrix']=u['matrix']
 ids=np.argsort(filas,kind='stable')
 propuesta=copia[ids]
 local=propuesta['ids'].astype('<u4').tobytes()
 cambios=[v for v in mov if v['anterior']!=v['actual']]
 print('Posiciones',len(mov),'entre teselas',len(cambios),'de',len(propuesta),flush=True)
 print('Controles',code(local),code(propuesta.tobytes()),flush=True)
 assert not any(d['antes'][:9]!=d['ahora'][:9]for d in mov)
 reg=dict(referencia=WRP_FIJO,origen=code(a.obj[sel].tobytes()),verificados=code(propuesta.tobytes()),activos=len(propuesta),orden=code(local),cambios=mov)
 outdata(T/'datos/orden-siverski.bin',local)
 save(T/'datos/ajustes-siverski.json',reg)
def comparar_objetos(a,w,esc,r):
 assert a.carretera==w.carretera and a.n==w.n and a.atributos==w.atributos
 assert a.s['subdivision']==w.s['subdivision']and a.s['materials']==w.s['materials']
 assert len(a.obj)==len(w.obj)==2589736
 assert np.array_equal(a.s['tiles'][1],w.s['tiles'][1])
 toca=ens.expandir(esc['toca'],0)[ens.orden]
 otros=np.flatnonzero(~toca);prev=0;mapas=0
 for j in [*np.flatnonzero(toca),65536]:
  assert memoryview(a.obj[a.limobj[prev]:a.limobj[j]]).cast('B')==memoryview(w.obj[w.limobj[prev]:w.limobj[j]]).cast('B')
  assert a.mapa[a.limmap[prev]:a.limmap[j]]==w.mapa[w.limmap[prev]:w.limmap[j]]
  if j==65536:break
  mapas+=int(bytes(a.trozo(j))!=bytes(w.trozo(j)))
  prev=j+1
 def incluidos(y):return y.obj[np.repeat(toca,np.diff(y.limobj))]
 u,v=incluidos(a),incluidos(w)
 assert code(u.tobytes())==r['origen']and code(v.tobytes())==r['verificados']
 assert np.array_equal(np.diff(a.limobj)[otros],np.diff(w.limobj)[otros])
 assert np.array_equal(np.diff(a.limmap)[otros],np.diff(w.limmap)[otros])
 i,j=np.argsort(u['ids']),np.argsort(v['ids'])
 dif=set()
 for x,y in zip(u[i],v[j]):
  if x.tobytes()==y.tobytes():continue
  assert x['ids']==y['ids'] and np.array_equal(x['matrix'][:9],y['matrix'][:9])
  m=x.copy();m['matrix'][9:]=y['matrix'][9:];assert m.tobytes()==y.tobytes()
  dif.add(int(x['ids']))
 assert dif=={x['id']for x in r['cambios']}<=set(esc['ribera']['arboles'])
 print('Del censo anterior al actual',len(v),'locales, total',len(w.obj),'raíces reajustadas',len(dif),flush=True)
 return dict(total=len(w.obj),iguales=len(w.obj)-len(dif),raices=sorted(dif),simbolos_por_tesela=mapas,
   teselas_sin_intervenir=len(otros),carreteras=code(w.carretera))
def ladera(h):
 x,z,_=REMATES['ladera'][0]
 alturas=[float(h[elige(x+u,z+v)]) for u,v in [(6,0),(0,6),(-6,6),(-6,0),(0,-6),(6,-6)]]
 centro=float(h[elige(x,z)])
 ejes=np.mean(np.array(alturas).reshape(2,3),axis=0)
 return dict(centro=centro,ejes=ejes.tolist(),desvio=float(centro-np.mean(ejes)))
def cerrar(nativo,base):
 p=T/nativo;w=cargar_w(nativo);a=partida(base)
 r=read(T/'datos/ajustes-siverski.json');sr=read(p/'seleccion.json')
 wr=read(p/'wrp.json');j=read(p/'orden.json')
 assert code(a.buf)==r['referencia']==j['referencia']and code(w.buf)==wr['wrp']==j['mundo']
 assert j['verificados']==r['verificados']and j['orden']==r['orden']
 assert code(a.h.tobytes())=='8247bc41c6e573a95c46a3ca29c9720d4076d7ec3ffcccd358b1f2656ea69912'
 for k,h in [('actual',w.h),('previo',a.h)]:
  assert code(h.tobytes())==(wr['alturas'] if k=='actual' else read(T/base/'wrp.json')['alturas'])
 alt,nd=nuevo(sum(REMATES.values(),[]),a.h)
 assert len(nd)==15 and np.array_equal(w.h,alt)
 sec={'previo':a.h.copy(),'actual':w.h.copy()}
 datos=dict(mundo=wr['wrp'],referencia=r['referencia'],nodos=nd,censo=comparar_objetos(a,w,sr,r),ladera={k:ladera(h)for k,h in sec.items()})
 assert datos['ladera']['previo']['desvio']>1.2 and abs(datos['ladera']['actual']['desvio'])<.01
 del a,w
 with np.load(p/'cotas-hidricas.npz',allow_pickle=False)as f:
  assert str(f['wrp'])==datos['mundo']
  grava=[recortar(f[n])for n in ('grava','gravaFisica')]
  agua=[np.concatenate([recortar(f[m]),recortar(f[n])])for m,n in [('placa','rio'),('contacto','rioFisico')]]
 with np.load(T/base/'cotas-hidricas.npz',allow_pickle=False)as f:
  assert str(f['wrp'])==r['referencia']
  # La única grava recalzada se encuentra junto al vivero y fuera de ambos tramos.
  # Confirmar que no ha cambiado ninguna cara visible o de contacto de los dos cortes.
  previas=[recortar(f[n])for n in ('grava','gravaFisica')]
  agua0=[np.concatenate([recortar(f[m]),recortar(f[n])])for m,n in [('placa','rio'),('contacto','rioFisico')]]
  for g0,g in zip(previas+agua0,grava+agua):
   for k,(c,d,a,b,z)in ZONAS_FINALES.items():
    u=d/np.linalg.norm(d);v=np.array([-u[1],u[0]])
    xs=np.arange(a,b+.001,.05);zs=np.arange(-z,z+.001,.05)
    assert np.array_equal(malla(g0,np.array(c),u,v,xs,zs),malla(g,np.array(c),u,v,xs,zs))
 datos['zonas']={k:revisar(k,sec,grava,agua)for k in ZONAS_FINALES}
 save(p/'exterior.json',datos)
if __name__=='__main__':
 if sys.argv[1]=='preparar':preparar(*sys.argv[2:])
 else:cerrar(sys.argv[1],'zona12')
