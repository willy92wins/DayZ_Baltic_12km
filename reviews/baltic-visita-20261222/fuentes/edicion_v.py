"""Edición completa de Baltic. Los materiales y modelos activos reproducen los PBO de esta entrega."""
from registros_v import *
from edicion_k import Flujo
def preparar(r,crear):
 p=B/EDIT;wrp=T/'mapa'/WRP
 assert p.stat().st_size==M['edicion_bytes'] and sha(wrp)==read(E/'bidones.json')['salida']
 with zipfile.ZipFile(p)as z:
  hist=json.loads(z.read('sha256.json'));h=json.loads(z.read('fuente.json'))
  assert list(hist)+['sha256.json']==z.namelist()
  assert hist[h['wrp_actual']]==M['mundo']and h['entrega']==MP and hist[h['registro_actual']]==sha(B/HITOS)
 m=read(r/'proyecto.json');mapa=read(r/'contenido.json');top=read(r/HITOS)
 assert m['mapa']==top['mapa'] and m['mundo']==top['mundo']==sha(wrp)
 patch={};resp='control/'+MP[:8]+'/';sector='visita/'
 nombres={n.casefold():n for n in hist}
 assert len(nombres)==len(hist)
 def an(n,u,pin=None):
  # El MLOD de Narva usa mayúsculas en el proyecto anterior. Mantener el nombre del archivo original.
  n=nombres.get(n.casefold(),n)
  dig=code(u)if isinstance(u,bytes)else sha(u)
  assert pin is None or pin==dig,n
  assert n not in patch and not n.startswith(('mlod/dz/','odol/dz/','material/dz/','visita/dz/'))
  if hist.get(n)==dig:return
  patch[n]=(u,dig)
 for name in [HITOS,'wrp.json','control.json',*m['indices']]:an(sector+name,r/name,m['indices'].get(name))
 an(sector+'bidones.json',E/'bidones.json')
 an(sector+'mundo/'+WRP,wrp,m['mundo'])
 an(sector+'porton.json',T/'narva/actual.json')
 for f in sorted(F.glob('*')):
  if f.suffix.lower() in ('.py','.cpp','.json'):
   # Congelar las fuentes antes de empezar a leer la edición de varios gigabytes.
   assert f.is_file() and f.resolve()==f
   an(sector+'fuentes/'+f.name,f.read_bytes())
 for k in KS:
  info=read(r/(k+'.json'));prefijo=pref(k)
  assert info['pbo']==m['archivos'][paquete(k)]
  an(sector+'datos/'+k+'.json',r/(k+'.json'))
  for n,file in archivos(r,k).items():
   an(sector+'autor/'+k+'/Fuente/'+prefijo+'/'+n,file)
   if n.endswith('.p3d'):an('mlod/'+prefijo+'/'+n,file,registro(k)['mlod'])
  # Estos generadores pasan por autor_v, nunca se ejecutan como un segundo exportador.
  for u in sorted((raiz(k)/'obra').glob('*/*.py')):
   an(sector+'autor/'+k+'/'+u.parent.name+'/'+u.name,u)
  for n,huella in info['recursos'].items():
   loc=('odol/' if n.endswith('.p3d')else 'material/')+prefijo+'/'+n
   an(loc,r/'modelos'/prefijo/n,huella)
 na=porton();d=T/'narva'/na['version']
 src=d/'proyecto'/PR
 for n in ('config.cpp','model.cfg',GATE):
  an('cuatro/autor/'+PR+'/'+n,src/n)
 an('mlod/'+PR+'/'+GATE,src/GATE,na['mlod'])
 for n,huella in na['recursos'].items():
  an(('odol/'if n.endswith('.p3d')else'material/')+PR+'/'+n,d/'stage'/PR/n,huella)
 # Mantener copia de cada recurso anterior sustituido o retirado antes de publicar la tabla nueva.
 fuera={n for n in hist if n.startswith('material/blt_once_')and n.split('/',1)[1] not in mapa}
 assert all(n.split('/',1)[1] in read_original for read_original in [read(B/'contenido.json')]for n in fuera)
 assert not fuera.intersection(patch)
 m0=dict(h,padre=MP,mundo_padre=M['mundo'],actualiza=MP,edicion_anterior=M['edicion'],edicion_que_sustituye=M['edicion'],entrega=m['mapa'],terreno_final=m['mundo'],registro_actual=sector+HITOS,proximo=sector+HITOS,wrp_actual=sector+'mundo/'+WRP,auditoria_sector=sector+'wrp.json',colocaciones=sector+'registro_once.json',once=sector+'registro_once.json',visita=sector+'control.json',malla_sin_regenerar=True,nota='Leer visita/EDICION.md. Once piezas retocadas, portón de Narva y altura de 58 bidones. La malla de IA sigue aplazada.')
 an(sector+'EDICION.md',("""# Baltic · Edición de la visita

Abrir fuente.json para localizar el registro, el terreno y las configuraciones en uso. El modelo editable de cada sitio está en visita/autor, en su carpeta Fuente. Las dependencias dz se resuelven desde la instalación original del juego. La carpeta mlod contiene los modelos editables y odol conserva el resultado compilado.

Los once encargos conservan sus identificadores. Las hojas de cada puerta doble comparten una fuente de animación. Las hojas simples y las correderas son independientes. En Narva se sustituye únicamente el portón doble de la frontera y su configuración. La terminal conserva dos entradas distintas.

Las referencias geográficas de esta versión están en visita/Baltic-Hitos.json y en los nueve registros contiguos. El WRP de visita/mundo rectifica únicamente el asiento de los 58 bidones en tierra. El de muelle se conserva. No se ha generado una malla nueva.

Las carpetas de los sectores anteriores conservan el estado histórico de sus entregas. Para volver a la edición anterior, usar su ZIP completo. No cargar las dos versiones a la vez. No usar generadores parciales como fuente final de los edificios. Los pasos de autoría están en visita/fuentes, con ajustes, accesorios, mecanismos y ensamblado antes de la compilación.

El aspecto dentro de DayZ y el funcionamiento real de las puertas quedan para la visita manual.
""").encode())
 an('fuente.json',serial(m0))
 def nombre(n):return resp+n if n in patch or n in fuera else n
 idx={nombre(n):v for n,v in hist.items()}
 assert not idx.keys()&patch.keys()
 idx.update({n:v[1] for n,v in patch.items()})
 assert len(idx)==len(hist)+len(patch)==len({n.casefold()for n in idx})
 for t in ('registro_actual','proximo','config_actual','config_bin_actual','wrp_actual','recorridos','auditoria_sector','seleccion','colocaciones','capas_actuales'):assert m0[t]in idx
 assert idx[m0['config_actual']]==m['plantillas']and idx[m0['config_bin_actual']]==m['config']
 odol={n[5:]for n in idx if n.startswith('odol/')}
 mlod={n[5:]for n in idx if n.startswith('mlod/')}
 assert odol==mlod and len(odol)==M['edicion_modelos']
 import paquete20 as q
 pares={n.split('/',1)[1].lower():v for n,v in idx.items()if n.startswith(('odol/',h['suelo_actual'],'material/'))and not n.startswith('material/fuentes/')}
 pares[WORLD+'/'+WRP]=idx[m0['wrp_actual']]
 pares[WORLD+'/config.bin']=idx[m0['config_bin_actual']]
 pares[WORLD+'/'+q.NM]=M['malla']
 for n,v in pares.items():assert mapa[n]==v,n
 assert all(pares.get(n)==v for n,v in mapa.items() if n.startswith(('blt_once_',PR+'/')))
 rec=dict(modelos=len(odol),recursos=len(idx),contrastados=len(pares)-3,mundo_y_config_y_malla=3,componentes=len(mapa),hitos=sha(r/HITOS),sustituciones=sum(1 for n in hist if n in patch),retirados=len(fuera))
 print('Contraste de la edición',rec,flush=True)
 if not crear:return
 out=r/EDIT;tmp=r/'nueva-edicion.parcial'
 if not out.exists():
  assert not tmp.exists() and sha(p)==M['edicion']
  with p.open('rb',buffering=8*1024**2)as base,zipfile.ZipFile(base)as old,tmp.open('xb',buffering=8*1024**2)as dst,zipfile.ZipFile(Flujo(dst),'w',allowZip64=True)as z:
   sec={}
   for j,(k,pin) in enumerate(hist.items()):
    zipadd(z,sec,nombre(k),old.read(k),pin)
    if j%1024==0:print('Edición',j,flush=True)
   for n,(b,pin)in patch.items():zipadd(z,sec,n,b,pin)
   assert sec==idx
   cerrar(z,sec)
  assert tmp.resolve()==tmp and tmp.parent==out.parent==r and not out.exists()
  tmp.rename(out)
 assert comprobar_edicion(out)==idx
 with zipfile.ZipFile(out)as z:
  assert json.loads(z.read('fuente.json'))==m0 and json.loads(z.read(m0['registro_actual']))==top
 rec['fuentes']={n.rsplit('/',1)[1]:v for n,v in idx.items()if n.startswith(sector+'fuentes/')}
 rec.update(mapa=m['mapa'],mundo=m['mundo'],anterior=M['edicion'],fichero=EDIT,sha=sha(out),bytes=out.stat().st_size)
 save(r/'edicion.json',rec)
 print('Edición leída',rec['sha'],rec['bytes'],flush=True)
if __name__=='__main__':preparar(caja(sys.argv[1]),'completa'in sys.argv)
