from entrega import *
def preparar_fuentes(root):
 q=read(root/(folio+'.json'));a=root/('Margenes-'+root.name+'.zip')
 assert sha(root/q['fichero'])==q['mapa'] and sha(archive)==A['edicion']
 originales=copy.deepcopy(cat['modelos'])
 textos=copy.deepcopy(cat['materiales'])
 reemplazos={}
 entradas=cambios(root/'v3')
 for ruta,src in entradas.items():
  if not ruta.endswith('.paa'):continue
  name='paa/'+ruta[len(world)+1:]
  reemplazos[name]=src
  textos[name]=dict(ruta=ruta,sha256=sha(src))
 for id0,r in q['modelos_leidos'].items():
  name=r['modelo'];o=originales[id0]
  assert name==o['modelo'] and r['antes']==o['despues'] and r['original']==o['fuente']
  src=root/'project/tramos'/Path(name).name
  odol=root/'native/output'/src.name
  assert sha(odol)==r['despues'] and sha(src)==r['mlod']
  reemplazos.update({'mlod/'+name:src,'odol/'+name:odol})
  originales[id0]=dict(modelo=name,id=int(id0),antes=o['despues'],despues=r['despues'],fuente=r['mlod'],previo=name,serie='margenes-'+root.name)
 with zipfile.ZipFile(archive)as z:
  index=json.loads(z.read('sha256.json'));ids0=sorted(set(index)|set(reemplazos))
  assert len(index)==2*len(cat['modelos'])+len(cat['materiales']) and len(ids0)==len(originales)*2+len(textos)
  assert all(index[f]==obj['sha256']for f,obj in cat['materiales'].items())
  for r in cat['modelos'].values():assert index['odol/'+r['modelo']]==r['despues'] and index['mlod/'+r['modelo']]==r['fuente']
  esperados={k:sha(reemplazos[k])if k in reemplazos else index[k]for k in ids0}
  if not a.exists():
   espacio(242<<20)
   with zipfile.ZipFile(a,'x')as zz:
    for name in ids0:
     with (reemplazos[name].open('rb')if name in reemplazos else z.open(name))as fuente,zz.open(archivo(name),'w')as dst:
      shutil.copyfileobj(fuente,dst,4<<20)
    zz.writestr(archivo('sha256.json'),enc(esperados))
 with zipfile.ZipFile(a)as zz:
  assert zz.namelist()==ids0+['sha256.json'] and json.loads(zz.read('sha256.json'))==esperados
  for name in ids0:
   with zz.open(name)as f:assert hashlib.file_digest(f,'sha256').hexdigest()==esperados[name],name
 assert all(esperados[k]==r['sha256']for k,r in textos.items())
 assert all(esperados['odol/'+v['modelo']]==v['despues']and esperados['mlod/'+v['modelo']]==v['fuente']for v in originales.values())
 p={ns:v for ns,v in tables().items()}
 enlaces={v['namespace']+'/'+n:h for v in q['pbo'].values()for n,h in v['modelos'].items()}
 assert all(enlaces[v['ruta']]==v['sha256']for n,v in textos.items()if n in reemplazos)
 assert all(enlaces[v['modelo']]==v['despues']for v in q['modelos_leidos'].values())
 assert len(enlaces)==len(q['modelos_leidos'])+len(entradas)and enlaces[world+'/baltic_trial.wrp']==q['mundo']
 meta=dict(sha256=sha(a),mapa=q['mapa'],base=A['mapa'],archivo_anterior=A['edicion'],modelos=originales,materiales=textos,control=f'{len(ids0)} entradas cotejadas con sus fuentes y releídas en el ZIP.',ajustes_wrp=q['terreno']['asiento'])
 save(a.with_suffix('.json'),meta)
 print(a.name,meta['sha256'],len(originales),len(textos),len(ids0),a.stat().st_size)
if __name__=='__main__':preparar_fuentes(D/sys.argv[1])
