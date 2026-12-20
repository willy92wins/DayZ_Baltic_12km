"""Publicación de la entrega privada tras cotejar los archivos y la visita del cliente."""
from paquete16 import *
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
def guardar(caja,nativo,*visitas):
 r=T/caja;m=read(r/MAN)
 ant=read(ANT/'Baltic-Frontera.json')
 ed=read(r/'edicion.json')
 assert m['padre']==MP and m['malla']==M['malla']and m['malla_sin_regenerar'] and m['zip_releido']
 info=read(E/'estado-01.json');fotos=read(OUT/'Fotografias.json')
 assert m['mapa']==ed['mapa']==info['mapa']==fotos['mapa'] and m['mundo']==ed['mundo']==info['mundo']==fotos['mundo']
 assert info['entradas_conservadas']+79==info['entradas']
 fotos2=read(E/'estado-02.json')
 assert fotos2['mapa']==m['mapa']and fotos2['galeria']==sha(r/'Baltic-Fotos.zip') and fotos2['vistas_nuevas']==25
 pruebas=[]
 fotos_ok=set()
 for v in visitas:
  visita=read(E/v/'prueba.json');carga=read(E/v/'carga.json')
  assert visita['mapa']==m['mapa'] and visita['mundo']==m['mundo']and visita['addons']==m['archivos']
  assert visita['estado']=='none' and visita['liberado']and visita['cierre']['run_retired']and not visita['propio_activo']
  assert visita['servidor']['complete']and not visita['servidor']['script_errors']
  pruebas.append(dict(visita=v,acta=sha(E/v/'prueba.json'),imagenes={n:o['sha256']for n,o in visita['imagenes'].items()},omitidas=visita['prueba']['sin_foto'],carga=sha(E/v/'carga.json'),cerrado=True))
  fotos_ok.update(visita['imagenes'])
 assert fotos_ok=={'V'+str(k)for k in range(28,53)}
 public=PUB/'Entornos'/m['mapa'][:8]
 assert public.resolve()==public and public.parent==PUB/'Entornos'and re.fullmatch('[a-f0-9]{8}',public.name)
 public.mkdir(parents=True,exist_ok=True)
 huellas={}
 def llevar(n,pin):
  assert '/'not in n and '\\' not in n and n not in huellas
  mismo(r/n,public/n,pin);huellas[n]=pin
 def escribir(n,d):
  assert Path(n).name==n and n not in huellas
  outdata(public/n,d);huellas[n]=code(d)
 assert ed['anterior']==M['edicion']and ed['modelos']==M['edicion_modelos']+16
 llevar(m['fichero'],m['mapa'])
 llevar(ed['fichero'],ed['sha'])
 llevar('Baltic-Fotos.zip',huella(r/'Baltic-Fotos.zip'))
 llevar('Baltic-Hitos.json',ed['hitos'])
 for n,pin in m['indices'].items():llevar(n,pin)
 for n,pin in [('capas.json',m['hierba']['capas']),('contenido.json',sha(r/'contenido.json'))]:llevar(n,pin)
 for n,p in [('Sakhal.md',OUT/'Sakhal.md'),('EDICION.md',REV/'EDICION.md'),('LEEME.md',REV/'README.md'),('accesos.json',E/'accesos.json'),('estado-01.json',E/'estado-01.json'),('estado-02.json',E/'estado-02.json'),('Fotografias.json',OUT/'Fotografias.json')]:
  escribir(n,p.read_bytes())
 extras={};f=ANT/'SHA256SUMS.txt'
 for raw in f.read_text('utf-8-sig').splitlines():
  if not raw.endswith('.blend'):continue
  hv,n=raw.split(None,1);n=n.strip().lstrip('*')
  assert re.fullmatch(r'[A-Za-z0-9_\-]+[.]blend',n)and re.fullmatch('[0-9a-f]{64}',hv)
  assert (ANT/n).is_file()
  extras[n]=hv
 assert len(extras)==14
 met=dict(m,carpeta=str(public),estado='Dieciséis oficios con entornos y accesos',probado_en_servidor=True,probado_en_cliente=True,prueba_vigente='Visita fotográfica, sin conducción, recorrido físico ni certificación de IA.',visitas_entornos=pruebas,comparativa='Baltic-Fotos.zip',archivo_fotos='Baltic-Fotos.zip',fotos=huellas['Baltic-Fotos.zip'],edicion=ed['sha'],archivo_edicion=ed['fichero'],edicion_bytes=ed['bytes'],edicion_anterior=ed['anterior'],edicion_que_sustituye=ed['anterior'],edicion_contrastes=ed['contrastados'],edicion_modelos=ed['modelos'],fuentes_blender_heredadas=dict(carpeta=str(ANT),archivos=extras),prueba_accesos=info,prueba_vistas=fotos2,archivos_fuente=huellas.copy())
 huellas[MAN]=sha(save(public/MAN,met))
 assert read(public/MAN)==met and read(public/'Baltic-Hitos.json')['mapa']==m['mapa']
 txt=''.join(v+'  '+n+'\n' for n,v in sorted(huellas.items()))
 assert set(f.name for f in public.iterdir())-{'SHA256SUMS.txt'}==set(huellas)
 outdata(public/'SHA256SUMS.txt',txt.encode())
 copia={n:dict(bytes=(public/n).stat().st_size,sha256=hv)for n,hv in huellas.items()}
 save(E/('material-'+m['mapa'][:8]+'.json'),copia)
 for n in ('SHA256SUMS.txt',MAN,'LEEME.md'):outdata(OUT/n,(public/n).read_bytes())
 print(public,sha(public/MAN),flush=True)
if __name__=='__main__':guardar(*sys.argv[1:])
