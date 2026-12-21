"""Edición acumulada de las localidades y destinos exteriores. Las rutas oficiales se resuelven desde la instalación local."""
from paquete_n import *
from edicion_k import EDIT,huella,comprobar_edicion,zipadd,final,Flujo
def identidad():
 p=ANT/EDIT
 assert EDIT==M['archivo_edicion']and p.stat().st_size==M['edicion_bytes']and huella(p)==M['edicion']
 with zipfile.ZipFile(p)as z:
  index=json.loads(z.read('sha256.json'));doc=z.read('fuente.json');h=json.loads(doc)
  assert len(index)==7463 and list(index)+['sha256.json']==z.namelist()
  assert code(doc)==index['fuente.json']and h['entrega']==MP and h['terreno_final']==WP
  assert h['registro_actual']=='ciudades/Baltic-Hitos.json'
  assert index[h['wrp_actual']]==WP and index[h['config_actual']]==M['plantillas']and index['ciudades/config/config.bin']==M['config']
  return p,h,index,doc
def preparar(caja,nativo,prueba=False):
 r=T/caja;sect=T/nativo
 m=read(r/MAN);wr=read(sect/'wrp.json')
 pub=read(r/'Baltic-Hitos.json')
 assert m['zip_releido']and m['padre']==MP and m['malla_sin_regenerar'] and m['mundo']==pub['mundo']==wr['wrp']and m['mapa']==pub['mapa']
 assert len(pub['integrados'])==12 and m['malla']==M['malla']
 p,h,hist,doc=identidad()
 nuevo={}
 def anotar(n,u,pin=None):
  assert n not in nuevo and '..'not in n and not n.startswith('/') and ':'not in n
  v=code(u)if isinstance(u,bytes)else huella(u)
  assert not pin or pin==v,(n,pin,v)
  nuevo[n]=u,v
 def an(x,u,pin=None):anotar('nucleos/'+x,u,pin)
 for name in ['Baltic-Hitos.json',*m['indices']]:an(name,r/name,m['indices'].get(name))
 for name in ['accesos.json','camaras.json','solares.json','urbanizacion.json','red-peatonal.json','equipos.json','pasos-exteriores.json']:an(name,sect/name)
 for name in ['wrp.json','registro.json','ajustes.json','seleccion.json']:an('sector/'+name,sect/name)
 an('mundo/'+WRP,sect/'final'/WRP,wr['wrp'])
 an('config/config.cpp',CFG/'config.cpp',m['plantillas'])
 an('config/config.bin',CFG/'config.bin',m['config'])
 esc=read(sect/'seleccion.json')
 pl=esc.get('placa')
 if pl:
  assert pl==m['nucleos']['placa']and esc['ribera']==m['nucleos']['ribera']
  a=T/pl['carpeta'];n=pl['modelo']
  anotar('mlod/'+n,a/'project'/n,pl['source'])
  anotar('odol/'+n,a/'native/output'/Path(n).name,pl['compiled'])
  an('sector/placa.json',a/'placa.json')
  an('sector/rio.json',sect/'rio.json')
  an('sector/agua-y-pasos.json',sect/'agua-y-pasos.json')
  an('sector/conservacion.json',T/esc['obra']/'conservacion.json')
  an('sector/ORÉDEZH.md',REV/'ORÉDEZH.md')
  # Se conserva el modelo propio anterior junto con su huella para una comparación local del cauce.
  b=contenido(pl['archivo'],Path(n).name)
  anotar('control/'+MP[:8]+'/odol/'+n,b,pl['anterior'])
  from margenes_n import CAJA2,MODELO2,MODELO3
  reg=read(sect/'orden.json')
  assert reg['mundo']==wr['wrp']==read(sect/'exterior.json')['mundo']
  an('datos/orden-siverski.bin',T/'datos/orden-siverski.bin',reg['orden'])
  an('datos/ajustes-siverski.json',T/'datos/ajustes-siverski.json',reg['ajustes'])
  an('sector/exterior.json',sect/'exterior.json')
  an('sector/orden.json',sect/'orden.json')
  if (sect/'relectura.json').is_file():
   rev=read(sect/'relectura.json')
   assert rev['mundo']==wr['wrp']and rev['testigos']==esc['testigos']
   assert rev['registro']==sha(sect/'registro.json')and rev['ajustes']==sha(sect/'ajustes.json')
   assert set(rev['controles'])=={n+'.json'for n in ('accesos','solares','equipos','red-peatonal','continuidad','pasos-exteriores','camaras','urbanizacion')}
   assert all(sha(sect/f)==v for f,v in rev['controles'].items())
   an('sector/relectura.json',sect/'relectura.json')
  h3=pl['margen'];n3=h3['modelo']
  assert n3==MODELO3 and h3['fuente_anterior']==pl['huerta']['fuente_anterior']
  anotar('mlod/'+n3,a/'project'/n3,h3['source'])
  anotar('odol/'+n3,a/'native/output'/Path(n3).name,h3['compiled'])
  anotar('control/'+MP[:8]+'/odol/'+n3,contenido(pl['archivo'],Path(n3).name),h3['anterior'])
  h2=pl['huerta'];n2=h2['modelo']
  assert n2==MODELO2 and huella(CAJA2)==h2['fuente_anterior']
  anotar('mlod/'+n2,a/'project'/n2,h2['source'])
  anotar('odol/'+n2,a/'native/output'/Path(n2).name,h2['compiled'])
  anotar('control/'+MP[:8]+'/odol/'+n2,contenido(pl['archivo'],Path(n2).name),h2['anterior'])
  with zipfile.ZipFile(CAJA2)as base2:
   anotar('control/Riberas51-V/mlod/'+n3,base2.read('mlod/'+n3),h3['mlod_anterior'])
   anotar('control/Riberas51-V/mlod/'+n2,base2.read('mlod/'+n2),h2['mlod_anterior'])
 an('EDICION.md',REV/'EDICION.md')
 an('sector/capas.json',r/'capas.json',m['hierba']['capas'])
 for pieza in ('portales','objetos','nombres','regional','postes02'):an('datos/'+pieza+'.json',T/('datos/'+pieza+'.json'))
 an('continuidad.json',sect/'continuidad.json')
 an('datos/obra.json',T/read(sect/'seleccion.json')['obra']/'obra.json')
 for f in sorted(x+'_n.py'for x in 'entrada base regional puestos area lectura trama barrios parcelas soleras frentes jardines ambiente enseres mesas patios parques ronda atraque destinos apoyo obra control continuidad red vistas sector union contraste fusion tierra paquete edicion encargos pasos cauce placa lecho huerta margenes ribera lindes curso orillas laminas orilla exterior relieve visor'.split()):
  an('fuentes/'+f,F/f)
 for z in (read(sect/'seleccion.json')['testigo'],nativo):
  for modo in ['testigo','intervencion']:
   radio=read(T/z/'seleccion.json')['radio']
   t=esc.get('testigos',{}).get(str(radio),z)if modo=='testigo'else z
   path=T/t/modo
   for n in ['entrada.json','sector.json','recibo.json',WRP,'nativo/output/'+WRP]:
    an('controles/'+z+'/'+modo+'/'+n,path/n)
 capas=read(r/'capas.json')['capas']
 assert len(capas)==m['hierba']['archivos']
 directorio='suelo/'+WORLD+'/'
 anteriores={}
 for n,k in capas.items():
  aq=directorio+n
  assert aq in hist and hist[aq]==k['antes']and not k['exterior']
  anotar(aq,T/m['hierba']['fase']/'capas'/n,k['despues'])
  anteriores[aq]=k['antes']
 assert hist.keys()&nuevo.keys()==anteriores.keys()
 respaldo='control/'+MP[:8]+'/'
 anotar(respaldo+'fuente.json',doc,hist['fuente.json'])
 meta=dict(h,padre=MP,mundo_padre=WP,actualiza=MP,edicion_que_sustituye=M['edicion'],entrega=m['mapa'],terreno_final=m['mundo'],edicion_anterior=M['edicion'],registro_actual='nucleos/Baltic-Hitos.json',proximo='nucleos/Baltic-Hitos.json',wrp_actual='nucleos/mundo/'+WRP,config_actual='nucleos/config/config.cpp',config_bin_actual='nucleos/config/config.bin',recorridos='nucleos/accesos.json',auditoria_sector='nucleos/sector/wrp.json',seleccion='nucleos/sector/seleccion.json',colocaciones='nucleos/'+ADJ,capas_actuales='nucleos/sector/capas.json',suelo_actual=directorio,red_peatonal='nucleos/red-peatonal.json',solares_nuevos='nucleos/solares.json',equipos_nuevos='nucleos/equipos.json',nota='Leer nucleos/EDICION.md. 26 centros, 14 aldeas y 21 destinos. Nueve solares y dos piezas menores más las tres reservas de Ciudades. Se conservan las capas anteriores. Malla heredada. San Petersburgo y el metro quedan para el final.')
 if pl:
  meta.update(agua_local='nucleos/sector/placa.json',curso='nucleos/sector/rio.json',agua_y_pasos='nucleos/sector/agua-y-pasos.json')
 anotar('fuente.json',(json.dumps(meta,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode())
 idx={(respaldo+n if n in anteriores else n):v for n,v in hist.items()if n!='fuente.json'}|{name:pair[1] for name,pair in nuevo.items()}
 assert len(idx)==len(hist)+len(nuevo)-1==len({n.casefold() for n in idx})
 for x in ('registro_actual','proximo','config_actual','wrp_actual','recorridos','auditoria_sector','seleccion','colocaciones','capas_actuales'):assert meta[x]in idx
 assert not any(n.lower().startswith(('mlod/dz/','odol/dz/','nucleos/dz/'))for n in nuevo)
 assert idx[meta['config_actual']]==m['plantillas']and idx[meta['config_bin_actual']]==m['config']
 mapa=read(r/'contenido.json')
 odol={k[5:]for k in idx if k.startswith('odol/')}
 mlod={k[5:]for k in idx if k.startswith('mlod/')}
 assert odol==mlod and len(odol)==M['edicion_modelos']+3*int(bool(pl))
 assert all(o['path']in odol or o['path'].startswith('dz/')for o in read(r/ADJ))
 pares={k.split('/',1)[1].lower():v for k,v in idx.items()if k.startswith(('odol/',directorio,'material/'))and not k.startswith('material/fuentes/')}
 assert len(pares)==M['edicion_contrastes']+3*int(bool(pl))
 pares[WORLD+'/'+WRP]=idx[meta['wrp_actual']]
 pares[WORLD+'/config.bin']=idx[meta['config_bin_actual']]
 pares[WORLD+'/'+q.NM]=M['malla']
 for n,v in pares.items():assert mapa[n]==v,n
 rec=dict(modelos=len(odol),recursos=len(idx),contrastados=len(pares)-3,mundo_y_config_y_malla=3,componentes=len(mapa),hitos=sha(r/'Baltic-Hitos.json'))
 print('Contraste',rec,flush=True)
 if prueba:return
 out=r/EDIT
 if not out.exists():
  with p.open('rb',buffering=8*1024**2)as base,zipfile.ZipFile(base)as old,out.open('xb',buffering=8*1024**2)as dst,zipfile.ZipFile(Flujo(dst),'w',allowZip64=True)as z:
   ahora={}
   for j,(k,pin) in enumerate(hist.items()):
    if k=='fuente.json':continue
    n=respaldo+k if k in nuevo else k
    assert pin==idx[n]
    zipadd(z,ahora,n,old.read(k),pin)
    if j%1024==0:print('Edición',j,flush=True)
   for n,(b,pin) in nuevo.items():zipadd(z,ahora,n,b,pin)
   assert ahora==idx
   final(z,ahora)
 assert comprobar_edicion(out)==idx
 with zipfile.ZipFile(out)as z:
  h=json.loads(z.read('fuente.json'))
  assert h==meta and json.loads(z.read(h['registro_actual']))==pub
 rec.update(mapa=m['mapa'],mundo=m['mundo'],anterior=M['edicion'],fichero=EDIT,sha=huella(out),bytes=out.stat().st_size)
 save(r/'edicion.json',rec)
 print('Edición leída',rec['sha'],rec['bytes'])
if __name__=='__main__':preparar(sys.argv[1],sys.argv[2],len(sys.argv)>3)
