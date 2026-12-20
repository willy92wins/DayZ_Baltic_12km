"""Edición acumulada de Baltic. Los catálogos DZ se resuelven desde la instalación local."""
from empaquetar import tabla,detalle,PBO,NAV,MAP
from lectura import *
from calzada import CARPETA
from nativo import PINBIN
from detalles import DATOS
def tar(n,data,zipfileobj,plano=False):
 it=zipfile.ZipInfo(n,(2026,12,18,0,0,0))
 it.compress_type=zipfile.ZIP_STORED if plano else zipfile.ZIP_DEFLATED
 zipfileobj.writestr(it,data,compresslevel=None if plano else 4)
def paquete_datos(**datos):
 ar=io.BytesIO();np.savez_compressed(ar,**datos);return ar.getvalue()
def huellas(root,meta):
 h,g=firme()
 world=meta['terreno'];reg=read(root/'registro.json')
 vv.LARGE_MODEL_INVENTORIES.setdefault(world['catalogo'],world['inventario'])
 a=Mundo(WRP,True)
 b=Mundo(root/'final/baltic_trial.wrp')
 assert code(b.buf)==meta['mundo']==world['wrp']and a.carretera==b.carretera
 assert code(h.tobytes())==world['alturas']and np.array_equal(h,b.h)
 rows=np.flatnonzero(h.ravel()!=a.h.ravel())
 assert len(rows)==world['nodos']
 altura=paquete_datos(idx=rows.astype('u4'),antes=a.h.ravel()[rows],despues=b.h.ravel()[rows])
 plantas=np.flatnonzero(np.isin(a.obj['model'],np.array(list(flora()))))
 assert len(plantas)==BASE['terreno']['vegetacion']
 ids_a=np.argsort(a.obj['ids']);ids_b=np.argsort(b.obj['ids'])
 coincide=ids_b[:len(ids_a)]
 assert np.array_equal(a.obj['ids'][ids_a],b.obj['ids'][coincide])and b.n[:len(a.n)]==a.n
 esdist=a.obj[ids_a]!=b.obj[coincide]
 ind=ids_a[esdist];actual=coincide[esdist]
 perm=np.argsort(ind);ind=ind[perm];actual=actual[perm]
 item=a.obj[ind];otro=b.obj[actual]
 p=np.searchsorted(plantas,ind)
 assert np.array_equal(plantas[p],ind)and len(p)==world['xyz']
 assert np.array_equal(item['matrix'][:,:9],otro['matrix'][:,:9])and np.array_equal(item['model'],otro['model'])
 m0=item['matrix'][:,9:];m1=otro['matrix'][:,9:]
 traslado=np.any(m0[:,::2]!=m1[:,::2],axis=1)
 assert int(traslado.sum())==world['movidos']
 veg=paquete_datos(ix=ind.astype('i4'),planta=p,antes=m0,nuevo=m1,traslado=traslado,tipo=item['model'],ids=item['ids'])
 cab=Counter(flora()[int(j)]['tipo']for j in item['model'][traslado])
 leyenda=dict(archivo=code(veg),total=world['vegetacion'],base=BASE['terreno']['vegetacion'],plantados=sum(q['uso']=='verde'for q in reg.values()),traslados=int(traslado.sum()),por_tipo=cab,solo_cota=len(p)-int(traslado.sum()),fila_relativa_a=PINW)
 raiz=pies(item);nueva=pies(otro)
 lista=[dict(ix=int(ind[i]),id=int(item['ids'][i]),anterior=raiz[i],pos=xz(nueva[i]),cambio=True,tipo=flora()[item['model'][i]]['tipo'],causas=['poblamiento'])for i in np.flatnonzero(traslado)]
 assert len(reg)==len(b.obj)-len(a.obj)==world['altas']
 for q,fila in zip(sorted(reg.values(),key=lambda d:d['id']),b.obj[ids_b[len(ids_a):]],strict=True):
  assert q['id']==fila['ids']and q['path']==b.n[fila['model']]and np.array_equal(fila['matrix'],q['matrix'])
 return {'alturas.npz':altura,'vegetacion.npz':veg,'reubicadas_validas.json':enc(lista),'arbolado.json':enc(leyenda),'wrp.json':enc(world)}
def ver_cambios(src,ed,base,mundo,reg):
 # Leer los cambios sobre la versión anterior y comparar el resultado con el WRP compilado.
 with np.load(io.BytesIO(ed.read('terreno/alturas.npz')))as z:
  h=base.h.copy()
  assert np.array_equal(h.ravel()[z['idx']],z['antes'])
  h.ravel()[z['idx']]=z['despues']
  assert np.array_equal(h,mundo.h)
 copy=base.obj.copy()
 with np.load(io.BytesIO(ed.read('terreno/vegetacion.npz')))as z:
  assert np.array_equal(copy['matrix'][z['ix'],9:],z['antes'])and np.array_equal(copy['ids'][z['ix']],z['ids'])
  copy['matrix'][z['ix'],9:]=z['nuevo']
 indices=np.argsort(mundo.obj['ids'])
 assert np.array_equal(copy[np.argsort(copy['ids'])],mundo.obj[indices[:len(copy)]])
 assert len(reg)+len(copy)==len(mundo.obj)
 assert src['terreno_final']==code(mundo.buf)
def capturar_edicion(root):
 meta=read(root/'Baltic-Poblacion.json')
 assert meta['padre']==PIN and sha(root/meta['fichero'])==meta['mapa']
 sol=huellas(root,meta)
 pbo=meta['pbo'][PBO]['recursos']
 assert pbo[MAP]==meta['mundo']
 reg=read(root/'registro.json')
 paquete_base=(ENV/BASE['archivo_edicion']).read_bytes()
 assert code(paquete_base)==BASE['edicion']
 raiz=TALLER/CARPETA;firmes=read(raiz/'resultado.json')
 piezas={v['path']:v for v in reg.values()if v['uso']=='rodadura'}
 assert len(piezas)==46
 print('Piezas de firme',len(piezas),'modelos. Cargando edición anterior',flush=True)
 f=io.BytesIO()
 files={}
 with zipfile.ZipFile(io.BytesIO(paquete_base))as prev,zipfile.ZipFile(f,'w',allowZip64=True)as ed:
  hist=json.loads(prev.read('sha256.json'))
  assert list(hist)+['sha256.json']==prev.namelist()
  anterior=json.loads(prev.read('fuente.json'))
  assert anterior['entrega']==PIN and anterior['terreno_final']==PINW
  def agregar(n,data,esperado=None):
   assert n not in files and '\\' not in n and '..'not in n and ':'not in n and not n.startswith('/')
   digest=code(data)
   if esperado is not None:assert digest==esperado,n
   files[n]=digest
   tar(n,data,ed,n.endswith(('.paa','.npz','.zip')))
  mpa=meta['capas']
  remplazar={'suelo/'+WORLD+'/'+n:n for n in mpa}
  assert set(remplazar)<=set(hist)
  cambiar={'terreno/'+n for n in sol}|{'fuente.json'}
  for n,b in hist.items():
   dat=prev.read(n);assert code(dat)==b,n
   if n in remplazar:
    assert mpa[remplazar[n]]['antes']==b,n
   else:agregar(('control/2f5d8eea/'if n in cambiar else '')+n,dat,b)
  for n,d in sol.items():agregar('terreno/'+n,d)
  with zipfile.ZipFile(TALLER/'acabado02/uso.zip')as piel:
   assert set(piel.namelist())==set(mpa)
   for n in sorted(mpa):agregar('suelo/'+WORLD+'/'+n,piel.read(n),pbo[n])
  for n,registro in sorted(piezas.items()):
   modelo=Path(n).name
   assert registro['sha']==firmes['salida'][modelo]==pbo['locales/'+modelo]
   agregar('mlod/'+n,(raiz/'project'/n).read_bytes(),firmes['entrada'][modelo])
   agregar('odol/'+n,(raiz/'native/output'/modelo).read_bytes(),registro['sha'])
  for n in ('piezas.json','cotas.json','soleras.json','modelos.json','transito.json','implantar.json','apoyos.json','replanteo_final.json','ramasB.json','ramasA.json','protecciones.npz','maniobra.json','nuevo_paso.json','trasladoM.npz','trasladoB.npz','trasladoU.npz','anclas.json','M.npz','B.npz','U.npz','nombres.json','nivel.npy','h.npy'):
   agregar('poblacion/datos/'+n,(D0/n).read_bytes())
  for n in DATOS:agregar('poblacion/original/'+n,(TALLER/'original'/n).read_bytes())
  for n in ('hitos.json','plano.json','registro.json','entrada_sector.json','recorrido.json','entrada.json','recibo.json','pbo.json','wrp.json','Baltic-Poblacion.json','nativo/output/baltic_trial.wrp','testigo/recibo.json','testigo/procedencia.json','testigo/nativo/output/baltic_trial.wrp'):
   agregar('poblacion/obra02/'+n,(root/n).read_bytes())
  for n in ('obra.json','resultado.json','locales.json'):agregar('poblacion/firmes01/'+n,(raiz/n).read_bytes())
  for n in ('resultado.json','uso.zip'):agregar('poblacion/acabado02/'+n,(TALLER/'acabado02'/n).read_bytes())
  for path in sorted((R/'fuentes').glob('*')):
   if path.suffix not in ('.py','.html','.js','.cjs','.md'):continue
   agregar('poblacion/fuentes/'+path.name,path.read_bytes())
  for n in ('referencia.json','compatibilidad.json','colocacion.json'):
   agregar('poblacion/evidencia/'+n,(E/n).read_bytes())
  for n in ('Baltic-Visitas.json','Baltic-Hitos.csv','Baltic-Hitos.pdf','Baltic-Objetos.csv','Baltic-Solares.blend'):
   agregar('poblacion/guias/'+n,(OUT/n).read_bytes())
  for n in ('solares.json','inventario.json'):
   agregar('poblacion/guias/'+n,(E/'plantillas'/n).read_bytes())
  agregar('poblacion/evidencia/especies.json',(BRO/'especies.json').read_bytes())
  agregar('poblacion/evidencia/plan-council.md',(Path.home()/'ObsidianVault/AI/10_Projects/DayZ_Baltic_12km/research/2026-12-17-council-poblamiento/SCORECARD.md').read_bytes())
  for n in ('06-Plano-local.json','09-Red-local.json','13-Orillas-local.json'):
   with zipfile.ZipFile(F/'Baltic-Plan.zip')as plano0:agregar('poblacion/base/'+n,plano0.read(n))
  agregar('poblacion/LEEME.md',(R/'EDICION.md').read_bytes())
  cabecera=dict(padre=PIN,mundo_padre=PINW,entrega=meta['mapa'],terreno_final=meta['mundo'],edicion_anterior=BASE['edicion'],orden=anterior['orden'],costa_actual=anterior['costa_actual'],suelo_previo=anterior['suelo_actual'],suelo_actual='poblacion/acabado02',poblacion='poblacion/obra02',proximo='poblacion/obra02/hitos.json',binarize=PINBIN,nota='Las carpetas mlod, odol, material y suelo contienen las versiones finales. Terreno y vegetación se aplican sobre el paquete padre 2f5d8eea. Altas por id en poblacion/obra02/registro.json. Las hojas de control y los estudios sectoriales heredados documentan la operación anterior. La malla de IA está aplazada. Ver poblacion/LEEME.md.')
  agregar('fuente.json',enc(cabecera))
  tar('sha256.json',enc(files),ed)
 return f.getvalue()
def validar(root,zp):
 m=read(root/'Baltic-Poblacion.json')
 print('Comprobación de inventario y lectura de los PBO',flush=True)
 with zipfile.ZipFile(io.BytesIO(zp))as z:
  d=json.loads(z.read('sha256.json'))
  assert list(d)+['sha256.json']==z.namelist()
  for k,h in d.items():assert code(z.read(k))==h,k
  src=json.loads(z.read('fuente.json'))
  assert src['entrega']==m['mapa']and src['padre']==PIN and src['terreno_final']==m['mundo']
  reg=json.loads(z.read('poblacion/obra02/registro.json'))
  assert len(reg)==1002
  fotos=json.loads(z.read('poblacion/guias/Baltic-Visitas.json'))
  assert fotos['B']['mapa']==src['entrega']and fotos['B']['terminal']=='END;19'and fotos['B']['liberado']
  solar=json.loads(z.read('poblacion/guias/solares.json'))
  fichas=json.loads(z.read('poblacion/obra02/hitos.json'))
  assert solar['terreno']==m['terreno']['alturas']
  assert [s['hito']for s in solar['escenas']]==fichas['lotes']==json.loads(z.read('poblacion/obra02/plano.json'))['fichas']
  assert z.read('poblacion/obra02/hitos.json')==(OUT/'Baltic-Hitos.json').read_bytes()
  bl=code(z.read('poblacion/guias/Baltic-Solares.blend'))
  assert all(q['archivo']==bl for q in json.loads(z.read('poblacion/guias/inventario.json')))
  assert json.loads(z.read('poblacion/evidencia/compatibilidad.json'))['mapa']==src['entrega']
  assert json.loads(z.read('poblacion/evidencia/colocacion.json'))['mundo']==m['mundo']
  vv.LARGE_MODEL_INVENTORIES.setdefault(m['terreno']['catalogo'],m['terreno']['inventario'])
  ver_cambios(src,z,Mundo(WRP,True),Mundo(root/'final/baltic_trial.wrp'),reg)
  odol={k[5:]for k in d if k.startswith('odol/')}
  mlod={k[5:]for k in d if k.startswith('mlod/')}
  assert odol==mlod and len(odol)==1327+46
  metas={k.split('/',1)[1]:v for k,v in d.items()if k.startswith(('odol/','suelo/'+WORLD+'/','material/'))and not k.startswith('material/fuentes/')}
  assert len(metas)==1373+1811+12,len(metas)
  visto=set()
  with zipfile.ZipFile(root/m['fichero'])as mapa:
   assert len(mapa.namelist())==3
   for entry in mapa.namelist():
    nombre=Path(entry).name;binario=mapa.read(entry)
    assert code(binario)==m['archivos'][nombre]
    cab,t,atr=tabla(binario)
    pref=atr['prefix'].replace('\\','/').lower().strip('/')
    for k,j in t.items():
     ruta=pref+'/'+k
     if ruta in metas:
      assert code(detalle(binario,t,k))==metas[ruta],ruta
      visto.add(ruta)
    if nombre==PBO:
     assert code(detalle(binario,t,MAP))==m['mundo']and code(detalle(binario,t,NAV))==m['malla']==BASE['malla']
    del binario
  assert visto==set(metas),list(set(metas)-visto)[:6]
 return dict(mapa=m['mapa'],mundo=m['mundo'],anterior=BASE['edicion'],fichero='Baltic-Edicion.zip',sha=code(zp),bytes=len(zp),modelos=len(odol),recursos=len(d),contrastados=len(visto))
def producir(root):
 zf=root/'Baltic-Edicion.zip'
 data=zf.read_bytes()if zf.exists()else capturar_edicion(root)
 res=validar(root,data)
 if not zf.exists():
  with zf.open('xb')as fd:
   for j in range(0,len(data),4<<20):
    b=data[j:j+(4<<20)];assert fd.write(b)==len(b)
 assert sha(zf)==res['sha']
 save(root/'fuentes.json',res)
 print('Fuentes',res)
if __name__=='__main__':producir(TALLER/sys.argv[1])
