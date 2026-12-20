"""Cuaderno local con originales del cliente, sin reescalar ni recomprimir la evidencia."""
from catalogo_b import *
from planos_b import planta
from html import escape
from PIL import Image
def numero(q):return ('%.1f'%q).replace('.',',')
def album(caja,nativo,planos,*visitas):
 r=T/caja;m=read(r/MAN)
 notas=read(F/'notas_b.json')
 assert notas['mapa']==m['mapa'] and m['malla_sin_regenerar']
 rev={};ejecuciones=[];paso=[]
 for v in visitas:
  p=read(E/v/'prueba.json')
  assert p['mapa']==m['mapa'] and p['liberado']and p['mundo']==m['mundo']
  assert p['estado']=='none'and not p['propio_activo'] and p['cierre']['run_retired']
  assert p['addons']==m['archivos']
  if p['prueba']['estado']=='ACCESOS_Y_FOTOS':
   assert p['prueba']['traza']==sha(E/v/'traza.json')
   paso.append(v)
  ejecuciones.append(dict(visita=v,acta=sha(E/v/'prueba.json'),imagenes={n:o['sha256']for n,o in p['imagenes'].items()},omitidas=p['prueba']['sin_foto'],carga=sha(E/v/'carga.json'),cerrado=True))
  for k,o in p['imagenes'].items():
   assert sha(E/v/'fotos'/(k+'.jpg'))==o['sha256']
   rev[k]=dict(o,visita=v)
 assert paso
 rutas=read(E/paso[-1]/'traza.json')['por_casa']
 fotos=notas['fotos']
 assert sorted(rev)==sorted(fotos)==['V%02d'%k for k in range(1,48)]
 assert len({r['sha256']for r in rev.values()})==47
 data=inventario(nativo,fotos)
 assert len(paso)==1 and len(rutas)==2
 registro={};total=0.
 for tr in rutas:
  a=tr['servidor'];b=tr['cliente']
  assert a['orden']==b['orden'] and len(a['orden'])==len(tr['puertas'])==4
  found={};total+=a['metros']
  for v in data:
   for c in v['casas']:
    if c['id']!=tr['id']:continue
    assert a['orden']==c['orden']
    c.update(estado='En DayZ',traza=c['ref'],metros=round(a['metros'],2))
    found[c['ref']]=c
  c,=found.values()
  outdata(OUT/('Planos/'+c['ref']+'.svg'),planta(c['tipo'],a['puntos']))
 qr=T/planos
 planos_rel=['Planos/'+n+'.svg'for n in list(BARRIO)+TIPOS]
 for n in planos_rel+['Mapa.png']:outdata(OUT/n,(qr/n).read_bytes())
 for v in data:
  k=v['id'];a=rev[k]
  src=E/a['visita']/'fotos'/(k+'.jpg');rel=v['foto']
  with Image.open(src)as im:assert list(im.size)==a['resolucion']==[1600,900] and im.format=='JPEG';im.verify()
  outdata(OUT/rel,src.read_bytes());assert sha(OUT/rel)==a['sha256']
  registro[k]=dict(ruta=rel,lugar=v['lugar'],localidad=v['zona'],plano=v['plano'],casa=v['toma'],sha256=a['sha256'],resolucion=a['resolucion'],pie=fotos[k],pies=a['pies'],objetivo=a['foco'],visita=a['visita'])
 assert all(o['texto']for o in data) and notas['portada']in fotos
 html=documento(data,notas['portada'],total,m['mapa'])
 outdata(OUT/'Galeria.html',html)
 casas={c['ref']:c for v in data for c in v['casas']}
 trazas=['Planos/'+c['traza']+'.svg'for c in casas.values()if 'traza'in c]
 assert len(casas)==115 and len(trazas)==2 and len(planos_rel)==57
 resumen=dict(mapa=m['mapa'],mundo=m['mundo'],fotos_actuales=len(registro),anterior=0,fotos=registro,pruebas=ejecuciones,recorrido=paso[0],metros=total,imagenes='DayZ',galeria=sha(OUT/'Galeria.html'),viviendas=casas,planos={n:sha(OUT/n)for n in planos_rel+trazas+['Mapa.png']})
 save(OUT/'Fotografias.json',resumen)
 paquete=r/'Baltic-Fotos.zip'
 files=['Galeria.html','Fotografias.json',*resumen['planos']]+[o['ruta']for o in registro.values()]
 assert len(files)==len(set(files))==109
 if not paquete.exists():
  with zipfile.ZipFile(paquete,'x',zipfile.ZIP_DEFLATED)as z:
   for n in files:z.write(OUT/n,n)
 with zipfile.ZipFile(paquete)as z:
  assert z.namelist()==files and all(z.read(n)==(OUT/n).read_bytes()for n in files)
 outdata(OUT/paquete.name,paquete.read_bytes())
 print('Fotos',len(registro),sha(paquete),numero(total),flush=True)
if __name__=='__main__':album(*sys.argv[1:])
