from ensamblar_g import *
def preparar_l():
 src=D/'K1';root=D/'L1';root.mkdir(exist_ok=True)
 s=D/'linde';prev=read(src/(pack+'.json'));obra=read(s/'obra.json')
 assert prev['mapa']=='0697fdd969d3fc86c731c57ec9dc557547dbaa3239f7fa8167f94d1ec0158c75'
 assert (D/'traspaso-linde.sha256').is_file()
 ctl=read(s/'control_cauces.json');anterior=read(D/'vuelta/control_cauces.json')
 assert all(ctl[k]==anterior[k]for k in ('visible','contacto','rocas','muestras_material','juntas'))
 assert read(s/'rebaje.json')['cima_ahora']['resto_cima']<.07 and read(s/'fisica.json')['warnings']==0
 assert len(obra['objetos'])==8 and all(m['coincidencia']for m in obra['objetos'].values())
 assert sha(s/'altura_prueba.npy')==sha(src/'altura_prueba.npy')and sha(s/'wrp.json')==sha(src/'wrp.json')
 a=read(src/'acabado.json')
 a.update(pliussa='linde',prueba='L',base=prev['mapa'])
 save(root/'acabado.json',a)
 for n in ('altura_prueba.npy','baltic_trial.wrp','wrp.json','ribera.json','arbolado.json','vegetacion.npz','reubicadas_validas.json','perfiles.json','litoral.json','densidad.npz','llegadas5.json','ajuste_arcen.json','asientos.json','raices.json','lineas.json','reparto5.json','copas.json','rendimiento.json','carta.jpg','carta.webp'):enlazar(src/n,root/n)
 assert read(src/'rendimiento.json')['fuente']==prev['mundo']
 put(root/'plano/08-Entorno.csv',(src/'plano/08-Entorno.csv').read_bytes())
 print('Listo L',prev['mundo'],a,flush=True)
def delta():
 k=read(D/'K1'/(pack+'.json'));l=read(D/'L1'/(pack+'.json'))
 assert k['mundo']==l['mundo']and k['malla']==l['malla']
 def tabla(a):return {p['namespace']+'/'+n:h for p in a['pbo'].values()for n,h in p['recursos'].items()}
 t,u=tabla(k),tabla(l)
 assert t.keys()==u.keys()
 dif={n:[t[n],h] for n,h in u.items()if t[n]!=h}
 obra=read(D/'linde/obra.json')['objetos']
 nombres={v['ruta']for v in obra.values()}|{n for n in read(D/'linde/texturas.json')['archivos'] if n.endswith('_mc.paa')}|{read(D/'linde/matiz.json')['ruta']}
 assert len(nombres)==10 and nombres==set(dif)
 print('Cambios de K a L',len(nombres),l['mapa'],flush=True)
 save(E/'cambioKL.json',dict(antes=k['mapa'],ahora=l['mapa'],wrp=l['mundo'],diferencias=dif))
def kit():
 from visor_pasos import construir,barandillas
 base=D/'rutaK1.json'
 for suf in ('','-sitios'):
  rows=read(D/('rutaK1'+suf+'.json'))
  d={j['id']:j for j in rows}
  # Entrar desde tierra firme y acabar mirando por encima de las piedras desde las tablas.
  g=[d[k]for k in ('V28','V29','V27')]
  if not suf:pos=g[-1]['feet']
  save(D/('rutaL1'+suf+'.json'),g)
 assert read(E/'sobre_tablas-cauces7.json')['ruta'][1]['feet']==pos
 construir('L1','visitaL','rutaL1.json',barandillas([pos]))
if __name__=='__main__':
 if sys.argv[1]=='preparar':preparar_l()
 elif sys.argv[1]=='comparar':delta()
 elif sys.argv[1]=='visita':kit()
 else:raise ValueError(sys.argv)
