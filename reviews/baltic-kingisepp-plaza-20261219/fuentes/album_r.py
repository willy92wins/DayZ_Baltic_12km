"""Encuadres equivalentes del juego y vistas de autor, conservados sin retoques."""
import plaza as pk
from cuaderno_r import *
import lectura_visita_k as lv,verifica_k as vk
IM={'K01':{'plaza':'El tenderete y los precios del día','carro':'El carro de la esquina','bici':'La bicicleta junto al ventanal','ribera':'Salida hacia la ribera','curva':'Muro y barandilla de la curva'},
 'K02':{'galpon':'El cobertizo y su desagüe','anden':'Las dos bocas de carga','carga':'La carretilla bajo el alero','reparto':'Del patio a la nave','traviesas':'Traviesas en reserva'}}
def taller(base,marca):
 res=[]
 for k,frames in IM.items():
  camino=base/k
  ref=firma(camino/(k+'_Kingisepp.blend'))
  ins=read(camino/'inspeccion.json')
  assert ins['saved_file_sha256']==ref
  info=read(camino/'nivel1.json')
  niveles=read(marca/'niveles.json')
  aux='K03'if k=='K01'else'K04'
  assert info['tris']==niveles['obra'][k][0]['triangulos']
  assert info['tris_aux']==niveles['detalle'][aux]['niveles'][0]['triangulos']
  assert len(info['juego'])>=9 and 'barrio'in info['atlas']
  dst=E/'escenas'/k
  put(dst/'inspeccion.json',(camino/'inspeccion.json').read_bytes())
  for n,tit in frames.items():
   r=read(camino/(n+'.json'));u=camino/(n+'.png')
   assert r['sha256']==sha(u)and r['artifact_sha256']==ref and r['id']==n
   put(dst/(n+'.json'),(camino/(n+'.json')).read_bytes())
   spot=k+'-'+n;loc='Taller/'+spot+'.png'
   put(OUT/loc,u.read_bytes())
   res.append(dict(origen='Blender',sector=k,id=spot,titulo=tit,archivo=loc,sha256=sha(u),blender=ref))
 save(E/'taller.json',res)
 return res
BASE_VISITA='246ba2099a19219c52f7bd29713cc1996c9404e183790515beb2de20360f56bd'
CAMBIOS=set('V03,V04,V06,V07,V08,V13,V14,V16,V17'.split(','))
SEGUNDO='f64e086020fb2c465fc043eea00ed0c49117812c9c6613f185a5bb90cb2ca149'
FINAL=set('V04,V05,V13,V14,V16'.split(','))
def vistas(caja,*series):
 m=read(caja/pk.MAN)
 assert list(series)==['visita24','visita25','visita26']
 fotos={};fuentes={};visitas=[];etiquetas={};revision=[]
 previo=read(pk.T/'entrega2'/pk.MAN)
 intermedio=read(pk.T/'entrega4'/pk.MAN)
 assert intermedio['mapa']==SEGUNDO and intermedio['mundo']==m['mundo']
 assert previo['mapa']==BASE_VISITA and previo['mundo']==pk.A['mundo']
 assert m['terreno']['base']==previo['mundo']and m['mundo']==read(E/'revision.json')['mundo']
 # La primera toma de cada encuadre retocado también se puede abrir desde el visor.
 for j,n in enumerate(series):
  res=read(E/n/'prueba.json')
  ficha=(previo,intermedio,m)[j]
  assert res['mapa']==ficha['mapa'] and res['addons']==ficha['archivos']and res['mundo']==ficha['mundo']
  assert res['liberado']and res['estado']=='none' and res['cierre']['run_retired']
  assert not res['prueba']['omitidas']and not res['prueba']['sin_foto']
  info=read(E/n/'orientacion.json');photos={q['id']:q for q in info['photos']}
  assert set(photos)==set(res['imagenes'])==({'V%02d'%i for i in range(1,17)},CAMBIOS,FINAL)[j]
  for k,q in sorted(res['imagenes'].items()):
   frm=photos[k];assert frm['feet']==q['pies'] and frm['target']==q['foco']
   sit,=[b for b in info['support'] if b['id']==k]
   etiquetas[k]=dict(titulo=info['names'][k],zona=sit['sector'],sitio=sit)
   loc='DayZ/'+res['mapa'][:8]+'/'+k+'.jpg'
   bs=(E/n/'fotos'/(k+'.jpg')).read_bytes()
   assert code(bs)==q['sha256']
   put(OUT/loc,bs)
   if (not j and k in (CAMBIOS|FINAL)) or (j==1 and k in FINAL):
    revision.append(dict(archivo=loc,id=k,titulo=info['names'][k],mapa=res['mapa'],sha256=q['sha256']))
   fotos[k]=dict(q,ruta=loc,mapa=res['mapa'])
   fuentes[k]=n
  visitas.append({k:res[k]for k in ('nombre','run','mapa','mundo','job','terminal','liberado')})
 assert len({q['sha256']for q in list(fotos.values())+revision})==30
 assert set(fotos)=={'V%02d'%i for i in range(1,18)}
 at=dict(series=visitas,fotos=fotos,fuentes=fuentes,etiquetas=etiquetas,revision=revision)
 save(E/('tomas-'+m['mapa'][:8]+'.json'),at)
 return at
def album(caja,hito,*series):
 m=read(caja/pk.MAN)
 actual=vistas(caja,*series)
 antes=read(pk.E/'tomas-8b6e3bb4.json')
 assert antes['series'][-1]['mapa']==m['padre']==pk.ID0
 fotos=[];pares=[];otros=[]
 for n in sorted(actual['fotos']):
  q=actual['fotos'][n];t=actual['etiquetas'][n];sit=t['sitio']
  ruta=q['ruta']
  assert sha(OUT/ruta)==q['sha256']
  fotos.append(dict(id=n,titulo=t['titulo'],origen='DayZ',mapa=q['mapa'],etapa='Final'if q['mapa']==m['mapa']else ('Segunda visita'if q['mapa']==SEGUNDO else 'Primera visita'),sector=t['zona'],archivo=ruta,sha256=q['sha256'],coordenadas=q['pies'],foco=q['foco']))
  if sit.get('anterior'):
   anterior='V%02d'%sit['anterior'];v=antes['fotos'][anterior]
   assert np.allclose(v['foco'],q['foco'],atol=.0002,rtol=0.)
   assert np.linalg.norm(np.array(v['pies'])-q['pies'])<.041
   old='DayZ/8b6e3bb4/'+anterior+'.jpg'
   data=(pk.OUT/old).read_bytes();assert code(data)==v['sha256']
   put(OUT/old,data);otros.append(old)
   assert v['resolucion']==q['resolucion']
   pares.append(dict(id=n,antes=old,ahora=ruta,etiqueta=f"{n} · {t['titulo']}",titulo=t['titulo'],zona='Mercado'if t['zona']=='K01'else'Almacén',original=v['sha256'],nueva=q['sha256']))
 assert len(pares)==8 and len(set(otros))==len(pares)
 # Agrupar las cuatro comparaciones del remate. Ambas cámaras comparten
 # las mismas coordenadas de pies y foco, incluidas las tres cotas.
 base=read(E/'visita25/prueba.json')['imagenes']
 for n,tit in [('V16','Borde de la farola'),('V14','Grava del cobertizo'),('V13','Pie de la escalera'),('V04','Acerado junto a la bicicleta')]:
  vieja=base[n];nueva=actual['fotos'][n]
  assert all(vieja[q]==nueva[q]for q in ('pies','foco','resolucion'))
  ver,=[x for x in actual['revision']if x['id']==n and x['mapa']==SEGUNDO]
  assert vieja['sha256']==ver['sha256'] and nueva['mapa']==m['mapa']
  pares.append(dict(id=n,antes=ver['archivo'],ahora=nueva['ruta'],etiqueta=f"{n} · {tit}",titulo=tit,zona='Mercado'if n=='V04'else'Almacén',original=ver['sha256'],nueva=nueva['sha256']))
 assert len(pares)==12
 blender=read(E/'taller.json')
 otros.extend(x['archivo']for x in actual['revision'])
 texto='De las 17 vistas principales, cinco corresponden a la entrega, cinco a la segunda visita y siete a la primera. Cada foto identifica la versión de Baltic que se usó. Las tres sesiones fueron fotográficas. Los recorridos se comprobaron sobre los modelos compilados. Las imágenes de Blender emplean materiales locales y referencias de apoyo grises.'
 pagina(fotos+blender,hito,'DayZ · '+m['mapa'][:8]+f' · {len(fotos)} vistas y {len(blender)} renders',m['mapa'],'index.html','Kingisepp-Plaza-Fotos.zip',texto,otros,pares,actual['revision'])
if __name__=='__main__':
 if sys.argv[1]=='taller':taller(*(pk.T/q for q in sys.argv[2:]))
 elif sys.argv[1]=='album':album(pk.T/sys.argv[2],*sys.argv[3:])
