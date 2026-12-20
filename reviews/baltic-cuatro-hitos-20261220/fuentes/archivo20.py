"""Conservar la entrega de juego y un proyecto editable independiente del área de trabajo."""
from recursos20 import *
from basezip20 import destino,copia
def origen(root,sector):
 m=read(root/MAN);wr=read(sector/'wrp.json')
 assert m['zip_releido'] and m['padre']==PARENT and m['malla_sin_regenerar'] and m['malla']==ANT['malla']
 assert m['terreno']==wr and wr['wrp']==m['mundo']and wr['base']==ANT['mundo']
 assert set(m['archivos'])==set(PINS) and len(m['oficios'])==NUMERO and m['archivos']['baltic_narva.pbo']==NUEVOS['baltic_narva']['pbo']
 assert m['fichero']==NAME+'.zip'
 assert huella(PRE/pk.MAN)==sha(MFILE)
 reg=read(root/'Baltic-Hitos.json')
 assert len(reg['integrados'])==12 and reg['integrados'][:6]==ANT['integrados']and reg['integrados']==m['integrados']
 assert reg['mapa']==m['mapa'] and reg['mundo']==m['mundo']
 for key,doc in [('entorno_m01','registro_plaza'),('kingisepp','registro_kingisepp'),('cuatro','registro_cuatro')]:
  assert reg[key]['sha']==sha(root/(doc+'.json'))
 d=PUB/m['mapa'][:8]
 assert re.fullmatch('[a-f0-9]{64}',m['mapa']) and m['mapa']!=PARENT
 d.mkdir(parents=True,exist_ok=True)
 assert not any(p.is_symlink()or p.is_junction()for p in (d,PUB,PUB.parent,PUB.parent.parent))
 assert d.resolve()==d and PRE.resolve()!=d.resolve() and PRE.resolve().parent.parent==d.resolve().parent.parent
 archivo=root/m['fichero']
 if not archivo.exists():archivo=d/m['fichero']
 assert archivo.is_file()and not archivo.is_symlink()and m['bytes']==archivo.stat().st_size
 return m,reg,d
def editorial(root,m):
 ed=read(root/'edicion.json')
 assert m['mapa']==ed['mapa'] and m['mundo']==ed['mundo'] and ed['anterior']==ANT['edicion']
 assert ed['modelos']==1473 and ed['contrastados']==ANT['edicion_contrastes']+sum(len(v['compilado'])for v in NUEVOS.values())+9
 assert ed['mundo_y_config_y_malla']==3 and ed['componentes']==len(read(root/'contenido.json'))
 assert ed['hitos']==sha(root/'Baltic-Hitos.json')and ed['fichero']==EDIT and ed['recursos']>=6304
 return ed
def ficha(p):return dict(sha256=huella(p),bytes=p.stat().st_size)
def adjuntar(dest,c,p,h,n=None):
 out=dest/(n or p.name)
 assert out.resolve().parent==dest and out.name not in c and not out.is_symlink()
 assert p.is_file()and not p.is_symlink()
 copia(p,out,h,p.stat().st_size)
 assert not out.samefile(p)
 c[out.name]=dict(sha256=h,bytes=out.stat().st_size)
 print('Archivo',out.name,c[out.name]['bytes'],h[:12],flush=True)
def publicar(root,sector):
 m,reg,d=origen(root,sector);ed=editorial(root,m)
 c={}
 # Si se trasladaron ambos ZIP en el mismo volumen, leer y cotejar los archivos finales.
 for n,pin,total in ((m['fichero'],m['mapa'],m['bytes']),(EDIT,ed['sha'],ed['bytes'])):
  if (root/n).is_file():adjuntar(d,c,root/n,pin)
  else:
   out=d/n
   assert out.is_file()and not out.is_symlink()and out.resolve().parent==d
   c[n]=ficha(out)
   assert c[n]==dict(sha256=pin,bytes=total)
   print('Cotejado',n,total,pin[:12],flush=True)
 adjuntar(d,c,root/'Baltic-Hitos.json',ed['hitos'])
 for n,q in ANT['material_entrega'].items():
  if n.endswith('.blend'):adjuntar(d,c,PRE/n,q['sha256'])
 assert len(c)==14
 for n,(p,h)in BLEND.items():adjuntar(d,c,p,h,n)
 for n in ('registro_plaza.json','registro_kingisepp.json','registro_cuatro.json'):
  adjuntar(d,c,root/n,sha(root/n))
 adjuntar(d,c,F/'EDICION.md',sha(F/'EDICION.md'))
 assert len(c)==21 and sum(k.endswith('.blend')for k in c)==14
 save(EV/('material-'+m['mapa'][:8]+'.json'),c)
 print(len(c),sum(v['bytes']for v in c.values()))
def evidencia(root,sector):
 m,reg,d=origen(root,sector);ed=editorial(root,m)
 ficha='candidato-'+m['mapa'][:8]
 for folder,names in ((root,'Baltic-Hitos edicion registro_cuatro capas'),(sector,'recorridos calzada seleccion wrp sustituciones oficios')):
  for n in names.split():grabar(EV/ficha/(n+'.json'),(folder/(n+'.json')).read_bytes())
 grabar(EV/ficha/'compilacion.json',(root/MAN).read_bytes())
 for n in ['entrada.json','sector.json','recibo.json','binarize.log']:
  p=sector/'intervencion'/n
  if p.is_file():grabar(EV/ficha/'intervencion'/n,p.read_bytes())
 for n in ('Baltic-Hitos.json','registro_cuatro.json','registro_plaza.json','registro_kingisepp.json'):
  grabar(OUT/n,(root/n).read_bytes())
 print(ficha,ed['sha'][:12],sha(root/MAN))
if __name__=='__main__':{'guardar':publicar,'evidencia':evidencia}[sys.argv[1]](*(Z/x for x in sys.argv[2:]))
