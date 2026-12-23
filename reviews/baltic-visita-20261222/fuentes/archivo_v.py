"""Cierre de la visita de diciembre. Solo archiva archivos enumerados y comprobados."""
from registros_v import *
ARCH=Path('E:/DayZ-Baltic-Archive/entregas/2026-12-22/Visita')
def preparar_registro(r):
 assert r.resolve()==r and r.parent==T
 m=read(r/'proyecto.json');ed=read(r/'edicion.json');gal=read(r/'galeria.json');ctrl=read(r/'control.json')
 assert m['mapa']==ed['mapa']==gal['mapa']==ctrl['mapa'] and m['mundo']==ed['mundo']==ctrl['mundo']
 assert m['mundo']==read(E/'bidones.json')['salida'] and m['malla']==M['malla']
 assert m['padre']==MP and m['archivo_edicion']==ed['fichero']==EDIT and m['archivo_modelos']==MODELOS
 assert m['edicion_anterior']==ed['anterior']==M['edicion']
 assert ed['fuentes']=={p.name:sha(p)for p in F.iterdir()if p.suffix.lower()in('.py','.json','.cpp')}
 assert len(gal['vistas'])==102 and gal['fichero']=='Baltic-Taller.html'
 assert len(m['archivos'])==38 and m['archivos']==read(r/'pines.json')
 assert m['movidos']==58 and m['revision']==ctrl['resumen']
 assert all(not m[k]for k in ('prueba_vigente','probado_en_servidor','probado_en_cliente','malla_corresponde_a_este_mundo'))
 assert m['malla_sin_regenerar'] and m['malla']==M['malla']
 assert m['fichero']=='Baltic-Visita.zip'and re.fullmatch('[a-f0-9]{64}',m['mapa'])
 dest=ARCH/m['mapa'][:8]
 m.update(carpeta=dest.as_posix(),edicion=ed['sha'],edicion_bytes=ed['bytes'],edicion_modelos=ed['modelos'],edicion_contrastes=ed['contrastados'],archivos_fuente=ed['recursos'],archivo_galeria=gal['fichero'],galeria=gal['sha'],vistas_de_taller=len(gal['vistas']),control=sha(r/'control.json'),contenido=sha(r/'contenido.json'),edicion_detalle=sha(r/'edicion.json'),primera_revision=read(T/'lote01/instalable.json')['mapa'])
 assert m['primera_revision'].startswith('ad2517ea')
 save(r/MAN,m)
 return m,dest
def archivar(r):
 m,dest=preparar_registro(r)
 assert ARCH.resolve()==ARCH and ARCH.is_dir() and dest.parent==ARCH and dest.resolve()==dest
 dest.mkdir(exist_ok=True)
 assert dest.resolve()==dest and not dest.is_junction()
 pendientes={}
 def an(n,p=None,pin=None):
  p=p or r/n; pin=pin or sha(p)
  assert n not in pendientes and (dest/n).resolve().is_relative_to(dest)
  assert p.resolve()==p and any(p.is_relative_to(h)for h in (r,E,OUT)) and not p.is_symlink()
  pendientes[n]=(p,pin)
 for n,pin in m['indices'].items():an(n,pin=pin)
 for n in ('pines.json','edicion.json','galeria.json','wrp.json'):an(n)
 for k in KS:an('modelos/'+k+'.json',r/(k+'.json'))
 an('bidones.json',E/'bidones.json')
 an(HITOS,pin=m['hitos'])
 an('control.json',pin=m['control'])
 an('contenido.json',pin=m['contenido'])
 an(m['archivo_galeria'],OUT/m['archivo_galeria'],m['galeria'])
 an(MODELOS,pin=m['modelos'])
 an(m['fichero'],pin=m['mapa'])
 an(EDIT,pin=m['edicion'])
 an(MAN)
 hashes={n:v for n,(p,v)in pendientes.items()}
 save(r/'integridad.json',hashes)
 an('integridad.json')
 for n,(p,h)in pendientes.items():
  q=dest/n
  assert q.resolve()==q and q.is_relative_to(dest) and not q.is_symlink()
  q.parent.mkdir(exist_ok=True)
  assert q.parent.resolve()==q.parent and not q.parent.is_junction()
  if not q.exists():
   assert p.is_file()and p.stat().st_nlink==1
   if n==EDIT:
    # La edición se acaba de releer por completo. Mismo volumen, sin sustituir el destino.
    assert os.name=='nt' and p.parent==r and p.drive==q.drive and q.parent==dest
    assert p.stat().st_size==m['edicion_bytes']
    p.rename(q)
   else:
    assert sha(p)==h,n
    with p.open('rb') as src,q.open('xb') as dst:shutil.copyfileobj(src,dst,4*1024**2)
  assert q.stat().st_nlink==1 and sha(q)==h,n
  if n.endswith(('.zip','.html')):print(n,q.stat().st_size,h,flush=True)
 assert read(dest/MAN)==m and read(dest/'integridad.json')==hashes
 assert {p.relative_to(dest).as_posix()for p in dest.rglob('*')if p.is_file()}==set(pendientes)
 assert len(m['indices'])==9 and read(dest/HITOS)['mapa']==m['mapa']
 for k in KS:
  assert read(dest/'modelos'/(k+'.json'))['pbo']==m['archivos'][paquete(k)]
 print('Entrega archivada',dest,len(pendientes),sha(dest/MAN),flush=True)
if __name__=='__main__':archivar(caja(sys.argv[1]))
