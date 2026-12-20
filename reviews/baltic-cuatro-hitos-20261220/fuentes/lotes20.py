"""Selección explícita de mapas de trabajo y PBO, levantada siempre sobre el mismo padre."""
from campo20 import EV,Z,F,read,os,Path
GRUPO=os.getenv('BALTIC_GRUPO','10')
assert GRUPO.isdigit()and len(GRUPO)==2
RAMA=os.getenv('BALTIC_MANDO','mando01')
assert RAMA.startswith('mando')and RAMA[5:].isdigit()
NUMERO=int(os.getenv('BALTIC_VIDA','16'))
assert 6<=NUMERO<=16
ORIG=EV/('origen'+GRUPO+'.json')
EST=EV/('configuracion'+GRUPO+'.json')
CFG=Z/('config'+GRUPO)
def pieza(i):return EV/'encargos'/('pieza-%02d.json'%i)
CAMBIOS='clases01'
ESTATICOS={'blt_vida_08','blt_vida_10','blt_vida_13'}if int(GRUPO)>=10 else set()
def activa(i):
 d=read(pieza(i));k=d['ficha']['pre']
 if k in ESTATICOS:
  c=read(EV/(CAMBIOS+'.json'))[k]
  assert c['padre']==d['paquete']['pbo'] and set(c['comparacion'])==set(d['comparacion'])
  d.update(paquete=c['paquete'],comparacion=c['comparacion'])
 return d
def fichas():
 return [activa(i)for i in range(1,NUMERO+1)]
def base(p,n):
 if Path(n).stem in ESTATICOS:return Z/CAMBIOS/n
 return Z/RAMA/n if n=='mga_ctc.pbo'else p/n
def via(n,autor=False):
 top=n.replace('\\','/').split('/')[0]
 if top.lower()in ESTATICOS:return Z/CAMBIOS/('project'if autor else 'modelos')/n
 if top.lower()=='mga_ctc':return Z/RAMA/('project'if autor else 'modelos')/n
 return Z/('autor'if autor else'modelos')/n
def extras():
 cat=read(EV/'origen5.json')
 doc=read(EV/(RAMA+'.json'))
 assert doc['padre']==cat['archivos']['mga_ctc']['pbo']
 cat['archivos']['mga_ctc']=doc['paquete']
 cat['oficios']={}
 for i,r in enumerate(fichas(),1):
  p=r['paquete'];k=r['ficha']['pre']
  assert k not in cat['archivos']and p['prefijo'].lower()==k
  assert p['paquete']==k+'.pbo'and cat['entrada'].get(p['archivo']) is None
  assert not ({n.casefold() for n in r['modelos']} & {n.casefold() for n in cat['modelos']})
  cat['entrada'][p['archivo']]=p['zip']
  cat['archivos'][k]=p;cat['modelos'].update(r['modelos'])
  cat['oficios']['%02d'%i]=r['ficha']
 assert len(cat['archivos'])==NUMERO+5
 cat['variante']=RAMA
 return cat
def preparar():
 import entradas20 as ent
 from campo20 import save
 d=extras();save(ORIG,d)
 for n,p in d['archivos'].items():
  assert ent.sha(base(ent.BASE,p['paquete']))==p['pbo']
 ent.mundo(ORIG,CFG,EST)
if __name__=='__main__':preparar()
