from conservar51 import *
def entrega(letters):
 letter=letters[-1];r=base_for(letter)
 doc=read(r/'Baltic-Riberas51.json');pack=r/doc['fichero']
 assert sha(pack)==doc['mapa'] and doc['zip_releido']
 root=D/letter/'entrega';visits=read(root/'Baltic-Riberas51-Visitas.json');photos=root/'Baltic-Riberas51-Fotos'
 assert visits['paquete']==doc['mapa'] and visits['base']==read(O/'Baltic-Vruda.json')['mapa']
 a=read(photos/'indice.json');assert a['package']==doc['mapa']
 assert len(a['items'])==61 and a['new']>=51
 assert a['total']==a['added']+272 and a['added']>=53
 assert sorted(t['id'] for t in a['items']if t['current'])==sorted(set(visits['fotos'])-{'TDN','TDS','AL25','BA25'}-set(read(D/'orientacionR.json'))-set(read(D/'orientacionS.json')))
 assert all(t['frames'][0]['sha']==visits['fotos'][t['id']]['sha'] for t in a['items']if t['current'])
 assert visits['visitas'][-1]['cierre']['post_check']['matching']==0
 assert visits['visitas'][-1]['addons']==doc['archivos']
 assert doc['malla_sin_regenerar'] and not doc['malla_corresponde_a_este_mundo']
 assert read(root/'control-pdf.json')['paginas']==17 and read(root/'control-pdf.json')['archivo']==sha(root/'Baltic-Riberas51-61.pdf')
 for s in ('control-Baltic-Riberas51.html.json','control-Abrir.html.json'):
  src=root/s if s.startswith('control-Baltic')else photos/s
  info=read(src)
  assert not info['errors']and len(info['log'])==3 and any(t['visited']==a['total']for t in info['log'])
  copy(src,R/'evidencia'/letter/s)
 doc.update(probado_en_cliente=True,probado_en_servidor=True,recibo_previo=sha(r/'Baltic-Riberas51.json'),visitas=sha(root/'Baltic-Riberas51-Visitas.json'),edicion=sha(r/('Riberas51-'+r.name[0]+'.zip')),album=sha(photos.with_suffix('.zip')),fotos_nuevas=a['added'],lugares_visitados=a['new'],historial=a['originals'])
 drive=read(D/'M/rodaje-plano-M.json')
 assert all(t['continuo']for t in drive['casos'])and len(drive['casos'])==3
 assert drive['archivo']==read(D/'M/Baltic-Riberas51.json')['mapa']
 doc.update(prueba_doble_paso=dict(version=drive['archivo'],run=drive['run'],registro=drive['registro'],medidas=sha(D/'M/rodaje-plano-M.json')),estado='Revisión de orillas, taludes y pasos a nivel. Visita en DayZ y rodaje en servidor. Malla de navegación anterior.')
 doc['terreno']['origen_estadisticas']=read(O/'Baltic-Vruda.json')['mapa']
 put(root/'Baltic-Riberas51.json',enc(doc))
 for n in ('atlas51.html','atlas51.py','ver51.cjs','laminas51.cjs','libreta51.py','conservar51.py','entrega51.py','dependencias51.py'):copy(D/n,R/'fuentes'/n)
 for p in (root/'control-pdf.json',root/'control-laminas.json',root/'principal-1440.jpg',root/'principal-390.jpg',root/'lista-movil.jpg',root/'coche-1440.jpg',root/'coche-390.jpg',photos/'indice.json',D/letter/'notas.json',root/'Baltic-Riberas51-Visitas.json',D/'M/rodaje-plano-M.json'):
  copy(p,R/'evidencia'/letter/p.name)
 copy(pack,O/pack.name)
 copy(D/'M/rodaje-plano-M.json',O/'Baltic-Riberas51-Coche.json')
 for n in ('Baltic-Riberas51.html','Baltic-Riberas51.json','Baltic-Riberas51-Visitas.json','Baltic-Riberas51-Fotos.zip','Baltic-Riberas51-61.pdf'):
  copy(root/n,O/n)
 for n in ['Doble-paso','Cauces','Zhelcha','Taludes','Tosna','Recodo','Margenes']:
  f=root/('Baltic-Riberas51-'+n+'.jpg')
  copy(f,O/f.name)
 for n in ['Abrir.html','indice.json']+[f['file']for t in a['items']for f in t['frames']]:
  copy(photos/n,O/photos.name/n)
 print('Entregado',doc['mapa'],a['total'],sha(O/'Baltic-Riberas51-Fotos.zip'))
if __name__=='__main__':entrega(sys.argv[1:])
