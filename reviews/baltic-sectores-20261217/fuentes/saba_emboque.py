from saba_ceja import *
def cierre(root):
 t,w,r,e,z,rc=simular()
 assert np.array_equal(t[1130:1172,785:821],np.load(C/'hv.npy')[1130:1172,785:821])
 tr=estudio_ceja(t,z,r,np.vstack([a[b[c]]for a,b,c,m,x in rc]))
 assert min(q['paso_min']for q in tr)>2.94 and min(q['prof_min']for q in tr)>.23
 en=max(p[-1] for p in rc)
 assert en<-.09
 assert not np.any((campo['navegable']|hum|rv|campo['apoyos'])[celda(*np.vstack([k[0][:,::2]for k in rc]).T)])
 g=peso(root,t,z,r,True);m,sto=contenido(root,t,e,r,rc,True)
 n=Path(nombre).name;path=root/'native/output'/n
 buf=io.BytesIO();m.write(buf);f=put(root/'project/rail'/n,buf.getvalue())
 sg=dict(ruta=nombre,id=oid,origen=org,anterior=sha0,agua_original=len(prim()[0]),lamina=len(e),grava=len(r),mlod=sha(f),relieve=code(np.load(C/'hv.npy').tobytes()),cantos=len(rc),caras_piedra=len(sto),paso=tr,enterradas_m=-en)
 if not path.exists():compilador(root)
 o=refirma(path.read_bytes(),t,e,r,sto,sg)
 np.savez(root/'salida.npz',**o);np.save(root/'terreno.npy',np.load(C/'hv.npy'))
 save(root/'obra.json',dict(compiler=binhash,objetos={n:sg},acabado=g))
def contraste(root):
 with np.load(root/'salida.npz')as f:o={k:f[k]for k in f.files}
 with np.load(D/'saba3/salida.npz')as f:ant={k:f[k]for k in f.files}
 t=np.load(C/'hv.npy')
 assert clave(o['gravaV'])==clave(ant['gravaV']) and clave(o['grava'])==clave(np.vstack([o['gravaV'],o['piedras']]))
 assert not clave(prim()[0])-clave(o['vista'])and not clave(prim()[1])-clave(o['agua'])
 assert np.allclose(o['gravaV'].min(axis=(0,1)),ant['gravaV'].min(axis=(0,1)))
 q,u=red(4782,4824,5352,5406,.0625);ya=suelo(q,t)
 def evalua(tr):
  pl=Plano(tr)
  return np.hstack([pl.top(pts)for pts in np.array_split(q,18)])
 gt=np.maximum(ya,evalua(o['gravaV']))
 fondo=np.maximum(gt,evalua(o['piedras']))
 y=evalua(o['vista']);y0=evalua(ant['vista']);yf=evalua(o['agua'])
 yab=np.abs(y-yf)
 assert np.max(yab[(y>.35)&(yf>.35)])<.001
 s,n=sn(q);out=[]
 ref=np.maximum(ya,evalua(ant['grava']))
 a=read(D/'D1/ribera.json')['cambios']
 # Revisar cada disco de raíz/amplitud con tierra natural, incluso suprimiendo las piedras de la orilla.
  # El paso es 2 cm y cubre el radio de cada objeto más una corona de 50 cm.
 dif_bajo=[]
 for ar in a:
  radio=ar['r']+.50
  dd=np.arange(-radio,radio+.02,.02);xc,zc=np.meshgrid(dd,dd);en=np.hypot(xc,zc)<radio
  test=np.stack([xc[en],zc[en]],1)+ar['pos']
  sol=suelo(test,t)
  wmax=np.maximum(Plano(o['vista']).top(test,1.),Plano(o['agua']).top(test,1.))
  dif_bajo.append(float(min(sol-wmax)))
 print('Tierra natural bajo las raíces a pleamar',dif_bajo,flush=True)
 assert min(dif_bajo)>.01
 n0=celda(*q.T)
 bases=campo['navegable'][n0]|campo['apoyos'][n0]|hum[n0]|rv[n0]
 for c in [.5,.55,.65,.7,.75,.80,.85,.95,1.0]:
  nuevo=np.maximum(y,c)>gt
  visible=np.maximum(y,c)>fondo
  contacto=np.maximum(yf,c)>fondo
  alter=nuevo!=(np.maximum(y0,c)>gt)
  assert not np.any(bases&alter)
  m,k=ndi.label((visible&contacto).reshape(865,673),np.ones((3,3)));areas=np.sort(np.bincount(m.ravel())[1:])[::-1]/(16**2)
  # Comprobar el corredor de 2,04 metros sobre 18 metros, incluyendo las dos junturas y la transición en marea baja.
  centro=(s>=3.9)&(s<=21.95)&(abs(n-curva(s))<=1.02)
  min_calado=np.minimum(np.maximum(y,c),np.maximum(yf,c))[centro]-fondo[centro]
  assert min_calado.min()>.23 and len(min_calado)>9100
  assert len(np.unique(m.ravel()[centro]))==1 and m.ravel()[centro][0]>0
  assert np.max(areas[1:],initial=0)<.42,(c,areas[:5])
  seco=cKDTree(q[visible]).query([j['pos']for j in a])[0]
  # El control inicial de 2,30 m se definió a 0,85. Extenderlo a pleamar sin extrapolar una distancia fija.
  anterior=cKDTree(q[np.maximum(y0,c)>ref]).query([j['pos']for j in a])[0]
  if c<=.85:assert min(seco)>2.3
  radios=np.array([j['r']for j in a])
  assert min(seco-radios)>.60
  if c==1.:assert np.all(seco>=anterior-.00001)
  assert np.min(suelo(np.array([j['pos']for j in a]),t)-c)>.48
  print(c,'cambio base m2',np.sum(alter)/256.,'principal',areas[:3],'mínimo',min_calado.min(),flush=True)
  out.append(dict(nivel=c,partes_m2=areas,calado=min_calado.min(),ancho=2.04,control=len(min_calado),diferencia_sin_rocas_m2=np.sum(alter)/256.,seco=seco,anterior=anterior,bajo_raiz=dif_bajo,frente=sum(visible^contacto)))
 save(root/'control.json',out)
if __name__=='__main__':
 root=D/sys.argv[1]
 if not (root/'obra.json').is_file():cierre(root)
 contraste(root)
