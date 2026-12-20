from replanteo import *
PAQUETE=TALLER/'origen'
MUESTRA=TMP/'local'
def locales():
 buf=WRP.read_bytes()
 (s,ini,pr),ob=abrir(buf)
 todos=set()
 for j,v in V.items():
  x,z,X,Z=v
  a,b=ob['matrix'][:,9],ob['matrix'][:,11]
  m=(a>x-334)&(a<X+334)&(b>z-334)&(b<Z+334)
  todos.update(nombres()[k]for k in np.unique(ob['model'][m])if not nombres()[k].startswith('dz/'))
 print('anclas en ventana grande',len(todos),flush=True)
 return todos
def pbos():
 print('carga',ZIP,flush=True)
 assert sha(ZIP)==PIN
 with zipfile.ZipFile(ZIP)as z:
  for item in z.infolist():
   if item.filename.endswith('.pbo'):
    k=Path(item.filename).name
    destino=PAQUETE/k
    if not destino.is_file():
     datos=z.read(item)
     assert code(datos)==BASE['archivos'][k]
     put(destino,datos)
    print(k,destino.stat().st_size,flush=True)
    yield k,destino
def modelo(name):
 if name.startswith('dz/'):return DZ.parent/name
 return MUESTRA/name
def extraer():
 ns=locales();obtenidos={}
 for k,path in pbos():
  data=path.read_bytes();assert code(data)==BASE['archivos'][k]
  encb,t,attrs=pbo_table(io.BytesIO(data),len(data));pref=attrs['prefix'].replace('\\','/').lower().strip('/')
  print('pbo',pref,len(t),flush=True)
  for n,e in t.items():
   nom=pref+'/'+n.lower()
   if nom in ns or (k=='narva_trial.pbo'and n.lower().startswith('data/layers/')and capa(n)):
    b=data[e.offset:e.offset+e.size]
    put(modelo(nom),b)
    obtenidos[nom]=code(b)
 assert ns.issubset(obtenidos),sorted(ns-set(obtenidos))[:6]
 print('registro',len(obtenidos),flush=True)
 save(D0/'anclas.json',dict(entrada=PIN,modelos=sorted(ns),datos=obtenidos))
def capa(n):
 aux=re.search(r'(?:^|/)[ms]_(\d+)_(\d+)_',n.lower())
 if not aux:return False
 i,j=map(int,aux.groups())
 v=sh.box(i*384-64,12288-j*384-448,i*384+448,12288-j*384+64)
 return any(v.intersects(sh.box(*p).buffer(80))for p in V.values())
if __name__=='__main__':extraer()
