"""Láminas cartográficas. Cortar agua y grava contra el terreno. Nunca dibujar el volumen de protección como la orilla."""
from area_n import *
import ast,itertools
R51=REV.parent/'baltic-51-20261216/fuentes/vanilla.py'
R17=REV.parent/'baltic-sectores-20261217/fuentes/contacto.py'
def recuperar(path,pin,nombres,**env):
 assert sha(path)==pin
 partes=[v for v in ast.parse(path.read_text('utf8')).body if isinstance(v,(ast.ClassDef,ast.FunctionDef))and v.name in nombres]
 assert len(partes)==len(nombres)
 exec(compile(ast.Module(partes,[]),str(path),'exec'),env)
 return env
def aguas(nativo):
 # Las mismas piezas de tablero y río que usa el WRP. Lectura de la revisión reseñada en accesos.
 p=T/nativo;met=read(p/'wrp.json')
 from paquete_n import cargar_w,fuentes_mapa,pack as packer
 w=cargar_w(nativo);info=read(p/'seleccion.json')
 pins,repl=fuentes_mapa(info)
 assert code(w.buf)==met['wrp']and code(w.h.tobytes())==info['terreno']and len(w.obj)==met['objetos']
 ind=np.array([n.startswith(('baltic_water_v30/','baltic_stream_pilot/','dz/water/'))or'/streams/'in n for n in w.n])
 ix=np.flatnonzero(ind[w.obj['model']])
 pack={};tablas={}
 for file in ('baltic_water_v30.pbo','baltic_stream_pilot.pbo'):
  src=repl.get(file,BASE/file)
  mem=src.read_bytes();assert code(mem)==pins[file]
  hh,ta,at=packer.table(src);tablas[file]=(ta,at['prefix'])
  pack[file]=io.BytesIO(mem)
 def dato(n):
  if n.startswith('dz/'):return (DZ/n).read_bytes()
  file,rel=capas.fuente(n)
  if file not in pack:return contenido(file,rel)
  ta,pr=tablas[file];assert pr+'/'+rel==n
  raw=q.get(pack[file],ta[rel])
  pl=info.get('placa',{})
  for pieza in (pl,pl.get('huerta',{}),pl.get('margen',{})):
   if pieza.get('modelo')==n:assert code(raw)==pieza['compiled']
  return raw
 sc=recuperar(R51,'c706aa6617bd8a4bc9df7f1119fbbc6d56504365275a6fd7fe3f2dad5542ac8b',('face','materialize'),np=np,pairwise=itertools.pairwise,xyz=lambda v:np.asarray(fm.xyz(v)),od=fm.od,children={},data=dato)
 mode=-1;tipos=collections.Counter();ras=collections.defaultdict(list);pin=[]
 dist=cKDTree(np.stack(list(O.values()))).query(w.obj[ix]['matrix'][:,9::2])[0]
 ix=ix[dist<585]
 print('Piezas de las cuencas',len(ix))
 for j in ix[np.argsort(w.obj['model'][ix])]:
  v=w.obj[j];b=int(v['model']);n=w.n[b]
  if b!=mode:
   mode=b;raw=dato(n);z=fm.od.ODOL.from_bytes(raw,strict=True)
   assert not z.lod_errors
  m=v['matrix'].reshape(4,3).astype(float);g=sc['materialize'](z,m,n)
  if not g:g['vista']=sc['face'](z.lods[0],m,'vista')
  si=tuple(a for a,r in g.items()if len(r))
  tipos[(n.split('/')[0],si)]+=1
  if not si and len(pin)<5:pin.append((n,len(z.lods[0].faces)))
  if n.startswith('baltic_water_v30/'):
   sitio=g.get('vista',[])
   if not len(sitio):sitio=g.get('agua',[])
   if len(sitio):ras['placa'].append(sitio.astype('f'))
   if len(g.get('agua',[])):ras['contacto'].append(g['agua'].astype('f'))
  else:
   if len(g.get('vista',[])):ras['rio'].append(g['vista'].astype('f'))
   if len(g.get('agua',[])):ras['rioFisico'].append(g['agua'].astype('f'))
  if len(g.get('grava',[])):ras['gravaFisica'].append(g['grava'].astype('f'))
  if len(g.get('gravaV',[])):ras['grava'].append(g['gravaV'].astype('f'))
 ts={k:np.vstack(a)for k,a in ras.items()}
 print('Clases',tipos,'ejemplos',pin,'caras',{n:len(v)for n,v in ts.items()})
 assert set(ts)=={'placa','rio','grava','contacto','rioFisico','gravaFisica'}
 f=io.BytesIO();np.savez(f,**ts,wrp=np.array(met['wrp']));outdata(p/'cotas-hidricas.npz',f.getvalue())
if __name__=='__main__':aguas(sys.argv[1])
