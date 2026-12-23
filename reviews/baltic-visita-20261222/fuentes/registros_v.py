"""Mantener sincronizados los modelos editables, el registro de objetos y el conjunto de paquetes."""
from lote_v import *
import copy
from edicion_k import zipadd,final as cerrar,comprobar_edicion
MODELOS='Baltic-Modelos.zip'
EDIT='Baltic-Edicion.zip'
MAN='Baltic-Visita.json'
HITOS='Baltic-Hitos.json'
def serial(x):
 return (json.dumps(x,default=conv,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def archivos(r,k):
 a=read(r/(k+'.json'));u=raiz(k)/'obra/Fuente'/pref(k)
 p3=pref(k)+'.p3d'
 assert sha(u/p3)==registro(k)['mlod'] and sha(r/'Addons'/a['n'])==a['pbo']
 piezas={}
 for p in sorted(u.rglob('*')):
  if not p.is_file():continue
  assert p.resolve()==p and not p.is_symlink()
  name=p.relative_to(u).as_posix()
  if name.lower() in a['recursos'] or name.lower() in ('config.cpp','model.cfg','$pboprefix$'):
   piezas[name]=p
 assert set(a['recursos'])-{'config.bin'}<={n.lower()for n in piezas} and 'config.cpp'in piezas
 if registro(k)['puertas']:assert 'model.cfg'in piezas
 return piezas
def modelos(r):
 pins={};p=r/MODELOS
 if not p.exists():
  with zipfile.ZipFile(p,'x',zipfile.ZIP_STORED)as z:
   for k in KS:
    pre=pref(k);a=read(r/(k+'.json'));mx=REG[k];raw=io.BytesIO()
    with zipfile.ZipFile(raw,'w')as individual:
     trazas={}
     for n,path in archivos(r,k).items():zipadd(individual,trazas,'Fuente/'+pre+'/'+n,path)
     zipadd(individual,trazas,'@'+pre+'/Addons/'+a['n'],r/'Addons'/a['n'],a['pbo'])
     zipadd(individual,trazas,'Ficha.md',('# '+mx['lugar']+' · '+mx['nombre']+'\n\nEdición de la visita de diciembre. Fuente contiene el modelo MLOD final, las configuraciones y los materiales propios. La carpeta @'+pre+' contiene el PBO de esta edición. El mapa ya incluye este PBO. Evita cargarlo por duplicado. Las referencias dz se resuelven desde DayZ.\n').encode())
     cerrar(individual,trazas)
    z.writestr(zipfile.ZipInfo(k+'/'+mx['archivo'],date_time=(2026,12,23,0,0,0)),raw.getvalue())
 with zipfile.ZipFile(p)as z:
  assert z.namelist()==[k+'/'+REG[k]['archivo']for k in KS]
  for k in KS:
   a=read(r/(k+'.json'));pre=pref(k);raw=z.read(k+'/'+REG[k]['archivo'])
   with zipfile.ZipFile(io.BytesIO(raw))as individual:
    tr=json.loads(individual.read('sha256.json'))
    assert list(tr)+['sha256.json']==individual.namelist()
    assert {q:code(individual.read(q))for q in tr}==tr
    assert tr['@'+pre+'/Addons/'+a['n']]==a['pbo']
    assert tr['Fuente/'+pre+'/'+pre+'.p3d']==registro(k)['mlod']
    for n,v in archivos(r,k).items():assert tr['Fuente/'+pre+'/'+n]==sha(v)
   pins[k]=code(raw)
 print('Archivos editables individuales',len(pins),sha(p),flush=True)
 return pins
def actualizar(r):
 cfg=read(r/'instalable.json');ctrl=read(r/'control.json')
 assert cfg['mundo']==ctrl['mundo'] and cfg['mapa']==ctrl['mapa']
 zips=modelos(r)
 inds=M['indices'];assert len(inds)==9
 original=read(B/'contenido.json');top=read(B/HITOS)
 informe=read(E/'bidones.json');mvs={x['id']:x for x in informe['medidas']if 'despues'in x}
 assert len(mvs)==58 and informe['entrada']==M['mundo'] and informe['salida']==cfg['mundo']
 control={};cantidad=Counter();cambios={};hecho=set();actuales={}
 for name,v in inds.items():
  p=B/name;assert p.name==name and sha(p)==v
  key=Path(name).stem.removeprefix('registro_')
  data=read(p)
  if key in ['cuatro','barrios','nucleos','once']:
   assert M[key]['sha']==top[key]['sha']==v
   for entry in data:
    oid=entry['id']
    if oid in mvs:
     a=mvs[oid];before=A(entry['matrix'],'f')
     assert oid not in cambios and entry['path']==informe['modelo']
     assert np.array_equal(before,A(a['antes'],'f')) and int(entry['indice'])==a['indice']
     after=A(a['despues'],'f');dy=float(after[10])-float(before[10])
     assert dy>0 and np.array_equal(np.flatnonzero(before!=after),[10])
     entry['matrix']=a['despues']
     if key=='cuatro':
      assert abs(entry['origen'][1]-before[10])<1e-4
      entry['local'][2]+=dy;entry['origen'][1]+=dy
     if key=='nucleos':
      assert abs(entry['y']-before[10])<1e-4
      entry['y']+=dy
     cambios[oid]=after.tolist();cantidad[key]+=1
    if key=='once':
     k=entry['ref'];assert entry==REG[k]and k not in hecho
     a=read(r/(k+'.json'));b=ctrl['modelos'][k]
     assert original[entry['path']]==entry['sha'] and b['modelo']==a['modelo']
     entry.update(sha=a['modelo'],pbo=a['pbo'],zip=zips[k],zip_original=entry['zip'],encaje=b['corredor'])
     hecho.add(k)
    if entry['path']==PR+'/'+GATE:
     assert entry['sha']==original[entry['path']]and oid==19402859 and key=='cuatro'
     entry['sha']=porton()['modelo'];hecho.add('Narva')
   h=sha(save(r/name,data))
   control[key]=dict(M[key],sha=h);top[key]['sha']=h
  else:
   h=sha(output(r/name,p.read_bytes()));assert h==v
  actuales[name]=h
 assert set(cambios)==set(mvs) and cantidad==dict(cuatro=6,barrios=29,nucleos=23)
 assert hecho==set(KS+['Narva'])
 estado='Revisión presencial pendiente desde Tosno. Puertas dobles y acabados en once lugares y portón de Narva.'
 top.update(mapa=cfg['mapa'],mundo=cfg['mundo'],estado=estado,actualiza=MP,padre=MP)
 save(r/HITOS,top)
 b=copy.deepcopy(M['terreno'])
 b.update(base=M['mundo'],wrp=cfg['mundo'],altas=0,movidos=len(cambios),clases_nuevas=0,teselas=sorted({e['tesela'] for k in ('cuatro','barrios','nucleos')for e in read(r/M[k]['registro']) if e['id']in cambios}),simbolos=dict(antes=b['simbolos']['despues'],despues=b['simbolos']['despues'],nuevos=[],reubicados=0))
 b.pop('banderas',None)
 b.update(nodos=0,xyz=0,variacion='Solo la componente de altura de los 58 bidones en tierra.',origen_huellas_estaticas=MP)
 save(r/'wrp.json',b)
 hist={k:copy.deepcopy(M[k])for k in list(M)[:list(M).index('carpeta')]}
 hist.update(cfg)
 hist.update(control)
 hist.update(terreno=b,altas=0,movidos=58,indices=actuales,actualiza=MP,padre=MP,estado=estado,paquete_origen=M['fichero'],malla_sin_regenerar=True,malla_corresponde_a_este_mundo=False,probado_en_servidor=False,probado_en_cliente=False,prueba_vigente=False,archivo_modelos=MODELOS,modelos=sha(r/MODELOS),archivo_edicion=EDIT,edicion_anterior=M['edicion'],edicion_que_sustituye=M['edicion'],hitos=sha(r/HITOS),revision=ctrl['resumen'],cambios_de_altura=cantidad,origen_de_los_sectores_previos=MP)
 save(r/'proyecto.json',hist)
 print('Índices',cantidad,'con malla previa',hist['malla'][:12],flush=True)
 return hist
if __name__=='__main__':actualizar(caja(sys.argv[1]))
