"""Vincular las fotos originales, el paquete probado, los croquis y las dos visitas."""
from base16 import *
import xml.etree.ElementTree as ET
def contrastar(caja,nativo,*visitas):
 r=T/caja
 m=read(r/'Baltic-Entornos.json')
 a=read(E/'estado-01.json')
 pasos=read(E/'accesos.json')
 assert read(T/nativo/'accesos.json')==pasos
 assert m['mundo']==pasos['mundo']==a['mundo']
 assert len(pasos['puntos'])==16
 assert sum(len(k['pasos'])for k in pasos['puntos'])==a['pasos']
 f=read(OUT/'Fotografias.json')
 assert f['mapa']==a['mapa']==m['mapa'] and f['mundo']==m['mundo']
 assert f['anterior']==22 and f['fotos_actuales']==25
 foto=f['fotografias'];nueva=[v for v in foto if v['esta_version']]
 assert len(nueva)==25 and len(foto)==47
 assert {s['toma']for s in nueva}=={f'V{k}'for k in range(28,53)}
 assert {s['visita']for s in nueva}==set(visitas)
 assert len(visitas)==2
 registro=[];resoluciones=set()
 for v in visitas:
  d=E/v;pr=read(d/'prueba.json');c=read(d/'carga.json')
  assert pr['mapa']==m['mapa'] and pr['mundo']==m['mundo']and pr['addons']==m['archivos']
  assert pr['estado']=='none'and pr['liberado']and not pr['propio_activo'] and pr['cierre']['run_retired']
  assert pr['servidor']['complete']and not pr['servidor']['script_errors']
  assert pr['prueba']['estado']=='SOLO_FOTOS'and not pr['prueba']['omitidas']and not pr['prueba']['sin_foto']
  assert c['cliente'] and not c['servidor']['menciones_al_modelo']and all(not u['menciones_al_modelo']for u in c['cliente'])
  fotos=[s for s in nueva if s['visita']==v]
  assert {s['toma']for s in fotos}==set(pr['imagenes'])
  for s in fotos:
   t=s['toma'];g=pr['imagenes'][t]
   assert g['sha256']==s['sha256']==sha(d/'fotos'/(t+'.jpg'))
   assert s['posicion']==g['pies'] and s['objetivo']==g['foco'] and s['tamano']==g['resolucion']
   resoluciones.add(tuple(g['resolucion']))
  registro.append(dict(visita=v,capturas=len(fotos),acta=sha(d/'prueba.json'),carga=sha(d/'carga.json'),cerrada=True,errores_de_script=False,menciones_de_carga_a_los_modelos=[]))
 lugares=[]
 with zipfile.ZipFile(r/'Baltic-Fotos.zip')as z:
  assert len(z.infolist())==66 and z.testzip()is None
  assert z.read('Galeria.html')==(OUT/'Galeria.html').read_bytes() and json.loads(z.read('Fotografias.json'))==f
  assert code(z.read('Accesos/Relieve.png'))==sha(OUT/'Accesos/Relieve.png')
  for p in foto:
   assert code(z.read(p['archivo']))==sha(OUT/p['archivo'])==p['sha256']
  for i,s in enumerate(pasos['puntos'],1):
   b=[k for k in foto if k['indice']==i]
   actual,=[k for k in b if k['tipo']=='Ahora']
   antes,=[k for k in b if k['tipo']=='Antes']
   n=sum(t['esta_version']for t in b)
   assert actual in nueva and antes['mapa']==MP
   assert actual['toma']==f'V{27+i}'
   path=f'Accesos/E{i:02d}.svg'
   doc=z.read(path);assert code(doc)==sha(OUT/path)
   svg=ET.fromstring(doc)
   assert svg.attrib['width']=='1280'and svg.attrib['height']=='720'
   x,_,u=m['oficios'][i-1]['centro']
   assert f'X {x:.1f}  ·  Z {u:.1f}'in ''.join(svg.itertext())
   rutas=s['pasos']
   lugares.append(dict(lugar=s['seccion'],nuevas=n,anteriores=len(b)-n,croquis=code(doc),tramos=len(rutas),longitud_m=round(sum(t['largo_m']for t in rutas),2)))
 assert sum(l['nuevas']for l in lugares)==25 and sum(l['anteriores']for l in lugares)==22
 info=dict(mapa=m['mapa'],mundo=m['mundo'],malla=m['malla'],malla_heredada=True,camara_inicial=a['camaras'],vistas_nuevas=len(nueva),vistas_anteriores=len(foto)-len(nueva),resoluciones=[list(r)for r in sorted(resoluciones)],visitas=registro,lugares=lugares,galeria=sha(r/'Baltic-Fotos.zip'),terreno_y_accesos=sha(E/'estado-01.json'),alcance='Cámara en el juego. Accesos medidos geométricamente. Sin prueba de marcha, conducción ni IA en esta entrega.')
 save(E/'estado-02.json',info)
 print('Contraste',len(nueva),len(foto),len(lugares),info['resoluciones'],info['galeria'])
if __name__=='__main__':contrastar(*sys.argv[1:])
