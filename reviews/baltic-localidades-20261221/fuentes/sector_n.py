"""WRP nativo, con testigo y propuesta sobre el mismo conjunto de teselas."""
from base_n import *
RADIO=2
def componente(n,b,esc,con):
 pl=esc.get('placa')
 if pl:
  for pieza in (pl,pl.get('huerta'),pl.get('margen')):
   if not pieza or pieza['modelo']!=n:continue
   assert code(b)==pieza['anterior']
   if con:
    b=(T/pl['carpeta']/'native/output'/Path(n).name).read_bytes()
    assert code(b)==pieza['compiled']
 return b
def insumos(p,esc,con):
 padre=CAND/'intervencion/project'
 cfg=(CFG/'config.cpp').read_bytes()
 assert code(cfg)==M['plantillas']==esc['plantillas']
 q.grabar(p/WORLD/'config.cpp',cfg)
 otras={}
 for base in padre.iterdir():
  if not base.is_dir()or base.name.lower()in ('dz','bin','core',WORLD.split('/')[0]):continue
  if not(base/'config.cpp').exists():continue
  for t in ('config.cpp','model.cfg','$PBOPREFIX$'):
   src=base/t
   if src.is_file():q.grabar(p/base.name/t,src.read_bytes());otras[base.name+'/'+t]=sha(src)
  n=base.name+'.pbo'
  n=next((k for k in M['archivos']if k.lower()==n),None)
  if not n:
   n,=[t for t in M['archivos']if tabla(t)[1]==base.name]
  ta,pref=tabla(n)
  assert pref==base.name
  with (BASE/n).open('rb') as f:
   for k,r in ta.items():
    if not k.endswith(('.p3d','.paa','.rvmat')):continue
    assert '..'not in k and not Path(k).is_absolute()
    q.grabar(p/pref/k,componente(pref+'/'+k,q.get(f,r),esc,con))
 piezas=T16/'piezas01'
 assert sha(piezas/'piezas.json')==esc['lote']
 ref=read(piezas/'piezas.json')
 for k in ref['recursos']:q.grabar(p/WORLD/k,contenido(PBO,k))
 return otras
def poblacion(a,root,info,con):
 p=root/'project';world=p/WORLD
 world.mkdir(exist_ok=True,parents=True)
 sec.vinculos(p)
 camino=world/'data';original=sec.PROJ/WORLD/'data'
 if not camino.exists():sec._winapi.CreateJunction(str(original.resolve(strict=True)),str(camino))
 assert camino.is_junction()and camino.samefile(original)
 radio=ens.expandir(info['toca'],RADIO)
 vec=np.concatenate([a.grupo(i) for i in np.flatnonzero(radio[ens.orden])])
 print('Sector',root.name,len(info['toca']),'teselas',sum(radio),'objetos',len(vec),flush=True)
 cfgs=insumos(p,info,con)
 md={}
 for modelo in np.unique(vec['model']):
  n=a.n[modelo]
  assert not Path(n).is_absolute()and '..'not in n and ':'not in n
  if not n.startswith('dz/'):
   d=componente(n,contenido(*fuente(n)),info,con);q.grabar(p/n,d)
   assert sha(p/n)==code(d)
  md[n]=sha(p/n)
 if 'placa'in info:
  pl=info['placa']
  for pieza in (pl,pl.get('huerta'),pl.get('margen')):
   if pieza:assert md[pieza['modelo']]==pieza['compiled'if con else'anterior']
 print('Modelos anclados',len(md),flush=True)
 cambios={u['id']:u for u in info['cambios']}
 assert set(cambios)<=set(vec['ids'])
 items=[]
 for ob in vec:
  n=a.n[ob['model']];uid=int(ob['ids'])
  m=ob['matrix']
  if uid in cambios:
   d=cambios[uid]
   assert n==d.get('prevpath',d['path']) and md[n]==d.get('anterior',d['sha'])and np.array_equal(m,d['antes'])and int(ens.tile(m))==d['tesela_antes']
   if con:
    n=d['path']
    assert n.startswith('dz/')and d['sha']==(md[n]if n in md else sha(p/n))
    md[n]=d['sha'];m=d['matrix']
  items.append(dict(path=n,sha=md[n],matrix=m,id=uid))
 if con:
  for nuevo in info['nuevos']:
   n=nuevo['path']
   if n not in md:md[n]=sha(p/n)
   assert n.startswith('dz/')and md[n]==nuevo['sha']
   items.append(dict(path=n,sha=md[n],matrix=nuevo['matrix'],id=nuevo['id']))
 save(root/'sector.json',dict(toca=info['toca'],entorno=RADIO,original=WP,terreno=info['terreno']if con else A['alturas'],config=info['plantillas']if con else M['plantillas'],configuraciones=cfgs,modelos=md,cambios=sorted(cambios)if con else []))
 return p,items
def reutilizar(base,a,esc):
 assert re.fullmatch('zona[0-9]+',base)
 f=T/base/'testigo'
 met=read(f/'sector.json');entrada=read(f/'entrada.json');r=read(f/'recibo.json')
 assert met['entorno']==RADIO and met['toca']==esc['toca'] and met['original']==WP
 assert met['terreno']==A['alturas']and met['config']==M['plantillas']==esc['plantillas']
 assert sha(sec.BIN)==entrada['exe']==sec.PINBIN and r['registro']==sha(f/'binarize.log')
 assert not r['codigo']and r['salida']==sha(f/'nativo/output'/WRP)
 radio=ens.expandir(esc['toca'],RADIO)
 vec=np.concatenate([a.grupo(i) for i in np.flatnonzero(radio[ens.orden])])
 nombres={a.n[i]for i in np.unique(vec['model'])}
 assert set(met['modelos'])==nombres and len(vec)==entrada['objetos']
 for n,pin in {**met['configuraciones'],**met['modelos']}.items():
  assert sha(f/'project'/n)==pin
 assert sha(f/'project'/WORLD/'config.cpp')==M['plantillas']
 pl=esc['placa']
 for pieza in (pl,pl.get('huerta'),pl.get('margen')):
  if pieza:assert met['modelos'][pieza['modelo']]==pieza['anterior']
 items=[dict(id=int(o['ids']),path=a.n[o['model']],matrix=o['matrix'])for o in vec]
 assert code(ss.fuente(a,items,a.h))==entrada['input']==r['entrada']==sha(f/WRP)
 print('Testigo idéntico',base,r['salida'],len(vec),flush=True)
def correr(caja,plan,modo='ambos',radio='2'):
 global RADIO
 RADIO=int(radio);assert RADIO in (2,3,4)
 assert re.fullmatch('zona[0-9]+',caja)and re.fullmatch('plan[0-9]+',plan)
 a=mundo();root=T/caja;esc=read(T/plan/'obra.json')
 assert esc['mapa']==MP and esc['origen']==WP and esc['config']==M['config']
 if esc['nodos']:
  assert esc['nodos']==esc['ribera']['nodos'] and esc['terreno']==esc['ribera']['alturas']
  assert esc['terreno']=='62fe882006b31caeab5462377039b99cd9b4d9f31f3047d6ba3be243440677ba' and len(esc['nodos'])==108
  pl=esc['placa']
  assert pl['archivo']=='baltic_water_v30.pbo'and pl['pbo']==sha(T/pl['carpeta']/pl['archivo'])
  if 'margen'in pl:
   assert pl['pbo']=='952e2dbcd3c1fb850edd5bf0a6f1442c53a612164a15f780a1d8c6748509512b' and pl['margen']['oid']==16820981 and pl['margen']['anterior']=='42f543f9154b60efa254e895e78c0625c9a1f734573f6e366df67c1241bed045'
   assert pl['huerta']['oid']==16820980 and pl['huerta']['anterior']=='763546fe8b31d41c28379c0bf86501a4f89a7df11a7913570e970033c3ce87db'
  elif 'huerta'in pl:
   assert pl['pbo']=='dc127af922f05ca67943d139aa06898fa95633f2abfa7f1416b0b5a1d13c95bf'
   assert pl['huerta']['oid']==16820980 and pl['huerta']['anterior']=='763546fe8b31d41c28379c0bf86501a4f89a7df11a7913570e970033c3ce87db'
  else:assert pl['pbo']=='8dcd7df3d5096e1d97036136be57386ee72bf5e74738f30723f5c36d0e542e14'
  ss.alturas(a,esc)
 else:assert esc['terreno']==A['alturas']
 esc['radio']=RADIO
 if plan in ('plan05','plan06')and RADIO in (2,4):
  pares={'2':'zona07','4':'zona08'}
  if all((T/n/'testigo/recibo.json').is_file()for n in pares.values()):
   reutilizar(pares[str(RADIO)],a,esc);esc['testigos']=pares
 save(root/'seleccion.json',esc);ss.poblacion=poblacion
 for nombre in ('testigo','intervencion'):
  if nombre=='testigo' and 'testigos'in esc:continue
  if modo in ('ambos',nombre):ss.compilar(root/nombre,a,esc,nombre=='intervencion')
if __name__=='__main__':correr(*sys.argv[1:])
