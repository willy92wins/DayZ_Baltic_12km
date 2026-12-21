"""Publicación de la entrega privada tras cotejar los archivos y la visita del cliente."""
from paquete_z import *
from banco_cobertura_z import contrato,AJUSTES,FOTOS
from edicion_k import huella
from shutil import copyfileobj
def mismo(p,q,s):
 assert p.is_file()and p.resolve()==p and q.resolve()==q and p!=q
 n=p.stat().st_size
 if not q.exists():
  with p.open('rb',buffering=8*1024**2)as f,q.open('xb',buffering=8*1024**2)as g:
   copyfileobj(f,g,8*1024**2)
   g.flush();os.fsync(g.fileno())
 assert q.stat().st_size==n and huella(q)==s,(q,n)
 print(q.name,n,s[:12],flush=True)
def datos(caja):
 r=T/caja;m=read(r/MAN);ed=read(r/'edicion.json')
 assert m['padre']==MP and m['malla']==M['malla']and m['malla_sin_regenerar'] and m['zip_releido']
 assert ed['anterior']==M['edicion']and ed['modelos']==M['edicion_modelos'] and ed['contrastados']==M['edicion_contrastes']
 assert m['mapa']==ed['mapa'] and m['mundo']==ed['mundo']
 assert re.fullmatch('[a-f0-9]{64}',m['mapa']) and r.parent==T
 public=PUB/m['mapa'][:8]
 assert public.resolve()==public and public.parent==PUB and re.fullmatch('[a-f0-9]{8}',public.name)
 public.mkdir(parents=True,exist_ok=True)
 return r,m,ed,public
def depositar(caja):
 r,m,ed,public=datos(caja)
 extras=M['fuentes_blender_heredadas']
 assert len(extras['archivos'])==14 and Path(extras['carpeta'])==PUB0/'fec5cb9a'
 for n,h in extras['archivos'].items():
  assert Path(n).name==n and n.endswith('.blend')and huella(Path(extras['carpeta'])/n)==h
 print('Fuentes de Blender',len(extras['archivos']),flush=True)
 for name,h in [(m['fichero'],m['mapa']),(ed['fichero'],ed['sha'])]:
  assert Path(name).name==name and name in (NOMBRE+'.zip','Baltic-Edicion.zip')
  mismo(r/name,public/name,h)
 save(E/('deposito-'+m['mapa'][:8]+'.json'),dict(mapa=m['mapa'],edicion=ed['sha'],carpeta=str(public),extras=len(extras['archivos'])))
def guardar(caja):
 r,m,ed,public=datos(caja)
 info=read(E/'estado-01.json');fotos=read(OUT/'Fotografias.json')
 assert info['mapa']==fotos['mapa']==m['mapa']and info['mundo']==fotos['mundo']==m['mundo']
 assert info['entradas_conservadas']+1+m['hierba']['archivos']==info['entradas']==20535
 fotos2=read(E/'estado-02.json')
 assert fotos2['mapa']==m['mapa']and fotos2['galeria']==sha(r/'Baltic-Fotos.zip') and fotos2['vistas_nuevas']==len(AJUSTES) and fotos2['primera_visita']==21-len(AJUSTES)
 pruebas=fotos['pruebas'];por=set();nuevas=set()
 for p in pruebas:
  v=p['visita'];x=read(E/v/'prueba.json')
  mk=contrato(v,m)
  assert x['mapa']==mk['mapa']==p['mapa'] and x['mundo']==mk['mundo']==p['mundo']and x['addons']==mk['archivos']
  if mk['mapa']==m['mapa']:nuevas.update(p['imagenes'])
  assert x['estado']=='none'and x['liberado']and x['cierre']['run_retired']and not x['propio_activo']
  assert x['servidor']['complete']and not x['servidor']['script_errors']
  assert p['acta']==sha(E/v/'prueba.json')and p['carga']==sha(E/v/'carga.json')
  assert p['imagenes']=={k:u['sha256']for k,u in x['imagenes'].items()}
  por.update(p['imagenes'])
 assert por==set(fotos['fotos'])==FOTOS and nuevas==set(AJUSTES)
 for k,o in fotos['fotos'].items():
  assert o['actual']==(k in nuevas)and o['actual']==(o['mapa']==m['mapa'])
  assert any(v['visita']==o['visita']and v['imagenes'].get(k)==o['sha256']and v['mapa']==o['mapa']for v in pruebas)
 assert info['edificios']==61 and info['portales']==122 and info['reservas']==3 and info['anteriores']==171
 deposito=read(E/('deposito-'+m['mapa'][:8]+'.json'))
 assert deposito==dict(mapa=m['mapa'],edicion=ed['sha'],carpeta=str(public),extras=14)
 huellas={m['fichero']:m['mapa'],ed['fichero']:ed['sha']}
 def llevar(n,pin):
  assert '/'not in n and '\\' not in n and n not in huellas
  mismo(r/n,public/n,pin);huellas[n]=pin
 def escribir(n,d):
  assert Path(n).name==n and n not in huellas
  outdata(public/n,d);huellas[n]=code(d)
 llevar('Baltic-Fotos.zip',huella(r/'Baltic-Fotos.zip'))
 llevar('Baltic-Hitos.json',ed['hitos'])
 for n,pin in m['indices'].items():llevar(n,pin)
 for n,pin in [('capas.json',m['hierba']['capas']),('contenido.json',sha(r/'contenido.json'))]:llevar(n,pin)
 for n,p in [('muestra-puertas.json',E/'muestra-puertas.json'),('EDICION.md',REV/'EDICION.md'),('PLAN.md',REV/'PLAN.md'),('red-peatonal.json',E/'red-peatonal.json'),('LEEME.md',REV/'README.md'),('accesos.json',E/'accesos.json'),('estado-01.json',E/'estado-01.json'),('estado-02.json',E/'estado-02.json'),('Fotografias.json',OUT/'Fotografias.json'),('Encargos-Baltic.zip',OUT/'Encargos-Baltic.zip'),('solares.json',E/'solares.json'),('urbanizacion.json',E/'urbanizacion.json'),('continuidad.json',E/'continuidad.json')]:
  escribir(n,p.read_bytes())
 met=dict(m,carpeta=str(public),estado='Gátchina, Luga y Nóvgorod con solares reservados',probado_en_servidor=True,probado_en_cliente=True,prueba_vigente='16 vistas de esta versión y 5 de la primera visita en encuadres sin retoques. Accesos medidos en los modelos del WRP. Muestra de puertas en servidor con resultado separado. No se probó cada puerta, la conducción, la economía ni la IA. Malla heredada.',visitas_ciudades=pruebas,visitas_barrios=M['visitas_barrios'],origen_visitas_barrios=MP,visitas_casas=M.get('visitas_casas',[]),origen_visitas_casas=M.get('origen_visitas_casas',M['padre']),archivo_fotos='Baltic-Fotos.zip',fotos=huellas['Baltic-Fotos.zip'],edicion=ed['sha'],archivo_edicion=ed['fichero'],edicion_bytes=ed['bytes'],edicion_anterior=ed['anterior'],edicion_que_sustituye=ed['anterior'],edicion_contrastes=ed['contrastados'],edicion_modelos=ed['modelos'],fuentes_blender_heredadas=M['fuentes_blender_heredadas'],prueba_accesos=info,prueba_vistas=fotos2,archivos_fuente=huellas.copy())
 huellas[MAN]=sha(save(public/MAN,met))
 assert read(public/MAN)==met and read(public/'Baltic-Hitos.json')['mapa']==m['mapa']
 txt=''.join(v+'  '+n+'\n' for n,v in sorted(huellas.items()))
 assert set(f.name for f in public.iterdir())-{'SHA256SUMS.txt'}==set(huellas)
 outdata(public/'SHA256SUMS.txt',txt.encode())
 copia={n:dict(bytes=(public/n).stat().st_size,sha256=hv)for n,hv in huellas.items()}
 save(E/('material-'+m['mapa'][:8]+'.json'),copia)
 for n in ('SHA256SUMS.txt',MAN,'LEEME.md','PLAN.md','EDICION.md'):outdata(OUT/n,(public/n).read_bytes())
 print(public,sha(public/MAN),flush=True)
if __name__=='__main__':{'depositar':depositar,'guardar':guardar}[sys.argv[1]](sys.argv[2])
