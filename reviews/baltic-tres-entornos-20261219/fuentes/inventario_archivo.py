from pathlib import Path
import os,json,zipfile,hashlib,collections
h=Path('E:/DayZ-Baltic-Archive/entregas')
p=Path(__file__).resolve().parents[1]/'evidencia'
final=h/'2026-12-19/f55bd7bc'
protegidos={'2026-12-19/a24ca10d','2026-12-19/f55bd7bc'}
def tar(q):
 assert q.is_dir()and not q.is_symlink()and not q.is_junction()and q.resolve()==q.absolute()
def leer(q):
 with zipfile.ZipFile(q)as z:
  return json.loads(z.read('sha256.json'))if 'sha256.json'in z.namelist()else {}
def fichas(o):
 t=o/'SHA256SUMS.txt'
 return {i[66:]:i[:64] for i in t.read_text('utf-8-sig').splitlines()if len(i)>66}if t.exists() else {}
def contrastar():
 tar(h);tar(h.parent);tar(final)
 vigente=leer(final/'Baltic-Edicion.zip')
 assert len(vigente)==5510
 actual=set(vigente.values())
 data={}
 for d in ('2026-12-17','2026-12-18'):
  parent=h/d;tar(parent)
  children=sorted(parent.iterdir())
  print('Carpetas',d,','.join(f.name for f in children),flush=True)
  for a in children:
   if not a.is_dir():print(a.name);continue
   if a.is_junction()or a.is_symlink():print('enlace omitido',a);continue
   tar(a)
   assert a.resolve().parent==parent.resolve()
   meta=fichas(a)
   files={};data[a.relative_to(h).as_posix()]=files
   for f in sorted(a.iterdir()):
    if f.is_symlink()or f.is_junction()or not f.is_file():print('excluido',f);continue
    st=f.stat()
    d0=dict(bytes=st.st_size,links=st.st_nlink,sha=meta.get(f.name),mtime=st.st_mtime_ns)
    files[f.name]=d0
    ext=f.suffix.lower()
    if ext=='.zip':
     with zipfile.ZipFile(f)as z:
      names=z.namelist();d0['total']=len(names);d0['muestra']=names[:3];d0['ext']=dict(collections.Counter(Path(n).suffix.lower()for n in names))
      if 'sha256.json'in names:
       idx=json.loads(z.read('sha256.json'));d0['en_indice']=len(idx)
       if isinstance(idx,dict):
        omit={n:t for n,t in idx.items()if isinstance(t,str)and t not in actual}
        d0['sin_coincidencia']=omit;d0['ext_dif']=dict(collections.Counter(Path(n).suffix.lower()for n in omit))
    if st.st_size>2e6:print(a.name,f.name,round(st.st_size/1048576),st.st_nlink,('PIN'if meta.get(f.name)else '-'),d0.get('total',''),d0.get('ext_dif',d0.get('ext','')),flush=True)
   print('Lote',a.name,len(files),'ficheros,',len(meta),'en la relación',flush=True)
 (p/'inventario_archivo_E.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':contrastar()
