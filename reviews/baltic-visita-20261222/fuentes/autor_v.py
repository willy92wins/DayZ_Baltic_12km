"""Vuelve a generar la geometría declarativa de los once autores sin ejecutar sus lanzadores."""
from base_v import *
import importlib,collections
def ruta(k):
 if k in ('SI01','PE01'):return 'Fuentes','compilar','write_model'
 if k in ('KR01','VO01','GR01'):return ('Proceso' if k=='GR01' else 'Construccion'),'juego','mlod'
 return 'Scripts','export','export'
def recortar(p,a,b,extra=''):
 s=p.read_text('utf-8-sig')
 assert s.count(a)==1 and s.count(b)==1,(p,a,b)
 i=s.index(a);j=s.index(b,i)
 output(p,s[:i]+extra+s[j:])
def cambiar(p,*pares):
 s=p.read_text('utf-8-sig')
 for a,b in pares:
  assert s.count(a)==1,(str(p),a,s.count(a))
  s=s.replace(a,b)
 output(p,s)
def preparar(k,carpeta):
 assert k in KS and re.fullmatch('[a-z][a-z0-9]{0,20}',carpeta)
 root=T/'piezas'/k/carpeta
 assert root.resolve()==root
 r=root/'obra'
 if not r.exists():
  shutil.copytree(AUT/k,r)
  for n in ('qa','Cache','tmp'):(r/n).mkdir(exist_ok=True)
 s,prog,fn=ruta(k)
 d=r/s
 os.environ.update(DAYZ_PROJECTS=str(DZ),DAYZ_PROJECT=str(DZ),DAYZ_TOOLS=str(BIN if s in ('Construccion','Proceso')else BIN.parent),BALTIC_LECTOR=str(OD),DAYZ_READERS=str(OD),PY3D_DIR=str(OD),PU01_PY3D=str(P3),DZ_ROOT=str(DZ/'dz'))
 sys.path.insert(0,str(d))
 return root,r,d,prog,fn
def piezas(k,m,t=1):
 if ruta(k)[1]=='juego':return m.build(t)[0]
 return m.parts
def inv(k,m):
 by={}
 for p in piezas(k,m):
  if isinstance(p,dict):n,v,c,ma=p['n'],p['v'],p['c'],p['m']
  else:n,v,c,ma=p[0],p[2],p[4] if len(p)==6 else p[5],p[1]
  v=np.asarray(v)
  if n not in by:by[n]=[0,v.min(0),v.max(0),0,set()]
  a=by[n];a[0]+=1;a[1]=np.minimum(a[1],v.min(0));a[2]=np.maximum(a[2],v.max(0));a[3]+=int(c);a[4].add(ma)
 save(RES/(k+'-piezas.json'),by)
 print(k,len(by),len(piezas(k,m)),flush=True)
def fuente(k,carpeta,auditar=False):
 root,r,d,prog,fn=preparar(k,carpeta)
 if not auditar:
  import ajustes_v
  ajustes_v.intervenir(k,d,recortar,cambiar)
  if prog=='export':
   p=d/'export.py';s=p.read_text('utf-8-sig')
   assert '    for rel in sorted(refs):' in s
   output(p,s[:s.index('    for rel in sorted(refs):')])
 m=importlib.import_module(prog)
 if prog=='compilar':m.build()
 if auditar:
  inv(k,m)
  return
 ajustes_v.seleccion(k,m)
 getattr(m,fn)()
 src=r/'Fuente'/pref(k)
 p=src/(pref(k)+'.p3d')
 assert p.is_file()
 return root,src
if __name__=='__main__':fuente(sys.argv[1],sys.argv[2],True)
