from atlas import *
import shutil
R=W/'reviews/baltic-vruda-20261216'
V=Path(r'X:/BALTIC_WORKSPACE\ObsidianVault\AI')
def copy(src,dst):
 src=src.resolve(strict=True);dst=dst.resolve()
 assert src.is_file()and (R in dst.parents or O in dst.parents),dst
 dst.parent.mkdir(exist_ok=True,parents=True)
 if not dst.is_file():
  with src.open('rb') as f,dst.open('xb') as g:shutil.copyfileobj(f,g,4<<20)
 assert sha(src)==sha(dst),dst
 return dst
def combine(letter):
 r=D/letter;q=read(r/'Baltic-Vruda.json')
 assert q['mapa']==sha(r/'Baltic-Vruda.zip')
 assert q['padre']==read(O/'Baltic-Recorrido.json')['mapa']
 ed=r/('Vruda-'+letter+'.zip');cat=read(ed.with_suffix('.json'))
 assert cat['sha256']==sha(ed) and cat['mapa']==q['mapa']
 assert len(cat['modelos'])==652
 assert not q['probado_en_cliente'] and not q['probado_en_servidor']
 e=R/'evidencia'/letter
 up=R/'edicion'
 for p in (ed,ed.with_suffix('.json')):copy(p,up/p.name)
 for n in ('native.log','agua_uv.json','materiales.json','remapeo.json','mezcla.json','comparado.json','muestras.json','Baltic-Vruda.json'):
  copy(r/n,e/n)
 for n in ('puntos_foto.json','comuna.json','tronco.json','SUYDA-seccion.json','TPUENTE-seccion.json','analisis_luz.json'):copy(D/n,R/'evidencia'/n)
 for n in ('lugar.py','base.py','superficie.py','tejer.py','agua_uv.py','materiales.py','mezcla.py','contraste.py','orla.py','paquete.py','visita.py','edicion.py','visor_banco.py','puntos_foto.py','cauces.py','comuna.py','tronco.py'):
  copy(D/n,R/'fuentes'/n)
 for n in ('origen1604/b4d946ccff09.p3d','ruta'+letter+'.json'):copy(D/n,R/'fuentes'/n)
 for f in (r/'pesos/vruda16_mask.png',r/'project/dayz_baltic_12km_dev/tb/narva_trial/streams/data/vruda16.rvmat',r/'project/dayz_baltic_12km_dev/tb/narva_trial/streams/data/vruda16_mask.paa'):
  copy(f,e/f.name)
 print('Edición y base verificadas',letter,q['mapa'][:8],cat['sha256'][:8])
def run_evidence(letter):
 f,r=source(letter)
 if letter=='I':
  assert set(r['encuadres'])-set(r['candidatas'])=={'TPUENTE'} and len(f)==9
  assert 'OMIT;TPUENTE;SURFACE' in next((D/'visitaI/short-views-7ddf07b71707').glob('*.log')).read_text('utf-8-sig').splitlines()
 else:assert r['encuadres']==r['candidatas']
 k=D/('visita'+letter)
 p=read(k/'geo-views.json');j=p['pin'][:12];src=k/('short-views-'+j)
 dst=R/k.name
 for name in ('geo-views.json','mini-'+j+'.json',p['script'],'recibos/'+j+'.json','enlace.py','recibir.py'):
  copy(k/name,dst/name)
 for b in k.glob('items-*.zip'):copy(b,dst/b.name)
 idx=read(src/'index.json')
 for name,pin in idx['files'].items():
  path=(src/name).resolve(strict=True)
  assert src.resolve()in path.parents and sha(path)==pin
  if path.suffix.lower()=='.rpt':
   raw=path.read_bytes().decode('utf-8','replace')
   tags=['vruda16','stone_tex_1_super','cannot load texture','cannot open object','cannot load material','cannot open file','script error','cannot create','cannot load surface','cannot load object','bad version','warning: material']
   stats={s:sum(1 for line in raw.splitlines() if s in line.lower())for s in tags}
   put(dst/src.name/'recuento-rpt.json',enc(dict(sha256=pin,entradas=stats)))
   print('RPT',stats)
   continue
  copy(path,dst/src.name/name)
 copy(src/'index.json',dst/src.name/'index.json')
 for n in ('run.json','directo.json'):
  if (src/n).is_file():copy(src/n,dst/src.name/n)
 restored=libro.sample(dst,j)
 assert {k:v['sha'] for k,v in restored.items()}=={k:v['sha']for k,v in f.items()}
 print('Recibos y fotos',letter,len(restored),r['run'])
def entrega(letters):
 letter=letters[-1];r=D/letter
 doc=read(r/'Baltic-Vruda.json');pack=r/doc['fichero']
 assert sha(pack)==doc['mapa'] and doc['zip_releido']
 root=r/'entrega';visits=read(root/'Baltic-Vruda-Visitas.json');photos=root/'Baltic-Vruda-Fotos'
 assert visits['paquete']==doc['mapa'] and visits['base']==doc['padre']
 a=read(photos/'indice.json');assert a['package']==doc['mapa']
 assert len(a['items'])==61 and a['new']==10
 assert a['total']==a['added']+261==272 and len(visits['intermedias'])==1 and visits['intermedias'][0]['site']=='VR2'
 assert sorted(t['id'] for t in a['items']if t['current'])==sorted(visits['fotos'])
 assert all(t['frames'][0]['sha']==visits['fotos'][t['id']]['sha'] for t in a['items']if t['current'])
 assert visits['visitas'][-1]['cierre']['post_check']['matching']==0
 assert visits['visitas'][-1]['addons']==doc['archivos']
 assert doc['malla_sin_regenerar'] and not doc['malla_corresponde_a_este_mundo']
 assert read(root/'control-pdf.json')['paginas']==12 and read(root/'control-pdf.json')['archivo']==sha(root/'Baltic-Vruda-61.pdf')
 for s in ('control-Baltic-Vruda.html.json','control-Abrir.html.json'):
  src=root/s if s.startswith('control-Baltic')else photos/s
  info=read(src)
  assert not info['errors']and len(info['log'])==3 and any(t['visited']==a['total']for t in info['log'])
  copy(src,R/'evidencia'/letter/s)
 doc.update(probado_en_cliente=True,probado_en_servidor=True,recibo_previo=sha(r/'Baltic-Vruda.json'),visitas=sha(root/'Baltic-Vruda-Visitas.json'),edicion=sha(r/('Vruda-'+letter+'.zip')),album=sha(photos.with_suffix('.zip')),fotos_nuevas=a['added'],lugares_visitados=a['new'],historial=a['originals'])
 put(root/'Baltic-Vruda.json',enc(doc))
 for n in ('atlas.html','atlas.py','ver_atlas.cjs','laminas.cjs','libreta.py','luz.py','contraluz.py','conservar.py'):copy(D/n,R/'fuentes'/n)
 for p in (root/'control-pdf.json',root/'control-laminas.json',root/'visor-1440.jpg',root/'visor-390.jpg',root/'lista-movil.jpg',photos/'indice.json',r/'analisis_luz.json',r/'notas.json',root/'Baltic-Vruda-Visitas.json',root/'Baltic-Vruda-Comparativa.jpg',root/'Baltic-Vruda-Talud.jpg',r/'junta_color.json'):
  copy(p,R/'evidencia'/letter/p.name)
 copy(pack,O/pack.name)
 for n in ('Baltic-Vruda.html','Baltic-Vruda.json','Baltic-Vruda-Visitas.json','Baltic-Vruda-Fotos.zip','Baltic-Vruda-Comparativa.jpg','Baltic-Vruda-Talud.jpg','Baltic-Vruda-Visita-1.jpg','Baltic-Vruda-Visita-2.jpg','Baltic-Vruda-61.pdf'):
  copy(root/n,O/n)
 for n in ['Abrir.html','indice.json']+[f['file']for t in a['items']for f in t['frames']]:
  copy(photos/n,O/photos.name/n)
 print('Entregado',doc['mapa'],a['total'],sha(O/'Baltic-Vruda-Fotos.zip'))
if __name__=='__main__':
 op=sys.argv[1]
 if op=='base':combine(sys.argv[2])
 elif op=='visita':run_evidence(sys.argv[2])
 elif op=='entrega':entrega(sys.argv[2:])
 else:raise ValueError(op)
