"""Asociar originales de las visitas con el mundo, cámara, informe y nota de campo que les corresponden."""
from fichas_n import *
from visual_n import pagina
from PIL import Image
def preparar(caja,nativo,*visitas):
 r=T/caja;m=read(r/MAN);n=T/nativo
 fo=read(n/'camaras.json');d=read(n/'accesos.json')
 assert fo['mundo']==m['mundo']==d['mundo']and m['padre']==MP and m['malla_sin_regenerar']
 rev={};ejecuciones=[];fotos={};arch={}
 assert visitas and len(set(visitas))==len(visitas)
 for v in visitas:
  assert re.fullmatch('visita[5-9][0-9]',v)
  p=read(E/v/'prueba.json');c=read(E/v/'carga.json')
  assert p['mapa']==m['mapa'] and p['liberado']and p['mundo']==m['mundo']
  assert p['estado']=='none'and not p['propio_activo'] and p['cierre']['run_retired']
  assert p['addons']==m['archivos']and p['prueba']['estado']=='SOLO_FOTOS'
  assert p['servidor']['complete'] and not p['servidor']['script_errors']
  assert 'servidor'in c and 'cliente'in c
  ejecuciones.append(dict(visita=v,mapa=m['mapa'],mundo=m['mundo'],acta=sha(E/v/'prueba.json'),imagenes={n:o['sha256']for n,o in p['imagenes'].items()},omitidas=p['prueba']['sin_foto'],carga=sha(E/v/'carga.json')))
  for k,o in p['imagenes'].items():
   assert re.fullmatch('V[0-9][0-9]',k) and sha(E/v/'fotos'/(k+'.jpg'))==o['sha256']
   rev[k]=dict(o,visita=v,mapa=p['mapa'],mundo=p['mundo'],actual=True)
 assert sorted(rev)==['V%02d'%j for j in range(1,len(fo['filas'])+1)],'Revisar vistas pendientes'
 assert len({q['sha256']for q in rev.values()})==len(rev)
 notas=read(E/'observaciones.json')
 assert notas['mapa']==m['mapa']and set(notas['vistas'])==set(rev)
 for fila,aux in zip(fo['filas'],fo['datos'],strict=True):
  id,nom,p,t=fila;v=rev[id];k=aux['k']
  assert aux['id']==id and np.allclose(v['pies'],p,atol=.001,rtol=0)and np.allclose(v['foco'],t,atol=.001,rtol=0)
  sector=K.get(k,k)
  assert sector==aux['sector']
  ruta='Fotos/'+id+'.jpg';foto=E/v['visita']/'fotos'/(id+'.jpg')
  with Image.open(foto)as im:assert list(im.size)==v['resolucion']and im.format=='JPEG'
  det=d['resultado'][k];enc=(det['solares'] or det['equipo']or{}).get('ref','')
  assert not enc or enc in NUEVOS
  g=1 if k in MAYORES else 2 if k in VILLAS else 3 if k in ALDEAS else 4
  b=notas['vistas'][id]
  assert b['sha256']==v['sha256'] and len(b['nota'].strip())>12
  fotos[id]=dict(k=k,lugar=NOMBRES[k],ruta=ruta,sector=sector,grupo=g,enc=enc,texto=b.get('titulo') or aux['nombre'],nota=b['nota'],**v)
  arch[ruta]=foto.read_bytes();assert code(arch[ruta])==v['sha256']
 assert {v['k']for v in fotos.values()}==set(BLOQUE)and {v['enc']for v in fotos.values()if v['enc']}==set(NUEVOS)
 return m,arch,fotos,ejecuciones
def galeria(caja,nativo,*visitas):
 m,arch,fotos,ejecuciones=preparar(caja,nativo,*visitas)
 for n,b in arch.items():outdata(OUT/n,b)
 full=pagina(fotos,m['mapa'],True)
 outdata(OUT/'Galeria.html',full)
 meta=dict(mapa=m['mapa'],mundo=m['mundo'],fotos=fotos,galeria=code(full),pruebas=ejecuciones)
 save(OUT/'Fotografias.json',meta)
 for n in ('Fotografias.json','Galeria.html'):
  outdata(E/n,(OUT/n).read_bytes())
 arch['Galeria.html']=pagina(fotos,m['mapa'],False)
 arch['Fotografias.json']=json.dumps(dict(meta,galeria=code(arch['Galeria.html'])),ensure_ascii=False,indent=2).encode('utf-8')
 from coleccion_n import comprobar
 links=comprobar(arch,{},fotos)
 path=T/caja/'Baltic-Fotos.zip'
 h=empaquetar_archivos(path,arch)
 outdata(OUT/path.name,path.read_bytes());assert sha(OUT/path.name)==h
 print(path.name,h,links,len(fotos),len({v['k']for v in fotos.values()}))
if __name__=='__main__':galeria(*sys.argv[1:])
