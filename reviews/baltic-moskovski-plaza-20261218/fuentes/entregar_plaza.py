"""Publicación de la variante sin modificar los directorios de trabajo de las otras tres reservas."""
from arrabal import *
from revision_plaza import publicar
def destino(root):
 m=read(root/'Baltic-Moskovski.json')
 assert m['padre']==MAP and m['malla_sin_regenerar'] and m['mapa']!=MAP
 return IN.parent/m['mapa'][:8]
def pasos(root,sector,con,mat,capa,arte,ensayo):
 m=read(root/'Baltic-Moskovski.json')
 w=read(sector/'wrp.json')
 reg=read(sector/'registro.json')
 q=read(E/ensayo/'prueba.json')
 assert q['mapa']==m['mapa'] and q['mundo']==w['wrp']==m['mundo']
 assert q['addons']==m['archivos']and q['prueba']['estado']=='IDA_Y_VUELTA' and q['prueba']['hitos']==24
 assert q['prueba']['sin_recolocacion']and q['liberado']and not q['propio_activo']
 assert w['base']==MADRE['mundo']and w['nodos']==w['movidos']==0
 assert w['altas']==len(reg)==23 and w['objetos']==MADRE['terreno']['objetos']+23
 pre=read(sector/'pasos.json')
 assert pre['entrada']==w['wrp']and set(pre['nativos'])=={Path(u['path']).stem for u in reg if u['uso']=='urbano'}
 res=m['pbo'][PBO]['recursos']
 assert len(res)==17 and set(res)==set(m['pbo'][PBO]['agregados'])|set(read(capa/'capas.json')['capas'])|{WRP}
 assert m['pbo'][PBO]['conservados']==12569 and m['pbo'][PBO]['modificados']==5 and m['pbo'][PBO]['antes']==MADRE['archivos'][PBO]
 assert all(res[LOC+'/'+k+'.p3d']==o['sha'] for k,o in pre['nativos'].items())
 assert m['malla']==MADRE['malla'] and m['malla_sin_regenerar'] and m['malla_generada_con_mundo']==MADRE['malla_generada_con_mundo']
 assert w['alturas']==MADRE['terreno']['alturas']and w['red']==MADRE['terreno']['red']and not w['banderas']['persistente']
 assert read(arte/'inspection.json')['saved_file_sha256']==sha(arte/'Plaza.blend')
 save(E/'ensayo.json',q)
 for folder,files in [(sector,'registro wrp sector recibo pasos contacto_verde'),(con,'pieza'),(mat,'materia'),(Z/'campos','verde'),(capa,'capas'),(Z/'testigo','recibo'),(arte,'inspection')]:
  for key in files.split():put(E/('testigo'if folder==Z/'testigo'else '')/(key+'.json'),(folder/(key+'.json')).read_bytes())
 save(E/'apoyos.json',dict(entrada=MAP,alta=m['mapa'],inmueble=MADRE['registro'],modelos_estacion=MADRE['exterior']['paso']['modelos'],capas_anteriores=MADRE['capas'],inventario=reg))
 for n in ('planta.jpg','calle.jpg','centro.jpg'):put(E/n,(mat/n).read_bytes())
 put(E/'compilacion.json',(root/'Baltic-Moskovski.json').read_bytes())
 print('Ensayo y apoyos',q['run'],q['prueba']['hitos'],len(res))
def preparar(root,arte):
 final=destino(root)
 m=read(root/'Baltic-Moskovski.json');ed=read(root/'edicion.json')
 assert ed['mapa']==m['mapa']and ed['mundo']==m['mundo'] and ed['contrastados']==3258
 assert ed['anterior']==MADRE['edicion']
 final.mkdir(exist_ok=True,parents=True)
 assert not final.is_symlink() and not final.is_junction() and final.resolve().parent==IN.parent.resolve()
 control={}
 def copia(p,h,fijo=False):
  out=final/p.name
  if not out.exists():
   if fijo and p.drive==out.drive:out.hardlink_to(p)
   else:put(out,p.read_bytes())
  assert out.stat().st_size==p.stat().st_size and sha(out)==h,out
  control[p.name]=dict(sha256=h,bytes=out.stat().st_size)
  print('Verificado',p.name,h[:12],flush=True)
 copia(root/m['fichero'],m['mapa'],True)
 copia(root/ed['fichero'],ed['sha'],True)
 copia(root/ed['modulo'],ed['sha_modulo'],True)
 copia(arte/'Plaza.blend',read(arte/'inspection.json')['saved_file_sha256'])
 for f in ('Anden.blend','Moskovski.blend'):copia(IN/f,MADRE['material_entrega'][f]['sha256'])
 copia(root/'Baltic-Hitos.json',ed['hitos'])
 copia(R/'EDICION.md',sha(R/'EDICION.md'))
 save(E/'edicion.json',ed);save(E/'entrega.json',control)
 publicar(final)
if __name__=='__main__':
 arg=sys.argv
 if arg[1]=='apoyos':pasos(*(Z/n for n in arg[2:-1]),arg[-1])
 elif arg[1]=='copiar':preparar(Z/arg[2],Z/arg[3])
 else:raise ValueError(arg)
