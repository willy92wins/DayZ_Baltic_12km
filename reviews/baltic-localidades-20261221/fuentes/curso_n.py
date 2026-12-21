"""Lectura de ambos niveles del mundo final. La prueba negativa usa los mismos puntos y el relieve padre."""
from cauce_n import *
from paquete_n import cargar_w,localizar,pack
from placa_n import caras,previsto,ARCHIVO,MODELO,OBJETO,cotejar
from ribera_n import terreno_sv,defensas,control_raiz,Parque,norm
def localizar_pieza(root,info,h):
 v=info['placa'];p=T/v['carpeta']/ARCHIVO
 assert sha(p)==v['pbo'] and v['modelo']==MODELO
 hd,ta,pref=pack.table(p)
 assert len(ta)==v['conservados']+1 and pref['prefix']+'/'+OBJETO==MODELO
 with p.open('rb') as f:raw=q.get(f,ta[OBJETO])
 assert code(raw)==v['compiled']
 mat=np.array(v['pose']);t=previsto(mat)
 err=[cotejar(t,a)for a in caras(raw,mat)]
 assert err==v['error']
 return dict(pbo=v['pbo'],modelo=MODELO,version=code(raw),visible=len(t),contacto=len(t),diferencias=err,instancias=1)
def recortar(arr,caso,radio=9.):
 x,z,u,v=FRENTE[caso]
 if not len(arr):return arr
 m=arr[:,:,::2]
 return arr[((m.max(1)>[x-radio,z-radio])&(m.min(1)<[u+radio,v+radio])).all(1)]
def capturar(file,caso,keys):
 return [obtn(recortar(file[k],caso))for k in keys]
def cotejar_antes(caso,a,b):
 def filas(m):
  return collections.Counter(tuple(sorted(tuple(x)for x in t))for t in m.t)
 for j,(m,u)in enumerate(zip(a,b)):
  x=filas(m);y=filas(u)
  assert not(x-y)
  mas=y-x
  if j==0 and caso=='recodo':
   assert mas==filas(obtn(anadir()))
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
  assert e['0.18']['radio']>(2.8 if caso=='recodo'else .8)
 return e
def resolver(caja,paso=.05):
 p=T/caja;wr=read(p/'wrp.json')
 w=cargar_w(caja);es=read(p/'seleccion.json')
 h=zona_alturas(es)
 assert np.array_equal(w.h,h) and np.array_equal(h,terreno_sv()[0])
 assert code(w.buf)==wr['wrp']and np.sum(H!=h)==60 and len(w.obj)==wr['objetos']
 v=localizar_pieza(p,es,h);res={}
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
  for caso in ZONAS:
   antes=capas_locales(caso,False)
   # La ventana de extracción inicial usa seis metros para el margen de la pieza.
   visible=capturar(f,caso,['placa','rio','grava'])
   fisico=capturar(f,caso,['contacto','rioFisico','gravaFisica'])
   x,z,u,b=FRENTE[caso];box=sh.box(x-5.8,z-5.8,u+5.8,b+5.8)
   def dentro(m):return [obtn(t.t[np.unique(t.tree.query(box))])for t in m]
   cotejar_antes(caso,dentro(antes),dentro(visible))
   e=res[caso]={}
   for label,model,alt,pre in [('antes',antes,H,True),('vista',visible,h,False),('contacto',fisico,h,False)]:
    e[label]=comparar(caso,model,alt,paso,pre)
    print(caso,label,e[label]['0.01']['piezas'],[round(e[label][n]['radio']*2,2)for n in ('0.01','0.08','0.18')],e[label]['margen'][0],flush=True)
   if caso=='huerta':
    # Acotar el borde físico ya heredado de la grava, también en las tres celdas que tocaba el corte.
    pg,wv,gv=malla_agua(caso,False,paso,visible)
    _,wp,gp=malla_agua(caso,False,paso,fisico)
    def discrepancia(nh):
     t=cota(nh,pg);y=np.maximum(t,gv);z=np.maximum(t,gp)
     return abs(y-z),((wv>y)^(wp>z))
    dx,antes0=discrepancia(H);dy,despues0=discrepancia(h)
    assert np.array_equal(wv,wp)and dy.max()<=dx.max()+.0005 and not np.any(despues0&~antes0)
    e['grava']=dict(desfase_anterior=float(dx.max()),desfase_actual=float(dy.max()),nuevos_desajustes=int(np.sum(despues0&~antes0)))
   e['diferencia_visible_contacto']=sh.from_wkt(e['vista']['superficie']).symmetric_difference(sh.from_wkt(e['contacto']['superficie'])).area
   print('Superficie distinta',e['diferencia_visible_contacto'])
 save(p/'rio.json',dict(mundo=wr['wrp'],base=WP,alturas=wr['alturas'],pieza=v,control=res,paso=paso))
if __name__=='__main__':resolver(sys.argv[1])
