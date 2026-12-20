from binarizar_vuelta import *
from validar_vuelta import ensayar
import ribera_pinar as sobre
from respaldo_temporal import real
def preparar():
 o,t,f,datos,nuevo,stat=sobre.generar()
 assert stat['pendientes_finales'][-1]<19 and stat['aristas_27'][1]==0
 base=D/'p_linde';dest=D/'p_pinar';dest.mkdir(exist_ok=True)
 origen=base/'Pliussa-fuente.npz';c=read(base/'puntos.json')
 assert c['modelo']==sha(origen)and c['alturas']==code(t.tobytes())
 with np.load(origen)as u:assert all(np.array_equal(u[k],v)for k,v in datos.items())
 datos.update(r=nuevo,idx=np.flatnonzero(f!=tfin),z=f[f!=tfin])
 out=dest/origen.name
 if not out.exists():np.savez_compressed(out,**datos)
 with np.load(out)as u:assert all(np.array_equal(u[k],v)for k,v in datos.items())
 if not(dest/'altura_prueba.npy').exists():np.save(dest/'altura_prueba.npy',f)
 assert np.array_equal(np.load(dest/'altura_prueba.npy'),f)
 c.update(modelo=sha(out),modelo_linde=sha(origen),pinar=stat,alturas=code(f.tobytes()))
 save(dest/'puntos.json',c)
 put(dest/'texturas.json',(base/'texturas.json').read_bytes())
 for n,h in read(base/'texturas.json')['archivos'].items():
  p=base/'project'/n
  assert sha(p)==h
  put(dest/'project'/n,p.read_bytes())
 for p in (base/'pesos').glob('*.png'):put(dest/'pesos'/p.name,p.read_bytes())
 calcular(D/'sol_pinar',patron,.00788,crudo=dest.name)
def nativo():
 generar_alto('p_pinar','pinar','sol_pinar')
 root=D/'pinar';old=D/'linde'
 for n in ('rebaje.json','matiz.json','pesos/surpaso14_mc.png','project/'+read(old/'matiz.json')['ruta']):put(root/n,(old/n).read_bytes())
 put(root/'altura_prueba.npy',(D/'p_pinar/altura_prueba.npy').read_bytes())
 with np.load(old/'Pliussa-lectura.npz')as a,np.load(root/'Pliussa-lectura.npz')as b:
  for n in ('vista','agua'):
   assert a[n].shape==b[n].shape
   def canon(r):return sorted(tuple(x)for x in r.reshape(-1,9))
   assert canon(a[n])==canon(b[n]),n
  o=Vuelta()
  t=np.load(old/'altura_prueba.npy');f=np.load(root/'altura_prueba.npy')
  datos=read(root/'fuentes.json')['control']['pinar']
  from revisar_cauces import fundir_vertices
  # Una misma arista de dos piezas ODOL acumula redondeos opuestos al volver de dos orígenes locales.
  # Exigir identidad de topología con la fuente antes de computar los bordes de la unión.
  datos['juntas']={}
  for v,q in ((old,a),(root,b)):
   with np.load(v/'Pliussa-fuente.npz')as ref:
    control={}
    for k,key in [('vista','v'),('agua','a'),('gravaV','r'),('grava','r')]:
     ts=q[k];raw=ref[key];pp,js=np.unique(raw.reshape(-1,3),axis=0,return_inverse=True)
     dd,n=cKDTree(pp).query(ts.reshape(-1,3))
     cub=fundir_vertices(ts)
     err=np.linalg.norm((cub-ts).reshape(-1,3),axis=1).max()
     assert err<.000002 and dd.max()<.000002
     assert len(arista(cub))==len(arista(raw))
     assert Counter(tuple(i)for i in np.sort(n.reshape(-1,3),1))==Counter(tuple(i)for i in np.sort(js.reshape(-1,3),1))
     control[k]=dict(diferencia_entre_modelos=err,desviacion_maxima=dd.max(),caras=len(ts),aristas=len(arista(cub)))
    datos['juntas'][v.name]=control
  datos['nativo']=sobre.revisar(o,t,f,*map(fundir_vertices,(a['gravaV'],b['gravaV'],b['vista'],b['agua'])))
  assert datos['nativo']['resguardo_canto_m']>.009
  save(root/'pinar.json',datos)
 print('Geometría húmeda intacta.',flush=True)
def medir():
 root=D/'pinar'
 put(root/'wrp.json',(real/'M1/wrp.json').read_bytes())
 put(root/'control_terreno.json',(real/'M1/control_terreno.json').read_bytes())
 ensayar('pinar')
 with np.load(root/'dibujo.npz')as a,np.load(D/'linde/dibujo.npz')as b:
  assert np.array_equal(a['Pliussa'],b['Pliussa'])
 med=read(root/'control_cauces.json');prev=read(D/'linde/control_cauces.json')
 for k in ('visible','contacto','rocas','muestras_material','juntas'):assert med[k]==prev[k],k
 print('Cuatro rocas, contorno, paso y juntas idénticos',flush=True)
