"""Candidato privado independiente. Conservar la edición anterior y comprobar el contenido de cada descarga."""
from paquete_o import *
from edicion_k import EDIT,huella
from album_o import original,verificar_album,clave
from originales_o import lugar
from shutil import disk_usage
def serial(d):return (json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def datos(caja):
 r=lote(caja);m=read(r/MAN);ed=read(r/'edicion.json')
 assert m['padre']==MP and m['malla']==M['malla']and m['malla_sin_regenerar'] and m['zip_releido']
 assert ed['anterior']==ED and ed['modelos']==M['edicion_modelos']+11
 assert ed['contrastados']==M['edicion_contrastes']+sum(len(dato(k)['compilados'])for k in REFS)
 assert m['mapa']==ed['mapa'] and m['mundo']==ed['mundo']
 assert re.fullmatch('[a-f0-9]{64}',m['mapa']) and r.parent==T
 public=PUB/m['mapa'][:8]
 assert public.resolve()==public and public.parent==PUB and re.fullmatch('[a-f0-9]{8}',public.name)
 assert len(m['archivos'])==38 and m['terreno']['objetos']==2589747 and m['terreno']['alturas']==A['alturas']
 assert m['terreno']['red']==A['red'] and m['terreno']['vias']==A['vias']
 assert m['integrados']==M['integrados']+REFS and m['altas']==11
 public.mkdir(parents=True,exist_ok=True)
 return r,m,ed,public
def zip_unico(p,archivos):
 assert all(valido(n)for n in archivos)and len({n.casefold()for n in archivos})==len(archivos)
 if not p.exists():
  with zipfile.ZipFile(p,'x',compression=zipfile.ZIP_STORED)as z:
   for n,(data,h)in archivos.items():
    u=data if isinstance(data,bytes)else data.read_bytes()
    assert code(u)==h
    z.writestr(zipfile.ZipInfo(n,(2026,12,21,0,0,0)),u)
 with zipfile.ZipFile(p)as z:
  assert z.namelist()==list(archivos)
  for n,(_,h)in archivos.items():assert code(z.read(n))==h,n
 print(p.name,len(archivos),p.stat().st_size,flush=True)
 return huella(p)
def redactar(p,datos):
 assert p.parent.parent==PUB and p.resolve()==p and not p.is_symlink()and not p.is_junction()
 if not p.exists():
  with p.open('xb')as g:g.write(datos);g.flush();os.fsync(g.fileno())
 assert p.read_bytes()==datos
 return code(datos)
def respaldar(caja):
 r,m,ed,pub=datos(caja)
 f={}
 for name,h,n in [(m['fichero'],m['mapa'],m['bytes']),(EDIT,ed['sha'],ed['bytes'])]:
  a=r/name;b0=pub/name
  assert a.stat().st_size==n and a.resolve()==a and b0.resolve()==b0 and not a.is_symlink()and not b0.is_symlink()
  # Dos nombres en la misma partición y ningún duplicado del bloque multigigabyte.
  if not b0.exists():b0.hardlink_to(a)
  assert b0.samefile(a)and b0.stat().st_size==n and huella(b0)==h
  f[name]=h
  print('Paquete comprobado',name,h,flush=True)
 guardar(E/('deposito-'+m['mapa'][:8]+'.json'),dict(mapa=m['mapa'],edicion=ed['sha'],carpeta=pub.as_posix(),archivos=f))
def verificar_fotos(r,m):
 a=r/'Baltic-Album.html';f=read(a.with_suffix('.json'))
 assert f['mapa']==m['mapa']and f['mundo']==m['mundo']
 assert [a['ref']for a in f['sitios']]==REFS
 assert verificar_album(a,f)==sha(a)
 fotos={};sesiones={};origenes={}
 for s in f['sitios']:
  k=s['ref'];assert s['zip']==sha(entrega(k))and s['pbo']==m['archivos'][pref(k)+'.pbo']
  for foto in s['fotos']:
   original(k,foto)
   origenes[foto['tipo']]=origenes.get(foto['tipo'],0)+1
   if foto['tipo']!='juego':continue
   visita=foto['ruta'].split('/')[0];key=Path(foto['foto']).stem
   if visita not in sesiones:
    info=E/visita/'prueba.json';q0=read(info)
    assert q0['mapa']==m['mapa']and q0['mundo']==m['mundo']and q0['addons']==m['archivos']
    assert q0['estado']=='none'and not q0['propio_activo'] and q0['liberado']and q0['cierre']['run_retired']
    sesiones[visita]=dict(run=q0['run'],acta=sha(info),carga=sha(info.with_name('carga.json')),vistas=[])
   sesiones[visita]['vistas'].append(key)
   assert foto['run']==sesiones[visita]['run']
   fotos[key]=foto['sha256']
 assert set(fotos)=={clave(k,j)for k in REFS for j in range(4)}
 assert len(set(fotos.values()))==origenes['juego']==44 and origenes['modelo']>=44 and origenes['ref']==11
 return f,sesiones,origenes
def archivar(caja,caso,coche,hojas):
 r,m,ed,pub=datos(caja)
 etapa=area(caso);assert re.fullmatch('visita[6-9][0-9]',coche)
 info=read(E/('deposito-'+m['mapa'][:8]+'.json'))
 assert info['mapa']==m['mapa'] and info['edicion']==ed['sha']
 inventario=info['archivos'].copy()
 for n,h in inventario.items():assert (r/n).samefile(pub/n)
 guardar0=lambda n,d:inventario.update({n:redactar(pub/n,d)})
 def copiar(n,p,pin=None):
  assert pin is None or pin==sha(p)
  guardar0(n,p.read_bytes())
 arch={k+'/'+entrega(k).name:(entrega(k),dato(k)['zip'])for k in REFS}
 inventario['Baltic-Modelos.zip']=zip_unico(pub/'Baltic-Modelos.zip',arch)
 for n,pin in m['indices'].items():copiar(n,r/n,pin)
 copiar('Baltic-Hitos.json',r/'Baltic-Hitos.json',ed['hitos'])
 copiar('contenido.json',r/'contenido.json')
 for n in ('PLAN.md','EDICION.md','LEEME.md'):copiar(n,REV/n)
 for n in ('once.json','camaras.json','wrp.json'):copiar(n,etapa/n)
 for n in ('requisitos.json','parcelas.json'):copiar(n,E/n)
 copiar('editables.json',E/'acabado/editables.json')
 for n in ('capas','pisos'):copiar(n+'.json',r/(n+'.json'),m['hierba'][n])
 copiar('preparar_modelo.py',F/'preparar_modelo.py')
 for n in ('Baltic-Atlas.html','Baltic-Album.html','Baltic-Album.json','Baltic-Cambios.html','edicion.json'):copiar(n,r/n)
 revisar=read(E/'revision.json')
 assert revisar['mapa']==m['mapa']and revisar['mundo']==m['mundo']and set(revisar['lugares'])==set(REFS)
 copiar('revision.json',E/'revision.json')
 f,visitas,conteo=verificar_fotos(r,m)
 u=E/coche/'rodadura/paso.json';test=read(u)
 assert test['mapa']==m['mapa'] and test['mundo']==m['mundo']and test['cierre_limpio']and test['casos']==len(test['datos'])==2
 copiar('rodadura.json',u)
 mat=read(E/'acabado/superficies.json');ctr=read(u.parent/'contraste.json')
 assert mat['mapa']==m['mapa'] and mat['mundo']==m['mundo']and set(mat['modelos'])==set(REFS)
 assert ctr['prueba']==sha(u)and revisar['contraste']==ctr and ctr['cruce_fisico']
 copiar('contraste.json',u.parent/'contraste.json')
 copiar('superficies.json',E/'acabado/superficies.json')
 for n,pin in test['archivos'].items():assert sha(u.parent/n)==pin
 z={'Fotografias.json':(r/'Baltic-Album.json',inventario['Baltic-Album.json'])}
 for s in f['sitios']:
  k=s['ref']
  for foto in s['fotos']:
   path=k+'/'+(foto['ruta']if foto['tipo']!='juego'else'Juego/'+foto['foto'])
   z[path]=(original(k,foto),foto['sha256'])
 assert len(z)==1+sum(conteo.values())
 assert re.fullmatch('[a-z0-9-]+',hojas)
 pag=T/'visuales01'/hojas
 for x in ('juego','modelo','ref'):
  n='Baltic-'+x+'.jpg';copiar(n,pag/n)
 for k in REFS:
  for tipo in ['juego','modelo']:
   n=k+'-'+tipo+'.jpg';z['Resumen/'+n]=(pag/n,sha(pag/n))
 inventario['Baltic-Fotos.zip']=zip_unico(pub/'Baltic-Fotos.zip',z)
 met=dict(m,carpeta=str(pub),estado='Once piezas en el mundo de Localidades. Nueve edificios, una báscula y un colmenar.',probado_en_servidor=True,probado_en_cliente=True,
  prueba_vigente='Cuatro cámaras por sitio en DayZ. Medición geométrica de los pasos. Ver rodadura.json para el coche. Sin recorrido jugado completo de cada edificio ni malla nueva.',
  visitas_once=visitas,conteo=conteo,rodadura=test,verificacion_paso=ctr,superficie_vanilla=mat['porcentaje'],origen_visitas_nucleos=MP,archivo_fotos='Baltic-Fotos.zip',fotos=inventario['Baltic-Fotos.zip'],
  preparar_editable='preparar_modelo.py',archivo_modelos='Baltic-Modelos.zip',modelos=inventario['Baltic-Modelos.zip'],edicion=ed['sha'],archivo_edicion=ed['fichero'],
  edicion_bytes=ed['bytes'],edicion_anterior=ED,edicion_que_sustituye=ED,edicion_contrastes=ed['contrastados'],edicion_modelos=ed['modelos'],
  fuentes_blender_heredadas=M['fuentes_blender_heredadas'],archivos_fuente=inventario.copy())
 for k in ('visitas_nucleos','visitas_ciudades','origen_visitas_ciudades','visitas_barrios','origen_visitas_barrios','visitas_casas','origen_visitas_casas'):
  if k in M:met[k]=M[k]
 guardar0(MAN,serial(met))
 assert read(pub/MAN)==met and read(pub/'Baltic-Hitos.json')['mapa']==m['mapa']
 assert {x.name for x in pub.iterdir()}-{'SHA256SUMS.txt'}==set(inventario)
 sums=''.join(v+'  '+n+'\n' for n,v in sorted(inventario.items()))
 redactar(pub/'SHA256SUMS.txt',sums.encode())
 copia={n:dict(bytes=(pub/n).stat().st_size,sha256=hv)for n,hv in inventario.items()}
 guardar(E/('material-'+m['mapa'][:8]+'.json'),copia)
 for n in ['SHA256SUMS.txt','preparar_modelo.py',MAN,'Baltic-Atlas.html','Baltic-Album.html','Baltic-Album.json','Baltic-Cambios.html','LEEME.md','rodadura.json','contraste.json','superficies.json','Baltic-juego.jpg','Baltic-modelo.jpg','Baltic-ref.jpg']:
  poner(OUT/n,(pub/n).read_bytes())
 print('Comprobados',len(inventario),'ficheros,',conteo,'imágenes.',flush=True)
if __name__=='__main__':{'depositar':respaldar,'archivar':archivar}[sys.argv[1]](*sys.argv[2:])
