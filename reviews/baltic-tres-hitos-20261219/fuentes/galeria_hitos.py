"""Visor sin red con originales, seis ejes de referencia y plantas del WRP."""
from eje_hitos import *
ZONAS={
'B01':dict(local='Begunitsy',titulo='Casa de la Cultura',breve='Casa de la Cultura',ficha='V01',par='V19',solar='V58'),
'U01':dict(local='Ust-Luga · Costa',titulo='Capitanía de Ust-Luga',breve='Capitanía',ficha='V06',par='V20',solar='V53'),
'U02':dict(local='Ust-Luga · Aserradero',titulo='Terminal maderera',breve='Terminal maderera',ficha='V13',par='V23',solar='V59')}
def validar_par(a,b):
 x=np.asarray(a['pies']);y=np.asarray(b['pies'])
 assert a['zona']==b['zona']and a['antes']and not b['antes']
 assert a['mapa']!=b['mapa'] and a['sha256']!=b['sha256']
 assert max(abs((x-y)[::2]))<.0002 and abs(x[1]-y[1])<.032 and max(abs(np.asarray(a['foco'])-b['foco']))<.0002
 assert np.max(np.abs(np.asarray(a['real'])[::2]-np.array(b['real'])[::2]))<.30
 return dict(antes=a['id'],ahora=b['id'],diferencia_de_cota_m=float(y[1]-x[1]))
def crear(root):
 m=read(root/'Baltic-Tres-Hitos.json')
 grupos=read(root/'cartografia.json')
 t=read(E/'tomas.json');a=read(E/'solares.json')
 guia=read(R/'vistas.json');g=guia['detalle']
 assert len(t['series'])==2 and all(u['liberado']and u['mapa']==m['mapa']and u['mundo']==m['mundo']for u in t['series'])
 assert set(t['fotos'])=={'V%02d'%i for i in range(1,25)}
 assert set(a)=={'V58','V53','V59'}and set(a)|set(t['fotos'])==set(g)
 inventario={}
 fotos=[];vistas={}
 for k,u in list(t['fotos'].items())+list(a.items()):
  pasada=k in a
  tipo='Archivo'if pasada else 'Interior' if t['etiquetas'][k]['sitio']['support']else 'Exterior'
  zona=u['zona']if pasada else t['etiquetas'][k]['zona']
  path=('Antes/' if pasada else 'DayZ/')+k+'.jpg'
  f=OUT/path
  assert sha(f)==u['sha256'] and u['sha256']not in inventario.values()
  inventario[path]=u['sha256']
  with Image.open(f)as im:
   assert im.size==(1600,900)and im.format=='JPEG';im.verify()
  z=grupos[zona];x,_,n=u['pies']
  assert abs(x-z['cx'])*z['sc']<305 and abs(n-z['cz'])*z['sc']<229
  run=u['run']if pasada else next(d['run']for d in t['series']if d['nombre']==t['fuentes'][k])
  q=dict(id=k,zona=zona,tipo=tipo,titulo=g[k][0],nota=g[k][1],archivo=path,antes=pasada,sha256=u['sha256'],mapa=u['mapa']if pasada else m['mapa'],mundo=u['mundo']if pasada else m['mundo'],sesion=run,pies=u['pies'],real=u['real']if pasada else u['leidos'][0][:3],foco=u['foco'])
  if not pasada:q.update(error_grados=u['error_angular'])
  assert q['titulo']and q['nota']and q['zona']in IDS
  fotos.append(q);vistas[k]=q
 assert len(fotos)==len(inventario)==27 and set(ZONAS)==set(grupos)
 pares={}
 for k,s in ZONAS.items():
  s['ficha']=guia['destacadas'][k]
  assert vistas[s['ficha']]['zona']==k and not vistas[s['ficha']]['antes']
  pares[k]=validar_par(vistas[s['solar']],vistas[s['par']])
 nota='Fotografías originales de DayZ a 1600 × 900. Los planos corresponden al mapa actual. Las líneas discontinuas indican itinerarios comprobados sobre la geometría. La posición y el objetivo de cada cámara se verificaron en las sesiones del portátil. La visita no mide el recorrido continuo, la conducción ni la navegación de IA.'
 registro=dict(mapa=m['mapa'],mundo=m['mundo'],portada=ZONAS['B01']['ficha'],zonas=ZONAS,fotos=fotos,pares=pares,nota=nota)
 sitio=(F/'visor_hitos.html').read_text('utf8')
 for name,p in [('VISITA',registro),('PLANOS',grupos)]:
  key='%%'+name+'%%';assert sitio.count(key)==1
  sitio=sitio.replace(key,json.dumps(p,ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('</script','<\\/script'))
 assert '%%'not in sitio
 put(OUT/'Baltic-Hitos.json',(root/'Baltic-Hitos.json').read_bytes())
 save(OUT/'Registro.json',registro)
 save(OUT/'Archivos.json',inventario)
 return sitio.encode('utf8')
if __name__=='__main__':
 b=crear(Z/sys.argv[1])
 p=(Z/sys.argv[1]/'visor.html')if len(sys.argv)==2 else OUT/'index.html'
 if p.is_file()and p.parent==Z/sys.argv[1]:p.write_bytes(b)
 else:put(p,b)
 print('Galería',len(b),code(b))
