"""Lectura de ambos niveles del mundo final. La prueba negativa usa los mismos puntos y el relieve padre."""
from cauce_n import *
import huerta_n as hu
import margenes_n as mg
from paquete_n import cargar_w,localizar,pack
from placa_n import caras,previsto,ARCHIVO,MODELO,OBJETO,cotejar,fondo
from ribera_n import terreno_sv,defensas,control_raiz,Parque,norm
def localizar_pieza(root,info,h):
 v=info['placa'];p=T/v['carpeta']/ARCHIVO
 assert sha(p)==v['pbo'] and v['modelo']==MODELO
 hd,ta,pref=pack.table(p)
 assert len(ta)==v['conservados']+3 and pref['prefix']+'/'+OBJETO==MODELO
 with p.open('rb') as f:
  raw=q.get(f,ta[OBJETO])
  raw2=q.get(f,ta[Path(hu.MODELO2).name])
  raw3=q.get(f,ta[Path(mg.MODELO3).name])
 orla=mg.comprobar(raw3)
 assert all(orla[k]==v['margen'][k] for k in orla)
 u=hu.verificar(raw2)
 assert all(u[k]==v['huerta'][k] for k in u)
 assert code(raw)==v['compiled']
 mat=np.array(v['pose']);t=previsto(mat)
 capas,grava,geo=caras(raw,mat,True)
 err=[cotejar(t,a)for a in capas]
 base,bordes=mg.recodo(h,grava,geo,mat)
 assert base==v['lecho']and bordes==v['orillas']
 _,(_,_,x0,_)=hu.leer(mg.previo())
 _,(_,_,x1,_)=hu.leer(raw3)
 add=np.asarray(list(hu.cotejar_total(x0,x1).elements()))-hu.P0+mg.P3
 # Verificar la pieza aislada de la huerta, la del recodo y las incorporaciones completas de ambas orillas.
 adicional=obtn(np.concatenate([grava[0],add]).astype('f'))
 assert err==v['error']
 return dict(pbo=v['pbo'],modelo=MODELO,version=code(raw),visible=len(t),contacto=len(t),diferencias=err,instancias=1,lecho=base,orillas=bordes,huerta=u,margen=orla),adicional
def recortar(arr,caso,radio=9.):
 x,z,u,v=FRENTE[caso]
 if not len(arr):return arr
 m=arr[:,:,::2]
 return arr[((m.max(1)>[x-radio,z-radio])&(m.min(1)<[u+radio,v+radio])).all(1)]
def capturar(file,caso,keys):
 return [obtn(recortar(file[k],caso))for k in keys]
def cotejar_antes(caso,a,b,grava):
 def filas(m):
  return collections.Counter(tuple(sorted(tuple(x)for x in t))for t in m.t)
 for j,(m,u)in enumerate(zip(a,b)):
  x=filas(m);y=filas(u)
  assert not(x-y)
  mas=y-x
  if j==0 and caso=='recodo':
   assert mas==filas(obtn(anadir()))
  elif j==2:assert mas==filas(grava)
  else:assert not mas
def comparar(caso,mod,h,paso,antes):
 pg,w,g=malla_agua(caso,antes,paso,mod)
 forma,d,e=eslabon(caso,pg,w,g,h,paso)
 e['islas']=[v.area for v in sh.get_parts(forma)if v.area<.4*forma.area]
 e['margen']=comprobar_borde(mod[0],h,sh.box(*FRENTE[caso]))
 e['superficie']=forma.simplify(.075).wkt
 for k in ('.01','.08','.18'):assert e['0'+k]['conexion']==(not antes)
 if antes:assert e['0.01']['piezas']==(6 if caso=='recodo'else 2)
 else:
  assert e['0.01']['piezas']==1 and not e['islas']and e['margen'][0]>.03
  assert not any(len(f0.interiors)for f0 in sh.get_parts(forma))
  assert e['0.18']['radio']>(2.8 if caso=='recodo'else .8)
 return e
def aristas(pg,d):
 x,z=pg[0,0];u,v=pg[-1,-1]
 forma=profundidad_a_contorno(pg[0,:,0],pg[:,0,1],d)
 lista=[]
 for reg in sh.get_parts(forma):
  pts=np.array(reg.simplify(.35).exterior.coords)[:-1]
  t=pts-np.roll(pts,1,axis=0);l=np.linalg.norm(t,axis=1)
  t=t/l[:,None]
  g=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',t,np.roll(t,-1,axis=0)),-1.,1.)))
  for i in np.argsort(-g):
   x1,z1=pts[i]
   if x+.9<x1<u-.9 and z+.9<z1<v-.9 and g[i]>=18 and min(l[i],l[(i+1)%len(t)])>.11:
    lista.append([round(float(g[i]),1),*np.round(pts[i],2).tolist()])
 return sorted(lista,reverse=True)[:6]
def quiebros(f,h,paso):
 resultado={}
 for caso in PERIFERIA:
  a=capas_locales(caso,False)
  v=capturar(f,caso,['placa','rio','grava'])
  g=capturar(f,caso,['contacto','rioFisico','gravaFisica'])
  r=resultado[caso]={}
  for label,model,alt in [('antes',a,H),('vista',v,h),('contacto',g,h)]:
   pg,w,gr=malla_agua(caso,True,paso,model)
   forma,d,e=eslabon(caso,pg,w,gr,alt,paso)
   e['giros']=aristas(pg,d)
   e['margen']=comprobar_borde(model[0],alt,sh.box(*FRENTE[caso]))
   e['superficie']=forma.simplify(.075).wkt
   e['islas']=[v0.area for v0 in sh.get_parts(forma)if v0.area<.4*forma.area]
   e['perfil']=dict(ancho_01=2*e['0.01']['radio'],ancho_18=2*e['0.18']['radio'])
   r[label]=e
   if label!='antes':
    assert all(e[j]['conexion'] for j in ('0.01','0.08','0.18'))and e['margen'][0]>.03
    assert e['giros'][0][0]<{'codo':39.9,'vivero':50.7,'pico':36.}[caso] and e['giros'][0][0]<r['antes']['giros'][0][0]*.4
    assert not e['islas']and not any(len(f0.interiors)for f0 in sh.get_parts(forma))
    if label=='vista':dd=d
    else:
     r['desfase']=float(np.max(abs(d-dd)))
     assert r['desfase']<.0005
   print(caso,label,e['giros'][0][0],round(e['perfil']['ancho_01'],3),round(e['perfil']['ancho_18'],3),flush=True)
  if caso=='vivero':
   assert r['antes']['0.01']['conexion'] and not r['antes']['0.08']['conexion'] and not r['antes']['0.18']['conexion']
   assert r['vista']['perfil']['ancho_18']>3.5
 return resultado
def comprobar_pisada(f,caso,paso,h):
 # Misma cota de terreno, piezas anteriores del mapa base y nueva superficie tras compilar.
 pg,wv,gv=malla_agua(caso,False,paso,capturar(f,caso,['placa','rio','grava']))
 _,wp,gp=malla_agua(caso,False,paso,capturar(f,caso,['contacto','rioFisico','gravaFisica']))
 # El mapa de partida solo registraba el agua visible. Leer las tres piezas físicas directamente del PBO padre.
 x,z,u,v=FRENTE[caso]
 an=hu.piezas_base(h,(x-.1,z-.1,u+.1,v+.1))[len(hu.suelo(h)):]
 assert len(an)>0
 g0=obtn(an)
 grid=pg.reshape(-1,2)
 g0=np.concatenate([g0.top(a,-100.)for a in np.array_split(grid,1+len(grid)//48000)]).reshape(pg.shape[:2])
 assert np.array_equal(wv,wp)
 t=cota(h,pg);v=np.maximum(t,gv)
 def revisar_grava(g):
  u=np.maximum(t,g)
  return np.abs(v-u),((wv>v)^(wp>u))
 dy,despues=revisar_grava(gp)
 # La comparación previa de huerta usa la vista y el contacto previos sobre la misma cota, sin las playas de esta fase.
 gv0=capas_locales(caso,False)[2]
 z0=np.concatenate([gv0.top(b,-100.)for b in np.array_split(grid,1+len(grid)//48000)]).reshape(pg.shape[:2])
 w0=np.maximum(t,z0);c0=np.maximum(t,g0)
 dx=np.abs(w0-c0);antes=(wv>w0)^(wv>c0)
 assert np.min(v-w0)>-.00001
 datos=dict(desfase_anterior=float(dx.max()),desfase_actual=float(dy.max()),puntos=dy.size,
  error_visible_anterior_m2=round(float(np.sum(dx>.0005)*paso**2),4),cambio_estado_anterior_m2=round(float(np.sum(antes&(dx>.0005))*paso**2),4),
  desajustes_antes=int(antes.sum()),desajustes_despues=int(despues.sum()),nuevos_desajustes=int(np.sum(despues&~antes)))
 print('Pisada',caso,datos,flush=True)
 assert dx.max()>.06 and np.any(antes) and dy.max()<.00001 and not np.any(despues)
 return datos
def resolver(caja,paso=.05):
 p=T/caja;wr=read(p/'wrp.json')
 w=cargar_w(caja);es=read(p/'seleccion.json')
 h=zona_alturas(es)
 assert np.array_equal(w.h,h) and np.array_equal(h,terreno_sv()[0])
 assert code(w.buf)==wr['wrp']and np.sum(H!=h)==108 and len(w.obj)==wr['objetos']
 v,grava=localizar_pieza(p,es,h);res={}
 j=Parque('SV','patios04')
 v['defensas']=defensas(j.s,j.c,h)
 ajustes=read(p/'ajustes.json');v['raices']=[]
 for d in ajustes:
  if d.get('motivo')!='ribera':continue
  mat=w.obj[d['indice']]
  assert mat['ids']==d['id']and w.n[mat['model']]==d['path']and np.array_equal(mat['matrix'],d['matrix'])
  assert control_raiz(d,mat['matrix'].astype(float),h)
  v['raices'].append(d['id'])
 assert v['raices']==es['ribera']['arboles']
 del w
 with np.load(p/'cotas-hidricas.npz',allow_pickle=False)as f:
  assert str(f['wrp'])==wr['wrp']
  angulos=quiebros(f,h,paso)
  for caso in ZONAS:
   antes=capas_locales(caso,False)
   # La ventana de extracción inicial usa seis metros para el margen de la pieza.
   visible=capturar(f,caso,['placa','rio','grava'])
   fisico=capturar(f,caso,['contacto','rioFisico','gravaFisica'])
   x,z,u,b=FRENTE[caso];box=sh.box(x-5.8,z-5.8,u+5.8,b+5.8)
   def dentro(m):return [obtn(t.t[np.unique(t.tree.query(box))])for t in m]
   cotejar_antes(caso,dentro(antes),dentro(visible),dentro([grava])[0])
   if caso=='recodo':
    assert np.array_equal(dentro(visible)[2].t,dentro(fisico)[2].t)or fondo.comparar_grava(dentro(visible)[2].t,dentro(fisico)[2].t)<.0001
   e=res[caso]={}
   for label,model,alt,pre in [('antes',antes,H,True),('vista',visible,h,False),('contacto',fisico,h,False)]:
    e[label]=comparar(caso,model,alt,paso,pre)
    print(caso,label,e[label]['0.01']['piezas'],[round(e[label][n]['radio']*2,2)for n in ('0.01','0.08','0.18')],e[label]['margen'][0],flush=True)
   if caso=='huerta':
    e['grava']=comprobar_pisada(f,caso,paso,h)
    FRENTE['grava_total']=hu.MARCO
    e['conjunto_grava']=comprobar_pisada(f,'grava_total',paso,h)
   e['diferencia_visible_contacto']=sh.from_wkt(e['vista']['superficie']).symmetric_difference(sh.from_wkt(e['contacto']['superficie'])).area
   print('Superficie distinta',e['diferencia_visible_contacto'])
 save(p/'rio.json',dict(mundo=wr['wrp'],base=WP,alturas=wr['alturas'],pieza=v,control=res,quiebros=angulos,paso=paso))
if __name__=='__main__':resolver(sys.argv[1])
