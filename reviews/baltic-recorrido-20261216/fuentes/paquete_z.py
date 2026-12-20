from relectura_z import *
md=mdw
import paquerel as pkg
pkg.P=D
pkg.nmeta=md
def run(name,series):
 root=D/name;assert root.resolve()==root and root.parent==D
 cert=read(root/'terreno.json');masks={};cat=catalog(*series)
 sec=read(root/'lectura.json')
 assert set(map(int,sec["agua"]))==set(cat)-{19400221,19400222}
 sec['estribos']=read(D/'panelZ/fisica.json')
 assert all(r['fisica_literal']for r in sec['estribos'].values())
 assert sha(root/'baltic_trial.wrp')==cert['wrp']
 mods={world+'/baltic_trial.wrp':root/'baltic_trial.wrp'}
 for k,r in masks.items():
  b=root/'layers'/Path(k).name;assert sha(b)==r['despues'] and code(data(k))==r['antes']
  mods[k]=b
 rows={}
 for i,r in cat.items():
  assert sha(arch(r))==r['compiled']and sha(arch(r,True))==r['sha']
  assert r['name'] not in mods;mods[r['name']]=arch(r)
  rows[i]=dict(modelo=r['name'],id=i,antes=code(actualW(i)),despues=r['compiled'],fuente=r['sha'],previo=r['original'],serie=r['serie'])
  assert r['name']==registro.get(i,dict(modelo=model(i)))['modelo'] and r['compiled']!=rows[i]['antes']
 save(root/'grupo.json',cat)
 zpath=root/'Baltic-Recorrido.zip';pins={};addons={}
 with zipfile.ZipFile(zpath,'x')as w:
  for n in md['archivos']:
   r=pkg.pbo(w,n,mods,root);pins[n]=r['ahora'];addons[n]=r
 assert sum(len(r['modelos'])for r in addons.values())==len(mods)
 for key,r in rows.items():
  b=next(u for u in addons.values()if r['modelo'].startswith(u['namespace']+'/'))
  k=r['modelo'].removeprefix(b['namespace']+'/')
  assert b['antes'][k]==r['antes'] and b['modelos'][k]==r['despues']
 with zipfile.ZipFile(zpath)as z:
  assert z.namelist()==['@BalticPondShore/Addons/'+n for n in pins]
  for n,h in pins.items():
   with z.open('@BalticPondShore/Addons/'+n)as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h
 print('ZIP',sha(zpath),zpath.stat().st_size)
 q=dict(unidad=md['unidad'],fecha='2026-12-16',estado='Orillas y taludes de los ríos. Incluye las dos riberas del Vruda, el Orédezh bajo el tren, el acabado de los apoyos y la laguna del bosque. Uso privado. Malla pendiente.',fichero='Baltic-Recorrido.zip',padre=md['mapa'],mapa=sha(zpath),bytes=zpath.stat().st_size,archivos=pins,zip_releido=True,probado_en_cliente=False,probado_en_servidor=False,mundo=cert['wrp'],malla=md['malla'],malla_generada_con_mundo=md['malla_generada_con_mundo'],malla_corresponde_a_este_mundo=False,malla_sin_regenerar='Malla de la versión anterior incluida para revisión visual. Regenerar al terminar de editar el terreno.',navegacion=md['navegacion'],pbo=addons,modelos_leidos=rows,terreno=cert,capas=masks,control_geometrico=sec)
 save(zpath.with_suffix('.json'),q)
if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
