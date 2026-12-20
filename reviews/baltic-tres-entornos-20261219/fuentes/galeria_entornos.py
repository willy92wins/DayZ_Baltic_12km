"""Cuaderno local de los tres solares y seguimiento de los arreglos, sin modificar los JPG."""
from seleccion_entornos import *
ZONAS={
'B01':dict(local='Begunitsy',titulo='Casa de la Cultura',breve='Casa de la Cultura',ficha='V19'),
'U01':dict(local='Ust-Luga · Costa',titulo='Capitanía de Ust-Luga',breve='Capitanía',ficha='V07'),
'U02':dict(local='Ust-Luga · Puerto',titulo='Terminal maderera',breve='Terminal maderera',ficha='V13')}
def crear(root):
 m=read(root/ALB)
 planos=read(root/'cartografia.json')
 t=read(E/'tomas.json')
 guion=read(R/'vistas.json');g=guion['detalle']
 assert m['mapa']==ARM and len(t['series'])==2 and all(u['liberado']for u in t['series'])
 assert set(t['fotos'])==PRINCIPALES==set(g)
 inventario=t['firmas'];fotos=[];vistas={}
 for k,u in t['archivo'].items():
  z=planos[u['zona']];x,_,n=u['pies']
  assert abs(x-z['cx'])*z['sc']<305 and abs(n-z['cz'])*z['sc']<229
  assert inventario[u['archivo']]==sha(OUT/u['archivo'])==u['sha256']
  title,caption,pre,gap=g[u['original']]
  if k[0]=='A':
   title='Antes · '+title
   caption=pre
  elif k[0]=='R':
   title='Primera pasada · '+title
   caption=gap
  assert title and caption
  q=dict(u,titulo=title,nota=caption)
  fotos.append(q);vistas[k]=q
 assert len(fotos)==len(inventario)==41 and set(ZONAS)==set(planos)
 for k,p in t['pares'].items():
  assert p==contrapunto(vistas[k],vistas[p['ahora']])
 for a in ZONAS.values():assert vistas[a['ficha']]['mapa']==m['mapa']
 nota='Capturas originales de DayZ a 1600 × 900. Las 9 fotos finales muestran las piezas corregidas. Las otras 10 vistas del recorrido proceden de la primera pasada. Cada foto lleva el identificador de su paquete. El plano indica la posición de la cámara y los itinerarios medidos sobre la geometría final. Estas visitas no prueban una marcha continua, la conducción ni la navegación de IA.'
 registro=dict(mapa=m['mapa'],mundo=m['mundo'],portada='V19',zonas=ZONAS,fotos=fotos,pares=t['pares'],nota=nota,series=t['series'])
 sitio=(F/'visor_entornos.html').read_text('utf8')
 for name,p in [('VISITA',registro),('PLANOS',planos)]:
  key='%%'+name+'%%';assert sitio.count(key)==1
  sitio=sitio.replace(key,json.dumps(p,ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('</script','<\\/script'))
 assert '%%'not in sitio
 put(OUT/'Baltic-Hitos.json',(root/'Baltic-Hitos.json').read_bytes())
 save(OUT/'Registro.json',registro)
 save(OUT/'Archivos.json',inventario)
 return sitio.encode('utf8')
if __name__=='__main__':
 root=Z/sys.argv[1]
 b=crear(root)
 if len(sys.argv)>2:
  assert sys.argv[2]=='final';put(OUT/'index.html',b)
 else:
  base=Z/'galeria'
  base.mkdir(exist_ok=True,parents=True)
  for n in ('DayZ','Primera','Antes'):
   for p in (OUT/n).glob('*.jpg'):put(base/n/p.name,p.read_bytes())
  for n in ('Baltic-Hitos.json','Registro.json','Archivos.json','Edificios.html','Edificios.csv','Carta.webp'):
   (base/n).write_bytes((OUT/n).read_bytes())
  (base/'index.html').write_bytes(b)
 print('Galería',len(b),code(b))
