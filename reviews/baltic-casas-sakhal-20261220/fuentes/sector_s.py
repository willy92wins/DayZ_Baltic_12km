"""Dos sectores nativos de control a partir de las dos teselas elegidas en addab026."""
from casas_s import *
from dependencia_s import CFG
RADIO=4
def insumos(p,esc,con):
 padre=CAND/'intervencion/project'
 cfg=(OT/'config10/config.cpp').read_bytes()
 assert code(cfg)==M['plantillas']==sha(padre/WORLD/'config.cpp')
 if con:
  cfg=(CFG/'config.cpp').read_bytes()
  assert code(cfg)==esc['plantillas']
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
    q.grabar(p/pref/k,q.get(f,r))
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
   d=contenido(*fuente(n));q.grabar(p/n,d)
   assert sha(p/n)==code(d)
  md[n]=sha(p/n)
 print('Modelos anclados',len(md),flush=True)
 cambios={u['id']:u for u in info['cambios']}
 assert set(cambios)==set(OBJ)and set(cambios)<=set(vec['ids'])
 items=[]
 for ob in vec:
  n=a.n[ob['model']];uid=int(ob['ids'])
  m=ob['matrix']
  if uid in cambios:
   d=cambios[uid]
   assert n==d['prevpath'] and md[n]==d['anterior']and np.array_equal(m,d['antes'])and int(ens.tile(m))==d['tesela']
   if con:
    n=d['path']
    assert n.startswith('dz/structures_sakhal/residential/houses/')and d['sha']==sha(p/n)
    md[n]=d['sha'];m=d['matrix']
  items.append(dict(path=n,sha=md[n],matrix=m,id=uid))
 save(root/'sector.json',dict(toca=info['toca'],entorno=RADIO,original=WP,terreno=A['alturas'],config=info['plantillas']if con else M['plantillas'],configuraciones=cfgs,modelos=md,cambios=sorted(cambios)if con else []))
 return p,items
def correr(caja,modo='ambos'):
 assert re.fullmatch('zona[0-9]+',caja)
 a=mundo();root=T/caja
 datos=read(E/'partida.json')
 cfg=read(E/'dependencia.json')
 assert datos['mapa']==MP and datos['origen']==WP and cfg['antes']==M['config']
 esc=dict(mapa=MP,origen=WP,terreno=A['alturas'],nodos=[],toca=sorted({c['tesela']for c in datos['casas']}),cambios=datos['casas'],nuevos=[],lote=sha(T16/'piezas01/piezas.json'),plantillas=cfg['plantillas'])
 assert len(esc['toca'])==2
 save(root/'seleccion.json',esc);ss.poblacion=poblacion
 for nombre in ('testigo','intervencion'):
  if modo in ('ambos',nombre):ss.compilar(root/nombre,a,esc,nombre=='intervencion')
if __name__=='__main__':correr(*sys.argv[1:])
