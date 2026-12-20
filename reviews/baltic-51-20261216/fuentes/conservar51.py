from atlas51 import *
import shutil
R=W/'reviews/baltic-51-20261216'
V=Path(r'X:/BALTIC_WORKSPACE\ObsidianVault\AI')
def copy(src,dst):
 src=src.resolve(strict=True);dst=dst.resolve()
 assert src.is_file()and (R in dst.parents or O in dst.parents),dst
 dst.parent.mkdir(exist_ok=True,parents=True)
 if not dst.is_file():
  with src.open('rb') as f,dst.open('xb') as g:shutil.copyfileobj(f,g,4<<20)
 assert sha(src)==sha(dst),dst
 return dst
def combine(root,letter):
 q=read(root/'Baltic-Riberas51.json')
 assert q['mapa']==sha(root/'Baltic-Riberas51.zip')
 assert q['padre']==read(O/'Baltic-Vruda.json')['mapa']
 ed=root/('Riberas51-'+letter+'.zip');cat=read(ed.with_suffix('.json'))
 assert cat['sha256']==sha(ed) and cat['mapa']==q['mapa'] and len(cat['modelos'])==711
 assert not q['probado_en_cliente'] and not q['probado_en_servidor']
 e=R/'evidencia'/letter;up=R/'edicion'
 for p in (ed,ed.with_suffix('.json')):copy(p,up/p.name)
 for n in ('native.log','mezcla.json','mundo.json','comparado.json','rios.json','surcos.json','fuentes.json','Baltic-Riberas51.json'):
  copy(root/n,e/n)
 for n in ('R2/native.log','R2/compilados.json','R2/fuentes.json','rasantes2.json','rodadura-J.json','rodadura-R2.json','colision-J.json','colision-K.json','anterior-G.json','contraste_cauce_g.json','quiebros.json','camaras51.json','piezas51.json','Lotes1/resumen.json'):
  copy(D/n,e/n)
 for n in ('limites.npz','ruta'+letter+'.json','piezas51.json','camaras51.json'):
  copy(D/n,R/'fuentes'/n)
 for n in ('Lotes1','cauce25R'):
  for f in (D/n).glob('*.np*'):copy(f,R/'fuentes'/n/f.name)
 for n in ['lugar','base','superficie','sedan','via','anclas','secciones','firme','empalmes','rodar','rodarG','sitios','orillas','piezas51','vanilla','campo','giros','linderos','cotas','suelo51','trias','artesano','plantar51','nuevo51','cauce25','curso25','definir','calibrar','alisar','aprecia','arcos','curvas','arco_firme','lotes','obra51','mundo51','mezcla51','taller51','contrastar51','muestras','rios51','lindero_z','paquete51','edicion51','angulo51','anterior51','contacto51','visita51','visor_banco','rodaje51','balance51']:
  copy(D/(n+'.py'),R/'fuentes'/(n+'.py'))
 for f in (root/'pesos/riberas51_mask.png',root/'project/dayz_baltic_12km_dev/tb/narva_trial/streams/data/riberas51.rvmat',root/'project/dayz_baltic_12km_dev/tb/narva_trial/streams/data/riberas51_mask.paa'):
  copy(f,e/f.name)
 print('Edición, modelos, perfiles y base verificados',letter,q['mapa'][:8],cat['sha256'][:8])
def run_evidence(letter,task):
 view=task=='views';assert view or task=='drive'
 k=D/(('visita' if view else 'rodaje')+letter)
 p=read(k/('geo-'+task+'.json'));j=p['pin'][:12];src=k/('short-'+task+'-'+j)
 dst=R/k.name
 assert sha(k/('mini-'+j+'.json'))==p['pin']
 if view:
  f,r=source(letter)
  print('Validadas',len(f),set(r['encuadres'])-set(r['candidatas']))
 else:assert read(k/'recibos'/(j+'.json'))['verdict']=='CLEAN_TERMINAL'
 for name in ('geo-'+task+'.json','mini-'+j+'.json',p['script'],'recibos/'+j+'.json','enlace.py','recibir.py'):
  copy(k/name,dst/name)
 if view:copy(D/('ruta'+letter+'.json'),R/'fuentes'/('ruta'+letter+'.json'))
 else:copy(k/'recorridos.json',dst/'recorridos.json')
 for b in k.glob('items-*.zip'):copy(b,dst/b.name)
 idx=read(src/'index.json')
 for name,pin in idx['files'].items():
  path=(src/name).resolve(strict=True)
  assert src.resolve()in path.parents and sha(path)==pin
  if path.suffix.lower()=='.rpt':
   raw=path.read_bytes().decode('utf-8','replace')
   tags=['riberas51','stone_tex_1_super','cannot load texture','cannot open object','cannot load material','cannot open file','script error','cannot create','cannot load surface','cannot load object','bad version','warning: material','non-convex','wrong vertex','too many vertices']
   stats={s:sum(1 for line in raw.splitlines() if s in line.lower())for s in tags}
   put(dst/src.name/'recuento-rpt.json',enc(dict(sha256=pin,entradas=stats)))
   print('RPT',stats)
   continue
  copy(path,dst/src.name/name)
 copy(src/'index.json',dst/src.name/'index.json')
 for n in ('run.json','directo.json'):
  if (src/n).is_file():copy(src/n,dst/src.name/n)
 print('Registro',k.name,idx['run'],len(idx['files']))
if __name__=='__main__':
 op=sys.argv[1]
 if op=='base':combine(D/sys.argv[2],sys.argv[3])
 else:run_evidence(sys.argv[2],op)
