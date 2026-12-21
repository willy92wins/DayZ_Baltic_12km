"""Compilar sólo los sectores con edificios, con y sin altas. No cambia ninguna altura o carretera."""
from encaje_o import *
from collections import Counter
@functools.lru_cache(None)
def original(n):
 assert n in M['archivos']
 return (T/'base'if n in(PBO,'baltic_water_v30.pbo')else b.T/'entrada')/n
@functools.lru_cache(None)
def tabla(n):
 h,t,a=q.table(original(n));assert norm(a['prefix'])==norm(M['pbo'][n]['namespace'])
 return t
def extraer(ruta):
 n=next(n for n,v in M['pbo'].items()if ruta.startswith(norm(v['namespace'])+'/'))
 nombre=ruta[len(M['pbo'][n]['namespace'])+1:]
 with original(n).open('rb') as f:return q.get(f,tabla(n)[nombre])
def lotes():
 ctrl=read(E/'parcelas.json')
 return sorted(int(ens.tile([0]*9+ctrl['entradas'][k]['origen']))for k in REFS)
def plano(a):
 base=read(E/'parcelas.json')
 assert base['mundo']==WP and base['base']==MP and base['primer_id']==int(a.obj['ids'].max())+1
 req=read(E/'requisitos.json')
 assert req['antes']==M['config'] and req['requisitos']==[pref(k)for k in REFS]
 return dict(mapa=MP,origen=WP,config=M['config'],plantillas=M['plantillas'],config_final=req['config'],plantillas_final=req['plantillas'],toca=lotes(),nodos=[],cambios=[],terreno=A['alturas'],incorporados=sorted(modelo(k)for k in REFS))
def nuevos(a):
 base=read(E/'parcelas.json');res=[]
 for i,k in enumerate(REFS):
  m=dato(k);r=read(carpeta(k)/'encaje.json');aceptar(r)
  assert r['ref']==k and r['modelo']==m['modelo'] and r['matriz']==m['pose'] and r['base']==WP
  id0=base['primer_id']+i
  d=dict(id=id0,ref=k,k=ficha(k)['k'],nombre=m['titulo'],lugar=m['lugar'],clase=m['clase'],tipo='exterior'if k in EX else'edificio',path=m['ruta'],sha=m['modelo'],archivo=m['archivo'],zip=m['zip'],pbo=m['pbo'],centro=m['forma']['centro'],origen=m['origen'],giro=ficha(k)['giro'],matrix=m['pose'],tesela=int(ens.tile(m['pose'])))
  assert d['path'] not in a.n and d['clase']==clase(k)
  assert d['tesela']==int(ens.tile([0]*9+d['origen'])),(k,d['tesela'],d['centro'])
  res.append(d)
 assert len(res)==len({o['sha']for o in res})==len({o['tesela']for o in res})==11
 return res
def union_link(p,original):
 ref=original.resolve(strict=True)
 assert p.parent.is_relative_to(T) and ref.is_dir() and not p.is_symlink()
 if not p.exists():sec._winapi.CreateJunction(str(ref),str(p))
 assert p.is_junction()and p.samefile(ref)
def poblacion(a,root,info,con):
 assert root.resolve().is_relative_to(T.resolve())
 p=root/'project';world=p/WORLD
 world.mkdir(parents=True,exist_ok=True)
 sec.vinculos(p);union_link(world/'data',sec.PROJ/WORLD/'data')
 cfg=(CFG if con else b.CFG)/'config.cpp'
 assert sha(cfg)==info['plantillas_final'if con else'plantillas']
 poner(world/'config.cpp',cfg.read_bytes())
 # Las carpetas anteriores son las del proyecto nativo que originó el WRP de partida.
 padre=ORIG/'intervencion/project'
 cfgs=read(ORIG/'intervencion/sector.json')['configuraciones']
 anterior=read(ANT/'contenido.json')
 for pre in sorted({s.split('/')[0] for s in cfgs}):
  assert pre not in ('dz','bin','core',WORLD.split('/')[0]) and pre+'.pbo' in M['archivos']
  union_link(p/pre,padre/pre)
 for n,pin in cfgs.items():assert sha(p/n)==pin,n
 for n in read(b.T16/'piezas01/piezas.json')['recursos']:
  ruta=WORLD+'/'+n
  data=extraer(ruta);assert code(data)==anterior[ruta];poner(p/ruta,data)
 radio=ens.expandir(info['toca'],info['radio'])
 vec=np.concatenate([a.grupo(i) for i in np.flatnonzero(radio[ens.orden])])
 print('Sector',root.name,len(info['toca']),'teselas',sum(radio),'objetos',len(vec),flush=True)
 md={}
 for modelo_ix in np.unique(vec['model']):
  n=a.n[modelo_ix]
  assert valido(n)
  if not n.startswith('dz/'):
   if not (p/n).exists():
    assert not (p/n.split('/')[0]).is_junction(),n
    poner(p/n,extraer(n))
   assert sha(p/n)==anterior[n],n
  md[n]=sha(p/n)
 items=[dict(id=int(ob['ids']),path=a.n[ob['model']],matrix=ob['matrix'])for ob in vec]
 if con:
  for nuevo in info['nuevos']:
   k=nuevo['ref'];pre=pref(k)
   d=dato(k);mod=carpeta(k)/'project'/pre
   assert d['zip']==nuevo['zip'] and d['pbo']==nuevo['pbo']
   for key,pin in d['compilados'].items():
    assert sha(mod/key)==pin
    if key!='config.bin':poner(p/pre/key,(mod/key).read_bytes())
   for key in ('config.cpp','model.cfg','$PBOPREFIX$'):
    fuente='Fuente/'+pre+'/'+key;pin=d['archivos'][fuente]
    assert sha(mod/key)==pin
    poner(p/pre/key,(mod/key).read_bytes())
    cfgs[pre+'/'+key]=pin
   assert sha(p/nuevo['path'])==nuevo['sha']
   md[nuevo['path']]=nuevo['sha']
   items.append(dict(id=nuevo['id'],path=nuevo['path'],matrix=nuevo['matrix']))
 print('Modelos contrastados',len(md),flush=True)
 guardar(root/'sector.json',dict(toca=info['toca'],entorno=info['radio'],original=WP,terreno=A['alturas'],config=sha(cfg),configuraciones=cfgs,modelos=md,cambios=[]))
 return p,items
def compilar(caso,modo):
 assert re.fullmatch('zona[0-9]{2}',caso) and modo in ('testigo','intervencion','ambos')
 assert read(T/'base/verificado.json')['pbo']==M['archivos']
 a=mundo();inicial=plano(a)
 if modo!='testigo':inicial['nuevos']=nuevos(a)
 ss.poblacion=poblacion
 for radio in [2,4]:
  root=T/caso/('r'+str(radio))
  esc=dict(inicial,radio=radio)
  t=root/'testigo'
  if modo!='testigo':guardar(root/'seleccion.json',esc)
  if modo in ('testigo','ambos'):
   guardar(root/'base.json',{n:v for n,v in esc.items()if n!='nuevos'})
   ss.compilar(t,a,esc,False)
  if modo in ('intervencion','ambos'):
   assert read(root/'base.json')=={n:v for n,v in esc.items()if n!='nuevos'}
   assert read(t/'recibo.json')['codigo']==0
   ss.compilar(root/'intervencion',a,esc,True)
if __name__=='__main__':compilar(*sys.argv[1:])
